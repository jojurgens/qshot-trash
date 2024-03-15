# pyright: reportRedeclaration=false
# pyright: reportAssignmentType=false
# pyright: reportOptionalMemberAccess=false
# pyright: reportAttributeAccessIssue=false


__all__ = ['find_or_create', 'copy_previous_week', 'update_taskwork', 'validate_taskwork']
import time
import pprint
import datetime as dt
from datetime import datetime, date, timedelta

import qshot
from qshot.qsix import long
from qshot import loggers
import qshot.constants as c
import qshot.lib.helpers as h
from qshot.apps.qclock.config import columnkeys as _
from qshot.sql.model import TaskWork
from . import _base
from . import task as api_task
from .find import _gui_find_one, find

if qshot.TYPE_CHECKING:
	from typing import Callable, Optional, Union
	from datetime import date, datetime
	from qshot.sql.model import *
	from qshot.api.entitylist import *
	from .typehint_helpers import *
	import qshot.scratch
	import qshot.sql.model as m
	import qshot.sql.model_task as mt


LOG = loggers.getLogger(__name__)

class TaskWorkError(Exception):
	pass

entyhash = lambda x: x if isinstance(x, (int, long, str)) else qshot._entity_hash(x)
"""
from __future__ import annotations
def find_or_create3(
	    user : ResolvableUser,
		task : Optional[ ResolvableTask ] = None,
		taskgroup : Optional[ ResolvableEntity ] = None,
		date : Optional[ str | date | datetime ] = None,
		entity : Optional[ ResolvableAsset | ResolvableSequence ] = None,
		step : str = '',
		return_type : str = 'gui',
		debug : Optional[ dict ] = None,
		add_to_session : bool = True,
		commit : bool = True,
		**swallow
	):
	pass
"""
def find_or_create(
	    user,  # type: ResolvableUser
		task = None,  # type: Optional[ ResolvableTask ]
		taskgroup = None,  # type: Optional[ ResolvableEntity ]
		date = None, # type: Optional[ str | date | datetime ]
		entity = None, # type: Optional[ ResolvableAsset | ResolvableSequence ]
		step = '',
		return_type = 'gui',
		debug = None, # type: Optional[ dict ]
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
		from qshot.apps.qclock.app import QClock                                   # noqa
		from qshot.apps.qclock.api import write                                    # noqa
		QClock.save_taskwork                                                      # noqa
		write.save_taskworks                                                       # noqa


	_log_find_or_create(1, locals().copy())
	# ..................................................................................

	debug_args = debug or {}
	del debug
	task_is_new = True

	# Resolve the given task or entity to their corresponding sqa records
	x = _resolve_rask(task, entity)
	task        = x[0]  # type: mt.Task
	entity      = x[1]  # type: m.Asset | m.Sequence
	task_is_new = x[2] 	# type: bool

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
	tm = time.time()
	work = TaskWork.find(
		TaskWork.task_id==task['id'], # type: ignore
		TaskWork.user_id==user['id'], # type: ignore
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

_BE_EXTRA_PARANOID = False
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
		project=None,  # type: ResolvableProject | None
		taskgroup=None, # type: ResolvableTaskGroup	| None
		hours=None, # type: float | None
		comment=''
	):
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
		'task':      qshot._entity_hash(task),
		'entity':    qshot._entity_hash(entity)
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

		if task.taskgroup_id and (task.taskgroup_id != taskgroup.id):
			_handle_error('Task/TaskGroup mismatch')

		if taskgroup.project_id != task.project_id:
			_handle_error('TaskGroup/Task project mismatch (%s/%s)' % (taskgroup.project_id, task.project_id))

		if (taskgroup.step or '') != (task.step or ''):
			_handle_error('TaskGroup/Task step mismatch (%s/%s)' % (taskgroup.step, task.step))

		# Some extra assertions to safeguard us from evil bugs
		if entity and _BE_EXTRA_PARANOID:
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
					# TaskWork('spermageddon / Shot TD /  - Martin Fatnes (2023-04-11)', hours=7.5, id=122213) etc
					da_fok_wat = [
						tw for tw in taskgroup.taskwork
						if not tw.retired and not tw.task.sequence_id
					]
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


def _log_find_or_create(wat, loc):
	try:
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
			LOG._log(loggers.NOTICE, msg.replace('\n', ' ').replace('  ', ' '), None)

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
			LOG._log(
				loggers.DEBUG,
				u'[tw save] Creating or fetching TaskWork for...'
				u'\n                 task: {task}'
				u'\n           task.users: {task[users]}'
				u'\n                 user: {user}'
				u'\n              project: {task[project]}'
				u'\n            taskgroup: {taskgroup}'
				u'\n    taskgroup_project: {tg_prj}'
				u'\n          task_is_new: {task_is_new}'
				.format(tg_prj=loc['taskgroup'].project if loc['taskgroup'] else None, **loc),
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

	if (
		task
		or (entity and entity['entity_type']=='Task') #	type: ignore
	  	or (entity is None and task)
	):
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
		if entry[_.qr_taskgroup]['ended']:
			result['ended'].append(entry)
		else:
			record = find_or_create(
				user=user,
				task=entry[_.qr_task],
				date=date,
				taskgroup=(entry[_.qr_taskgroup] or {}).get('id'),
				commit=False
			)
			if hasattr(record, '__NEW'):
				result['new'].append(record)
				del record.__NEW
			else:
				result['exist'].append(record)
	TaskWork.commit()
	return result
'''

# most of the following is some revolting shit code that will be
# completely removed once QClock row refactor is done, promise!



def convert_stupid_schema(rows, specific_day=None, timerange=None):
	# Turn list of hours into something nore readable and CoPilot'able
	def _shitballz(row):
		return {
			'taskgroup': {'code': row.qr_taskgroup['code'],'id': row.qr_taskgroup['id']},
			'project': {'code': row.qr_project['code'],'id': row.qr_project['id']},
			'user': {'shortname': row.qr_user['shortname'],'id': row.qr_user['id']},
			'task': {'code': row.qr_task['code'],'id': row.qr_task['id']}
		}

	def dayDingDong(day):
		return {
			'date': day.tw_date,
			'hours': day.tw_hours,
			'id': day.tw_id,
			'code': day.tw_code,
			#'comment': day.tw_comment,
			'status': day.tw_status,
			'day': day.tw_date.strftime('%A')
		}

	print('[APR] Submit from qclock - get rows')
	data = []
	for row in rows:
		day_default = _shitballz(row)
		for day in row.qr_days.values():
			if specific_day and specific_day.tw_date != day.tw_date:
				continue
			day_data = dayDingDong(day)
			day_data.update(day_default)
			data.append(day_data)
	return data

def convert_stupid_schema2_hoursPage(rows, specific_day=None, timerange=None):
	#  More ugly code needed until we merge schemas
	def _shitballz(row):
		return {
			'taskgroup': {'code': row['taskgroup']['label'],'id': row['taskgroup']['id']},
			'project': {'code': row['project']['code'],'id': row['project']['id']},
			'user': {'shortname': row['user']['shortname'],'id': row['user']['id']},
			'task': {'code': row['task']['code'],'id': row['task']['id']}
		}
	def dayDingDong(day):
		day = day.copy()
		day['day'] = day['date'].strftime('%A')
		return day

	print('[APR] Submit from qclock - get rows')
	data = []
	for row in rows:
		day_default = _shitballz(row)
		for day in row['dates'].values():
			if day['id']:
				#if specific_day and specific_day.tw_date != da['date']:
				#	continue
				day_data = dayDingDong(day)
				day_data.update(day_default)
				data.append(day_data)
	return data

def validate_hours_before_submit(rows, timerange):
	# type: (list[dict] , list[dt.date]) -> tuple[bool, str]
	# Still relies on silly QClock column names, but that will be fixed soon

	from qshot.apps.qclock.config import columnkeys as _
	message = []

	# Sum all hours
	all_hours = sum([day['hours'] for day in rows])
	approved_hours = sum([day['hours'] for day in rows if day['status']=='apr'])
##	#sum_by_day = (day['day'], day['hours']) for day in data}

	if not all_hours:
		return False, ['Found no hours to submit.']

	# FIX THIS:
	#List of days that are included in `timerange`
	workweek_days = [
		t.strftime('%A') for t in timerange
		  if t.strftime('%A') in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
	]
	weekend_days = [
		t.strftime('%A') for t in timerange
		  if t.strftime('%A') in ['Saturday', 'Sunday']
	]

	sum_by_day = {day: 0 for day in workweek_days + weekend_days}
	for entry in rows:
		if entry['day'] in sum_by_day: # meaning it's within the month we're interested in
			sum_by_day[entry['day']] += entry['hours']

	days_w_no_hours = [day for day in workweek_days if sum_by_day[day] == 0]
	days_w_less     = [day for day in workweek_days if sum_by_day[day] < 7.4
					   and day not in days_w_no_hours]
	days_w_more     = [day for day in workweek_days if sum_by_day[day] > 7.6]
	if days_w_no_hours:
		message.append('You have no hours on %s' % ', '.join(days_w_no_hours))

	if days_w_less:
		message.append('You have less than 7.5 hours on %s' % ', '.join(days_w_less))

	if days_w_more:
		message.append('You have more than 7.5 hours on %s' % ', '.join(days_w_more))

	if sum([sum_by_day[day] for day in weekend_days]):
		message.append('You have worked on a weekend')

	# Show how many hours have been logged combined
	if approved_hours and (all_hours - approved_hours) <= 0:
		message.append('All %s hours have already been approved' % approved_hours)
	else:
		if approved_hours:
			message.append(
				'Found %s hours to submit. (%s hours have already been approved'
				% ((all_hours - approved_hours), approved_hours)
			)
		else:
			message.append('Found %s hours to submit' % (all_hours - approved_hours))

	# Total expected hours per week is 37.5, so warn if less or more -
	# but ONLY if all days are within the same month
	all_days_are_in_same_month = len(set([date.month for date in timerange])) == 1
	if all_days_are_in_same_month and len(timerange)==7:
		total_expected = 37.5
		if all_hours < total_expected:
			message.append('This is %s hours less than the required 37.5' % (total_expected - all_hours))
		elif all_hours > total_expected:
			message.append('This is %s hours more than the required 37.5' % (all_hours - total_expected))

	return True, '\n\n'.join(message)

def hours_page_message(rows2):
	year, month = rows2[0]['date'].year, rows2[0]['date'].month
	entries_by_date = {}
	entries_with_hours = []
	for day in rows2:
		date = day['date']
		datestr = date.strftime('%Y-%m-%d')
		entries_by_date.setdefault(datestr, [])
		entries_by_date[datestr].append(day)
		if day['hours']:
			entries_with_hours.append(day)

	import datetime as dt
	grouped_by_weeknumber = {}
	for datestr, day_entries in entries_by_date.items():
		weeknumber = day_entries[0]['date'].isocalendar()[1]
		grouped_by_weeknumber.setdefault(weeknumber, []).extend(day_entries)

	messages_by_week = {}
	for weeknumber, rows in grouped_by_weeknumber.items():
		monday = dt.datetime.strptime('{year}-W{week}-1'.format(
			year=rows[0]['date'].year, week=weeknumber), "%Y-W%W-%w"
		)
		dates_in_week = [
			monday + dt.timedelta(days=i)
			for i in range(7)
		]
		dates_in_week_this_month = [
			d for d in dates_in_week if
			d <= dt.datetime.now() and (d.year, d.month) == (year, month)
		]
		# Remove any dates that are in the future
		if dates_in_week_this_month:
			valid, message = validate_hours_before_submit(
				rows, dates_in_week_this_month
			)
		messages_by_week[weeknumber] = (valid, message)

	message_text_by_week = ['<table>']
	for weeknumber in sorted(messages_by_week):
		(valid, message) = messages_by_week[weeknumber]
		html = (
			'<tr>'
			'<td valign=top><b>Week %s</b></td>'
			'<td> </td>'
			'<td>%s</td>'
			'</tr>'
		) % (
			 weeknumber, message.replace('\n\n', '<br>').replace('\n', '<br>')
		)
		message_text_by_week.append(html)
	message_text_by_week.append('</table>')
	message_text_by_week = '\n'.join(message_text_by_week)
	return valid, message_text_by_week

def submit_to_db(self, rows, status):
	"""
	for example:

	rows = [{
	    'date': datetime.date(2024, 3, 1),
	    'day': 'Friday',
	    'hours': 19.0,
	    'id': 159896,
		'code': 'fullgass/Animasjon - Char model/Julian/ip',
	    'project': {'code': 'fullgass', 'id': 1692},
	    'status': 'apr',
	    'task': {'code': 'lPen_model', 'id': 345704},
	    'taskgroup': {'code': '46: Animasjon / Prop model (462073))', 'id': 2209},
	    'user': {'id': 15, 'shortname': 'Jo'}}]
	status = rev

	valod status names/values:
	(
		('Submit to Approval', 'rev'),
		('Revoke Submit', ''),
		('Start Reviewing', 'chk'),
		('Reject', 'rej'),
		('Approve', 'apr'),
		)
	"""
	text = []
	rows = sorted(rows, key=lambda x: x['date'])
	for row in rows:
		if not row['id']:
			text.append(
				u"[apr]    skip {project[code]}/{task[code]}, {day}"
				.format(new_status=status, **row)
			)
		else:
			text.append(
				u"[apr]    UPDATE {code}/{id}, {day}: '{status}' > '{new_status}'"
				.format(new_status=status, **row)
			)
	print('\n'.join(text))

	from qshot.sql.model import TaskWork

	ids = [row['id'] for row in rows]
	taskworks = TaskWork.find(TaskWork.id.in_(ids))
	print(u"[APR] Set status '%s' on %i shitballs" % (status, len(taskworks)))
	for tw in taskworks:
		tw.status = status

	TaskWork.commit()

	print(u"[APR] Refresh gui")
	self.app18._set_qclock_context(why='reloadClicked', force=True)

'''