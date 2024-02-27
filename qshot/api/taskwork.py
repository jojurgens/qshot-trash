# pyright: reportGeneralTypeIssues=false
__all__ = ['find_or_create', 'copy_previous_week']

import pprint
import datetime as dt
from datetime import datetime, date, timedelta

import qshot
from qshot.qsix import long
from qshot import loggers
import qshot.constants as c
import qshot.lib.helpers as h
from qshot.sql.model import TaskWork
from . import _base
from . import task as api_task
from .find import _gui_find_one

if qshot.TYPE_CHECKING:
	from datetime import date, datetime
	from qshot.sql.model import *
	from qshot.api.entity import *
	from .typehint_helpers import *

LOG = loggers.getLogger(__name__)

class TaskWorkError(Exception):
	pass

entyhash = lambda x: x if isinstance(x, (int, long, str)) else qshot._entity_hash(x)

def find_or_create(
	    user,  # type: ResolvableUser
		task = None,  # type: ResolvableTask | None
		taskgroup = None,  # type: ResolvableEntity | None
		date = None, # type: str | date | datetime | None
		entity = None, # type: ResolvableAsset | ResolvableSequence | None
		step = '',
		return_type = 'gui',
		debug = None, # type: dict | None
		add_to_session = True,
		commit = True,
		**swallow
	):
	"""
    Create or find an existing TaskWork entry for a given task, user, and date.

    Args:
        `user`: Resolvable user (email, shortname, id or data)
        `task`: Resolvable task (dict or Task/TaskEntity).
        `entity`: Resolveable Asset, Sequence or Task object. If none, this will
		          be extracted from given task object
        `step`: Step for task.
        `date`: Date of taskwork entry.
        `debug`: Debug parameters dict.
        `commit` (bool): Whether to commit the session.
        `return_type`: Type of return, either 'gui' or 'declarative'.
        `add_to_session` (bool): Whether to add new TaskWork to session.
	"""
	_log_find_or_create(1, locals().copy())
	# ..................................................................................

	debug_args = debug or {}
	del debug
	task_is_new = True

	# Resolve the given task or entity to their corresponding sqa records
	task, entity, task_is_new = _resolve_rask(task, entity) # type: (task, Asset|Sequence, bool)

	if not task:
		# Fetch existing task for this entity/step, or create it
		# Note that this is only for Qshot tasks. Studio/project tasks are created by create_missing_studio_tasks()
		assert step
		LOG.info(u'[tw save] Created new task on %s / %s' % (entity, step))
		task = api_task.find_or_create(entity, step, debug=debug_args)
		if debug_args.get('return_new'):
			task, task_is_new = task
			LOG.debug(u'[tw save] Created new task %s' % task)
	else:
		LOG.debug('[tw save] Use existing task: <%s/%s>' % (task.code, task.id))

	step      = step or task.step # type: str
	user      = _base.resolve('User', user)  # type: User
	taskgroup = _base.resolve('TaskGroup', taskgroup) # type: TaskGroup
	_log_find_or_create(2, locals())

	if task.taskgroup and (task.project != task.taskgroup.project):
		# Send report on project mismatch
		raise TaskWorkError(
			'task.project DIFFERENT from task.taskgroup.project '
			'({task[project][id]}/{task[project][code]} !='
			' {task[taskgroup][project][id]}/{task[taskgroup][project][code]})'
			.format(**locals())
		)

	if not task.project.tb:
		# Die when Tidsbanken id missing on project
		raise TaskWorkError('Tidsbanken/24-7 id (tb) not set on project %s' % task.project)

	# Trying to avoid THAT bug
	_validate_taskgroup(taskgroup, task, entity)
	task.taskgroup = taskgroup

	if not date:
		date = datetime.now().date()

	# See if a TaskWork entry exists for given task/user/day
	work = TaskWork.find(
		TaskWork.task_id==task['id'],
		TaskWork.user_id==user['id'],
		TaskWork.date==date
	) # type: TaskWork

	if work:
		work = work[0]
		new = False
		assert work.step==task.step
		LOG.debug(u'[tw save] Found existing taskwork: %s/%s' % (work.code, work.id))
	else:
		# Nah, it didn't. Create it
		groupname, name = _get_taskwork_name(task, entity, user, date)
		code = task.code
		if task.step:
			code = code.replace('_'+task.step, '')
		elif task.step is None:
			# step should NOT be None, but have had it happen a few times, so...
			# No, WAIT, that's just Qshot tasks, isn't it?
			LOG.debug('Task.step is None')

		save_data = {
			'code': code,
			'name': name,
			'task': task,
			'user_id':  user.id, # Must set user_id, not just user, for this to work
			'username': user.shortname, # lazy ass helper column - not to be used in production
			'project': task.project,
			'date': date,
			'step': task.step,
			'groupname': groupname,
			'taskgroup': taskgroup,
			'_thumbnail': task._thumbnail,
		}
		print(
			'[tw save] Creating new TaskWork record with args: {\n    %s\n}'
			% u'\n    '.join(pprint.pformat(save_data)[1:-1].split('\n'))
		)

		work = TaskWork(**save_data)
		work.__NEW = True

		if task.link_type != 'Qore':
			assert work.step == task.step==step

		if add_to_session or commit:
			work.add_to_session(commit)

		new = True
		LOG.notice(
			u"[tw save] Created taskwork: '{code}' on '{projectname} for {user}/{date}"
			.format(**{k: work.get(k) for k in ('code', 'projectname', 'user', 'date')})
       )

	#result = _base._return_entitity(work, return_type)
	#return result
	if return_type=='declarative' or commit is False:
		return work
	else:
		if debug_args.get('return_new'):
			return _gui_find_one('TaskWork', id=work.id), new
		else:
			return _gui_find_one('TaskWork', id=work.id, map_entity=return_type!='dict')


