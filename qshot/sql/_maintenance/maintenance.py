#!/usr/bin/python
# -*- coding: utf-8-*-
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
"""
UPDATE Activity SET `group`='tripletex' WHERE CODE LIKE 'tripletex%';
UPDATE Activity SET `group`='set_solan_main_takes' WHERE CODE LIKE 'set_solan_main_takes%';
UPDATE Activity SET `group`='purge_version' WHERE CODE LIKE 'purged_version%';
UPDATE Activity SET `group`='quicktime' WHERE CODE LIKE 'quicktime_%';
UPDATE Activity SET `group`='update_sequence_tasks' WHERE CODE LIKE 'update_sequence_tasks%';
UPDATE Activity SET `group`='update_bid_days' WHERE CODE LIKE 'update_bid_days_%';
UPDATE Activity SET `group`='purge_version' WHERE CODE LIKE 'version_already_purged%';
UPDATE Activity SET `text`='' WHERE `text` IS NULL;
UPDATE Activity SET `description`='' WHERE `description` IS NULL;
SELECT COUNT(`group`), `group` FROM Activity GROUP BY `group`


SELECT *  FROM EventLog WHERE attribute_name='_thumbnail';
DELETE FROM EventLog WHERE attribute_name='_metadata';
DELETE FROM EventLog WHERE attribute_name='projectname';
DELETE FROM EventLog WHERE attribute_name='_path_meta';
DELETE FROM EventLog WHERE entity_type='Version' AND attribute_name IN ('size','age_difference','_filetypes');



"""



##from qshot import Path
##import datetime
##import qshot.api as api
##import qshot.reader2 as read
##seqs = fancyfind('Sequence', project=['solan2'],
##                 joinedload=['shots'])
##for seq in seqs.records:
##	read.add_master_version_to_shot(seq.shots, 'date',
##	                                inject=True, inject_thumbnail=False)
##	shot_thumbnails = []
##	for s in seq.shots:
##		if s.version_latest:
##			if s.version_latest['_thumbnail']:
##				shot_thumbnails.append(eval(s.version_latest['_thumbnail']))
##		if len(shot_thumbnails)<3:
##			continue
##
##		thumbdir, thumbfile, sizes = thumbnail.thumbnail_path('Sequence',seq.id,[320])
##		#filmstrip_path = (thumbdir+'/'+thumbfile.format('jpg')).replace('//','/')
##		filmstrip_path  = Path(thumbdir, thumbfile).parent
##		filmstrip_path = '%s/%s_filmstrip_%s.jpg' % (filmstrip_path, seq.code, '%i')
##		Path(filmstrip_path).parent.mkdir()
##
##		sourcefiles = [t['thumbnail_path'] % 320 for t in shot_thumbnails]
##		strip = filmDEPERACTE#Dstrip.filmstrip_montage('', 320, 180, sourcefiles, filmstrip_path)
##		thumb_enty = seq.thumbnail
##		thumb_enty['filmstrip_frames'] = len(sourcefiles)
##		thumb_enty['filmstrip_gapsize'] = None
##		thumb_enty['filmstrip_path'] = filmstrip_path
##		del(thumb_enty['filmstrip'],thumb_enty['thumbnail'])
##		seq._thumbnail = str(thumb_enty)
##
##		seq.commit()

import time
import datetime
from qshot import Path
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot.sql.events

##SKIP_PROJECTS = SELECT COUNT(projectname), projectname FROM task GROUP BY projectname
SKIP_PROJECTS = ('knutsen solan2 pelle2 rulletrappen solan knerten_02 knerten_03 '
                 'amnesty_international aukrust_maaneferd idun_mindre_sukker '
                 'kongsberg_ics kongsberg_kda kongsberg_uae solan2_animatic4 solan_temp '
                 'big_buck_bunny dmt assetlib_demo hakkebakke_purgatory '
                 'hakkebakke_pilot solan2_animatic solan2_animatic2 solan2_animatic3 solan2_animatic35 '
                 'pelle2_animatic1 stratos_madcon fjordland_alver coop_bygg_truck kutoppen test_project '
                 'coop_bygg_container kongsberg hunderfossen_felleskjopet hydro_seeds slipphaminn '
                 'jotun matrevolusjon elkjop_2010_jul pombar_2010_watermonster boblemix aukrust_maaneferd'
                 'aukrust_maaneferd atkins_2012_advantage pelle1_kill ').split(' ')

