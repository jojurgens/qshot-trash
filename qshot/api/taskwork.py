# pyright: reportGeneralTypeIssues=false
# elisabeth [147544, 147543]
from qshot.qsix import long


__all__ = ['find_or_create', 'copy_previous_week']

import pprint
from datetime import datetime, date, timedelta

import qshot
from qshot import loggers
import qshot.constants as c
from qshot.sql.model import TaskWork
from . find import find
from . import _base
from . import task as api_task
from .find import _gui_find_one

if qshot.TYPE_CHECKING: # pragma: no cover
	from qshot.sql.model import *

LOG = loggers.getLogger(__name__)

entyhash = lambda x: x if isinstance(x, (int, long, str)) else qshot._entity_hash(x)

def find_or_create(
	    user,  # type: str | int | dict | User | UserEntity # type: ignore
		task = None,  # type: dict | Task # type: ignore
		taskgroup = None,  # type: dict | int | TaskGroup # type: ignore
		date = None, # type: str | date | datetime | None
		entity = None, # type: Asset | Sequence | Task | None # type: ignore
		step = '',
		return_type = 'gui',
		debug = None, # type: dict | None
		add_to_session = True,
		commit = True,
		**swallow
	):
	"""
    Creates or finds an existing TaskWork entry for a given task, user, and date.

    Args:
        user: Resolvable user (email, shortname, id or data)
        task: Resolvable task (dict or Task/TaskEntity).
        entity: Resolveable Asset, Sequence or Task object. If none, this will
		        be extracted from given task object
        step: Step for task.
        date: Date of taskwork entry.
        return_type: Type of return, either 'gui' or 'declarative'.
        debug: Debug parameters dict.
        add_to_session (bool): Whether to add new TaskWork to session.
        commit (bool): Whether to commit the session.

    Returns:
        Returns TaskWork entry for given task, user, and date.
	"""
	_megalog(1, locals().copy())
	# ..................................................................................

	debug_args = debug or {}
	del debug
	task_is_new = True

	# Resolve the given task or entity to their corresponding sqa records
	task, entity, task_is_new = _resolve_rask(task, entity) # type: (task, Asset | Sequence, bool)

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
	"""
	From qapi version:
	try:
		taskgroup = _base.resolve('TaskGroup', taskgroup) # type: TaskGroup
	except:
		qshot.report_exception()
		taskgroup = None

	# If taskgroup not set on task (buggeti bug), simply set it to the provided TaskGroup
	if taskgroup:
		if not task.taskgroup_id:
			task.taskgroup = taskgroup
		elif task.taskgroup_id != taskgroup.id:
			try:
				raise qshot.exc.HandledError('Task/TaskGroup mismatch')
			except:
				qshot.report_exception()
	"""	
	taskgroup = _base.resolve('TaskGroup', taskgroup) # type: TaskGroup

	if 1:
		if 1:
			try:
				# so much debug oh no
				_taskgroup_project = taskgroup.project if taskgroup else None
				LOG.info(
					'[tw save] Creating TaskWork, woopti woop, using...'
					'\n                 task: {task}'
					'\n           task.users: {task[users]}'
					'\n                 user: {user}'
					'\n              project: {task[project]}'
					'\n            taskgroup: {taskgroup}'
					'\n    taskgroup_project: {_taskgroup_project}'
					'\n          task_is_new: {task_is_new}'
					.format(**locals())
				)
			except:
				qshot.report_exception(logger=LOG)

	if task.taskgroup and (task.project != task.taskgroup.project):
		# Send report on project mismatch
		try:
			raise ArithmeticError('task.project != task.taskgroup.project')
		except:
			qshot.report_exception(logger=LOG)

	if not task.project.tb:
		# Die when Tidsbanken id missing on project
		raise Exception('tb not set on project %s' % task.project)

	# If taskgroup not set on task (buggeti bug), simply set it to the provided TaskGroup
	if taskgroup:
		if not task.taskgroup_id:
			LOG.info(u'[tw save] Set taskgroup on task: %s/%s > %s/%s' % (
				task.code, task.id, taskgroup.code, taskgroup.id
			))
			task.taskgroup = taskgroup
		elif task.taskgroup_id != taskgroup.id:
			try:
				raise qshot.exc.HandledError('Task/TaskGroup mismatch')
			except:
				qshot.report_exception(logger=LOG)
	else:
		try:
			raise ArithmeticError('No taskgroup')
		except:
			qshot.report_exception(logger=LOG)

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
		"""
		FUCKFAIL:
		<TaskWork b'spermageddon / q041.0_crowdsim - Johan b. (2023-09-19)' (142057) at 0x1deda97b388>
		Task(code='Animasjon - Vfx supervisor', id=310697)
		"""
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
			# No, WAIT, thats just Qshot tasks isnt it?
			LOG.debug('Task.step is None')#, extra_data=qshot._entity_hash(task))

		save_data = {
			'code':         code,
			'name':         name,
			'task':         task,
			'user_id':      user.id, # Must set user_id, not just user, for this to work
			'username':     user['shortname'], # lazy ass helper column - not to be used in production
			'project':      task.project,
			'date':         date,
			'step':         task.step,
			'groupname':    groupname,
			'taskgroup':    taskgroup,
			'_thumbnail':   task._thumbnail,
		}
		try:
			if 1:
				if 1:
					# WHat a fucking amount of logginhg
					LOG.info(u'[tw save] Creating new TaskWork record with args: {\n    %s\n}'
						  % '\n    '.join(pprint.pformat(save_data)[1:-1].split('\n')))
		except:
			qshot.report_exception(logger=LOG)

		work = TaskWork(**save_data)
		work.__NEW = True

		if task.link_type != 'Qore':
			assert work.step == task.step==step

		if add_to_session or commit:
			work.add_to_session(commit)
		new = True
		try:
			LOG.notice(
				u"[tw save] Created taskwork: '{code}' on '{projectname} for {username}/{date}"
				.format(**work.__dict__)
			)
		except:
			LOG.notice("[tw save] Created taskwork")

	# ..................................................................................
	task      = entyhash(task     )
	taskgroup = entyhash(taskgroup)
	work2     = entyhash(work )
	user      = entyhash(user     )

	_megalog(2, locals().copy()) # type: ignore

	if return_type=='declarative' or commit is False:
		return work
	else:
		if debug_args.get('return_new'):
			return _gui_find_one('TaskWork', id=work.id), new
		else:
			return _gui_find_one('TaskWork', id=work.id, map_entity=return_type!='dict')

