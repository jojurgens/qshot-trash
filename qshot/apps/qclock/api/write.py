import os
import datetime as dt
import qshot
from qshot.qsix import long
from qshot import loggers
from qshot.sql.model import Task, TaskGroup, User
from qshot.api import taskwork as api_taskwork
from qshot.api.rest import util as rest_util
from qshot.sql.helpers import format_query, replace_sessions, execute_query

LOG = loggers.getLogger(__name__)

def create_missing_studio_tasks(user_id, # type: int
								taskgroup_id, # type: int
								project_id, # type: int
								project_code, # type: str
								category, # type: str
								label, # type: str
								):
	"""Actually creates either studio or project tasks - meaning tasks that
	aren't linked to any production entities (Asset, Sequence, Shot). This
	is equuivalent to what we used to call Activities in Qore. Still haven't
	decided on the naming conventions here."""
	replace_sessions('create_missing_studio_tasks')

	task_query = (
		Task.query(
			Task.id,
			Task.code,
			Task.projectname
			).join(
				Task.users,
				Task.taskgroup,
				TaskGroup.taskgroupdefault
				).filter(
					User.id==user_id,
					TaskGroup.id==taskgroup_id
				)
	)
	# Little Bobby Tables!
	#ball = format_query(task_query); execute_query(ball)
	tasks = task_query.all()

	if tasks:
		assert len(tasks)==1
		taskdata = {
			'entity_type': 'Task',
			'id': tasks[0][0],
			'code': tasks[0][1],
			'projectname': tasks[0][2],
			'new': False
		}
		#rest_util.cleanup_entities([sack])
		#return qshot._entity_hash(task)
	else:
		users = User.find(User.id==user_id)
		args = {
			'code'        : '%s - %s' % (category, label),
			'taskgroup_id': taskgroup_id,
			'users'       : users,
			'usernames'   : users[0].shortname,
			'project_id'  : project_id,
			'projectname' : project_code,
			'link_type'   : 'Qore',
			#'status'      : 'fin' if taskgroup_ended else 'ip'
		}
		task = Task(**args)
		task.add_to_session()
		task.commit()
		taskdata = qshot._entity_hash(task)
		taskdata['new'] = True

	#try:
	#	return rest_util.cleanup_entities([task])
	#except:
	return taskdata

def find_or_create_taskwork(user, # type: int
							task, # type: dict | int
							date, # type: dt.date
							taskgroup, # type: dict | int
							return_type = 'dict'
							):
	result = api_taskwork.find_or_create(user=user, task=task,
										 date=date, taskgroup=taskgroup)
	return rest_util.cleanup_entities([result])[0]

def save_taskworks(what, # type: str
				   user, # type: dict
				   #day, # type: str
				   value, # type: float | str
				   #rows, # type: list[QClockRow]
				   task, # type: dict
				   date, # type: dt.date
				   taskgroup, # type: dict | int
				   #data_type, # type: str
				   callback=None
				   ):
	replace_sessions('save_taskworks')
	if os.getenv('QSHOT_SQLITE') and isinstance(date, str):
		date = dt.datetime.strptime(date, '%Y-%m-%d').date()

	work = api_taskwork.find_or_create(user = user,
									   task = task,
									   taskgroup = taskgroup,
									   date = date,
									   add_to_session = True,
									   return_type = 'declarative',
									   commit = False
								   ) # type: qshot.sql.model.TaskWork

	if what=='hours':
		LOG.info('*TaskWork save* Set hours=%s on %s' % (value, work))
		work.hours = value  # type: ignore
	else:
		LOG.info('*TaskWork save* Set comment on %s' % work)
		work.comment = value # type: ignore
	work.commit()

	# Prefetch
	#work.task
	#work.taskgroup
	#work.project
	data = rest_util.cleanup_entities([work])[0]
	data.update({
		'task':qshot._entity_hash(work.task),
		'taskgroup': qshot._entity_hash(work.taskgroup),
		'project': qshot._entity_hash(work.project),
		'user': qshot._entity_hash(work.user)
	})
	#data['taskgroup'] = qshot._entity_hash(work.taskgroup)
	return data