_SKIP_PROJECTS2 = ''.join(["'%s',"%x for x in SKIP_PROJECTS])[:-1]

SKIP_PROJECT_IDS = [e['id'] for e in db.execute('SELECT id FROM project WHERE code IN (%s)' % _SKIP_PROJECTS2)]
_TIMING = {}

def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		_TIMING[(name, args)] = round(time.time()-tm, 3)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper

@timing
def cleanup_task_users(commit=True, events=False, print_=False):
	qshot.sql.events.NO_EVENTS2 = not events
	tm = time.time()
	tasks = m.Task.find(m._not(m.Task.projectname.in_(SKIP_PROJECTS)),
	                     #m.Task.usernames != None,
	                     #m.Task.usernames != '',
	                    joinedload=['users'])
	print 'Found %i tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3))
	users = m.User.find(precommit=False)
	users = dict((usr.shortname.lower(), usr) for usr in users)

	def prent(x):
		if print_:
			print x

	changed = []
	errors = []
	for i, t in enumerate(tasks):
		if t.usernames and ',' in t.usernames:
			continue
		if t.users: # if t.usernames.lower()=='ola.haldor'
			if t.usernames != t.users[0].shortname:
				if t.usernames.lower() == t.users[0].shortname.lower():
					t.usernames = t.users[0].shortname # (u'ola.haldor', u'Ola.Haldor')
				elif t.usernames:
					if t.usernames.lower() not in users:
						prent('UNKNOWN username: %s %s' % (t.projectname, t.usernames))
						errors.append(t)
					else:
						if t.usernames.lower() != t.users[0].shortname.lower():
							prent('MISMATCH: %s %s %s - was %s'\
								  % (t.projectname, t.usernames, users.get(t.usernames).shortname, t.users))
						user_records = users.get(t.usernames)
						if user_records and t.users != [user_records]:
							t.users = [user_records]
						elif t.users != []:
							t.users = []
						changed.append(t)
				else:
					prent('ERROR: %s %s %s' % (t.projectname,  t, t.users))
					errors.append(t)
		elif t.usernames:
			if 'Day' in t.usernames or t.step=='shoot':
				continue
			user = users.get(t.usernames.lower())

			if user:
				qshot.PRINT("FIX %s/%s - usernames:'%s' user:%s - was %s"
			                % (t.projectname, t, t.usernames, user, t.users))
			else:
				qshot.PRINT("SKIP %s/%s - usrnames:'%s' - User record not found"
			                % (t.projectname, t, t.usernames))

##					print 'SKIP', t.projectname, t, (u"'%s'" % t.usernames), 'User record not found'
##			#except:
##			#	print 'FIX', t, (u"'%s'" % t.usernames), user, '- was', t.users

			if user and t.users != [user]:
				t.users = [user]
			elif not user and t.users != []:
				t.users = []
			changed.append(t)

	if changed:
		print '%i changes' % len(changed)
		if commit:
			_commit()
	else:
		print 'No Changes'

	qshot.sql.events.NO_EVENTS2 = False


