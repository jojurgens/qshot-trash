# -*- coding: utf-8-*-
import os
import datetime as dt
import pprint
import qshot
from qshot.lib import qdebug
from qshot.api import resolve
from qshot import loggers
from qshot.sql.model import Task, TaskGroup, User
from qshot.api import taskwork as api_taskwork
if qshot.api.USE_API2:
	from qshot.api2.rest import util as rest_util
else:
	from qshot.api.rest import util as rest_util
from qshot.sql.helpers import replace_sessions
from qshot.apps.qclock.api import write_debug
LOG = loggers.getLogger(__name__)

def create_missing_studio_tasks(
	    user_id, # type: int
	    taskgroup_id, # type: int
	    project_id, # type: int
	    project_code, # type: str
	    category, # type: str
	    label, # type: str
	    error_callback = None # type: callable
	):
	"""
	Actually creates either studio or project tasks - meaning tasks that
	aren't linked to any production entities (Asset, Sequence, Shot). This
	is equivalent to what we used to call Activities in Qore.

	"""
	_INITIAL_ARGS = qdebug.locals_to_dict(locals(), 'error_callback')
	_COMMAND = (
	    '# %s - qshot.apps.qclock.api.write\ncreate_missing_studio_tasks(**{\n %s\n})'
	    % (dt.datetime.now(), pprint.pformat(_INITIAL_ARGS, indent=4)[1:-1])
	)
	print(_COMMAND)
	LOG.debug('/START create studio tasks')
	try:
		LOG.info(
		    u'create_missing_studio_tasks(user_id={user_id}, taskgroup_id={taskgroup_id},'
		    u' project_id={project_id}, project_code={project_code}, category={category}, label={label})'
		    .format(**locals())
		)
	except UnicodeDecodeError: # øl bæsj ål
		qshot.report_exception()

	replace_sessions('create_missing_studio_tasks')

	_debug_data = {
	    'initial_args': _INITIAL_ARGS,
	    'command':     _COMMAND,
	    'user':        qshot._entity_hash(resolve('User', user_id, precommit=False)),
	    'taskgroup':   qshot._entity_hash(resolve('TaskGroup', taskgroup_id, precommit=False)),
	}
	del _INITIAL_ARGS, _COMMAND

	# Find task for current user that are linked to given TaskGroup.
	# There should only be ONE task for each user/taskgroup combination
	#
	#    SELECT Task.id, Task.code, Task.projectname FROM Task
	#        INNER JOIN x_Task_User AS x_Task_User_1 ON Task.id = x_Task_User_1.Task_id
	#        INNER JOIN User ON User.id = x_Task_User_1.User_id
	#        INNER JOIN TaskGroup ON Task.taskgroup_id = TaskGroup.id
	#        INNER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
	#    WHERE Task.retired = false
	#        AND User.id = 43
	#        AND TaskGroup.id = 1253

	task_query = (
	    Task.query(
	        Task.id, Task.code, Task.projectname
	        ).join(
	            Task.users, Task.taskgroup, TaskGroup.taskgroupdefault
	            ).filter(
	                User.id==user_id,
	                TaskGroup.id==taskgroup_id
	            )
	)
	tasks = task_query.all()
	_taskrecords = Task.find(Task.id.in_([t.id for t in tasks]))
	_debug_data['tasks'] = qshot._entity_hash(_taskrecords, update_entity=False)

	if tasks:
		if len(tasks) > 1:
			main_task = write_debug._handle_dupe_task_errors(
			    tasks, error_callback, _debug_data
			)
			taskdata = {
			    'entity_type': 'Task',
			    'id': main_task.id,
			    'code': main_task.code,
			    'projectname': main_task.project.code,
			    'new': False
			}
		else:
			taskdata = {
			    'entity_type': 'Task',
			    'id': tasks[0][0],
			    'code': tasks[0][1],
			    'projectname': tasks[0][2],
			    'new': False
			}
		try:
			LOG.debug('Found existing task: %s ' % taskdata)
		except UnicodeDecodeError: # æøå
			LOG.debug('Found existing task  %s' % taskdata['id'])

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
		try:
			LOG.info(
			    "Creating new task: '{code}' for {usernames} on project '{projectname}'"
			    .format(**args)
			)
		except UnicodeDecodeError: # æøå
			LOG.info('Creating new task')

		task = Task(**args)
		task.add_to_session()
		task.commit()
		LOG.info('Created task %i' % task.id)
		taskdata = qshot._entity_hash(task)
		taskdata['new'] = True

	LOG.debug('/END create studio tasks')
	return taskdata

def find_or_create_taskwork(
	user, # type: int
	task, # type: dict | int
	date, # type: dt.date
	taskgroup, # type: dict | int
	return_type = 'dict',
	**swallow
	):
	LOG.nag(u'Creating taskwork, ho hey %s' % taskgroup)
	result = api_taskwork.find_or_create(
	    user=user, task=task,  date=date, taskgroup=taskgroup, **swallow
	)
	return rest_util.cleanup_entities([result])[0]