def _megalog(wat, loc):
	if wat==1:
		LOG.info(u'\napi.taskwork.find_or_create(**%s)' % pprint.pformat(loc))
		task, entity, user = loc['task'], loc['entity'], loc['user']
		msg = (
			u"[tw save] Find or create TaskWork entry on {date} with task='{task}',"
			u" entity = '{entity},' user = '{user}'".format(
			   date = loc['date'],
			   task = (task if isinstance(task, (int, long)) else (qshot._entity_hash(task) if task else 'NA')),
			   entity = qshot._entity_hash(entity) if entity else 'NA',
			   user = (user if isinstance(user, (int, long)) else (user['shortname'] if user else 'NA'))
			)
		)
		LOG.info(msg.replace('\n', ' ').replace('  ', ' '))
##		except:
##			qshot.report_exception()
##	else:
##		if 1:
##			message = (
##				u"Saved taskwork: '{work[code]}'/{work[id]}"
##				u" on '{work[projectname]}' for {user[shortname]}/{date}"
##				.format(**loc)
##			)
##			qshot.report_message(message, extra_data=loc, level='debug')
##			LOG.notice(u'%s:\n%s' % (
##				message, pprint.pformat(locals()).replace(" u'", " '").replace(" u'", " '")
##			))
##		#except:
##		#	qshot.report_exception()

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

"""
def copy_previous_day(user, target_date=None, max_previous_days=30):
	target_date = target_date or date.today()
	messages = {'created': [], 'exists': [], 'ended': []}

	# Fetch all activities from Qore, so we can be sure we don't copy
	# any activities that have ended
	##if qshot._DEPRECATE_QORE:
	##	from qshot.apps.qclock.api.old import qore_readers
	##else:
	##	from qshot.apps.qproject.qore_sync.qcock import qore_readers
	ended = []
	for ac in qore_readers.get_ended_activities():
		ended.append((ac['project_id'], ac['qs_step']))

	# step backwards in database to find last day with entries
	prev_day = target_date
	i = 0
	while 1:
		i += 1
		if i > max_previous_days:
			return [None, {'nothing_found': 'Found no entries in the past %i days' % max_previous_days}]
		prev_day = prev_day - timedelta(days=1)
		# NotImplementedError: Don't know how to literal-quote value datetime.date(2021, 6, 8)
		rows = find('TaskWork',
					date=prev_day.strftime('%Y-%m-%d'),
					user_id=user['id']) # type: list[TaskWork]
		if rows:
			break
	assert prev_day != target_date

	new_entries = []
	for row in rows:
		if not row['task_id']:
			continue
		# FixMe: Copying asset tasks where som asset types have ended
		# Since we have different activities for asset char, set and model one
		# activity may have ended, while others are open. For example, if we're
		# trying to copy a prop-model task, and the char-model activity has
		# ended, QShot will think all model tasks have ended
		activity_key = (row['project']['fm'], row['step'])
		if activity_key in ended:
			messages['ended'].append((row['projectname'], row['step']))
		else:
			entry = {
				'user': user,
				'task': {'id': row['task_id']},
				'step': row['step'],
				'date': target_date
			}
			record, is_new = find_or_create(debug = {'return_new': True}, **entry)
			if is_new:
				messages['created'].append((row['projectname'], row['step']))
				new_entries.append(record)
			else:
				messages['exists'].append((row['projectname'], row['step']))
	return new_entries, messages
"""

import datetime as dt
import qshot.lib.helpers as h
def copy_previous_week(user, week=None, year=None):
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
