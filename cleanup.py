import qshot.sql.model as m
from qshot.entities.version.version import get_latest_version
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True

def version_cleanup_seqid():
	versions = m.Version.find(m.Version.sequence_id==None)
	for v in versions:
		if v.shot is not None:
			v.sequence_id = v.shot.sequence_id
	m.Version.commit()


def __cleanup_name():
	import qshot.sql.model as m
	import qshot.entities.version.scan_folders2 as skank
	versions = m.Version.find()
	for v in versions:
		if v.projectname in ('pelle2','solan'):
			continue
		name, code = skank.CODE(v.projectname, v['step'],
	                            v['shot']['code'], v['path_base'])
		v.name = name
		v.code = code
	m.Version.commit()


def version_cleanup_master(projectnames=None):

	def doBANG(s):
		versions_by_step = {}
		for v in s.versions:
			versions_by_step.setdefault(v.step, [])
			versions_by_step[v.step].append(v)
		for step, step_versions in versions_by_step.items():
			step_versions_data = [v.extract() for v in step_versions]
			master = get_latest_version(step, step_versions_data)

			if master:
				for v in versions_by_step[v.step]:
					v.version_count = len(versions_by_step[v.step])
					v.master = v.id==master['id']

	if not projectnames:
		projects = sqh.execute("SELECT projectname FROM `Version` GROUP BY projectname")
		# WHERE projectname != 'pelle2' AND projectname != 'solan'
		projects = [pr['projectname'] for pr in projects]
	else:
		projects = projectnames

	for pr in projects: # pr = 'big_buck_bunny'
		shots = m.Shot.find(m.Shot.projectname==pr, joinedload=['versions'])
		y = 0
		for s in shots:
			try:
				doBANG(s)
			except Exception as err:
				print err
				print s
				print

			if y == 100:
				m.Version.commit()
				y = 0
			y += 1
	m.Version.commit()



def shot_set_thumbnail(projectnames=None):
	from qshot.entities.version.version import get_latest_version

	def doBANG(s):
			versions_by_step = {}
			for v in s.versions:
				versions_by_step.setdefault(v.step, [])
				versions_by_step[v.step].append(v)
			step_versions = versions_by_step['comp']
			#for step, step_versions in versions_by_step.items():
			step_versions_data = [v.extract() for v in step_versions]
			master = get_latest_version('comp', step_versions_data)

			if master and v._thumbnail:
				s._thumbnail = master['_thumbnail']
##				for v in versions_by_step[v.step]:
##					v.version_count = len(versions_by_step[v.step])
##					v.master = v.id==master['id']

	import qshot.sql.model as m
	import qshot.sql.helpers as sqh
	if not projectnames:
		projects = sqh.execute("SELECT projectname FROM `Version` GROUP BY projectname")
		# WHERE projectname != 'pelle2' AND projectname != 'solan'
		projects = [pr['projectname'] for pr in projects]
	else:
		projects = projectnames

	for pr in projects: # pr = 'big_buck_bunny'
		shots = m.Shot.find(m.Shot.projectname==pr, joinedload=['versions'])
		y = 0
		for s in shots:
			try:
				doBANG(s)
			except Exception as err:
				print err
				print s
				print

			if y == 100:
				m.Version.commit()
				y = 0
			y += 1
	m.Shot.commit()

def task_set_thumbnail__shot():
##	projects = sqh.execute('''SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
##	FROM Task
##	INNER JOIN Project ON Task.project_id = Project.id
##	WHERE Task.status NOT IN ('fin', 'omt')
##	AND Project.status='Active' OR Project.code IN ('big_buck_bunny','knutsen')
##	GROUP BY Project.name ORDER BY Project.name''')
##	# 	AND Task.link_type='Shot'
	projects = sqh.execute('''SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
	FROM Task
	INNER JOIN Project ON Task.project_id = Project.id
	GROUP BY Project.name ORDER BY Project.name''')
	project_ids = [p['id'] for p in projects]
	#tasks = m.Task.find(m.Task.project_id.in_(project_ids), precommit=False)
	shots = m.Shot.find(m.Shot.project_id.in_(project_ids),
	                    joinedload=['versions', 'tasks'],
	                    precommit=False)
	for shot in shots:
		if not shot.tasks:
			continue
		tasks_by_step = dict((t.step, t) for t in shot.tasks)
		version_by_step = dict((v.step, v) for v in shot.versions if v.master)
		for step, version in version_by_step.items():
			if tasks_by_step.get(step):
				tasks_by_step[step]._thumbnail = version._thumbnail
				print tasks_by_step[step],  version.path_base
			elif shot._thumbnail and step in tasks_by_step:
				tasks_by_step[step]._thumbnail = shot._thumbnail
				print tasks_by_step[step],  version.path_base

	m.Shot.commit()


def task_set_thumbnail__asset():
##	projects = sqh.execute('''SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
##	FROM Task
##	INNER JOIN Project ON Task.project_id = Project.id
##	WHERE Task.status NOT IN ('fin', 'omt')
##	AND Project.status='Active' OR Project.code IN ('big_buck_bunny','knutsen')
##	GROUP BY Project.name ORDER BY Project.name''')
##	# 	AND Task.link_type='Shot'
	projects = sqh.execute('''SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
	FROM Task
	INNER JOIN Project ON Task.project_id = Project.id
	GROUP BY Project.name ORDER BY Project.name''')
	project_ids = [p['id'] for p in projects]
	#tasks = m.Task.find(m.Task.project_id.in_(project_ids), precommit=False)
	assets = m.Asset.find(m.Asset.project_id.in_(project_ids),
	                    joinedload=['tasks'],
	                    precommit=False)
	for ass in assets:
		for t in ass.tasks:
			t._thumbnail = ass._thumbnail

	m.Asset.commit()


