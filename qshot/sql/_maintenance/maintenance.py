#!/usr/bin/python
# -*- coding: utf-8-*-
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

"""
from qshot import Path
import datetime
from qshot.api.find import fancyfind
import qshot.reader2 as read
seqs = fancyfind('Sequence', project=['solan2'],
                 joinedload=['shots'])
for seq in seqs.records:
	read.add_master_version_to_shot(seq.shots, 'date',
	                                inject=True, inject_thumbnail=False)
	shot_thumbnails = []
	for s in seq.shots:
		if s.version_latest:
			if s.version_latest['_thumbnail']:
				shot_thumbnails.append(eval(s.version_latest['_thumbnail']))
		if len(shot_thumbnails)<3:
			continue

		thumbdir, thumbfile, sizes = thumbnail.thumbnail_path('Sequence',seq.id,[320])
		#filmstrip_path = (thumbdir+'/'+thumbfile.format('jpg')).replace('//','/')
		filmstrip_path  = Path(thumbdir, thumbfile).parent
		filmstrip_path = '%s/%s_filmstrip_%s.jpg' % (filmstrip_path, seq.code, '%i')
		Path(filmstrip_path).parent.mkdir()

		sourcefiles = [t['thumbnail_path'] % 320 for t in shot_thumbnails]
		strip = filmDEPERACTE#Dstrip.filmstrip_montage('', 320, 180, sourcefiles, filmstrip_path)
		thumb_enty = seq.thumbnail
		thumb_enty['filmstrip_frames'] = len(sourcefiles)
		thumb_enty['filmstrip_gapsize'] = None
		thumb_enty['filmstrip_path'] = filmstrip_path
		del(thumb_enty['filmstrip'],thumb_enty['thumbnail'])
		seq._thumbnail = str(thumb_enty)

		seq.commit()

"""
import time
from qshot import Path, PRINT
import qshot.sql.helpers as sqh
import qshot.sql.model as m
import qshot.sql.events
import qshot.api._base as api
import qshot.api.project as api_project



##SKIP_PROJECTS = SELECT COUNT(projectname), projectname FROM task GROUP BY projectname
SKIP_PROJECTS = ('pelle2 rulletrappen solan knerten_02 knerten_03 big_buck_bunny dmt assetlib_demo '
                 'hakkebakke_pilot solan2_animatic solan2_animatic2 solan2_animatic3 solan2_animatic35 '
                 'pelle2_animatic1 stratos_madcon fjordland_alver coop_bygg_truck kutoppen test_project '
                 'coop_bygg_container kongsberg hunderfossen_felleskjopet hydro_seeds slipphaminn '
                 'jotun matrevolusjon elkjop_2010_jul pombar_2010_watermonster boblemix aukrust_maaneferd'
                 'aukrust_maaneferd atkins_2012_advantage').split(' ')
SKIP_PROJECTS2 = SKIP_PROJECTS + ['solan2','knutsen','kurt','sintel','solan2_animatic2x',
                                  'solan2_animatic4','pelle1','kongsberg_dc','kongsberg_ics',
                                  'kongsberg_uae','solan_temp','goretex_lucywalker',
                                  'assetlib','mayarigs','pelle1_kill','pelle','rulletrappen']
SKIP_PROJECTS3 = SKIP_PROJECTS + SKIP_PROJECTS2
TIMING = {}
SKIP_PROJECTS = []


def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		TIMING[(name, args)] = round(time.time()-tm, 3)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper


def list_to_dict_with_lists(key, data):
	newdict = {}
	for entry in data:
		newdict.setdefault(entry[key], [])
		newdict[entry[key]].append(entry)
	return newdict





def get_projects_with_tasks(projectname='', precommit=True,
                            skip_projects =  SKIP_PROJECTS3,
                            active_projects = False):
	projects_query = '''SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
	FROM Task
	INNER JOIN Project ON Task.project_id = Project.id
	GROUP BY Project.name ORDER BY Project.name'''
	if projectname:
		projects_query = projects_query.replace('GROUP BY',
				                                "WHERE projectname='%s'\n\tGROUP BY"%projectname)
	elif active_projects:
		projects_query = projects_query.replace('GROUP BY',
				                                ("WHERE Project.status='active' "
		                                         "AND Project.code NOT IN ('solan2','knutsen','kongsberg_ics')"
		                                         "\n\tGROUP BY"))
	elif skip_projects:
		projects_query = projects_query.replace('GROUP BY',
				                                "WHERE projectname NOT IN (%s)\n\tGROUP BY" % str(skip_projects)[1:-1])

	projects = sqh.execute(projects_query, scoped_session=precommit)
	project_ids = [p['id'] for p in projects]
	return project_ids



