from maintenance import *


SHOTS_1,TASKS_1,VERSIONS_1 = [],[],[]
def task_set_thumbnail_shot(projectname='', commit=True, events=False, printt=False):
	qshot.sql.events.NO_EVENTS2 = not events
	projects_query, projects, project_ids = project_tasks_query(projectname)

	#tasks = m.Task.find(m.Task.project_id.in_(project_ids), precommit=False)
	shots = m.Shot.query(joinedload=['versions', 'tasks'])\
	    .filter(m.Shot.project_id.in_(project_ids))

	print 'QUERY 1:\n%s\n\n' % sqh.format_query(shots)
	SHOTS_1.extend(shots)
	#m.Shot.seqname.in_(['q003.0','q005.0']),

	CHANGES = []
	for shot in shots:
		TASKS_1.extend(shot.tasks)
		VERSIONS_1.extend(shot.versions)
		if not shot.tasks:
			continue
		tasks_by_step = dict(((t.id,t.step), t) for t in shot.tasks)
		version_by_step = dict((v.step, v) for v in shot.versions if v.master)

		for (task_id,step), task in tasks_by_step.items():
			if task.id in [25707, 24851, 25057, 45704, 46682]:
				task
			if step=='block' and 'block' not in version_by_step\
			   or step=='setup' and 'setup' not in version_by_step\
			   or step=='layout' and 'layout' not in version_by_step:
				step = 'anim'
			if step=='vfx' and 'vfx' not in version_by_step:
				step = 'light'

			if step in version_by_step:
				if task._thumbnail != version_by_step[step]._thumbnail:
					task._thumbnail = version_by_step[step]._thumbnail
					CHANGES.append([task['id'], version_by_step[step]['_thumbnail']])
					if printt:
						print 'Set version thumbnail on', task.__repr__()
			elif shot._thumbnail:
				if task._thumbnail != shot._thumbnail:
					task._thumbnail = shot._thumbnail
					CHANGES.append([task['id'], shot['_thumbnail']])
					if printt:
						print 'Set shot thumbnail on', task.__repr__()
			elif printt:
				try:
					print 'NO THUMBNAIL', task.__repr__()
				except:
					print 'NO THUMBNAIL', 'unicode error'
	print 'LEN CHANGES 1',len(CHANGES)
	return CHANGES
##	if commit:
##		_commit()
##	qshot.sql.events.NO_EVENTS2 = False


FILTHY_FUCKERS = []
SHOTS_2,TASKS_2,VERSIONS_2 = [],[],[]
def task_set_thumbnail_shot2(projectname='', commit=True, events=False, printt=False):
	#qshot.sql.events.NO_EVENTS2 = not events
	projects_query, projects, project_ids = project_tasks_query(projectname)

	shots = api_find.fancyfind('Shot', project_id=project_ids)
	print 'QUERY 2:\n%s\n\n' % sqh.format_query(shots._queryset.query)
	shots = shots.execute()


	tasks = api_find.fancyfind('Task',  m.Task.shot_id != None,
	                           project_id=project_ids).execute()
	versions = api_find.fancyfind('Version',  m.Version.shot_id != None,
	                              project_id=project_ids).execute()
	shots_by_id = dict((s['id'],s) for s in shots)

	for s in shots:
		s['tasks'] = []
		s['versions'] = []
	for t in tasks:
		t['shot'] = shots_by_id.get(t['shot_id'], [])
		if t['shot']:
			t['shot']['tasks'].append(t)

	for v in versions:
		v['shot'] = shots_by_id.get(v['shot_id'], [])
		if v['shot']:
			v['shot']['versions'].append(v)

	SHOTS_2.extend(shots)
	TASKS_2.extend(tasks)
	VERSIONS_2.extend(versions)

	CHANGES = []
	for shot in shots:
		if not shot['tasks']:
			continue
		tasks_by_step = dict(((t['id'],t['step']), t) for t in shot['tasks'])
		version_by_step = dict((v['step'], v) for v in shot['versions'] if v['master'])

		for (task_id, step), task in tasks_by_step.items():
			if task['id'] in [25707, 24851, 25057, 45704, 46682]:
				FILTHY_FUCKERS.append(task)

			if step=='block' and 'block' not in version_by_step\
			   or step=='setup' and 'setup' not in version_by_step\
			   or step=='layout' and 'layout' not in version_by_step:
				step = 'anim'
			if step=='vfx' and 'vfx' not in version_by_step:
				step = 'light'

			if step in version_by_step:
				if task['_thumbnail'] != version_by_step[step]['_thumbnail']:
					#task['_thumbnail'] = version_by_step[step]['_thumbnail']
					CHANGES.append([task['id'], version_by_step[step]['_thumbnail']])
					if printt:
						print 'Set version thumbnail on', api_find.repr_(task)
			elif shot['_thumbnail']:
				if task['_thumbnail'] != shot['_thumbnail']:
					#task['_thumbnail'] = shot['_thumbnail']
					CHANGES.append([task['id'], shot['_thumbnail']])
					if printt:
						print 'Set shot thumbnail on', api_find.repr_(task)
			elif printt:
				try:
					print 'NO THUMBNAIL', api_find.repr_(task)
				except:
					print 'NO THUMBNAIL', 'unicode error'
	print 'LEN CHANGES 2',len(CHANGES)
	return CHANGES
