# pyright: reportGeneralTypeIssues=false
__all__ = ['find_or_create', 'copy_previous_week', 'update_taskwork', 'validate_taskwork']
import os, sys, time
import pprint
import datetime as dt
from datetime import datetime, date

if '-api2' in sys.argv and 'api2' not in __file__:
	from qshot.api import WrongApi
	raise WrongApi('Wrong api')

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
	from qshot._typing import *
	from typing import *
	from datetime import date, datetime
	from qshot.sql.model import *
	import qshot.scratch
	import qshot.sql.model as m
	import qshot.sql.model_task as mt
	from .entitylist import *
	from .typehint_helpers import *

LOG = loggers.getLogger(__name__)

class TaskWorkError(Exception):
	pass

def entyhash(x):
	if isinstance(x, (int, long, str)):
		return x
	else:
		try:
			return qshot._entity_hash(x)
		except:
			pass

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
	if qshot._NAVIGATION_HELPER:
		# How did we get here...

		# Saving from taskWorkPivot (month view) page:
		from qshot.entities.taskworkpivot.page.taskworkpivot_grid import PageGrid  # noqa
		PageGrid._onDataChanged                                                    # noqa

		# Saving from QClock                                                       # noqa
		from qshot.apps.qclock.app import QClock, CallbackHell                     # noqa
		from qshot.apps.qclock.api import write                                    # noqa
		CallbackHell._weekview_edited                                              # noqa
		write.save_taskworks                                                       # noqa


	_log_find_or_create(1, locals().copy())
	# ..................................................................................

	_DEBUG_DATA = {}
	debug_args = debug or {}
	del debug
	task_is_new = True

	# Resolve the given task or entity to their corresponding sqa records
	x = _resolve_rask(task, entity)
	task        = x[0]  # type: mt.Task
	entity      = x[1]  # type: m.Asset | m.Sequence
	task_is_new = x[2] 	# type: bool
	_DEBUG_DATA['task'] = entyhash(task)
	_DEBUG_DATA['entity'] = entyhash(entity)

	if not task:
		# Fetch existing task for this entity/step, or create it
		# Note that this is only for Qshot tasks. Studio/project tasks are created by create_studio_task()
		assert step
		LOG.info(u'[tw save] Created new task on %s / %s' % (entity, step))
		task = api_task.find_or_create(entity, step, debug=debug_args)
		if debug_args.get('return_new'):
			task, task_is_new = task # type: ignore
			LOG.debug(u'[tw save] Created new task %s' % task)
	else:
		LOG.debug('[tw save] Use existing task: <%s/%s>' % (task.code, task.id))

	step      = step or task.step # type: str
	user      = _base.resolve('User', user)  # type: m.User
	taskgroup = _base.resolve('TaskGroup', taskgroup) # type: TaskGroup
	_log_find_or_create(2, locals())

	_DEBUG_DATA['user'] = entyhash(user)
	_DEBUG_DATA['taskgroup'] = entyhash(taskgroup)

	if task.taskgroup and (task.project != task.taskgroup.project):
		_DEBUG_DATA['task.taskgroup']         = entyhash(task.taskgroup)
		_DEBUG_DATA['task.project']           = entyhash(task.project)
		_DEBUG_DATA['task.taskgroup.project'] = entyhash(task.taskgroup.project)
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
	tm = time.time()
	work = TaskWork.find(
		TaskWork.task_id==task['id'],
		TaskWork.user_id==user['id'],
		TaskWork.date==date
	) # type: list[TaskWork]

	if work:
		work = work[0]
		new = False
		assert work.step==task.step
		LOG.debug(
			u'[tw save] Found existing taskwork in {:.1f} seconds: {}/{}'
			.format(time.time()-tm, work.code, work.id)
		)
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

def update_taskwork(
		taskwork,  # type: TaskWork
		hours = None, # type: Optional[float]
		comment = '',
		commit = True,  # type: bool
		callback = None,  # type: Optional[Callable[[str], None]]
		force = False
	):
	# type: (...) -> TaskWork
	taskwork = _base.resolve('TaskWork', taskwork)
	if force:
		validate, message = True, ''
	else:
		validate, message = validate_taskwork(taskwork)

	if not validate:
		if callback:
			callback(message)
		else:
			raise Exception(message)

	taskwork._validation_passed = True
	if hours is not None:
		taskwork.hours = hours
	if comment is not None:
		taskwork.comment = comment
	del taskwork._validation_passed

	if commit:
		taskwork.commit()
	return taskwork



