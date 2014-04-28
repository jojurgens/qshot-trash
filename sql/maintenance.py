#!/usr/bin/python
# -*- coding: utf-8-*-

import time
from qshot import Path
import qshot.sql.helpers as sqh
import qshot.sql.model as m
import qshot.sql.events



def cleanup_task_users():
	tasks = m.Task.find(m.Task.projectname!='knutsen', joinedload=['users'])
	users = m.User.find()
	users = dict((usr.shortname, usr) for usr in users)
	for t in tasks:
		if t.users:
			if t.usernames != t.users[0].shortname:
				print 'MISMATCH', t.usernames, users.get(t.usernames).shortname, '- was', t.users
				t.users = [users.get(t.usernames)]
		elif t.usernames:
			print 'ORPHAN', t.usernames, users.get(t.usernames).shortname, '- was', t.users
			t.users = [users.get(t.usernames)]
	m.Task.commit()

#cleanup_task_users()

def cleanup_projectname():
	def clean(table):
		print 'CLEAN', table
		changed = 0

		entities = table.find()
		for e in entities:
			if e.project:
				if e.projectname != e.project.code:
					changed += 1
					print e.__repr__(), e.projectname, e.project.code
					#prinxt e
					e.projectname = e.project.code
			elif e.projectname:
				e
		if changed:
			table.commit()
	for table in m.PROJECTABLE:
		clean(table)


def task_set_note_count(tasks=None, commit=True, prnt=True, no_events=False):
	qshot.sql.events.NO_EVENTS = no_events
	tasks = tasks or m.Task.find(joinedload=['notes'])#m.Task.projectname=='knutsen',
	#updated_count = 0
	tm = TM = time.time()
	changed = []
	for t in tasks:
		if not t.notes:
			if t._note_count is not None:
				t._note_count = None
				changed.append(t)
		if not t._note_count:
			continue

		closed_notes = [n for n in t.notes if n.closed]
		open_notes = [n for n in t.notes if not n.closed]
		count = {
		    'closed': len(closed_notes),
		    'open': len(open_notes),
		    'open_todo': len([n for n in open_notes if n.type=='todo']),
		    'open_sticky': len([n for n in open_notes if n.type=='sticky']),
		    'open_comment': len([n for n in open_notes if n.type=='comment'])}

		if all([count[k]==t.note_count[k]\
		        for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]):
			continue
		# [(count[k], t.note_count[k]) for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]

		t._note_count = str(count)
##		if prnt:
##			try:
##				prinxt t, count
##			except:
##				prinxt 'UNICODE', t.id, count
		changed.append(t)

	if prnt:
		print 'Updated note_count on %i tasks in %i seconds' % (len(changed), time.time()-tm)
		tm = time.time()

	if commit and changed:
		m.Task.commit()

		if prnt:
			print 'Comitted in %i seconds' % (time.time()-TM)

	qshot.sql.events.NO_EVENTS = False


def task_set_thumbnail__asset(projectname=''):
	qshot.sql.events.NO_EVENTS = True
	projects_query = '''SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
	FROM Task
	INNER JOIN Project ON Task.project_id = Project.id
	GROUP BY Project.name ORDER BY Project.name'''
	if projectname:
		projects_query = projects_query.replace('GROUP BY',
		                        "WHERE projectname='%s'\n\tGROUP BY"%projectname)
	projects = sqh.execute(projects_query)
	project_ids = [p['id'] for p in projects]

	#tasks = m.Task.find(m.Task.project_id.in_(project_ids), precommit=False)
	assets = m.Asset.find(m.Asset.project_id.in_(project_ids),
	                      joinedload=['tasks'],
	                      precommit=False)
	for ass in assets:
		for t in ass.tasks:
			if t._thumbnail != ass._thumbnail:
				t._thumbnail = ass._thumbnail
				try:
					print t, ass, ass.thumbnail['thumbnail_path']
				except:
					print t.id

	m.Asset.commit()
	qshot.sql.events.NO_EVENTS = False


def task_set_thumbnail__shot(projectname=''):
	qshot.sql.events.NO_EVENTS = True
	projects_query = '''SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
	FROM Task
	INNER JOIN Project ON Task.project_id = Project.id
	GROUP BY Project.name ORDER BY Project.name'''
	if projectname:
		projects_query = projects_query.replace('GROUP BY',
		                        "WHERE projectname='%s'\n\tGROUP BY"%projectname)
	projects = sqh.execute(projects_query)
	project_ids = [p['id'] for p in projects]

	#tasks = m.Task.find(m.Task.project_id.in_(project_ids), precommit=False)
	shots = m.Shot.find(m.Shot.project_id.in_(project_ids),
	                    joinedload=['versions', 'tasks'],
	                    precommit=False)
	#m.Shot.seqname.in_(['q003.0','q005.0']),

	for shot in shots:
		if not shot.tasks:
			continue
		tasks_by_step = dict((t.step, t) for t in shot.tasks)
		version_by_step = dict((v.step, v) for v in shot.versions if v.master)
		for step, task in tasks_by_step.items():
			if step=='block' and 'block' not in version_by_step\
			   or step=='setup' and 'setup' not in version_by_step\
			   or step=='layout' and 'layout' not in version_by_step:
				step = 'anim'
			if step=='vfx' and 'vfx' not in version_by_step:
				step = 'light'

			if step in version_by_step:
				if task._thumbnail != version_by_step[step]._thumbnail:
					task._thumbnail = version_by_step[step]._thumbnail
					print 'Set version thumbnail on', task.__repr__()
			elif shot._thumbnail:
				if task._thumbnail != shot._thumbnail:
					task._thumbnail = shot._thumbnail
					print 'Set shot thumbnail on', task.__repr__()
			else:
				print 'NO THUMBNAIL', task.__repr__()

	m.Shot.commit()
	qshot.sql.events.NO_EVENTS = False