def active_projects(projectname='', precommit=True,
                    skip_projects =  SKIP_PROJECTS3,
                    active_projects = False):
	projects_query = ("SELECT id FROM Project WHERE status='active' "
	                  "AND code NOT IN ('solan2','knutsen')")
	projects = sqh.execute(projects_query, scoped_session=precommit)
	return [p['id'] for p in projects]


@timing
def cleanup_task_users(commit=True, events=False, active_projects=True):
	qshot.sql.events.NO_EVENTS2 = not events
	tm = time.time()

	# get project ids for active projects, or all
	project_ids = get_projects_with_tasks(active_projects=active_projects)
	USERS = m.User.find(precommit=False)
	USERS = dict((usr.shortname.lower(), usr) for usr in USERS)

	tasks = m.Task.find(m.Task.project_id.in_(project_ids),
	                    precommit=False,
	                    joinedload=['users'],
	                    order_by='projectname')
	print 'Found %i tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3))

	changed = []
	errors = []
	for t in tasks:
		if t.users:
			if t.users[0].code == 'Shotgun_Support':
				t.users = []
				t.usernames = ''
			elif t.users[0].code == 'Morten_Pedersen':
				t.usernames = 'morten.p'
			elif t.usernames.lower() != t.users[0].shortname.lower():
				if ',' in t.usernames or '/' in t.usernames:
					t.users	= []
				elif t.usernames:
					if t.usernames.lower() not in USERS:
						print 'UNKNOWN username', t.projectname, t.usernames
						errors.append(t)
					else:
						print 'MISMATCH', t.projectname, t.usernames, USERS.get(t.usernames.lower()).shortname, '- was', t.users
						t
						user_records = USERS.get(t.usernames.lower())
						print ' SET: %s' % user_records
						if user_records:
							t.users = [user_records]
						else:
							t.users = []
						changed.append(t)
				else:
					print 'ERROR', t.projectname,  t, t.users
					errors.append(t)
		elif t.usernames:
			if ',' not in t.usernames and '/' not in t.usernames:
				if 'Day' in t.usernames:
					continue
				try:
					user = USERS.get(t.usernames)
					if user:
						print 'ORPHAN', t.projectname, t, t.usernames, USERS.get(t.usernames).shortname, '- was', t.users
					else:
						print 'ORPHAN', t.projectname, t, t.usernames, 'User record not found'
				except:
					print 'ORPHAN', t, t.usernames, USERS.get(t.usernames, 'NADA'), '- was', t.users


			user_records = USERS.get(t.usernames.lower())
			if user_records and t.users != [user_records]:
				t.users = [user_records]
				t.usernames = user_records.shortname
				changed.append(t)
			elif t.users != []:
				t.users = []
				changed.append(t)

	if changed:
		print '%i changes' % len(changed)
		if commit:
			_commit()
	else:
		print 'No Changes'

	qshot.sql.events.NO_EVENTS2 = False

# 3.0
@timing
def cleanup_projectname(events=False, commit=True, active_projects=True):
	qshot.sql.events.NO_EVENTS2 = not events
	project_ids = get_projects_with_tasks(active_projects=active_projects)

	for table in m._PROJECTABLE:
		changed = 0
		entities = table.find(table.project_id.in_(project_ids))
		print 'cleanup_projectname', table.__tablename__, sorted(set([e.projectname for e in entities])), len(entities)
		#__debug = list_to_dict_with_lists('projectname', entities)

		for e in entities:
			if e.project:
				if e.projectname != e.project.code:
					changed += 1
					print e.__repr__(), e.projectname, e.project.code
					#prinxt e
					e.projectname = e.project.code
			elif e.projectname:
				e
		if changed and commit:
			m.Project.commit()

	qshot.sql.events.NO_EVENTS2 = False