@timing
def cleanup_projectname(events=False, commit=True):
	commit = False
	def clean(table):
		changed = 0
		if table.__tablename__ == 'media':
			return
		result = api.find(table.__tablename__,
		                  table.projectname == None,
		                  m._not(table.project_id.in_(SKIP_PROJECT_IDS)))
		entities = result.execute()
		#entities = table.find(m._not(table.projectname.in_(SKIP_PROJECTS)))
		#print 'cleanup_projectname', table.__tablename__, len(entities)
		#print ','.join(sorted(set([e['projectname'] for e in entities])))
		print
		CHANGED = []
		for e in entities:
			if e['project']:
				if e['projectname'] != e['project']['code']:
					print "%s('%s', %s) - '%s'/'%s'" \
					      % (e['entity_type'], e['code'][:20], e['id'],
					         e['projectname'], e['project']['code'])
					CHANGED.append([e['entity_type'], e['project']['code'], e['id']])

		if CHANGED:
			print '-' * 80
			statements = []
			for entity_type, projectname, id in CHANGED:
				statements.append("UPDATE %s SET projectname='%s' WHERE id=%i" \
				                  % (entity_type, projectname, id))
			print '\n'.join(statements)
			if commit:
				db.execute('\n'.join(statements))

	for table in m._PROJECTABLE:
		clean(table)



@timing
def task_set_note_count(tasks=None, prnt=True, commit=True, events=False, precommit=True):
	qshot.sql.events.NO_EVENTS2 = not events
	# when user sets note step, tasks are passed. When running maintenance,
	# fetch all tasks for active projects
	if not tasks:
		projects_query, projects, project_ids = \
		    project_tasks_query('', precommit=precommit)
		tasks = m.Task.find(m.Task.project_id.in_(project_ids),
			                joinedload=['notes'],
			                precommit=False)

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


def project_tasks_query(projectname, precommit=True):
	projects_query = ('SELECT Project.project_type, Project.name, Project.code, Project.id,'
	                  '\nCOUNT(Task.id) AS task_count, Project.status'
	                  '\nFROM Task'
	                  '\nINNER JOIN Project ON Task.project_id = Project.id'
	                  '\nGROUP BY Project.name ORDER BY Project.name')
	if projectname:
		projects_query = projects_query.replace('GROUP BY',
		                        "WHERE projectname='%s'\n\tGROUP BY"%projectname)
	else:
		projects_query = projects_query.replace('GROUP BY',
		                        "WHERE projectname NOT IN (%s)\n\tGROUP BY" % str(SKIP_PROJECTS)[1:-1])

	projects = db.execute(projects_query, scoped_session=precommit)
	project_ids = [p['id'] for p in projects]
	return projects_query, projects, project_ids


def get_projects(projectname='', skip_projects=None):
	if projectname:
		projects = m.Project.find(m.Project.code==projectname)
	elif skip_projects:
		projects = m.Project.find(m.Project.status == 'Active',
		                          m.Project.code.notin_(skip_projects))
	else:
		projects = m.Project.find(m.Project.status == 'Active') #uc
	return projects # [p.code for p in projects]

####