##def version_pelle_errors():
##	import qshot.sql.model as m
##	versions = m.Version.find(m.Version.projectname=='pelle2')
##	for v in versions:
##		errors = v.errors
##		errors_new = []
##		for e in errors:
##			v


def note_cleanup():
	#tasks = m.Task.query_include_retired(joinedload=['notes', 'tasks']).all()
	notes = m.Note.query_include_retired(joinedload=['tasks'], precommit=False).filter(m.Note.projectname==None).all()
	shots = m.Shot.query_include_retired(precommit=False).all()
	assets = m.Asset.query_include_retired(precommit=False).all()
	shots = dict((s.id,s) for s in shots)

	for i, note in enumerate(notes):
		print '%i/%i' % (i, len(notes))
		try:
			note.step = note.tasks[0].step
			if note.tasks[0].shot_id:
				task_shot = shots[note.tasks[0].shot_id]
				note.shots.append(task_shot) # expensive!
				note.linked_entity_type = 'Shot'
				note.link_code = task_shot.code
			if not note.project_id:
				note.project_id = note.tasks[0].project_id
			note.projectname
		except Exception as err:
			print err

	notes.commit()

def notes_cleanup2():
	import time
	tm = time.time()
	notes = m.Note.find(joinedload=['tasks','shots','assets'])
	print 'GIGA QUERY', time.time()-tm

	no_entity,no_tasks,no_project = [], [], []
##	no_tasks = m.Note.find(m.Note.id.in_([2934L, 2935L, 2936L, 2937L, 2938L, 2939L,
##	                                      2940L, 2941L, 2942L, 2943L, 2944L, 2945L,
##	                                      2946L, 2947L, 3080L, 3084L, 3085L, 3086L,
##	                                      3087L, 3088L, 3089L, 3090L, 3091L, 3092L]))
##	no_project = m.Note.find(m.Note.id.in_([2934L, 2935L, 2936L, 2937L, 2938L, 2939L,
##	                                      2940L, 2941L, 2942L, 2943L, 2944L, 2945L,
##	                                      2946L, 2947L, 3080L, 3081L, 3082L, 3083L,
##	                                      3084L, 3085L, 3086L, 3087L, 3088L, 3089L,
##	                                      3090L, 3091L, 3092L]))
	no_project = []
	for n in notes:
		if not n.project:
			no_project.append(n)
		if not n.shots and not n.assets:
			no_entity.append(n)
		if not n.tasks:
			no_tasks.append(n)

##	for n in no_entity:
##		print n.subject, n.tasks
	import qshot.entities.note.note_edit_scratch as notescratch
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
		#print n.subject, n.shots, n.assets, n.tasks
		#	notescratch.link_to_task(n)
		if n.assets:
			n.project = n.assets[0].project
		elif n.shots:
			n.project = n.shots[0].project
		elif n.tasks:
			n.project = n.tasks[0].project

	m.Note.commit()


import pprint
def solan_notes_cleanup():
	shots = m.Shot.query_include_retired(joinedload=['tasks'], precommit=False)\
	    .filter(m.Shot.projectname=='solan').all()
	for i, s in enumerate(shots):
		if s.comments_cleanup or s.comments:
			print '\n%i/%i' % (i, len(shots))
		if s.comments_cleanup:
			_do_solan_note('comments_cleanup', s, 'cleanup')
		if s.comments:
			_do_solan_note('comments', s, 'comp')
	m.Note.commit()

def _do_solan_note(f, s, step):
	tasks = dict((t.step, t) for t in s.tasks)
	comment = getattr(s, f)
	args = dict(code='solan/%s/%s'%(s.code, 'cleanup'),
	            author = 'Steven',
	            #subject = comment[:25]+'...',
	            content = comment,
	            shots = [s],
	            link_code = s.code,
	            linked_entity_type = 'Shot',
	            type = 'sticky',
	            step = step,
	            projectname ='solan',
	            project_id = s.project_id,
	            tasks = [tasks.get(step)])

	print pprint.pformat(args)

	note = m.Note(**args)
	m.Note.session.add(note)

def knutsen_descr2note():
	assets = m.Asset.find(m.Asset.projectname=='knutsen', joinedload=['tasks'])
	step = 'design'
	for ent in assets:
		prjcode = ent.project.code
		if ent.description:
			tasks = dict((t.step, t) for t in ent.tasks)
			args = dict(code='%s/%s/%s/screenplayAssets'%(prjcode, ent.code, 'design'),
				        author = 'Jo',
				        subject = 'Screenplay Assets',
				        content = ent.description,
				        assets = [ent],
				        link_code = ent.code,
				        linked_entity_type = 'Asset',
				        type = 'comment',
				        step = step,
				        projectname = prjcode,
				        project_id = ent.project_id,
				        tasks = [tasks.get(step)])
			print args
			note = m.Note(**args)
			m.Note.session.add(note)
	m.Note.commit()



if __name__=='__main__':
	task_set_note_count()
	task_set_thumbnail__shot()
	task_set_thumbnail__asset()

	#knutsen_asset_descr2note()
	#shot_set_thumbnail(['pelle2'])
	#version_cleanup_master(['kongsberg'])
	#version_pelle_errors()
	#version_cleanup_seqid()
	#version_cleanup_master()