def _validate_taskgroup(taskgroup, task, entity):
	"""Do some extensive checking for an error that has kept appearing -
	probably due to a gui bug with the Add Activity panel"""
	# type: (TaskGroup, Task, Asset | Sequence) -> None

	def _handle_error(msg, deathmurderkill=True):
		if qshot.DEBUGMODE and deathmurderkill:
			raise TaskWorkError(msg)
		else:
			try:
				raise TaskWorkError(msg)
			except:
				qshot.report_exception()

	_debug = {
		'taskgroup': qshot._entity_hash(taskgroup),
		'task':  qshot._entity_hash(task),
		'entity':  qshot._entity_hash(entity)
		} # type: ignore
	if not taskgroup:
		raise TaskWorkError('TaskGroup is None')

	for tw in taskgroup.taskwork:
		if not tw.task:
			qshot.RAISE_HELL('No task on %s' % tw)
		elif tw.task.retired:
			# tw,tw.task
			#(TaskWork('sabeltann2 / parrotSabeltann_model - Svein.Otto (2023-02-28) False', hours=0.5, id=22786),
			# Task(id=304558))
			_handle_error('taskgroup has retired tasks', deathmurderkill=False)

		if task.taskgroup_id != taskgroup.id:
			_handle_error('Task/TaskGroup mismatch')

		if taskgroup.project_id != task.project_id:
			_handle_error('TaskGroup/Task project mismatch (%s/%s)' % (taskgroup.project_id, task.project_id))

		if (taskgroup.step or '') != (task.step or ''):
			_handle_error('TaskGroup/Task step mismatch (%s/%s)' % (taskgroup.step, task.step))

		# Some extra assertions to safeguard us from evil bugs
		if entity:
			if entity.entity_type=='Asset':
				# Slightly inefficient way of writing this - casting ids to a list
				#  first and then checking them, but we want to ensure
				# that we have enough debug data later on if an exception is raised
				"""
				[Task(id=304558),
				Task('sabeltann2/Animasjon - Char model/Svein.Otto/ip', id=312856),
				Task('sabeltann2/Animasjon - Char model/Svein.Otto/ip', id=312856),
				Task('sabeltann2/Animasjon - Char model/Svein.Otto/ip', id=312856),
				Task('sabeltann2/Animasjon - Char model/Julian/ip',     id=312935),
				Task('sabeltann2/Animasjon - Char model/Julian/ip',     id=312935),
				Task('sabeltann2/Animasjon - Char model/Julian/ip',     id=312935),
				Task('sabeltann2/Animasjon - Char model/Julian/ip',     id=312935),
				Task('sabeltann2/Animasjon - Char model/Julian/ip',     id=312935)]
				"""
				no_task_asset_id = [
					tw.task.id
					for tw in taskgroup.taskwork
					if not tw.task.asset_id and not tw.task.retired and not tw.retired
					and tw.task.id not in [312856, 312856, 312856, 312935, 312935, 312935, 312935, 312935]
				]

				if no_task_asset_id:
					_handle_error('asset not set on all tasks in taskgroup', deathmurderkill=False)

			elif entity.entity_type=='Sequence':
				##[(tw, tw.task) for tw in taskgroup.taskwork if not tw.task.sequence_id if not tw.retired and tw.hours]
				##[tw.id for tw in taskgroup.taskwork if not tw.task.sequence_id ]
				## {Task('spermageddon/Animasjon - ANIM Adrian/Adrian.d/fin', id=312904),
				##  Task('spermageddon/Animasjon - ANIM Christos/Chris/fin', id=312913)}
				seq_ids = [
					tw.task.sequence_id for tw in taskgroup.taskwork
					if not tw.task.sequence_id
					and tw.task.id not in [312904, 312913]
				]
				if not all(seq_ids):
					_handle_error('sequence not set on all tasks in taskgroup')
			else:
				errors = []
				for tw in taskgroup.taskwork:
					if tw.task.asset_id or tw.task.sequence_id:
						errors.append(qshot._entity_hash(tw.task))
				if errors:
					_handle_error('asset or sequence set on task that shouldnt have any')

		##LOG.info(u'[tw save] Set taskgroup on task: %s/%s > %s/%s' % (
		##	task.code, task.id, taskgroup.code, taskgroup.id
		##))