@timing
def task_set_note_count(tasks=None, prnt=True, commit=True, events=False,
                        precommit=True, active_projects=True):
	qshot.sql.events.NO_EVENTS2 = not events

	# when user sets note step, tasks are passed. When running maintenance,
	# fetch all tasks for active projects
	if not tasks:
		project_ids = get_projects_with_tasks(active_projects=active_projects)
		tasks = m.Task.find(m.Task.project_id.in_(project_ids),
				            joinedload=['notes'],
				            precommit=False)
		print 'task_set_note_count: Checking %i tasks on %i projects' \
		      % (len(tasks), len(project_ids))

	tm = TM = time.time()
	changed = []
	for t in tasks:
		if not t.notes:
			if t._note_count is not None:
				t._note_count = None
				changed.append(t)
			continue

		closed_notes = [n for n in t.notes if n.closed]
		open_notes = [n for n in t.notes if not n.closed]
		count = {
			'closed': len(closed_notes),
			'open': len(open_notes),
			'open_todo': len([n for n in open_notes if n.type=='todo']),
			'open_sticky': len([n for n in open_notes if n.type=='sticky']),
			'open_comment': len([n for n in open_notes if n.type=='comment'])}

		if t.note_count:
			if all([count[k]==t.note_count[k]\
					for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]):
				continue
##		 [(count[k], t.note_count[k]) for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]

		t._note_count = str(count)
		print repr(t), t._note_count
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
		_commit()

		if prnt:
			print 'Comitted in %i seconds' % (time.time()-TM)

	qshot.sql.events.NO_EVENTS2 = False


@timing
def task_set_thumbnail_asset(projectname='', commit=True,
                             events=False, active_projects=True):
	qshot.sql.events.NO_EVENTS2 = not events
	project_ids = get_projects_with_tasks(projectname,
	                                      active_projects=active_projects)

	assets = m.Asset.find(m.Asset.project_id.in_(project_ids),
	                      joinedload=['tasks'])

	changed = []
	for ass in assets:
		for t in ass.tasks:
			if t._thumbnail != ass._thumbnail:
				t._thumbnail = ass._thumbnail
				changed.append(t)

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False


@timing
def task_set_thumbnail_shot(projectname='', commit=True, events=False,
                            active_projects=True):
	qshot.sql.events.NO_EVENTS2 = not events
	project_ids = get_projects_with_tasks(projectname,
	                                      active_projects=active_projects)

	#
	shots = m.Shot.find(m.Shot.project_id.in_(project_ids),
		                joinedload=['versions', 'tasks'],
		                precommit=False)

	changed = []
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
					changed.append(task)
			elif shot._thumbnail:
				if task._thumbnail != shot._thumbnail:
					task._thumbnail = shot._thumbnail
					changed.append(task)
			else:
				PRINT(u'NO THUMBNAIL on %s' % task.__repr__(),
				      error_text='NO THUMBNAIL on task %s' % task.id),

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False


@timing
def note_set_thumbnail(notes=None, projectname='', commit=True,
                       events=False, active_projects=True):
	qshot.sql.events.NO_EVENTS2 = not events

	if notes:
		if not isinstance(notes, (list, tuple)):
			notes = [notes]
		notes = api.resolve('Note', notes, precommit=False)
	else:
		project_ids = get_projects_with_tasks(active_projects=active_projects)
		notes = m.Note.find(m.Note.project_id.in_(project_ids),
		                    joinedload=['tasks','assets','shots'],
		                    precommit=False)
	att = []
	for n in notes:
		n.set_thumbnail()

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False