@timing
def task_set_thumbnail_asset(projectname='', commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	projects_query, projects, project_ids = project_tasks_query(projectname)

	#tasks = m.Task.find(m.Task.project_id.in_(project_ids), precommit=False)
	assets = m.Asset.find(m.Asset.project_id.in_(project_ids),
	                      #m.Asset.projectname!='knutsen',
	                      #m.Asset.code == 'fish_box',
	                      joinedload=['tasks'],
	                      precommit=False)
	for ass in assets:
		for t in ass.tasks:
			#print 	t.projectname, t
			if t._thumbnail != ass._thumbnail:
				t._thumbnail = ass._thumbnail
				try:
					print t, ass, ass.thumbnail['thumbnail_path']
				except:
					print t.id

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False


# HEAVY!
def task_set_thumbnail_shot(projectname = '',
                            skip_projects = None,
                            declarative = False,
                            execute_raw_sql = True,
                            commit = True,
                            events = None,
                            printt = False,
                            return_records = False):
##	qshot.sql.events.NO_EVENTS2 = not events
	# old style: only gets projects that have tasks
##	projects_query, projects, project_ids = project_tasks_query(projectname)

	# new style, just get specified or active minus skip_projects
	project_ids = [x.id for x in get_projects(projectname, skip_projects)]

	shots = api.find('Shot', project_id=project_ids)
	shots.tasks
	shots.versions
##	print 'QUERY 2:\n%s\n\n' % sqh.format_query(query_shot)
	#shots = query_shot.execute()

##	query_tasks = api.find('Task',
##	                       m.Task.shot_id != None,
##	                       project_id=project_ids)
##	tasks = query_tasks.execute()
##
##	query_versions = api.find('Version',
##	                                    m.Version.shot_id != None,
##	                                    project_id=project_ids)
##	versions = query_versions.execute()
##	shots_by_id = dict((s['id'],s) for s in shots)
##
##	for s in shots:
##		s['tasks'] = []
##		s['versions'] = []
##	for t in tasks:
##		t['shot'] = shots_by_id.get(t['shot_id'], [])
##		if t['shot']:
##			t['shot']['tasks'].append(t)
##
##	for v in versions:
##		v['shot'] = shots_by_id.get(v['shot_id'], [])
##		if v['shot']:
##			v['shot']['versions'].append(v)

	# --------------------------------------------------------------------------

	def eval_thumbstr(text):
		if text:
			try:
				thumb = eval(text)
			except:
				return {}
			for k, v in thumb.items():
				if isinstance(v, Path):
					v = str(v.normpath())
			return thumb
##				version_thumb = eval_thumbstr(version_by_step[step]['_thumbnail'])
##				if task_thumb and version_thumb:
##					for k in task_thumb.keys():
##						if task_thumb[k] != version_thumb[k]:
##							print 'mismatch',task['code'], k

	CHANGES = []
	NO_THUMBNAILS = []

	for shot in shots:
		if not shot['tasks']:
			continue
		tasks_by_step = dict(((t['id'],t['step']), t) for t in shot._tasks)
		version_by_step = dict((v['step'], v) for v in shot._versions if v['master'])

		for (task_id, step), task in tasks_by_step.items():
			if step=='block' and 'block' not in version_by_step\
			   or step=='setup' and 'setup' not in version_by_step\
			   or step=='layout' and 'layout' not in version_by_step:
				step = 'anim'
			if step=='vfx' and 'vfx' not in version_by_step:
				step = 'light'

			task_thumb = eval_thumbstr(task['_thumbnail'])

			if step in version_by_step:
				version_thumb = eval_thumbstr(version_by_step[step]['_thumbnail'])


				if not (task_thumb and version_thumb)\
				   or  task_thumb.get('thumbnail_created_at') != version_thumb.get('thumbnail_created_at'):
					CHANGES.append({'id': task['id'],
					                '__code': task['code'],
					                '__projectname': task['projectname'],
##					                '__hello': 'a',
##					                '__record': task,
##					                '_thumbnail_old': task['_thumbnail'],
					                '_thumbnail': str(version_thumb)})
					if printt:
						print 'Set version thumbnail on', api.repr_(task)

##			elif SHOT_HAS_THUMBNAIL and shot['_thumbnail']:
##				shot_thumb = eval_thumbstr(shot['_thumbnail'])
##
##				if task_thumb and shot_thumb:
##					for k in task_thumb.keys():
##						if task_thumb[k] != shot_thumb[k]:
##							print 'mismatch',task['code'], k
##
##				if task_thumb != shot_thumb:
##					CHANGES.append({'id': task['id'],
##					                '__code': task['code'],
##					                '__projectname': task['projectname'],
##					                #'__record': task,
##					                #'__hello': 'b',
##					                #'_thumbnail_old': task['_thumbnail'],
##					                '_thumbnail': shot['_thumbnail']})
##					print '%s\n%s\n' % (task['_thumbnail'],shot['_thumbnail'])
##					if printt:
##						print 'Set shot thumbnail on', api_find.repr_(task)
			elif printt:
				print 'NO THUMBNAIL', api.repr_(task)
				NO_THUMBNAILS.append(task.id)
	print 'LEN CHANGES 2',len(CHANGES)

##	from qshot import Path
##	import pprint
##	f = Path(__file__).parent / 'task_set_thumbnail_shot.py'
##	f.write(pprint.pformat(CHANGES))

	if CHANGES and (declarative or commit or execute_raw_sql):
		update('Task', CHANGES,
		       declarative = declarative,
		       execute_raw_sql = execute_raw_sql,
		       events = False,
		       return_records = return_records,
		       commit = True)

	return CHANGES



@timing
def note_set_thumbnail(notes=None,
                       projectname='',
                       skip_projects=None,
                       commit=True,
                       events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	if isinstance(projectname, bool):
		raise TypeError('bool')

##	#Note.attachment != None, Note.attachment != '',
	if notes:
		if not isinstance(notes, (list, tuple)):
			notes = [notes]
		notes = api.resolve('Note', notes, precommit=False)
	else:
		project_ids = [x.id for x in get_projects(projectname, skip_projects)]
		notes = api.find('Note',
		                 #m.Note.projectname=='big_buck_bunny',
		                 m.Note.project_id.in_(project_ids),
		                 joinedload=['tasks','assets','shots'])
	tm = time.time()
	tm
	note_records = notes.records
	print 'note_set_thumbnail', round(time.time()-tm, 3)
	#return
	att = []
	for n in note_records:
		n.set_thumbnail()

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False

@timing
def cleanup_files(projectname, commit=True, events=False):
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
def note_set_links(projectname='', skip_projects=None,
                   commit=True, events=False, print_=False):
	qshot.sql.events.NO_EVENTS2 = not events
##	event_id = db.execute('SELECT id FROM `eventlog` ORDER BY id DESC LIMIT 1',
##	                       as_dict=False)
##	event_id = event_id.fetchone()[0]

	import qshot.entities.note.note_edit_scratch as notescratch
	tm = time.time()
	projects = get_projects(projectname, skip_projects)

	notes = m.Note.find(
	    m.Note.type != 'bug',
	    m.Note.project_id.in_([p.id for p in projects]),
	    joinedload=['tasks','shots','assets'])

	if projectname:
		print 'GIGA QUERY - %i notes, %s sec - projects: %s' \
		      % (len(notes), round(time.time()-tm, 3),
		         ' '.join([p.code for p in projects]))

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
			# todo: check if task is already linked
			# assumes one task per step
			if print_:
				print link_type, n.step, 'shots:', n.shots, 'assets:', n.assets
			if n.shots or n.assets:
				_link_note_to_task(link_type, n, print_=print_)
		elif print_:
			try:
				print 'Not linked to task',n
			except:
				print 'Not linked to task',n.id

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



def _link_note_to_task(linked_type, note, print_=True): # move to api?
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
		# this fires an absolutely horrible shitload of queries when running maintenance
		link_attr = getattr(m.Task, '%s_id'%linked_type.lower())
		tasks = m.Task.find(m.Task.link_type==linked_type,
	                        link_attr.in_(linked_entitities),
	                        m.Task.step==note.step)
		if not tasks:
			if print_:
				print 'WARNING: No tasks exist for parent entity'
		else:
			note.tasks = tasks


##if __name__=='__main__':
##	PROJECTS = db.execute(('SELECT projectname FROM Asset '
##	    'WHERE path_root IS NOT NULL GROUP BY projectname ORDER BY projectname'))
##	for prj in PROJECTS:
##		cleanup_files(prj['projectname'])
@timing
def update_sequence_summaries(projectname, commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events

	seqs = m.Sequence.find(m.Sequence.projectname==projectname, joinedload=['shots'])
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
	if not projectnames:
		projects = db.execute("SELECT projectname FROM `Version` GROUP BY projectname")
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

@timing
def solan_puppet_count():
	print 'solan_puppet_count'
	all_shots = db.execute('SELECT id FROM Shot where project_id=409 and retired=0')
	all_shots = [x['id'] for x in all_shots]
	puppet_count = db.execute(
	    """SELECT Shot.id AS shot_id, COUNT(Asset_1.id) AS puppet_count
	       FROM Shot
	       LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
	                        JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
	       WHERE Shot.project_id = 409
	         AND Shot.retired = 0
	         AND Asset_1.retired = 0
	         AND Asset_1.type = 'char'
	       GROUP BY Shot.id""")
	shots_w_puppets = {}
	for i, pupp in enumerate(puppet_count):
		#print ('%i of %i: Shot %i > %i'%((i+1), len(puppet_count),
		#                                 pupp['shot_id'],pupp['puppet_count']))
		shots_w_puppets[pupp['shot_id']] = \
		    ('UPDATE Shot SET sm_puppet_count={puppet_count} '
		     'WHERE id={shot_id}').format(**pupp)

	no_pupp_for_you = []
	for shot_id in all_shots:
		if shot_id not in shots_w_puppets:
			no_pupp_for_you.append('UPDATE Shot SET sm_puppet_count=0 '
			                       'WHERE id=%i' % shot_id)

	print db.execute(';\n'.join(shots_w_puppets.values()))
	print db.execute(';\n'.join(no_pupp_for_you))


def set_solan_animator_dop(print_=False): # test/refactor api on this!
	qshot.api.RETURN_TYPE = 2
	qshot.LoggedInUser.set_user('qshot-sm_set_animator-'+qshot.__version__)

	import qshot.api as api
	LINKED = {'Task': {'conditions': [{'conditions': [
		                                     ['status', 'is', ['apr', 'ip', 'fin', 'hld', 'rdy']],
		                                     ['step', 'is', 'shoot'],
		                                     ['projectname', 'is', u'solan2'],
		                                     ['link_type', 'is', 'Shot']],
		                      'operator': 'and'}],
		      'operator': 'all'}}
	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],

	shots = api.find('Shot',
	                 linked=LINKED,
	                 #seqname='q002.0',
	                 goddamn_linked_task_cocksucker=True)
	if shots._raw is not None:
		raise Exception('Already executed')
	tm = time.time()
	shots.execute()
	print '\nSHOT EXECUTE', round(time.time()-tm, 3)

	import qshot.api.entitylist
	isinstance(shots, qshot.api.entitylist.ShotList)
	shot_records = shots
	tm = time.time()
	shots.fetch_takes()
	print 'FETCH TAKES', round(time.time()-tm, 3)
	tm = time.time()
	shots.fetch_tasks()
	print 'FETCH TASKS', round(time.time()-tm, 3)

	UPDATES_SHOT,UPDATES_TASK = [],[]
	for shot in shot_records:
		take_dates = []
		##		shot_id = shot.id
		##		takes = api.find('Take',
		##		                           ['shots>Shot.id', 'is', [shot_id]],
		##		                           precommit=False) # precommit no good
		##		takes = takes.execute(True)
		##		assert len(takes) == len(shot.takes)
		##		continue

		animtakes = [t for t in shot.takes if t['layer']=='anim1']
		if not animtakes:
			animtakes = [t for t in shot.takes if t['layer']=='anim2']
			if not animtakes:
				animtakes = [t for t in shot.takes if t['animator']]
		if animtakes:
			# this fires a cocksucking query for tasks on every goddamn shot
			shoot_task = [t for t in shot.tasks if t['step']=='shoot']

			if shot.sched_anim != animtakes[0]['animator']:
				UPDATES_SHOT.append({'entity_type': 'Shot',
				                     '__code': shot.code,
				                     'id': shot.id,
				                     'sched_anim': animtakes[0]['animator']})
			if shot.sched_dop != animtakes[0]['lighting_camera']:
				UPDATES_SHOT.append({'entity_type': 'Shot',
				                     'id': shot.id,
				                     '__code': shot.code,
				                     'sched_dop': animtakes[0]['lighting_camera']})
			if shoot_task:
				usernames = '%s, %s' % (animtakes[0]['animator'],
				                        animtakes[0]['lighting_camera'])
				if usernames != shoot_task[0].usernames:
					UPDATES_TASK.append({
					    'entity_type': 'Task',
					    'id': shoot_task[0].id,
					    '__code': shoot_task[0].code,
					    'usernames': usernames})
	if not UPDATES_SHOT and not UPDATES_TASK:
		print 'No changes'
		return
	result_shots = db.batch_update('Shot', UPDATES_SHOT)
	result_tasks = db.batch_update('Task', UPDATES_TASK)
	import pprint
	print 'SHOTS:'+pprint.pformat(result_shots)
	print 'TASKS:'+pprint.pformat(result_tasks)


def sm_set_hakke_shoot_week(print_=False, in_progress_only=True): # test/refactor api on this!
	import qshot.api
	import qshot.api.db as db
	qshot.LoggedInUser.set_user('qshot-set_shoot_week-'+qshot.__version__)

	import qshot.api as api
	LINKED = {'Task': {
	                'operator':'all',
	                   'conditions': [{
	                        'operator': 'and',
	                        'conditions': [
	                            ['step', 'is', 'shoot'],
	                            ['projectname', 'is', u'hakkebakke'],
	                            ['link_type', 'is', 'Shot']]}]}}
	if in_progress_only:
		LINKED['Task']['conditions'][0]['conditions'].append(['status', 'is', 'ip'])

##	['>>tasks', 'is', [['status', 'is', ['ip']],
##	                   ['step', 'is', 'shoot'],
##	                   ['projectname', 'is', u'hakkebakke'],
##	                   ['link_type', 'is', 'Shot']]]

	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],
	shots = api.find('Shot', code='no not really, just connecting in order to time the queries better')
	tm = time.time()
	shots = api.find('Shot',
	                 [['shoot_week','is','$NULL'],
	                  ['seqname','is_not','q200.0']],
	                 qq_linked=LINKED,
	                 goddamn_linked_task_cocksucker=True)

	print 'BUILD QUERY',round(time.time()-tm, 3)
	#if shots._raw is not None:
	#	raise Exception('Already executed')
	tm = time.time()
	shots.execute()
	shots.print_query()
	print '\nSHOT EXECUTE - Found %i shots in %s sec' % (len(shots), round(time.time()-tm, 3))
	if not shots:
		return

	import qshot.apps.sm_schedule.schedule_weeks_hakkebakke as weeks
	UPDATES = []
	for s in shots:
		if s.shoot_week in (None, -99, 0, 666):
			UPDATES.append({'entity_type': 'Shot',
				            '__code': s.code,
				            'id': s.id,
				            'shoot_week': weeks.CURRENT_WEEK})
	activity = 'Set shoot week on {len_records} shots'

	if UPDATES:
		result = db.batch_update('Shot', UPDATES)

# q019.0_s003.0
# q2 s16 TAKES NOT SHOWING
# q010.0_s001.6 gonna have newer denoise, wriong payback
# ORPHAN: q011.0_s009.0_anim1_t2
def solan_set_master():
	return

# version_set_shotseqname
def version_set_shotseqname(projectname):
	shots = m.Shot.find(joinedload=['versions'])
	for s in shots:
		for v in s.versions:
			if s.seqname != v.seqname or s.code!=v.shotname:
				print "UPDATE Version set seqname='%s', shotname='%s' where id=%i;" % (s.seqname, s.code, v.id)
				v.shotname = s.code
				v.seqname = s.seqname
	m.Shot.commit()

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

def __find_dupe_tasks():
	projects_query, projects, project_ids = project_tasks_query('')
	all_tasks = api.find('Task', m.Task.shot_id != None,
	                     project_id=project_ids).execute()
	tasks = {}
	for t in all_tasks:
		key = (t['shot_id'], t['step'])
		tasks.setdefault(key, [])
		tasks[key].append(t)

	dupes = []
	for tt in tasks.values():
		if len(tt)>1:
			dupes.append(tt)

	dupe_ids = {}
	for dupe_set in dupes:
		for t in dupe_set:
			key = (t['projectname'], t['code'], t['step'])
			dupe_ids.setdefault(key, [])
			dupe_ids[key].append(t)


def _commit():
	m.Project.commit()

def update(entity_type, changes,
           commit=None,
           declarative=True,
           execute_raw_sql = False,
           events=None,
           return_records=False):
	if declarative and execute_raw_sql:
		raise qshot.ArgumentError('declarative and execute_raw_sql cannot both be True')
	if not declarative and not execute_raw_sql:
		raise qshot.ArgumentError('declarative and execute_raw_sql cannot both be False')
	# etc

	if not declarative and events:
		raise qshot.ArgumentError('events cannot be used when declarative is False')

	result = {'columns': [], 'changed': {}, 'unchanged': [], 'records': None}
	if not changes:
		return result

	table = m.TABLES[entity_type]
	columns = table.columns().keys()

	if declarative:
		entities_by_id = _update_declarative(changes, entity_type, columns, result, commit, events)
	elif execute_raw_sql:
		_update_raw(changes, columns, table, commit)

##	else:
##		for change in changes:
##			for k, value in change.items():
##				if k == 'id' or k.startswith('__'):# not in columns:
##					continue
##				if k in columns:
##					update = table.__table__.update()\
##				        .where(table.id==change['id'])\
##				        .values({'_thumbnail': 'asdasd'})#k: value,
##						#.values(_thumbnail='asssdd23d')#k: value,
##						#.values({'_thumbnail': 'asdasd'})#k: value,
##					print update
##				else:
##					print 'Not a column:', k


	if return_records:
		if declarative:
			result['records'] = entities_by_id.values()
		else:
			ids = list(set([x['id'] for x in changes]))
			result['records'] = api.find(entity_type, id=ids).records
			print [r._thumbnail for r in result['records']]
	return result

def _update_raw(changes, columns, table, commit):
	statements = []
	for change in changes:
		for k, value in change.items():
			if k == 'id' or k.startswith('__'):# not in columns:
				continue
			if k in columns:
				statement = ('UPDATE {tablename} SET '
			                 '{column}="{value}" '
			                 'WHERE id={id};').format(tablename=table.__tablename__,
			                                          column=k, value=value,
			                                          id=change['id'])
			statements.append(statement)
	#print '\n'.join(statements)
	if commit:
		for statement in statements:
			db.execute(statement)

def _update_declarative(changes, entity_type, columns, result, commit, events):
	ids = sorted(set([c['id'] for c in changes]))
	query = api.find(entity_type, id=ids)
	entities_by_id = dict((t.id,t) for t in query.records)

	for change in changes:
		for k, value in change.items():
			if k == 'id' or k.startswith('__'):# not in columns:
				continue
			if k in columns:
				print '%s\n%s\n%s\n' % (entity.code, value_orig, value)
				ID = (entity.projectname, entity.link_type, entity.code)
				setattr(entity, k, value)
				#result['records'].append(entity)
				result['columns'].append([entity.id, k, value_orig, value, ID])
				result['changed'].setdefault(entity.id, {})
				result['changed'][entity.id][k] = [value_orig, value, ID]
			else:
				result['unchanged'].append([entity.id, k, value_orig, ID])

	if commit:
		current_events_setting = qshot.sql.events.NO_EVENTS2
		qshot.sql.events.NO_EVENTS2 = not events
		_commit()
		qshot.sql.events.NO_EVENTS2 = current_events_setting
	return entities_by_id


##
##for change in changes:
##	table.__table__.update().where(table.id==change['id'])\
##	    .values(_thumbnail = 'asdasdasd')#k: value,
##result['records'] = api.find(entity_type, id=ids).records
##print [r._thumbnail for r in result['records']]

if __name__=='__main__':
	#while 1:
	sm_set_hakke_shoot_week()
	#time.sleep(300)
	set_solan_animator_dop()
	#note_set_thumbnail(projectname='solan2')
	#note_set_thumbnail(projectname='knutsen')
	#note_set_thumbnail(skip_projects=['knutsen','solan2'])

##	changes = task_set_thumbnail_shot('solan2',
##		                              return_records=True,
##		                              execute_raw_sql=True)
	#update('Task', changes)

##	note_set_links(projectname='solan2', print_=False)
##	note_set_links(projectname='knutsen', print_=False)
##	note_set_links(skip_projects=['knutsen','solan2'], print_=False)
