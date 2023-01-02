from __future__ import absolute_import


__all__ = ['find_or_create']


import time
from datetime import datetime, date, timedelta
import warnings

import qshot
from qshot.sql.model import TaskWork

from . find import find, find_one
from . import _base
from . import task as api_task
from .find import _gui_find_one

from qshot import loggers
LOG = loggers.getLogger(__name__)



def find_or_create(user, task=None, entity=None, step='', date=None,
				   return_type='gui', debug=None, add_to_session=True, commit=True):
	debug = debug or {}
	task_is_new = True

	if task or (entity and entity['entity_type']=='Task') \
	   or (entity is None and task):
		task = _base.resolve('Task', task or entity)
		entity = api_task.linked_entity(task)
		task_is_new = False
	else:
		# Entity will be asset or sequence
		entity  = _base.resolve(entity['entity_type'], entity)
		if task:
			task  = _base.resolve('Task', task)
			task_is_new = False

	if not task:
		# Transparently fetch existing task for this entity/step, or create it
		assert step
		task = api_task.find_or_create(entity, step, debug=debug)
		if debug.get('return_new'):
			task, task_is_new = task
			LOG.debug('Created new task %s' % task)

	if not step:
		step = task.step

	user = _base.resolve('User', user)

	if not date:
		date = datetime.now().date()

	# See if a TaskWork entry exists for given task/user/day
	work = TaskWork.find(TaskWork.task_id==task['id'],
						 TaskWork.user_id==user['id'],
						 TaskWork.date==date) # type: TaskWork
	if work:
		work = work[0]
		new = False
		assert work.step==task.step
		LOG.debug('Found existing entry: %s' % work)
	else:
		# Nah, it didn't. Create it
		if entity.entity_type=='Asset':
			assettype = entity['type'].lower()
			if assettype not in ('char', 'prop', 'set'):
				assettype = 'prop'
			groupname = '{user[shortname]}/{entity[projectname]}/{assettype}-{step}'.format(**locals())
		else:
			groupname = '{user[shortname]}/{entity[projectname]}/seq-{step}'.format(**locals())

		data = {
			'code': task.code.replace('_'+task.step, ''),
			'name': '%s / %s - %s (%s) %s' % (task.projectname, task.code,
											 user['shortname'], date, task_is_new),
			'_thumbnail': task._thumbnail,
			'task': task,
			'user': user,
			'username': user['shortname'], # lazy ass helper column - not to be used in production
			'project': task.project,
			'date': date,
			'step': task.step,
			'groupname': groupname
		}
		work = TaskWork(**data)

		assert work.step == task.step==step
		if add_to_session or commit:
			work.add_to_session(commit)
		new = True
		LOG.debug('Created %s' % work)

	if return_type=='declarative' or commit is False:
		return work
	else:
		if debug.get('return_new'):
			return _gui_find_one('TaskWork', id=work.id), new
		else:
			return _gui_find_one('TaskWork', id=work.id)


def copy_previous_day(user, target_date=None, max_previous_days=30):
	target_date = target_date or date.today()
	messages = {'created': [], 'exists': [], 'ended': []}

	# Fetch all activities from Qore, so we can be sure we don't copy
	# any activities that have ended
	from qshot.apps.qclock_old import qore_readers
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
		rows = find('TaskWork', date=prev_day.strftime('%Y-%m-%d'), user_id=user['id'])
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


def copy_previous_week(user):
	from qshot.apps.qclock.config import constants
	from qshot.lib.helpers import days_in_week
	constants.COPY_PREVIOUS_WEEK # navigation helper

	today = date.today()
	dates = days_in_week(offset=-1)

	work_entries = find(
		'TaskWork', [['date', 'larger_or_equal', dates[0].strftime('%Y-%m-%d')],
						 ['date', 'smaller_or_equal', dates[-1].strftime('%Y-%m-%d')]],
		user_id=user['id']
	)
	messages = {'created': [], 'exists': [], 'ended': []}

	# Fetch ended activities from Qore, so we can be sure we don't copy
	# any activities that have ended
	from qshot.apps.qclock_old import qore_readers
	ended = []
	for ac in qore_readers.get_ended_activities():
		ended.append((ac['project_id'], ac['qs_step']))

	## step backwards in database to find last day with entries
	#prev_day = target_date
	#i = 0
	#while 1:
	#	i += 1
	#	if i > max_previous_days:
	#		return [None, {'nothing_found': 'Found no entries in the past %i days' % max_previous_days}]
	#	prev_day = prev_day - timedelta(days=1)
	#	# NotImplementedError: Don't know how to literal-quote value datetime.date(2021, 6, 8)
	#	rows = find('TaskWork', date=prev_day.strftime('%Y-%m-%d'), user_id=user['id'])
	#	if rows:
	#		break
	#assert prev_day != target_date

	new_entries = []
	for row in work_entries:
		if not row['task_id']:
			continue
		# FixMe: Copying asset tasks where some asset types have ended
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
				'date': today
			}
			record, is_new = find_or_create(debug = {'return_new': True}, **entry)
			if is_new:
				messages['created'].append((row['projectname'], row['step']))
				new_entries.append(record)
			else:
				messages['exists'].append((row['projectname'], row['step']))
	return new_entries, messages