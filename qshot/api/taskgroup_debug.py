# -*- coding: utf-8-*-
##import os
##import datetime as dt
##import pprint
import qshot
from qshot import loggers
from qshot.sql.model import Task, TaskGroup#, User
##from qshot.sql.helpers import replace_sessions
##from . import taskwork as api_taskwork
##from .rest import util as rest_util

LOG = loggers.getLogger(__name__)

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

##	check_dupes_fucketi = {}
##	duparoonies = []
##	for t in taskrecords:
##		for tw in t.taskwork:
##			date = tw.date
##			if date in check_dupes_fucketi:
##				duparoonies.append(tw)
##			else:
##				check_dupes_fucketi[date] = tw
##	if duparoonies:
##		print('\n'.join([str(tw) for tw in duparoonies]))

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
		    'task: {task_created}: {task[code]} ({task[id]})'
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




def _more_stupid_checks_while_creating_taskwork(entity, tw, taskgroup, _handle_error):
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



if __name__=='__main__':
	# duplicates:
	#     Animasjon - Cg supervisor (127110) - 2023-05-30, 2.0 h - tg: 46: Animasjon / Cg supervisor (464310)) (1954) - task tg: 46: Animasjon / Cg supervisor (464310)) (1954)
	#     Animasjon - Cg supervisor (127806) - 2023-05-30, 0 h - tg: 46: Animasjon / Cg supervisor (464310)) (1954) - task tg: 46: Animasjon / Cg supervisor (464310)) (1954)
	from qshot.api.taskgroup import create_studio_task
	create_studio_task(**{
		'category': 'Animasjon',
		'label': 'Cg supervisor',
		'project_code': 'sabeltann2',
		'project_id': 1476,
		'taskgroup_id': 1954,
		'user_id': 825
	})