def _log_save_taskworks(what, user, value, task, date, taskgroup):
	if 1:
		LOG.debug('[tw save] START')
		msg = (
			u"[tw save] save_taskworks(what='{what}', user={usr},"
			u" value='{value}', task={task}, date={date}, taskgroup={taskgroup})".format(
				usr={'id': user['id'], 'login': user['login']} if user else None,
				tsk={'id': task['id'], 'login': task['code']} if task else None,
				**locals()
			)
		)
		LOG.info(msg)

		msg2 = '\n'.join((
			u"save_taskworks(",
			u"    what = '{what}',",
			u"    user = {usr},",
			u"    value = {val},",
			u"    task = {task},",
			u"    date = '{date}',",
			u"    taskgroup={taskgroup})"
		))
		print(msg2.format(
			val = value if what=='hours' else "'%s'" % value,
			usr={'id': user['id'], 'login': user['login']} if user else None,
			tsk={'id': task['id'], 'login': task['code']} if task else None,
			**locals()
		))
##	except:
##		qshot.report_exception()
##		print(pprint.pformat(locals()))

def save_taskworks(
	what, # type: str
	user, # type: dict
	value, # type: float | str
	task, # type: dict
	date, # type: dt.date
	taskgroup, # type: dict | int
	callback=None
	):
	_log_save_taskworks(what, user, value, task, date, taskgroup)
	replace_sessions('save_taskworks')

	if os.getenv('QSHOT_SQLITE') and isinstance(date, str):
		date = dt.datetime.strptime(date, '%Y-%m-%d').date()

	# Fetch existing TaskWOrk for given activity/user/date if one exists - or create it
	work = api_taskwork.find_or_create(
		user = user,
		task = task,
		taskgroup = taskgroup,
		date = date,
		add_to_session = True,
		return_type = 'declarative',
		commit = True
		) # type: qshot.sql.model.TaskWork

	if what=='hours':
		LOG.notice('[tw save] Set hours=%s on %s' % (value, work))
		work.hours = value  # type: ignore
	else:
		LOG.notice('[tw save] Set comment on %s' % work)
		work.comment = value # type: ignore
	work.commit()

	has_id = work.id is not None
	if not has_id:
		LOG.debug('[tw save] Added and committed new TaskWork %s' % work.id)
	else:
		LOG.debug('[tw save] Updated TaskWork %s' % work.id)

	data = rest_util.cleanup_entities([work])[0]
	data.update({
	    'id':        work.id, # backwards compatibility hack
	    'taskwork':  qshot._entity_hash(work),
	    'task':      qshot._entity_hash(work.task),
	    'taskgroup': qshot._entity_hash(work.taskgroup),
	    'project':   qshot._entity_hash(work.project),
	    'user':      qshot._entity_hash(work.user)
	})
	LOG.debug('[tw save] END')
	return data

### martina
##a, b = [Task('sabeltann2/Animasjon - Cg supervisor/Martina/', id=315061),
##		Task('sabeltann2/Animasjon - Cgi supervisor/Martina/ip', id=310433)]
##a
### julian fixed
##a = Task('sabeltann2/Animasjon - Asset supervisor/Julian/', id=316619)
##b = Task('sabeltann2/Animasjon - Asset supervisor/Julian/', id=313566)
##"""
##	task: May 30, 23: Animasjon - Asset supervisor (316619
##	   50 taskworks from May 30, 23 to Jan 10, 24
##	task: Apr 24, 23: Animasjon - Asset supervisor (313566
##	   14 taskworks from Apr 24, 23 to May 26, 23
##"""
##	create_missing_studio_tasks(**{
##		'category': 'Animasjon',
##		'label': 'Asset supervisor',
##		'project_code': 'sabeltann2',
##		'project_id': 1476,
##		'taskgroup_id': 1953,
##		'user_id': 945
##	})
##if __name__=='__main__':
##	# duplicates:
##	#     Animasjon - Cg supervisor (127110) - 2023-05-30, 2.0 h - tg: 46: Animasjon / Cg supervisor (464310)) (1954) - task tg: 46: Animasjon / Cg supervisor (464310)) (1954)
##	#     Animasjon - Cg supervisor (127806) - 2023-05-30, 0 h - tg: 46: Animasjon / Cg supervisor (464310)) (1954) - task tg: 46: Animasjon / Cg supervisor (464310)) (1954)
##
##
##	create_missing_studio_tasks(**{
##		'category': 'Animasjon',
##		'label': 'Cg supervisor',
##		'project_code': 'sabeltann2',
##		'project_id': 1476,
##		'taskgroup_id': 1954,
##		'user_id': 825
##	})