@qshot.catch_errors
def _log_find_or_create(wat, loc):
	#LOG.info(u'\napi.taskwork.find_or_create(**%s)' % pprint.pformat(loc))
	if wat == 1:
		task, entity, user = loc['task'], loc['entity'], loc['user']
		logdata = loc.copy()
		logdata.update({
			'date': loc['date'],
			'task': (task if isinstance(task, (int, long)) else (qshot._entity_hash(task) if task else 'NA')),
			'entity': qshot._entity_hash(entity) if entity else 'NA',
			'user': (user if isinstance(user, (int, long)) else (user['shortname'] if user else 'NA'))
		})
		msg = (
			u"[tw save] Find or create TaskWork entry on {date} with task='{task}',"
			u" entity = '{entity},' user = '{user}'".format(**logdata)
		)
		LOG.info(msg.replace('\n', ' ').replace('  ', ' '))

		msg2 = u'\n'.join((
			u"def find_or_create(",
			u"    user = {user}",
			u"    task = {task},",
			u"    taskgroup = {taskgroup},",
			u"    date = '{date},",
			u"    entity = {entity},",
			u"    step = '{step}',",
			u"    return_type = '{return_type}',",
			u"    add_to_session = True,",
			u"    commit = True",
			u")"
		)).format(**logdata)
		print(msg2)
	else:
		LOG.debug(
			u'[tw save] Creating or fetching TaskWork for...'
			u'\n                 task: {task}'
			u'\n           task.users: {task[users]}'
			u'\n                 user: {user}'
			u'\n              project: {task[project]}'
			u'\n            taskgroup: {taskgroup}'
			u'\n    taskgroup_project: {tg_prj}'
			u'\n          task_is_new: {task_is_new}'
			.format(tg_prj=loc['taskgroup'].project if loc['taskgroup'] else None, **loc)
		)

