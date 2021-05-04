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


"""
	class TaskWork(_b.EntityBase, DeclarativeBase):
		__tablename__ = 'TaskWork'
		#_no_events = True

		id = sq.Column(sq.Integer, primary_key=True,
					info={'no_events': True})
		project = sq.Column(sq.String(64), info={'no_events': True})
		code    = sq.Column(sq.String(256), info={'no_events': True})
		date    = sq.Column(sq.Date)
		username= sq.Column(sq.String(256), info={'no_events': True})
		step    = sq.Column(sq.String(32), info={'no_events': True})
		hours   = sq.Column(sq.Float)
		user_id = sq.Column(sq.Integer) # not relation
		project_id = sq.Column(sq.Integer) # not relation
	sqh.setup_one_to_many(Task, TaskWork, backref='hours')
"""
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
		work = TaskWork(code = task.code, #'%s-%s-%s' % (task.projectname, task.code, date),
						task=task, user=user, username=user.shortname,
						project=task.project, date=date, step=task.step)
		work.add_to_session(True)
		new = True

	#if return_type=='declarative':
	#	return work
	#else:
	return _gui_find_one('TaskWork', id=work.id), new
