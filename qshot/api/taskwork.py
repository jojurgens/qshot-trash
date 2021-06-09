from __future__ import absolute_import


__all__ = ['find_or_create']


import time
from datetime import datetime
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
	if entity and entity['entity_type']=='Task':
		task = _base.resolve('Task', entity)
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
		task = api_task.find_or_create(entity, step, debug=debug)
		if debug.get('return_new'):
			task, task_is_new = task

	user = _base.resolve('User', user)

	if not date:
		date = datetime.now().date()

	# See if a TaskWork entry exists for given task/user/day
	work = TaskWork.find(TaskWork.task_id==task['id'],
						 TaskWork.user_id==user['id'],
						 TaskWork.date==date)
	if work:
		work = work[0]
		new = False
		assert work.step==task.step
	else:
		# Nah, it didn't. Create it
		if entity.entity_type=='Asset':
			assettype = entity['type'].lower()
			if assettype not in ('char', 'prop', 'set'):
				assettype = 'prop'
			groupname = '{user[shortname]}/{entity[projectname]}/{assettype}-{step}'.format(**locals())
		else:
			groupname = '{user[shortname]}/{entity[projectname]}/seq-{step}'.format(**locals())

		work = TaskWork(code = task.code.replace('_'+task.step, ''),
						name = '%s / %s - %s (%s) %s' % (task.projectname, task.code,
														 user.shortname, date, task_is_new),
						_thumbnail = task._thumbnail,
						task = task,
						user = user,
						username = user.shortname, # lazy ass helper column - not to be used in production
						project = task.project,
						date = date,
						step = task.step,
						groupname = groupname
						)
		assert work.step==task.step==step
		if add_to_session or commit:
			work.add_to_session(commit)
		new = True

	if return_type=='declarative':
		return work
	else:
		if debug.get('return_new'):
			return _gui_find_one('TaskWork', id=work.id), new
		else:
			return _gui_find_one('TaskWork', id=work.id)