def cleanup_files(projectname):
	assets = m.Asset.find(m.Asset.projectname==projectname,
	                    #Asset.path_root.like('%World Rigs%'),
	                    order_by=[m.Asset.type, m.Asset.code])
	ass_by_code = dict((a.code, a) for a in assets)
	MISS = []
	PATHS = []
	#prinxt '\n'.join([a.path_root for a in assets if a.path_root])

	for ass in assets:
		assname = ass.code
		if assname.endswith('_props'):
			continue
		if 'EXTW' in assname:
			ass
		# get template path
		default_root = ass.ppaths().root
		default_ref  = ass.ppaths().ref

		meta = ass.path_meta

		if not ass.path_root and default_root and default_root.exists():
			ass.path_root = default_root
			#prinxt 'DEFAULT ROOT', ass.path_root
			meta['root_exists'] = True
		elif ass.path_root:
			ass.path_root = ass.path_root.replace('\\','/')
			meta['root_exists'] = Path(ass.path_root).exists()

		if ass.path_root and ass.path_ref:
			ass.path_ref = ass.path_ref.replace('\\','/')
			ass.path_ref = ass.path_ref.replace(ass.path_root+'/', '')
			ass.path_ref = ass.path_ref.replace(ass.path_root, '')

		if not ass.path_ref and default_ref and Path(ass.path_root, default_ref).exists():
			ass.path_ref = default_ref
			meta['ref_exists'] = True
		elif ass.path_ref:
			meta['ref_exists'] = Path(ass.path_root, ass.path_ref).exists()

		ass._path_meta = str(meta)


	for ass in assets:
		isinstance(ass, m.Asset)
		if ass.code.endswith('_props'):
			daddy = ass.code.replace('_props', '')
			daddy = ass_by_code[daddy]
			daddy_root = daddy.ppaths().root

			if daddy_root.exists():
				meta['root_exists'] = True

			ass._path_meta = str(meta)

##	for ass in assets:
##		if ass.path_meta['root_exists'] is False:
##			prinxt 'MISS ROOT', ass.code, ass.path_root
##		if ass.path_meta['ref_exists'] is False:
##			prinxt 'MISS REF ',ass.code, ass.path_ref
	m.Asset.commit()


def note_set_links():
	import qshot.entities.note.note_edit_scratch as notescratch
	tm = time.time()
	notes = m.Note.find(joinedload=['tasks','shots','assets'])
	print 'GIGA QUERY', time.time()-tm

	no_entity,no_tasks,no_project = [], [], []

	no_project = []
	for n in notes:
		if not n.project:
			no_project.append(n)
		if not n.shots and not n.assets:
			no_entity.append(n)
		if not n.tasks:
			no_tasks.append(n)

	for n in no_entity:
		if len(n.tasks)==1:
			task = n.tasks[0]
			if task.link_type=='Asset':
				n.assets = [task.asset]
				n.link_code = task.asset.code
				n.linked_entity_type = 'Asset'
			elif task.link_type=='Shot':
				n.shots = [task.shot]
				n.link_code = task.shot.code
				n.linked_entity_type = 'Shot'


	for n in no_tasks:
		link_type = 'KUK'
		if len(n.shots)>0:
			link_type = 'Shot'
		elif len(n.assets)>0:
			link_type = 'Asset'

		print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
		print
		if n.step:
			print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
			print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
			if n.shots or n.assets:
				notescratch.link_to_task(link_type, n)

	for n in no_project:
		#prinxt n.subject, n.shots, n.assets, n.tasks
		#	notescratch.link_to_task(n)
		if n.assets:
			n.project = n.assets[0].project
		elif n.shots:
			n.project = n.shots[0].project
		elif n.tasks:
			n.project = n.tasks[0].project

	m.Note.commit()

##if __name__=='__main__':
##	PROJECTS = sqh.execute(('SELECT projectname FROM Asset '
##	    'WHERE path_root IS NOT NULL GROUP BY projectname ORDER BY projectname'))
##	for prj in PROJECTS:
##		cleanup_files(prj['projectname'])

def update_sequence_summaries(projectname):
	seqs = m.Sequence.find(m.Sequence.projectname==projectname)
	for seq in seqs:
		shots = m.Shot.find(m.Shot.sequence==seq)
		has_frames = True
		framecount = 0
		for s in shots:
			assert s.seqname == seq.code
			if s.cut_duration:
				framecount += s.cut_duration
			else:
				has_frames = False
		if has_frames:
			seq.frame_count = framecount
			seq.seconds = round(framecount/24, 1)
		seq.shot_count = len(shots)
		print seq, seq.shot_count, seq.frame_count
	m.Sequence.commit()

if __name__=='__main__':
	update_sequence_summaries('pelle2')
	update_sequence_summaries('solan')
	update_sequence_summaries('big_buck_bunny')
	update_sequence_summaries('knerten2')
	update_sequence_summaries('knerten3')
	#note_set_links()
	#task_set_thumbnail__asset()
	#task_set_thumbnail__shot('rulletrappen')
	#task_set_note_count()
	cleanup_files('knutsen')
	cleanup_files('rulletrappen')
