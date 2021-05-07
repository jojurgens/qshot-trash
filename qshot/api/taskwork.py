from __future__ import absolute_import


__all__ = ['find_or_create']


import time
from datetime import datetime
import warnings

import qshot
from qshot.sql.model import TaskWork

from . import find, find_one, _base, task as api_task

from qshot.loggers2 import getLogger, getLogName, TIMING_QUERY
LOG = getLogger(getLogName(__file__))



def find_or_create(user, task=None, entity=None, step='', date=None,
				   return_type='gui', commit=True):
	#user    = _base.resolve('Project', user)
	if entity:
		entity  = _base.resolve(entity['entity_type'], entity)
	if task:
		entity  = _base.resolve('Task', task)

	user = _base.resolve('User', user)

	if not date:
		date = datetime.now().date()
	if not task:
		task = api_task.create_if(entity, step)

	work = TaskWork.find(TaskWork.task_id==task['id'],
						 TaskWork.user_id==user['id'],
						 TaskWork.date==date)
	if work:
		work = work[0]
		new = False
	else:
		work = TaskWork(code = task.code.replace('_'+task.step, ''), #'%s-%s-%s' % (task.projectname, task.code, date),
						_thumbnail = task._thumbnail,
						task=task, user=user, username=user.shortname,
						project=task.project, date=date, step=task.step)
		work.add_to_session(True)
		new = True

	if return_entity:
		return find_one('TaskWork', id=work.id), new
	#	return work
	#else:
	return _gui_find_one('TaskWork', id=work.id), new