@timing
def __cleanup_files(projectname, commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events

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
	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False


@timing
def note_set_links(commit=True, events=False, active_projects=True):
	qshot.sql.events.NO_EVENTS2 = not events

	import qshot.entities.note.note_edit_scratch as notescratch
	tm = time.time()
	project_ids = get_projects_with_tasks(active_projects=active_projects)

	notes = m.Note.find(m.Note.type != 'bug',
	                    m.Note.project_id.in_(project_ids),
	                    joinedload=['tasks','shots','assets'])
	print 'note_set_links GIGA QUERY', time.time()-tm

	# find notes that are missing links
	no_entity,no_tasks,no_project = [], [], []
	for n in notes:
		if not n.project:
			no_project.append(n)
		if not n.shots and not n.assets:
			no_entity.append(n)
		if not n.tasks:
			no_tasks.append(n)

	for n in no_entity:
		# if no entity link, use task's entity if note is linked to task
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

		if n.step:
			print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
			if n.shots or n.assets:
				_link_note_to_task(link_type, n)
		else:
			PRINT('Not linked to task %s %s %s %s' % (n.link_code, n.step, n.projectname, n),
				print 'Not linked to task',n
			      error_text='Not linked to task %s' % n.id)

	for n in no_project:
		#prinxt n.subject, n.shots, n.assets, n.tasks
		#	notescratch._link_note_to_task(n)
		if n.assets:
			n.project = n.assets[0].project
		elif n.shots:
			n.project = n.shots[0].project
		elif n.tasks:
			n.project = n.tasks[0].project

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False



@timing
def _link_note_to_task(linked_type, note): # move to api?
	"""Used by note_set_links"""
	if linked_type=='Task':
		return
	elif linked_type=='Shot':
		linked_entitities = [x.id for x in note.shots]
	elif linked_type=='Asset':
		linked_entitities = [x.id for x in note.assets]


	if not note.step and linked_type != 'Task':
		note.tasks = []
	else:
		link_attr = getattr(m.Task, '%s_id'%linked_type.lower())
		tasks = m.Task.find(m.Task.link_type==linked_type,
				            link_attr.in_(linked_entitities),
				            m.Task.step==note.step)
		if not tasks:
			print 'WARNING: No tasks exist for parent entity'
		else:
			note.tasks = tasks
	print note.tasks

@timing
def update_sequence_summaries(commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	project_ids = active_projects()
	#project_ids = api_project.ProjectCache.get_active_projects()

	seqs = m.Sequence.find(m.Sequence.project_id.in_(project_ids),
	                       joinedload=['shots'])
	for seq in seqs:
		#shots = m.Shot.find(m.Shot.sequence==seq)
		has_frames = True
		framecount = 0
		for s in seq.shots:
			if s.seqname != seq.code:
				print 'seqname mismatch', s.seqname, seq.code
			if s.cut_duration:
				framecount += s.cut_duration
			else:
				has_frames = False
		if has_frames:
			if seq.cut_duration != framecount:
				print 'Change frame_count on %s/%s from %s to %s' \
					  % (seq.projectname, seq.code, seq.cut_duration, framecount)
				seq.cut_duration = framecount
				seq.seconds = str(int(framecount/24))
		else:
			seq.cut_duration = 0
			seq.seconds = ''

		shot_count = len(seq.shots)
		if seq.shot_count != shot_count:
			print 'Change shot_count on %s/%s from %s to %s' \
				  % (seq.projectname, seq.code, seq.shot_count, shot_count)
			seq.shot_count = len(seq.shots)
		#print seq, seq.shot_count, seq.frame_count

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False


@timing
def shot_set_thumbnail_from_version(projectnames=None, commit=False, events=False):
	qshot.sql.events.NO_EVENTS2 = not events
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
				_commit()
				y = 0
			y += 1
	_commit()
	qshot.sql.events.NO_EVENTS2 = False

##@timing
##def __solan_puppet_count():
##	print 'solan_puppet_count'
##	all_shots = sqh.execute('SELECT id FROM Shot where project_id=409 and retired=0')
##	all_shots = [x['id'] for x in all_shots]
##	puppet_count = sqh.execute(
##		"""SELECT Shot.id AS shot_id, COUNT(Asset_1.id) AS puppet_count
##	       FROM Shot
##	       LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
##	                        JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
##	       WHERE Shot.project_id = 409
##	         AND Shot.retired = 0
##	         AND Asset_1.retired = 0
##	         AND Asset_1.type = 'char'
##	       GROUP BY Shot.id""")
##	shots_w_puppets = {}
##	for i, pupp in enumerate(puppet_count):
##		#print ('%i of %i: Shot %i > %i'%((i+1), len(puppet_count),
##		#                                 pupp['shot_id'],pupp['puppet_count']))
##		shots_w_puppets[pupp['shot_id']] = \
##			('UPDATE Shot SET sm_puppet_count={puppet_count} '
##			 'WHERE id={shot_id}').format(**pupp)
##
##	no_pupp_for_you = []
##	for shot_id in all_shots:
##		if shot_id not in shots_w_puppets:
##			no_pupp_for_you.append('UPDATE Shot SET sm_puppet_count=0 '
##						           'WHERE id=%i' % shot_id)
##
##	print sqh.execute(';\n'.join(shots_w_puppets.values()))
##	print sqh.execute(';\n'.join(no_pupp_for_you))
##	print 'done puppy'

@timing
def sm_set_animator_dop():
	qshot.LoggedInUser.set_user('qshot-sm_set_animator-'+qshot.__version__)

##	USERS = m.User.find(precommit=False)
##	USERS = dict((usr.shortname.lower(), usr) for usr in USERS)

	import qshot.api.find as api_find
	LINKED = {'Task': {'conditions': [
	                         {'conditions': [
	                             ['status', 'is', ['apr', 'ip', 'fin', 'hld', 'rdy']],
	                             ['step', 'is', 'shoot'],
	                             ['projectname', 'is', u'hakkebakke'],
	                             ['link_type', 'is', 'Shot']],
	                          'operator': 'and'}],
	                   'operator': 'all'}}
	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],

	shots = api_find.find('Shot', linked=LINKED, joinedload=['takes','tasks'])


	changes = []
	for shot in shots['records']:
		take_dates = []
		takes = api_find.find('Take', ['shots>Shot.id', 'is', [shot.id]])

		animtakes = [t for t in takes['records'] if t.layer=='anim1']
		if not animtakes:
			# no anim1 layer; try anim2
			animtakes = [t for t in takes['records'] if t.layer=='anim2']
			if not animtakes:
				# no anim2 either; just use whatever layer can be found
				animtakes = [t for t in takes['records'] if t.animator]
		if animtakes:
			shoot_task = [t for t in shot.tasks if t.step=='shoot']
			shot.sched_anim = animtakes[0].animator
			shot.sched_dop  = animtakes[0].lighting_camera
			if shoot_task:
##				shoot_task[0].users = [x for x in (USERS.get(animtakes[0].animator),
				usernames = '%s, %s' % (animtakes[0].animator,
				                        animtakes[0].lighting_camera)
				if shoot_task[0].usernames != usernames:
					shoot_task[0].usernames = usernames
					print shoot_task[0], shoot_task[0].usernames
	_commit()


# q019.0_s003.0
# q2 s16 TAKES NOT SHOWING
# q010.0_s001.6 gonna have newer denoise, wriong payback
# ORPHAN: q011.0_s009.0_anim1_t2
##def solan_set_master():
##	return

# version_set_shotseqname
##def version_set_shotseqname(projectname):
##	shots = m.Shot.find(joinedload=['versions'])
##	for s in shots:
##		for v in s.versions:
##			print "UPDATE Version set seqname='%s', shotname='%s' where id=%i;" % (s.seqname, s.code, v.id)
##			v.shotname = s.code
##			v.seqname = s.seqname
##	m.Shot.commit()
##
##if __name__=='__main__':
##	version_set_shotseqname('hakkebakke')


##	versions = m.Version.query().filter(m.Version.projectname=='solan2',
##	                          m.Version.layer!='anim1',
##	                          m.Version.master==True,
##	                          m.Version.step!='animatic').order_by(m.Version.code)
##	for v in versions.all():
##		if v.master:
##			if v.comment in ('main','master'):
##				print 'master',v.code, v.step, v.layer
##			elif v.master:
##				print v.code, v.step, v.layer
##				v.master = False
##	_commit()

# check_cut_duration
##def check_cut_duration():
##	shots = m.Shot.find(m.Shot.projectname=='odd')
##	for s in shots:
##		if s.cut_duration != s.cut_out - s.cut_in + 1\
##		   and (s.cut_out, s.cut_in) != (0,0):
##			s
##
##if __name__=='__main__':
##	check_cut_duration()

def _commit():
	m.Project.commit()



if __name__=='__main__':
	qshot.LoggedInUser.set_user('qclean(solan_set_master)'+qshot.__version__)
	set_solan_animator_dop()
	#while 1:
	#	note_set_links()
	#set_solan_animator_dop()
##	#solan_klalal()
##	#solan_puppet_count()
##	task_set_thumbnail_asset()
##	task_set_thumbnail_shot()#['rulletrappen', 'solan2', 'hakkebakke_pilot']
##	note_set_thumbnail()
##	cleanup_task_users()
##	cleanup_projectname()
##	task_set_note_count()
##	for prj in ('solan2', 'knutsen'): #, 'solan2_animatic3',   'pelle2', 'solan', 'big_buck_bunny', 'knerten2', 'knerten3'
##		update_sequence_summaries(prj)

##	note_set_links()
##	cleanup_files('knutsen')
##	cleanup_files('rulletrappen')
##
##	print '-'*80
##	for k, v in TIMING.items():
##		print v, k
##	print '-'*80
##	#raw_input('Done')
##
