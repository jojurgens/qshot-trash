# -*- coding: utf-8-*-
import os
import datetime as dt
import pprint
import qshot
from qshot.api import resolve
from qshot import loggers
from qshot.sql.model import Task, TaskGroup, User
from qshot.api import taskwork as api_taskwork
if qshot.api.USE_API2:
	from qshot.api2.rest import util as rest_util
else:
	from qshot.api.rest import util as rest_util
from qshot.sql.helpers import replace_sessions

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
	_INITIAL_ARGS = ({k: v for k, v in locals().copy().items() if k!='error_callback'})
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
	except: # øl bæsj ål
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

	##   SELECT Task.id, Task.code, Task.projectname FROM Task
	##       INNER JOIN x_Task_User AS x_Task_User_1 ON Task.id = x_Task_User_1.Task_id
	##       INNER JOIN User ON User.id = x_Task_User_1.User_id
	##       INNER JOIN TaskGroup ON Task.taskgroup_id = TaskGroup.id
	##       INNER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
	##   WHERE Task.retired = false
	##       AND User.id = 43
	##       AND TaskGroup.id = 1253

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
	_debug_data['tasks'] = qshot._entity_hash(_taskrecords, update_entity=False)

	if tasks:
		if len(tasks) > 1:
			main_task = _handle_dupe_task_errors(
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
		except: # æøå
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
		except: # æøå
			LOG.info('Creating new task')

		task = Task(**args)
		task.add_to_session()
		task.commit()
		LOG.info('Created task %i' % task.id)
		taskdata = qshot._entity_hash(task)
		taskdata['new'] = True

	LOG.debug('/END create studio tasks')
	return taskdata

def _handle_dupe_task_errors(tasks, error_callback, _debug_data):
	# OH NO! There should only be ONE task for each user/taskgroup combo,
	# but some times we get duplicate tasks, which is bad bad bad
	# Some debug data for RollBar
	from qshot.lib.helpers import list_unique
	taskgroup = TaskGroup.find_one(TaskGroup.id==_debug_data['taskgroup']['id'])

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

	wrongnesses, main_task = _degenerate_debug_hacks(taskgroup, taskrecords, DO_IT=False)

	msg = (
	    "Found {taskcount} duplicate tasks for user {users}.\n"
	    "I'll try to add the activity, but please paste the following in a mail to pipe:\n\n"
	    ' taskgroup: {taskgroup_str}\n\n{wrongnesses}\n'
	    '{command}'
	    .format(
	        users = ', '.join(list_unique(_debug_users)),
	        taskcount = len(taskrecords),
	        taskgroup_str = ' '.join(map(str, list_unique(taskgroup_ids))),\
	        wrongnesses = '\n'.join(wrongnesses),
	        command = _debug_data['command']
	    )
	    ).replace(" u'", " '").replace("L, ", ", ")
	if error_callback:
		error_callback('Database error: ' + msg + '. Please tell pipe.')
	try:
		raise RuntimeError(msg)
	except:
		for t_id, tws in taskworks_by_task.items():
			taskworks_by_task[t_id] = ','.join([str(tw['id']) for tw in tws])
		qshot.report_exception(level='critical', force=True)
	return main_task

def _degenerate_debug_hacks(taskgroup, taskrecords, DO_IT):
	print('-'*100)
	# Figure out which task has the most taskworks
	from qshot.api.retire import retire_task
	task_w_taskworks = []
	wrongnesses = []
	more_debug_cokeri = []
	for task in taskrecords: # taskrecords = [taskrecords[1]]
		more_debug_cokeri.append(u'%s' % task)
		taskrecords[0].taskwork[1].hours
		taskworks = sorted(task.taskwork, key=lambda x: x.id)
		for ohMyGod in taskworks:
			ohMyGod.task, ohMyGod.taskgroup
			more_debug_cokeri.append(
			    '    {code} ({id}) - {date}, {hrs} h - '
			    'tg: {taskgroup[code]} ({taskgroup[id]}) - '
			    'task tg: {task[taskgroup][code]} ({task[taskgroup][id]})'
			    .format(hrs=(ohMyGod.hours or 0), **ohMyGod.DATA)
			)
		wrongnesses.append(
		    'task: {task_created}: {task[code]}'
		    '\n   {count} taskworks from {start} to {end}'
		    .format(task_created = task.created_at.strftime('%b %d, %y'),
		            count = len(taskworks),
		            start = taskworks[0].created_at.strftime('%b %d, %y'),
		            end = taskworks[-1].created_at.strftime('%b %d, %y'),
		            **locals())
		)
		task_w_taskworks.append((task.taskwork, task))
		# 314358  309974
	print(u'\n'.join(more_debug_cokeri))
	print('\nSummary:\n' + '\n'.join(wrongnesses))

	task_w_taskworks = sorted(task_w_taskworks, key=lambda x: len(x[0]))
	main_task = task_w_taskworks[-1][1]
	print('\nmain_task:', main_task)
	# len(t.taskwork), len(main_task.taskwork)
	FORCE = False
	#if 'dev' in __file__.lower():
	#    raise ArithmeticError(';SLDSKJ')
	# [t.taskgroup for t in taskrecords]
	# [t.project for t in taskrecords]
	# [len(t.taskwork) for t in taskrecords]

	if 'dev' in __file__:
		FORCE=1; DO_IT=1
	if DO_IT:
		for t in taskrecords: # t = taskrecords[1]
			if t.id == main_task.id:
				continue
			elif t.taskwork:
					# why the FUCK do i have to copy the list for this to work:)23&)():>?
				# Must be SqlAlchemy being too smart for its own good
				taskworks_on_task = t.taskwork[:]
				for i, tw in enumerate(taskworks_on_task):
					if tw.taskgroup == taskgroup:# or FORCE:
						main_task.taskwork.append(tw)
					else:
						qshot.RAISE_HELL('GO TO HELL')

				if t.taskwork:
					t.comment = 'TaskGroup bug'
					t.commit()
					qshot.RAISE_HELL('I HATE MY LIFE')
				else:
					main_task_tw_ids = [tw.id for tw in main_task.taskwork]
					assert len(set(main_task_tw_ids)) == len(main_task.taskwork)
					assert all([tw.id in main_task_tw_ids] for tw in taskworks_on_task)
					t.commit()
					retire_task(t, commit=True)
	return wrongnesses, main_task


def find_or_create_taskwork(user, # type: int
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


if __name__=='__main__':
	args = {
	    'category': u'Ferie, syk, etc', 'user_id': 70, 'label': u'1 Egen sykdom (egenmelding) (hele dager)',

	    'taskgroup_id': 1669, 'project_id': 1630, 'project_code': u'ferie_fravaer'}

	create_missing_studio_tasks(**args)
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