def validate_taskwork(
	    taskwork=None, # type: TaskWork | None
		project=None,  # type: ResolvableProject
		taskgroup=None, # type: ResolvableTaskGroup
		hours=None, # type: float | None
		comment=''
	): # huh
	"""
	Called by the relevant validator methods on `qshot.sql.model.TaskWoerk`,
	and by `qshot.api.taskwork.find_or_create()`.

	Validates the following:
	- project is active
	- project has a tb id
	- taskgroup is active
	- taskgroup is not ended
	- hours are not more than 24
	"""
	# type: (...) -> Tuple[bool, str]
	# When validating a TaskWork that hasn't been created yet, we only check if project or activity are valid
	errors = []
	if taskgroup:
		taskgroup = _base.resolve('TaskGroup', taskgroup, precommit=False)
	if project:
		project = _base.resolve('Project', project, precommit=False)
	if taskwork:
		taskwork = _base.resolve('TaskWork', taskwork, precommit=False)
		if not project and taskwork.project:
			project = taskwork.project
		if not taskgroup and taskwork.taskgroup:
			taskgroup = taskwork.taskgroup

	if project:
		if project.status.lower() != 'active':
			errors.append('Cannot add time to an inactive project')
		if not project.tb:
			errors.append('Tidsbanken/24-7 id not set on project')
	else:
		if not taskwork.id:
			# We are probably in the middle of creating the TaskWork, in which case
			# project or taskgroup may not have been set yet, hasn't been set yet,
			# so it's a bit too early to check
			pass
		else:
			errors.append('Project not set')

	if taskgroup and taskgroup.ended:
		errors.append('Cannot add or change time on an ended activity')
	elif not taskgroup and taskwork.id: # same as above - if no id, TaskWork still being created
		errors.append('Activity not set')

	if hours and hours > 24:
		# Limit is actually lower than this, cause of some Tidsbanken limitation
		# but cant remember what it is
		errors.append('Hours are more than 24')

	# Can't think of anything to validate on comments here...

	return not errors, '\n'.join(errors)


##_BE_EXTRA_PARANOID = 'dev' in __file__.lower()

def _validate_taskgroup(taskgroup, task, entity):
	"""Do some extensive checking for an error that has kept appearing -
	probably due to a gui bug with the Add Activity panel"""
	# type: (TaskGroup, Task, Asset | Sequence) -> None

	"""
	def _handle_error(msg, deathmurderkill=True, local_values=None):
		if 0:#qshot.DEBUGMODE and deathmurderkill:
			raise TaskWorkError(msg)
		else:
			try:
				raise TaskWorkError(msg)
			except:
				qshot.report_exception(force=True)
	"""


	if not taskgroup:
		raise TaskWorkError('TaskGroup is None')

	warnings = {'retired': []}
	errors = {'taskgroup_mismatch': [], 'project_mismatch': [], 'step': []}
	for tw in taskgroup.taskwork:
		if tw.retired:
			continue
		if not tw.task:
			qshot.RAISE_HELL('No task on %s' % tw)
		elif tw.task.retired:
			# tw,tw.task
			# (TaskWork('sabeltann2 / parrotSabeltann_model - Svein.Otto (2023-02-28) False', hours=0.5, id=22786),
			# Task(id=304558))
			death = [tw for tw in taskgroup.taskwork if not tw.task] # print([int(tw.id) for tw in taskgroup.taskwork if not tw.task])
			[tw for tw in taskgroup.taskwork if tw.task.retired] #
			warnings['retired'].append({
				'taskwork': entyhash(tw), 'task': entyhash(tw.task)
			})

		if task.taskgroup_id and (task.taskgroup_id != taskgroup.id): # from qshot.api.retire import retire_taskwork; retire_taskwork(170982)
			errors['taskgroup_mismatch'].append({
				'taskwork': entyhash(tw),
				'taskgroup': entyhash(taskgroup),
				'task': entyhash(task),
				'task.taskgroup':  entyhash(task.taskgroup)
			})

		if taskgroup.project_id != task.project_id:
			errors['project_mismatch'].append({
				'taskwork': entyhash(tw),
				'taskgroup': entyhash(taskgroup),
				'task': entyhash(task),
				'taskgroup.project': entyhash(taskgroup.project),
				'task.project': entyhash(task.project)
			})

		if (taskgroup.step or '') != (task.step or ''):
			errors['step'].append({
				'taskgroup.step': taskgroup.step,
				'taskgroup': entyhash(taskgroup),
				'task': entyhash(task),
				'task.step': task.step,
			})
		# Some extra assertions to safeguard us from evil bugs
		'''
		if entity and _BE_EXTRA_PARANOID:
			if entity.entity_type=='Asset':
				# Slightly inefficient way of writing this - casting ids to a list
				#  first and then checking them, but we want to ensure
				# that we have enough debug data later on if an exception is raised
				"""
				no_task_asset_id = [
					tw.task.id
					for tw in taskgroup.taskwork
					if not tw.task.asset_id and not tw.task.retired and not tw.retired
					and tw.task.id not in [312856, 312856, 312856, 312935, 312935, 312935, 312935, 312935]
				]

				if no_task_asset_id:
					_handle_error(
						'Asset not set on all tasks in taskgroup',
						locals().copy(), deathmurderkill=False
					)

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
					# TaskWork('spermageddon / Shot TD /  - Martin Fatnes (2023-04-11)', hours=7.5, id=122213) etc
					da_fok_wat = [
						tw for tw in taskgroup.taskwork
						if not tw.retired and not tw.task.sequence_id
					]
					_handle_error('sequence not set on all tasks in taskgroup'), locals().copy()
			else:
				errors = []
				for tw in taskgroup.taskwork:
					if tw.task.asset_id or tw.task.sequence_id:
						errors.append(qshot._entity_hash(tw.task))
				if errors:
					_handle_error(
						'asset or sequence set on task that shouldnt have any', locals().copy()
					)
		'''
	for k, entries in errors.items():
		if entries:
			raise TaskWorkError('Validate taskgroup fucking failed: ' + k)
	for k, entries in warnings.items():
		if entries:
			try:
				raise TaskWorkError('Validate taskgroup warning: ' + k)
			except:
				qshot.report_exception(force=True, level='warn')