##	if CHANGES:
##		statements = []
##		for id, thumbnail in CHANGES:
##			statements.append("UPDATE Task set _thumbnail='%s' WHERE id=%i;" % (thumbnail, id))
##		print '\n'.join(statements)



##	projects_query, projects, project_ids = project_tasks_query('')
##	shots1 = m.Shot.find(m.Shot.project_id.in_(project_ids))
##	shots2 = m.Shot.find(m.Shot.project_id.in_(project_ids), joinedload=['versions', 'tasks'])
##	shots3 = api_find.fancyfind('Shot', m.Shot.project_id.in_(project_ids))

##	shits = m.Shot.find(m.Shot.id.in_([17468L, 17396L, 17404L, 23846L, 23848L]))
##	task_ids__from_shots = []
##	for s in shits:
##		task_ids__from_shots.extend([t.id for t in s.tasks])
##	task_ids__from_shots.sort()
##	for mystery_task in [25707L, 24851L, 25057L, 45704L, 46682L]:
##		print mystery_task, mystery_task in task_ids__from_shots
##
##	def kuk():
##		shots2 = m.Task.find(m.Task.id.in_([25707L, 24851L, 25057L, 45704L, 46682L]),
##		                     joinedload=['shot'])
##		shot_ids = [t.shot.id for t in shots2]
##		return shots2
##	sisyysfett = kuk()

def compare_results():
	c2 = task_set_thumbnail_shot2()
	c1 = task_set_thumbnail_shot()
	c2 = [c[0] for c in c2]
	c1 = [c[0] for c in c1]

	DIFF_1 = []
	DIFF_2 = []

	for c in c2:
		if c not in c1:
			DIFF_2.append(c)

	for c in c1:
		if c not in c2:
			DIFF_1.append(c)

	print 'shots',len(SHOTS_1),len(SHOTS_2)
	print 'tasks',len(TASKS_1),len(TASKS_2)
	print 'versions',len(VERSIONS_1),len(VERSIONS_2)

	# tasks found w query2
	[25707L, 24851L, 25057L, 45704L, 46682L]

	# find tasks, join shots
	shittasks = m.Task.find(m.Task.id.in_([25707L, 24851L, 25057L, 45704L, 46682L]),
	                        joinedload=['shot'])

	# annoying shots
	shitty_shot_ids = [t.shot.id for t in shittasks]
	[17468L, 17396L, 17404L, 23846L, 23848L]
	shitty_shots = m.Shot.find(m.Shot.id.in_(shitty_shot_ids))


	SHOTS_1



if __name__=='__main__':
	compare_results()