def _resolve_rask(task, entity):
	if task or (entity and entity['entity_type']=='Task') \
	   or (entity is None and task):
		LOG.debug(u'[tw save] Resolving task - passed task: %s, entity: %s' % (
			'yes' if task else 'no', 'yes' if entity else 'no',
		))
		task = _base.resolve_one('Task', task or entity) # type: Task  # type: ignore
		LOG.debug(u'[tw save] Resolved task %s' % task)
		if task.link_type==c.QORE_TASK_LINKTYPE:
			assert entity is None
		else:
			entity = api_task.linked_entity(task) # type: Asset | Sequence  # type: ignore
			LOG.debug(u'[tw save] Resolved entity %s' % entity)
		task_is_new = False
		#assert task.taskgroup.id == taskgroup
	elif task.link_type != c.QORE_TASK_LINKTYPE:
		# Entity will be asset or sequence
		entity  = _base.resolve(entity['entity_type'], entity) # type: Asset | Sequence # type: ignore
		LOG.debug(u'[tw save] Resolved entity %s' % entity)
		if task:
			task  = _base.resolve_one('Task', task) # type: Task  # type: ignore
			LOG.debug(u'[tw save] Resolved task %s' % entity)
			task_is_new = False
	return task, entity, task_is_new

def _get_taskwork_name(task, entity, user, date):
	if task.link_type == c.QORE_TASK_LINKTYPE:
		try:
			groupname = (
				u'{user[shortname]}/{task[projectname]}'
				u'/{task[taskgroup_id]}-#092hdo9'.format(**locals())
			)
		except:
			groupname = "unicode jesus christ"
		tw_name = (
			u'{task[projectname]} / '
			u'{category} / {task[taskgroup][label]}'
			u' - {user[shortname]} ({date})'
			).format(
				category = (task.taskgroup.category
							or task.taskgroup.taskgroupdefault.label),
				**locals()
			).replace('\r', ' ')
	else:
		tw_name = (
			'{task[projectname]} / {task[code]}'
			' - {user[shortname]} ({date})'
		).format(**locals())

		if entity.entity_type=='Asset':
			assettype = entity['type'].lower()
			if assettype not in ('char', 'prop', 'set'):
				assettype = 'prop'
			groupname = (
				'{user[shortname]}/{entity[projectname]}'
				'/{assettype}-{task[step]}'.format(**locals())
			)
		else:
			groupname = (
				'{user[shortname]}/{entity[projectname]}'
				'/seq-{task[step]}'.format(**locals())
			)
	return groupname, tw_name

def copy_previous_week(user, week=None, year=None):
	# Also used to have copy_previous_day - last seen in 5513a07ee617047c9e397fee5e2ec0003bad2cef
	from qshot.apps.qclock.api.taskworks import get_taskworks
	if week:
		last_week = week - 1
		date = h.days_in_week(year, week)[0]
	else:
		date = dt.datetime.now()
		last_week = date.isocalendar()[1] - 1

	last_week_work = get_taskworks(user, last_week, year)
	result = {'ended': [], 'new': [], 'exist': []}

	for entry in last_week_work:
		if entry.qr_taskgroup['ended']:
			result['ended'].append(entry)
		else:
			record = find_or_create(
				user=user,
				task=entry.qr_task,
				date=date,
				taskgroup=(entry.qr_taskgroup or {}).get('id'),
				commit=False
			)
			if hasattr(record, '__NEW'):
				result['new'].append(record)
				del record.__NEW
			else:
				result['exist'].append(record)
	TaskWork.commit()
	return result

##class TykkeTerje(qshot.sdict):
##	pass
##class FeteGrethe(qshot.sdict)