def _log_find_or_create(wat, loc):
	try:
		#LOG.info(u'\napi.taskwork.find_or_create(**%s)' % pprint.pformat(loc))
		loc['usr'] = loc.get('user', 'NA')
		if not isinstance(loc['usr'], (int, long)):
			try:
				loc['usr'] = '<%s (%s)>' % (
					loc['usr'].get('login', loc['usr'].get('shortname')),
					loc['usr']['id']
				)
			except:
				pass

		if wat == 1:
			task, entity = loc['task'], loc['entity']
			logdata = loc.copy()
			logdata.update({
				'date': loc['date'],
				'task': (task if isinstance(task, (int, long)) else (qshot._entity_hash(task) if task else 'NA')),
				'entity': qshot._entity_hash(entity) if entity else 'NA',
				'user': loc['usr']
			})
			msg = (
				u"[tw save] Find or create TaskWork entry on {date} with task='{task}',"
				u" entity = '{entity},' user = '{user}'".format(**logdata)
			)
			LOG._log(loggers.DEBUG, msg.replace('\n', ' ').replace('  ', ' '), None)

			if not os.getenv('RUNNING_QAPI'):
				msg2 = u'\n'.join((
					u"def find_or_create(",
					u"    user = {usr}",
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
			if os.getenv('RUNNING_QAPI'):
				LOG._log(
					loggers.INFO,
					u'[tw save] Using TaskWork: {taskgroup}/{task} for {usr}'.format(**loc),
					None
				)
			else:
				LOG._log(
					loggers.DEBUG,
					u'[tw save] Creating or fetching TaskWork for...'
					u'\n                 task: {task}'
					u'\n           task.users: {task[users]}'
					u'\n                 user: {usr}'
					u'\n              project: {task[project]}'
					u'\n            taskgroup: {taskgroup}'
					u'\n    taskgroup_project: {tg_prj}'
					u'\n          task_is_new: {task_is_new}'
					.format(
						tg_prj=loc['taskgroup'].project if loc['taskgroup'] else None,  **loc),
					None
				)
	except:
		if qshot.DEBUGMODE:
			import six, sys
			six.reraise(*sys.exc_info())
		qshot.report_exception()


def _resolve_rask(task, entity):
	# type: (ResolvableTask | None, ResolvableEntity | None) -> tuple[Task, Asset | Sequence, bool]
	tm = time.time()
	task_is_new = False # redundant, I think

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
		entity  = _base.resolve(entity['entity_type'], entity) # type: Asset | Sequence  # type: ignore
		LOG.debug(u'[tw save] Resolved entity in {:.1f} seconds: {}'.format(time.time()-tm, entity))
		if task:
			task  = _base.resolve_one('Task', task) # type: Task
			LOG.debug(u'[tw save] Resolved task in {:.1f} seconds: {}'.format(time.time()-tm, task))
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