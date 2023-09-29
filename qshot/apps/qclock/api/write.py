# -*- coding: utf-8-*-
import os
import datetime as dt
import qshot
from qshot.api import resolve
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
								error_callback = None
								):
	"""
	Actually creates either studio or project tasks - meaning tasks that
	aren't linked to any production entities (Asset, Sequence, Shot). This
	is equivalent to what we used to call Activities in Qore. Still haven't
	decided on the naming conventions here.
	"""
	print(locals())
	LOG.debug('/START create studio tasks')
	try:
		LOG.info(
			u'create_missing_studio_tasks(user_id={user_id}, taskgroup_id={taskgroup_id},'
			u' project_id={project_id}, project_code={project_code}, category={category}, label={label})'
			.format(**locals())
		)
	except: # øl bæsj ål
		qshot.report_exception()

	replace_sessions('create_missing_studio_tasks')

	_debug_ballz = {
		'user':      qshot._entity_hash(resolve('User', user_id, precommit=False)),
		'taskgroup': qshot._entity_hash(resolve('TaskGroup', taskgroup_id, precommit=False)),
	}
	# Find task for current user that are linked to given TaskGroup.
	# There should only be ONE task for each user/taskgroup combination

	##   SELECT Task.id, Task.code, Task.projectname FROM Task
	##   	INNER JOIN x_Task_User AS x_Task_User_1 ON Task.id = x_Task_User_1.Task_id
	##   	INNER JOIN User ON User.id = x_Task_User_1.User_id
	##   	INNER JOIN TaskGroup ON Task.taskgroup_id = TaskGroup.id
	##   	INNER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
	##   WHERE Task.retired = false
	##   	AND User.id = 43
	##   	AND TaskGroup.id = 1253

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
	tasks = task_query.all()
	_taskrecords = Task.find(Task.id.in_([t.id for t in tasks]))
	_debug_ballz['tasks'] = qshot._entity_hash(_taskrecords, update_entity=False)

	if tasks:
		if len(tasks) > 1:
			main_task = _handle_dupe_task_errors(
				tasks, error_callback, _debug_ballz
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
		except: # ���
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
		except: # ���
			LOG.info('Creating new task')

		task = Task(**args)
		task.add_to_session()
		task.commit()
		LOG.info('Created task %i' % task.id)
		taskdata = qshot._entity_hash(task)
		taskdata['new'] = True

	LOG.debug('/END create studio tasks')
	return taskdata

def _handle_dupe_task_errors(tasks, error_callback, _debug_ballz):
	# OH NO! There should only be ONE task for each user/taskgroup combo,
	# but some times we get duplicate tasks, which is bad bad bad
	# Some debug data for RollBar
	from qshot.lib.helpers import list_unique
	taskgroup = TaskGroup.find_one(TaskGroup.id==_debug_ballz['taskgroup']['id'])

	taskrecords = Task.find(Task.id.in_([t[0] for t in tasks]))
	_debug_taskrecords = []
	_debug_users = []
	taskgroup_ids = []
	for t in taskrecords:
		taskgroup_ids.append('%s:%s' % (t.taskgroup.code, t.taskgroup_id))
		_debug_taskrecords.append(
			'{code}/{id} {taskgroup_id}'.format(**t.__dict__)
		)
		for usr in t.users:
			_debug_users.append(usr.shortname)

	taskworks_by_task = {t.id: None for t in taskrecords}
	for t in taskrecords:
		if t.taskwork:
			taskworks_by_task[t.id] = qshot._entity_hash(t.taskwork)

	ballsacks, main_task = _fix_FUCKING_BUG(taskgroup, taskrecords, DO_IT=False)

	msg = (
		'Found {taskcount} duplicate tasks for user {users}, taskgroup: {taskgroup_str}\n\n{ballsacks} - please tell pipe'
		.format(
			users = ', '.join(list_unique(_debug_users)),
			taskcount = len(taskrecords),
			taskgroup_str = ' '.join(map(str, list_unique(taskgroup_ids))),\
			ballsacks = '\n'.join(ballsacks)
		)
	)
	if error_callback:
		error_callback('Database error: ' + msg + '. Please tell pipe.')
	try:
		raise RuntimeError(msg)
	except:
		for t_id, tws in taskworks_by_task.items():
			taskworks_by_task[t_id] = ','.join([str(tw['id']) for tw in tws])
		qshot.report_exception(level='critical', force=True)
	return main_task

def _fix_FUCKING_BUG(taskgroup, taskrecords, DO_IT): # DO_IT = True
	print('-'*100)
	# Figure out which task has the most taskworks
	from qshot.api.retire import retire_task
	task_w_taskworks = []
	ballsacks = []
	for task in taskrecords: # taskrecords = [taskrecords[1]]
		taskrecords[0].taskwork[1].hours
		taskworks = sorted(task.taskwork, key=lambda x: x.id)
		for fuck in taskworks:
			print(fuck, fuck.date, fuck.hours)
		ballsacks.append(
			'task: {task_created}: {task[code]}'
			'\n   {count} taskworks from {start} to {end}'
			.format(task_created = task.created_at.strftime('%b %d, %y'),
					count = len(taskworks),
					start = taskworks[0].created_at.strftime('%b %d, %y'),
					end = taskworks[-1].created_at.strftime('%b %d, %y'),
					**locals())
		)
		task_w_taskworks.append((task.taskwork, task))

	print('\n'.join(ballsacks))
	task_w_taskworks = sorted(task_w_taskworks, key=lambda x: len(x[0]))
	main_task = task_w_taskworks[-1][1]
	print('\nmain_task:', main_task)
	# len(t.taskwork), len(main_task.taskwork)
	FORCE = False
	if DO_IT:
		for t in taskrecords: # t = taskrecords[1]
			if t.id == main_task.id:
				continue
			elif t.taskwork:
				for tw in t.taskwork:
					if tw.taskgroup == taskgroup or FORCE:
						main_task.taskwork.append(tw)
					else:
						tw

				if t.taskwork:
					t.comment = 'TaskGroup bug'
					t.commit()
				else:
					retire_task(t, commit=False)
	return ballsacks, main_task

if __name__=='__main__':
	#tasks = Task.find(Task.id.in_([310697, 319083]))
	#_handle_dupe_task_errors(tasks, None, {})
	I_HATE_MY_LIFE = {
		'user_id': 1106,
		'taskgroup_id': 1242,
		'project_id': 1439,
		'project_code': 'spermageddon',
		'category': 'Animasjon',
		'label': 'Vfx supervisor',
		'error_callback': None
	}
	create_missing_studio_tasks(**I_HATE_MY_LIFE)

# FUCK
"""
task: Apr 03, 23: Animasjon - Vfx supervisor
   133 taskworks from Jan 10, 23 to Sep 15, 23
task: Jun 06, 23: q041.0_crowdsim
   12 taskworks from Sep 06, 23 to Sep 26, 23

main_task: Task(code='Animasjon - Vfx supervisor', id=310697)
"""

def find_or_create_taskwork(user, # type: int
							task, # type: dict | int
							date, # type: dt.date
							taskgroup, # type: dict | int
							return_type = 'dict',
							**swallow
							):
	result = api_taskwork.find_or_create(
		user=user, task=task,  date=date, taskgroup=taskgroup, **swallow
	)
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

	LOG.debug('[tw save] START')
	try:
		msg = (
			u"[tw save] save_taskworks(what='{what}', user={usr},"
			u" value='{value}', task={task}, date={date}, taskgroup={taskgroup})".format(
				usr={'id': user['id'], 'login': user['login']} if user else None,
				tsk={'id': task['id'], 'login': user['login']} if task else None,
				**locals()
			)
		)
		LOG.info(msg)
	except Exception as err:
		qshot.report_exception()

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
		LOG.notice('[tw save] Set hours=%s on %s' % (value, work))
		work.hours = value  # type: ignore
	else:
		LOG.notice('[tw save] Set comment on %s' % work)
		work.comment = value # type: ignore

	has_id = work.id is not None
	work.commit()
	if not has_id:
		LOG.debug('[tw save] Added and committed new TaskWork %s' % work.id)
	else:
		LOG.debug('[tw save] Updated TaskWork %s' % work.id)

	# Prefetch
	data = rest_util.cleanup_entities([work])[0]
	data.update({
		'task': qshot._entity_hash(work.task),
		'taskgroup': qshot._entity_hash(work.taskgroup),
		'project': qshot._entity_hash(work.project),
		'user': qshot._entity_hash(work.user)
	})
	LOG.debug('[tw save] END')
	return data

if __name__=='__main__':
	goddamnit = {
		'category': u'Animasjon', 'user_id': 1106, 'label': u'Vfx supervisor',
		'taskgroup_id': 1242L, 'project_id': 1439L, 'project_code': u'spermageddon'
	}
	create_missing_studio_tasks(**goddamnit)
	#user_id, # type: int
	#taskgroup_id, # type: int
	#project_id, # type: int
	#project_code, # type: str
	#category, # type: str
	#label


	# martin fatnes, [Task(code='Animasjon - Shot TD', id=314117, Task(code='starspunk_model', id=313800]
	#create_missing_studio_tasks(user_id=1072, taskgroup_id=1915, project_id=1439, project_code='spermageddon', category='Animasjon', label='Shot TD')
	#correct_taskgroup = TaskGroup.find(TaskGroup.projectname=='spermageddon',
	#									TaskGroup.qshot_type=='Asset',
	#									TaskGroup.asset_type=='prop',
	#									TaskGroup.step=='model')

	# kristina.a [Task(code='Animasjon - Tech issues (with comment)', id=316504, Task(code='q047.0_anim', id=284964]
	create_missing_studio_tasks(user_id=1130, taskgroup_id=1381, project_id=1439, project_code='spermageddon', category='Animasjon', label='Tech issues (with comment)')

"""
SELECT `Task`.id, `Task`.code, `Task`.projectname
FROM `Task`
	INNER JOIN `x_Task_User` AS `x_Task_User_1` ON `Task`.id = `x_Task_User_1`.`Task_id`
	INNER JOIN `User` ON `User`.id = `x_Task_User_1`.`User_id`
	INNER JOIN `TaskGroup` ON `Task`.taskgroup_id = `TaskGroup`.id
	INNER JOIN `TaskGroupDefault` ON `TaskGroup`.taskgroupdefault_id = `TaskGroupDefault`.id
WHERE `Task`.retired = false
	AND `User`.id = 43
	AND `TaskGroup`.id = 1253
"""