def validate_hours_before_submit(rows):
	# Still relies on silly QClock column names, but that will be fixed soon

	from qshot.apps.qclock.config import columnkeys as _
	sumHours = 0
	message = []
	"""
	row.qr_days looks like this:
	{'fri': <DayPlaceHolder  {'date': datetime.date(2024, 3, 1), 'tw_date': datetime.date(2024, 3, 1), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1439, 'entity_type': 'Project', 'code': 'spermageddon', 'name': 'Spermageddon', 'tb': 1012, 'type': 'Feature Film', 'brand': '', 'department': 2, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'Anim', 'category': 'Animasjon'}} at 0x176D005DE48>,
	 'mon': <TaskWorkEntry 'b'spermageddon - Animasjon / Anim / q068.0_anim (Jo, 2024-02-26, 0.0 hrs)'' at 0x176d004f308>,
	 'sat': <DayPlaceHolder  {'date': datetime.date(2024, 3, 2), 'tw_date': datetime.date(2024, 3, 2), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1439, 'entity_type': 'Project', 'code': 'spermageddon', 'name': 'Spermageddon', 'tb': 1012, 'type': 'Feature Film', 'brand': '', 'department': 2, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'Anim', 'category': 'Animasjon'}} at 0x176D005DEC8>,
	 'sun': <DayPlaceHolder  {'date': datetime.date(2024, 3, 3), 'tw_date': datetime.date(2024, 3, 3), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1439, 'entity_type': 'Project', 'code': 'spermageddon', 'name': 'Spermageddon', 'tb': 1012, 'type': 'Feature Film', 'brand': '', 'department': 2, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'Anim', 'category': 'Animasjon'}} at 0x176D005DF48>,
	 'thu': <DayPlaceHolder  {'date': datetime.date(2024, 2, 29), 'tw_date': datetime.date(2024, 2, 29), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1439, 'entity_type': 'Project', 'code': 'spermageddon', 'name': 'Spermageddon', 'tb': 1012, 'type': 'Feature Film', 'brand': '', 'department': 2, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'Anim', 'category': 'Animasjon'}} at 0x176D005DDC8>,
	 'tue': <DayPlaceHolder  {'date': datetime.date(2024, 2, 27), 'tw_date': datetime.date(2024, 2, 27), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1439, 'entity_type': 'Project', 'code': 'spermageddon', 'name': 'Spermageddon', 'tb': 1012, 'type': 'Feature Film', 'brand': '', 'department': 2, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'Anim', 'category': 'Animasjon'}} at 0x176D005DCC8>,
	 'wed': <DayPlaceHolder  {'date': datetime.date(2024, 2, 28), 'tw_date': datetime.date(2024, 2, 28), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1439, 'entity_type': 'Project', 'code': 'spermageddon', 'name': 'Spermageddon', 'tb': 1012, 'type': 'Feature Film', 'brand': '', 'department': 2, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'Anim', 'category': 'Animasjon'}} at 0x176D005DD48>}

	 """
	# Turn list of hours into something nore readable and CoPilot'able
	data = []
	for row in rows:
		"""
		row example

		{'_QUERY': < ... retired = FALSE AND date >= '2024-02-26' AND date <= '2024-03-03' AND User.id = '15' >,
		'code': 'Pipeline / IT-Drift/It - Path Templates/It/QTemplate',
		'entity_type': 'QClock',
		'hello': 'kw2o02b2',
		'id': 325151,
		'qr_asset': {'code': None, 'entity_type': 'Asset', 'id': None, 'type': None},
		'qr_asset_type': None,
		'qr_code': 'Pipeline / IT-Drift/It - Path Templates/It/QTemplate',
		'qr_data_type': 'Studio Activities',
		'qr_days': {'fri': <DayPlaceHolder  {'date': datetime.date(2024, 3, 1), 'tw_date': datetime.date(2024, 3, 1), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1546, 'entity_type': 'Project', 'code': 'pipe', 'name': 'Pipeline / IT-Drift', 'tb': 101, 'type': 'Qvisten', 'brand': '', 'department': 1, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'QTemplate', 'category': 'It'}} at 0x207F804E548>,
					'mon': <TaskWorkEntry 'b'pipe - It / QTemplate / It - Path Templates (Jo, 2024-02-26, 0.0 hrs)'' at 0x207f8047f48>,
					'sat': <DayPlaceHolder  {'date': datetime.date(2024, 3, 2), 'tw_date': datetime.date(2024, 3, 2), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1546, 'entity_type': 'Project', 'code': 'pipe', 'name': 'Pipeline / IT-Drift', 'tb': 101, 'type': 'Qvisten', 'brand': '', 'department': 1, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'QTemplate', 'category': 'It'}} at 0x207F804E5C8>,
					'sun': <DayPlaceHolder  {'date': datetime.date(2024, 3, 3), 'tw_date': datetime.date(2024, 3, 3), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1546, 'entity_type': 'Project', 'code': 'pipe', 'name': 'Pipeline / IT-Drift', 'tb': 101, 'type': 'Qvisten', 'brand': '', 'department': 1, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'QTemplate', 'category': 'It'}} at 0x207F804E648>,
					'thu': <DayPlaceHolder  {'date': datetime.date(2024, 2, 29), 'tw_date': datetime.date(2024, 2, 29), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1546, 'entity_type': 'Project', 'code': 'pipe', 'name': 'Pipeline / IT-Drift', 'tb': 101, 'type': 'Qvisten', 'brand': '', 'department': 1, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'QTemplate', 'category': 'It'}} at 0x207F804E4C8>,
					'tue': <DayPlaceHolder  {'date': datetime.date(2024, 2, 27), 'tw_date': datetime.date(2024, 2, 27), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1546, 'entity_type': 'Project', 'code': 'pipe', 'name': 'Pipeline / IT-Drift', 'tb': 101, 'type': 'Qvisten', 'brand': '', 'department': 1, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'QTemplate', 'category': 'It'}} at 0x207F804E3C8>,
					'wed': <DayPlaceHolder  {'date': datetime.date(2024, 2, 28), 'tw_date': datetime.date(2024, 2, 28), 'tw_hours': 0, 'placeholder': True, 'tw_status': '', 'tw_project': {'id': 1546, 'entity_type': 'Project', 'code': 'pipe', 'name': 'Pipeline / IT-Drift', 'tb': 101, 'type': 'Qvisten', 'brand': '', 'department': 1, 'status': 'Active'}, 'hello': '320292j', 'user': {'entity_type': 'User', 'code': 'Jo_Jurgens', 'id': 15, 'name': 'Jo Jurgens', 'login': 'jo.jurgens', 'shortname': 'Jo'}, 'activity': {'label': 'QTemplate', 'category': 'It'}} at 0x207F804E448>},
		'qr_fetched': datetime.datetime(2024, 2, 26, 21, 42, 35, 668726),
		'qr_icon': Icon('C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot-beta/resources/icons/projects/pipe.png'),
		'qr_is_qshot': False,
		'qr_name': 'pipe / Pipelineutvikler / QTemplate - Jo (2024-02-26)',
		'qr_number': 492902,
		'qr_project': {'brand': '',
					   'code': 'pipe',
					   'department': 1,
					   'entity_type': 'Project',
					   'id': 1546,
					   'name': 'Pipeline / IT-Drift',
					   'status': 'Active',
					   'tb': 101,
					   'type': 'Qvisten'},
		'qr_project_name': 'Pipeline / IT-Drift',
		'qr_projectname': 'pipe',
		'qr_sequence': {'code': None,
						'entity_type': 'Sequence',
						'id': None,
						'title': None},
		'qr_status': '',
		'qr_step': '',
		'qr_task': {'code': 'It - Path Templates',
					'entity_type': 'Task',
					'id': 325151,
					'link_type': 'Qore',
					'number': 492902,
					'project': 'pipe',
					'project_id': 1546,
					'retired': 0,
					'status': '',
					'step': '',
					'taskgroup_id': 2041,
					'taskgroupdefault_id': 1135,
					'usernames': 'Jo'},
		'qr_task_code': 'It - Path Templates',
		'qr_task_id': 325151,
		'qr_task_link_type': 'Qore',
		'qr_task_project': 'pipe',
		'qr_task_project_id': 1546,
		'qr_task_retired': 0,
		'qr_task_status': '',
		'qr_task_step': '',
		'qr_task_thumbnail': {},
		'qr_task_usernames': 'Jo',
		'qr_taskgroup': {'category': 'It',
						 'code': '49: It / Qtemplate (492902))',
						 'code2': 'It: 492902 - Qtemplate - pipe',
						 'ended': 0,
						 'entity_type': 'Taskgroup',
						 'id': 2041,
						 'label': 'QTemplate',
						 'number': 492902,
						 'project': 'pipe',
						 'project_id': 1546,
						 'taskgroupdefault_id': 1135},
		'qr_taskgroup_category': 'It',
		'qr_taskgroup_category_number': -666,
		'qr_taskgroup_ended': 0,
		'qr_taskgroup_id': 2041,
		'qr_taskgroup_label': 'QTemplate',
		'qr_taskgroup_label2': 'QTemplate',
		'qr_taskgroup_number': 492902,
		'qr_taskgroup_project': 'pipe',
		'qr_taskgroup_project_id': 1546,
		'qr_user': {'entity_type': 'User', 'id': 15, 'shortname': 'Jo', 'tb': 53},
		'qr_week': 9,
		'shittBallZ': '',
		'thumbnail': {...}
		"""
		day_default = {
			'taskgroup': {'code': row.qr_taskgroup['code'],'id': row.qr_taskgroup['id']},
			'project': {'code': row.qr_project['code'],'id': row.qr_project['id']},
			'user': {'shortname': row.qr_user['shortname'],'id': row.qr_user['id']},
			'task': {'code': row.qr_task['code'],'id': row.qr_task['id']}
		}
		for day in row.qr_days.values():
			"""
			day example:
			{'activity': {'category': 'It', 'label': 'QTemplate'},
			'date': datetime.date(2024, 3, 3),
			'hello': '320292j',
			'placeholder': True,
			'tw_date': datetime.date(2024, 3, 3),
			'tw_hours': 0,
			'tw_project': {'brand': '',
						   'code': 'pipe',
						   'department': 1,
						   'entity_type': 'Project',
						   'id': 1546,
						   'name': 'Pipeline / IT-Drift',
						   'status': 'Active',
						   'tb': 101,
						   'type': 'Qvisten'},
			'tw_status': '',
			'user': {'code': 'Jo_Jurgens',
					 'entity_type': 'User',
					 'id': 15,
					 'login': 'jo.jurgens',
					 'name': 'Jo Jurgens',
					 'shortname': 'Jo'}}
					 """


			#if day.tw_hours:
			day_data = {
				'date': day.tw_date,
				'hours': day.tw_hours,
				'id': day.tw_id,
				#'comment': day.tw_comment,
				'status': day.tw_status,
				'day': day.tw_date.strftime('%A')
			}
			day_data.update(day_default)
			data.append(day_data)

	# Sum all hours
	all_hours = sum([day['hours'] for day in data])
	#sum_by_day = (day['day'], day['hours']) for day in data}

	if not all_hours:
		return False, 'Found no hours to submit.', []

	workweek_days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
	weekend_days = ['Saturday', 'Sunday']
	sum_by_day = {day: 0 for day in workweek_days + weekend_days}
	for entry in data:
		sum_by_day[entry['day']] += entry['hours']


	workweek_hours   = sum([sum_by_day[day] for day in workweek_days])
	weekend_hours    = sum([sum_by_day[day] for day in weekend_days])

	days_w_no_hours = [day for day in workweek_days if sum_by_day[day] == 0]
	days_w_less     = [day for day in workweek_days if sum_by_day[day] < 7.5 and day not in days_w_no_hours]
	days_w_more     = [day for day in workweek_days if sum_by_day[day] > 7.5]

	if days_w_no_hours:
		message.append('You have no hours on %s' % ', '.join(days_w_no_hours))
	if days_w_less:
		message.append('You have less than 7.5 hours on %s' % ', '.join(days_w_less))
	if days_w_more:
		message.append('You have more than 7.5 hours on %s' % ', '.join(days_w_more))
	if weekend_hours:
		message.append('You have worked on a weekend')

	# Show how many hours have been logged combined on the workweek, with another line if on weekend
	if message:
		message.append('')
	message.append('Found %s hours to submit' % all_hours)
	total_expected = 37.5
	if all_hours < total_expected:
		message.append('This is %s hours less than the required 37.5' % (total_expected - all_hours))
	elif all_hours > total_expected:
		message.append('This is %s hours more than the required 37.5' % (all_hours - total_expected))

	return True, '\n'.join(message), [row for row in data if row['hours']]

def dingel_dangel(self, rows):
	from qshot.sql.model import TaskWork

	ids = [row['id'] for row in rows]
	taskworks = TaskWork.find(TaskWork.id.in_(ids))

	for tw in taskworks:
		tw.status = 'rev'
	TaskWork.commit()

	self.reloadGridFromPage()