# -*- coding: utf-8-*-
from __future__ import division
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import time
import datetime
import qshot
from qshot import Path
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events
import qshot.sql._maintenance.maintenance_legacy as legacy

##SKIP_PROJECTS = SELECT COUNT(projectname), projectname FROM task GROUP BY projectname
SKIP_PROJECTS = ('knutsen hakkebakke odd solan2 pelle2 rulletrappen solan knerten_02 knerten_03'
                 ' amnesty_international aukrust_maaneferd idun_mindre_sukker'
                 ' kongsberg_ics kongsberg_kda kongsberg_uae solan2_animatic4 solan_temp'
                 ' big_buck_bunny dmt assetlib_demo hakkebakke_purgatory storplate_tagon sorlandschips2013'
                 ' hakkebakke_pilot solan2_animatic solan2_animatic2 solan2_animatic3 solan2_animatic35'
                 ' pelle2_animatic1 stratos_madcon fjordland_alver coop_bygg_truck kutoppen_tv test_project'
                 ' coop_bygg_container kongsberg hunderfossen_felleskjopet hydro_seeds slipphaminn'
                 ' jotun matrevolusjon elkjop_2010_jul pombar_2010_watermonster boblemix aukrust_maaneferd'
                 ' aukrust_maaneferd atkins_2012_advantage pelle1_kill'
                 ' elias_animatic olsenbanden_2016 stratos_melky').split(' ')
SKIP_PROJECTS.extend([u'elias',
                      u'festlig_film',
                      u'fps_test',
                      u'knerten4',
                      u'solan2_animatic2x',
                      u'knutsen2_pitch',
                      u'kongsberg_protector',
                      u'nsb_app_2017',
                      u'olsenbanden_2017',
                      #u'pode',
                      u'pondus',
                      #u'qshot_test_project',
                      u'qvisten',
                      #u'sabeltann',
                      u'skyggeprosjekt',
                      u'prj',
                      u'solan3_purgatory',
                      u'tmp'])
_SKIP_PROJECTS2 = ''.join(sorted(["'%s',"%x for x in SKIP_PROJECTS if x]))[:-1]
SKIP_PROJECT_IDS = [int(e['id']) for e in db.execute('SELECT id FROM project WHERE code IN (%s)' % _SKIP_PROJECTS2)]
_TIMING = {}

def PRINT(x):
	print x
	sys.stdout.flush()
	

_DEBUG_RAISE_ON_ALL = False
class MaintenanceError(Exception):
	pass

import qshot.core
class MaintenanceApp(qshot.core.Application):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-MaintenanceApp'
	__name__ = 'MaintenanceApp'

	def __init__(self, errorlogging=True, projectnames=None, *args, **kwargs):
		super(MaintenanceApp, self).__init__(errorlogger = '',
		                                     *args, **kwargs)
		self.projectnames = projectnames or ['kutoppen','solan3', 'pode']
		if errorlogging:
			self.debug._add_errorlogger('rollbar', attach=True,
			                            swallow_stdout=False)

	def _args(self, _locals):
		_locals = _locals.copy()
		del(_locals['self'])
		return _locals

	def find_dupe_tasks(self):
		return find_dupe_tasks(self)

	def cleanup_projectname(self, events=True):
		return cleanup_projectname(events=events)

	def task_set_note_count(self, events=False):
		return task_set_note_count(events=events)

	def cleanup_task_users(self, events=True, print_=True):
		for prj in self.projectnames:
			return cleanup_task_users(prj, events=events)

	def update_sequence_summaries(self, events=True):
		for prj in self.projectnames:
			update_sequence_summaries(prj, events=events)

	def note_set_thumbnail(self, events=False):
		return note_set_thumbnail(events=events)

	def note_set_links(self, events=True):
		for prj in self.projectnames:
			return note_set_links(prj, events=events)

	def task_set_thumbnail_asset(self, events=False):
		for prj in self.projectnames:
			task_set_thumbnail_asset(prj, events=events)

	def task_set_thumbnail_shot(self, projectname='', events=False):
		for prj in self.projectnames:
			task_set_thumbnail_shot(prj, events=events)
			sqh.replace_sessions()		
			
	def version_set_shotseqname(self, events=True):
		for prj in self.projectnames:
			version_set_shotseqname(prj, events=events)

	def set_seq_tasks(self, projectname):
		import qshot.sql._maintenance.set_seq_tasks2 as set_seq_tasks2
		for prj in self.projectnames:
			set_seq_tasks2.run(projectname)

	def set_sm_dop_animator(self, projectname):
		import maintenance_sm
		maintenance_sm.set_sm_animator_dop(projectname or 'solan3')
		

def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		PRINT('RUN %s' % name)
		result = func(*args, **kwargs)
		_TIMING[(name, args)] = round(time.time()-tm, 3)
		PRINT('%s: %s seconds' % (name, round(time.time()-tm, 3)))
		return result
	return wrapper

_TASK_USERS_API_TEST = False
def _cleanup_task_users_get_stuff(projectname):
	tm = time.time()
	if projectname:
		tasks = m.Task.find(m.Task.projectname==projectname,
	                        #m.Task.usernames != '',
	                        joinedload=['users'])
	else:
		tasks = m.Task.find(m._not(m.Task.projectname.in_(SKIP_PROJECTS)),
	                        #m.Task.usernames != None,
	                        #m.Task.usernames != '',
	                        joinedload=['users'])
	PRINT('Found %i db  tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3)))


	if _TASK_USERS_API_TEST:
		tm = time.time()
		if projectname:
			api_tasks  = api.find('Task', [['projectname','is',projectname]])
		else:
			api_tasks  = api.find('Task', [['projectname','is_not',SKIP_PROJECTS]])
		api_tasks.execute()
		PRINT('Found %i api tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3)))

		api_tasks._fetch_many_to_many('User')
		api_tasks.users

	users = m.User.find(precommit=False)
	users = dict((usr.shortname.lower(), usr) for usr in users)

	if _TASK_USERS_API_TEST:
		api_users = api.find('User')

		assert len(api_tasks) == len(tasks)
		assert len(api_users) == len(users)
		assert sorted([x.id for x in users.values()]) == sorted([x.id for x in api_users])
		assert sorted([x.id for x in tasks]) == sorted([x.id for x in api_tasks])
		usrs = api_tasks.users
		return (tasks, users,
		        dict((x.id, x) for x in api_tasks),
		        dict((x.id, x) for x in api_users))
	else:
		return tasks, users, [], []


@timing
def cleanup_task_users(projectname='', commit=True, events=False, print_=False):
	"""This makes a really big and heavy query, oh man"""
	qshot.sql.events.NO_EVENTS2 = not events
	tasks, users, api_tasks, api_users = _cleanup_task_users_get_stuff(projectname)

	changed = []
	errors = []
	for i, t in enumerate(tasks):
		task_usernames = t.usernames.lower()
		task_user_records = t.users
##		if _TASK_USERS_API_TEST:
##			t2 = api_tasks[t.id]
##			assert sorted([x.id for x in t.users]) == sorted([x.id for x in t2.users])
##			assert t.usernames == t2.usernames
##		#usr_0_shortname = t.users[0].shortname.lower()
		if task_usernames and ',' in task_usernames:
			continue
		if t.users: # if task_usernames=='ola.haldor'
			if t.usernames != t.users[0].shortname:
				if task_usernames == t.users[0].shortname.lower():
					# Fix upper/lowercase difference
					setattr(t, 'usernames', t.users[0].shortname) # (u'ola.haldor', u'Ola.Haldor')
##					if _TASK_USERS_API_TEST:
##						t2.setattr('usernames', t2.users[0].shortname)
				elif t.usernames:
					if task_usernames not in users:
						PRINT('UNKNOWN username %s, on %s/%s' % (t.usernames, t.projectname, t.code))
						errors.append(t)

					else:
						if task_usernames != t.users[0].shortname.lower():
							PRINT('MISMATCH: %s usernames:%s,  user_shortname:%s - was %s'\
								  % (t.projectname, t.usernames, users.get(task_usernames).shortname, t.users))

						user_records = users.get(task_usernames)
						if user_records and t.users != [user_records]:
							# fuck faen, api klarer ikke dette!!!
							setattr(t, 'users', [user_records])
##							##if _TASK_USERS_API_TEST:
##							##	t2.setattr('users', [user_records])
						elif t.users != []:
							setattr(t, 'users', [])
##							if _TASK_USERS_API_TEST:
##								t2.setattr('users', [])
						changed.append(t)
				else:
					PRINT('ERROR: %s %s %s' % (t.projectname,  t, t.users))
					errors.append(t)
		elif t.usernames:
			if 'Day' in t.usernames or t.step=='shoot':
				continue
			user = users.get(task_usernames)

			if user:
				qshot.PRINT("Link User on %s/%s - usernames:'%s' user:%s - was %s"
							% (t.projectname, t, t.usernames, user, t.users))
			else:
				qshot.PRINT("SKIP %s/%s - usrnames:'%s' - User record not found"
							% (t.projectname, t, t.usernames))

##				print 'SKIP', t.projectname, t, (u"'%s'" % t.usernames), 'User record not found'
##			#except:
##			#	print 'FIX', t, (u"'%s'" % t.usernames), user, '- was', t.users

			if user and t.users != [user]:
				setattr(t, 'users', [user])
			elif not user and t.users != []:
				setattr(t, 'users', [])
			changed.append(t)

	if changed:
		PRINT('%i changes' % len(changed))
		if commit:
			_commit()
	else:
		PRINT('No Changes')

	qshot.sql.events.NO_EVENTS2 = False
	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('cleanup_task_users')


@timing
def cleanup_projectname(events=False, commit=True):
	def clean(table):
		changed = 0
		if table.__tablename__ == 'media':
			return
		result = api.find(table.__tablename__,
				          expressions=[table.projectname == None,
		                               m._not(table.project_id.in_(SKIP_PROJECT_IDS))])
		entities = result.execute()
		#entities = table.find(m._not(table.projectname.in_(SKIP_PROJECTS)))
		#print 'cleanup_projectname', table.__tablename__, len(entities)
		#print ','.join(sorted(set([e['projectname'] for e in entities])))
		print
		CHANGED = []
		for e in entities:
			if e['project']:
				if e['projectname'] != e['project']['code']:
					PRINT("%s('%s', %s) - '%s'/'%s'" \
						  % (e['entity_type'], e['code'][:20], e['id'],
							 e['projectname'], e['project']['code']))
					CHANGED.append([e['entity_type'], e['project']['code'], e['id']])

		if CHANGED:
			PRINT('-' * 80)
			statements = []
			for entity_type, projectname, id in CHANGED:
				statements.append("UPDATE %s SET projectname='%s' WHERE id=%i;" \
								  % (entity_type, projectname, id))
			PRINT('\n'.join(statements))
			if commit:
				for statement in statements:
					db.execute(statement)

	for table in m._PROJECTABLE:
		clean(table)

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('cleanup_projectname')



@timing
def task_set_note_count(tasks=None, prnt=True, commit=True, events=False, precommit=True):
	qshot.sql.events.NO_EVENTS2 = not events
	# when user sets note step, tasks are passed. When running maintenance,
	# fetch all tasks for active projects
	if not tasks:
		projects_query, projects, project_ids = \
			_project_tasks_query('', precommit=precommit)
		tasks = m.Task.find(m.Task.project_id.in_(project_ids),
				            joinedload=['notes'],
				            precommit=False)

	tm = TM = time.time()
	changed = []
	for t in tasks:
		if not t.notes:
			if t._note_count is not None:
				setattr(t, '_note_count', None)
				changed.append(t)
			continue

		closed_notes = [n for n in t.notes if n.closed]
		open_notes = [n for n in t.notes if not n.closed]
		count = {
			'closed':       len(closed_notes),
			'open':         len(open_notes),
			'open_todo':    len([n for n in open_notes if n.type=='todo']),
			'open_sticky':  len([n for n in open_notes if n.type=='sticky']),
			'open_comment': len([n for n in open_notes if n.type=='comment'])}

		if t.note_count:
			if all([count[k]==t.note_count[k]\
					for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]):
				continue
##		 [(count[k], t.note_count[k]) for k in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')]

		PRINT('task_set_note_count %s %s' % (t.projectname,t.code))
		#if t.note_count and count:
		PRINT('    old: %s' % [t.note_count.get(x) for x in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')])
		PRINT('    new: %s' % [count.get(x)        for x in ('closed', 'open', 'open_todo', 'open_sticky', 'open_comment')])
		setattr(t, '_note_count', str(count))
##		if prnt:
##			try:
##				prinxt t, count
##			except:
##				prinxt 'UNICODE', t.id, count
		changed.append(t)

	PRINT('Updated note_count on %i tasks in %i seconds' % (len(changed), time.time()-tm))
	tm = time.time()

	if commit and changed:
		_commit()
		PRINT('Comitted in %i seconds' % (time.time()-TM))

	qshot.sql.events.NO_EVENTS2 = False

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('task_set_note_count')


def set_task_code(projectname):
	tasks = api.find('Task', projectname=projectname)
	tasks.fetch_assets()
	tasks.fetch_sequences()
	tasks.fetch_shots()
	mismatch = []
	for t in tasks:
		entity = t.entity
		if entity:
			code = entity.code+'_'+t.step
			if t.code != code:
				PRINT( 'set_task_code: %s > %s' % (t.code, code))
				mismatch.append({'task': t, 'entity': entity,
				                 'old_name': t.code, 'new_name': code})
				t.setattr('code', code)
	if mismatch:
		t.commit()
	return mismatch

@timing
def _project_tasks_query(projectname, precommit=True):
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
				                                "WHERE Task.project_id NOT IN (%s)\n\tGROUP BY" 
		                                        % str(SKIP_PROJECT_IDS)[1:-1])

	projects = db.execute(projects_query, scoped_session=precommit)
	project_ids = [p['id'] for p in projects]
	return projects_query, projects, project_ids


def _get_projects(projectname='', skip_projects=None):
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
	projects_query, projects, project_ids = _project_tasks_query(projectname)

	assets = m.Asset.find(m.Asset.project_id.in_(project_ids),
		                  joinedload=['tasks'],
		                  precommit=False)
	for ass in assets:
		for t in ass.tasks:
			if t._thumbnail != ass._thumbnail:
				setattr(t, '_thumbnail', ass._thumbnail)
				try:
					PRINT( t.code, ass.thumbnail['thumbnail_path'])
				except:
					PRINT( t.id)

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False
	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('task_set_thumbnail_asset')


# HEAVY! - maybe use limits and clear session?
@timing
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
##	projects_query, projects, project_ids = _project_tasks_query(projectname)

	# new style, just get specified or active minus skip_projects
	project_ids = [x.id for x in _get_projects(projectname, skip_projects)]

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
		if text not in (None,'','None'):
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

			version_thumb = None
			if step in version_by_step:
				version_thumb = eval_thumbstr(version_by_step[step]['_thumbnail'])
			else:# no version for current task step exist, so use an older one
				if shot['projectname'] == 'solan3':
					previous_versions = version_by_step.get('cleanup',
				                                            version_by_step.get('denoise',
				                                                                version_by_step.get('shoot',
				                                                                                    version_by_step.get('animatic'))))
				else:
					# hahahah:
					previous_versions = version_by_step.get('light',
										                    version_by_step.get('anim',
										                                        version_by_step.get('block',
										                                                            version_by_step.get('layout',
										                                                                        version_by_step.get('animatic')))))
				if previous_versions:
					version_thumb = eval_thumbstr(previous_versions['_thumbnail'])


			if not (task_thumb and version_thumb)\
		       or  task_thumb.get('thumbnail_created_at') != version_thumb.get('thumbnail_created_at'):
				CHANGES.append({'id': task['id'],
			                    '__code': task['code'],
			                    '__projectname': task['projectname'],
			                    #'__hello': 'a',
			                    #'__record': task,
			                    #'_thumbnail_old': task['_thumbnail'],
			                    '_thumbnail': str(version_thumb)})
				if printt:
					PRINT( 'Set version thumbnail on', api.repr_(task))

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
				PRINT( 'NO THUMBNAIL %s' % api.repr_(task))
				NO_THUMBNAILS.append(task.id)
	PRINT( 'LEN CHANGES 2 %s' %len(CHANGES))

##	from qshot import Path
##	import pprint
##	f = Path(__file__).parent / 'task_set_thumbnail_shot.py'
##	f.write(pprint.pformat(CHANGES))

	if CHANGES and (declarative or commit or execute_raw_sql):
		legacy.update('Task', CHANGES,
		              declarative = declarative,
		              execute_raw_sql = execute_raw_sql,
		              events = False,
		              return_records = return_records,
		              commit = True)

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('task_set_thumbnail_shot')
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
		project_ids = [x.id for x in _get_projects(projectname, skip_projects)]
		notes = m.Note.find(m.Note.project_id.in_(project_ids),
				            joinedload=['tasks','assets','shots'])
	att = []
	for n in notes:
		n.set_thumbnail()

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False
	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('note_set_thumbnail')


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
def note_set_links(projectname='', skip_projects=None,
                   commit=True, events=False, print_=False):
	qshot.sql.events.NO_EVENTS2 = not events
##	event_id = db.execute('SELECT id FROM `eventlog` ORDER BY id DESC LIMIT 1',
##	                       as_dict=False)
##	event_id = event_id.fetchone()[0]

	#import qshot.entities.note.note_edit_scratch as notescratch
	tm = time.time()
	projects = _get_projects(projectname, skip_projects)

	notes = m.Note.find(m.Note.type != 'bug',
	                    m.Note.project_id.in_([p.id for p in projects]),
	                    joinedload=['tasks','shots','assets'])

##	if projectname:
	PRINT( 'GIGA QUERY - %i notes, %s sec - projects: %s' \
	      % (len(notes), round(time.time()-tm, 3),
	         ' '.join([p.code for p in projects])))

	# find notes that are missing links
	no_entity,no_tasks,no_project = [], [], []
	for n in notes:
		if not n.project:
			no_project.append(n)
		if not n.shots and not n.assets:
			no_entity.append(n)
		if not n.tasks:
			no_tasks.append(n)
	no_entity		
	for n in no_entity:
		# if no entity link, use task's entity if note is linked to task
		if len(n.tasks)==1:
			task = n.tasks[0]
			if task.link_type=='Asset':
				setattr(n, 'assets',  [task.asset])
				setattr(n, 'link_code',  task.asset.code)
				setattr(n, 'linked_entity_type',  'Asset')
			elif task.link_type=='Shot':
				setattr(n, 'shots',  [task.shot])
				setattr(n, 'link_code',  task.shot.code)
				setattr(n, 'linked_entity_type',  'Shot')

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
			qshot.PRINT('Not linked to task %s %s %s %s'
			            % (n.link_code, n.step, n.projectname, n),
			            error_text='Not linked to task %s' % n.id)

	for n in no_project:
		#prinxt n.subject, n.shots, n.assets, n.tasks
		#	notescratch._link_note_to_task(n)
		if n.assets:
			setattr(n, 'project', assets[0].project)
		elif n.shots:
			setattr(n, 'project', n.shots[0].project)
		elif n.tasks:
			setattr(n, 'project', n.tasks[0].project)

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('note_set_links')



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
				PRINT( 'WARNING: No tasks exist for parent entity')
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
				PRINT( 'seqname mismatch %s %s' % (s.seqname, seq.code))
			if s.cut_duration:
				framecount += s.cut_duration
			else:
				has_frames = False
		if has_frames:
			if seq.cut_duration != framecount:
				PRINT( 'Change frame_count on %s/%s from %s to %s' \
					  % (seq.projectname, seq.code, seq.cut_duration, framecount))
				setattr(seq, 'cut_duration', framecount)
				setattr(seq, 'seconds', str(framecount // 24))

		shot_count = len(seq.shots)
		if seq.shot_count != shot_count:
			PRINT( 'Change shot_count on %s/%s from %s to %s' \
				  % (seq.projectname, seq.code, seq.shot_count, shot_count))
			setattr(seq, 'shot_count', len(seq.shots))
		#print seq, seq.shot_count, seq.frame_count

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('update_sequence_summaries')

def __set_seqtask_biddays():
	from qshot.sql.model import Task
	import qshot.apps.schedule.tripletex_import2 as trip
	tasks = Task.find(Task.link_type=='Sequence',
		              Task.projectname=='elias',
		              Task.step.in_(['layout','anim']),
		              joinedload=['sequence'])

	def _update_shots(seqtask, bid_days):
		shottasks = Task.find(Task.shot_id.in_([x.id for x in seqtask.sequence.shots]),
		                      Task.step==t.step)
		for st in shottasks:
			if round(bid_days,3) != round(st.bid_days,3):
				PRINT( '   %s %s > %s' % (st, st.bid_days, bid_days))
				st.bid_days = bid_days

	for t in tasks:
		bid_days = t.sequence.cut_duration / 24 / trip.SEC_PER_DAY[t.step]
		if t.bid_days:
			if round(bid_days,3) != round(t.bid_days,3):
				PRINT( '%s %s > %s' % (t.code, t.bid_days, bid_days))
				t.bid_days = bid_days
				_update_shots(t, bid_days)
				#print 'UPDATE Task SET bid_days=%s WHERE id=%i;' % (bid_days, t.id)
				#t.bid_days = bid_days

		else:
			if t.bid_days != bid_days:
				PRINT( '%s %s > %s' % (t.code, t.bid_days, bid_days))
				t.bid_days = bid_days
				_update_shots(t, bid_days)

	#trip.set_seq_length()
	Task.commit()


@timing
def __shot_set_thumbnail_from_version(projectnames=None, commit=False, events=False):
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
def version_set_shotseqname(projectname, events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	shots = m.Shot.find(m.Shot.projectname==projectname,
	                    joinedload=['versions'])
	for s in shots:
		for v in s.versions:
			# faen!
			if projectname=='solan3' and v.step=='animatic':
				if 'animatic4' in v.path_base:
					v.layer = 'animatic4'
					v.name = 'animatic4'
					v.code = v.shotname + '_animatic4'
			if v.seqname != s.seqname:# or s.code!=v.shotname:
				#print "UPDATE Version SET seqname='%s' where id=%i;" % (s.seqname, v.id)
				PRINT( "Version.seqname: %s - '%s' > '%s'" % (v.code, v.seqname, s.seqname))
				v.seqname = s.seqname
			if v.shotname != s.code:
				#print "UPDATE Version SET shotname='%s' where id=%i;" % (s.code, v.id)
				PRINT( "Version.shotname: %s - '%s' > '%s'" % (v.code, v.shotname, s.code))
				v.shotname = s.code
			if v.projectname != s.projectname:
				#print "UPDATE Version SET projectname='%s' where id=%i;" % (s.projectname, v.id)
				PRINT( "Version.projectname: %s - '%s' > '%s'" % (v.code, v.projectname, s.projectname))
				v.projectname = s.projectname

	m.Shot.commit()
	qshot.sql.events.NO_EVENTS2 = False

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('version_set_shotseqname')



def find_dupe_tasks(app=None):
	projects_query, projects, project_ids = _project_tasks_query('')
	all_tasks = api.find('Task',
		                 project_id=project_ids).execute()
	tasks = {}
	for t in all_tasks:
		if t.id in (84708, 63880, 45705, 45706, 51854, 24819):
			continue
		if not t.custom_task:
			key = (t['sequence_id'], t['shot_id'], t['asset_id'], t['step'])
			tasks.setdefault(key, [])
			tasks[key].append(t)

	dupes = []
	dupe_names = []
	dupes_dict = {}
	for key, tt in tasks.items():
		if len(tt)>1:
			if tt[0].code not in ('vase_texture','sewer_texture','office_ext_texture'):
				dupes.append(tt)
				for x in tt:
					dupe_names.append('%s/%s (%s)' % (x.projectname, x.code, x.id))
				dupes_dict[key] = tt
				
	dupe_ids = {}
	if dupes:
		try:
			raise MaintenanceError('Maintenance: %i Duplicate tasks' % len(dupes))
		except:
			app.report_exception()
		
		PRINT( 'Found duplicate tasks')
		#print '\t' + '\n\t'.join(dupe_names)
		for dupe_set in dupes:
			PRINT( dupe_set)
			for t in dupe_set:
				key = (t['projectname'], t['code'], t['step'])
				dupe_ids.setdefault(key, [])
				dupe_ids[key].append(t)
		PRINT(MaintenanceError('%i duplicate tasks' % len(dupe_ids)))
	else:
		PRINT('Found no dupe tasks')
	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('find_dupe_tasks')

	# Delete dupes
	"""
		# Delete dupes
		ids = []
		for bunch in dupes:
			for t in bunch[1:]:
				print t.code, t.sequence_id, t.shot_id, t.link_type, t.status, t.usernames
				ids.append(t.id)
		raw_input(recs = m.Task.find(m.Task.id.in_(ids)))
		import qshot.api.retire as ret
		for rec in recs:
			ret.retire_task(rec)
	"""
	# Alternative solution:
	"""
	check_dupes = db.execute(("SELECT COUNT(CODE), CODE FROM  task "
	                           "WHERE projectname='elias' AND LINK_TYPE='Shot' "
	                           "AND shot_id IS NOT NULL "
	                           "GROUP BY CODE"))
	dupes = []
	for c in check_dupes:
		if c['COUNT(CODE)'] > 1:
			dupes.append(str(c['CODE']))
	shots = m.Task.find(m.Task.projectname=='elias', m.Task.code.in_(dupes))
	if dupes:
		pri nt '-'*50
		pri nt 'DUPLICATE TASKS:'
		pri nt '\n'.join(dupes)
		rai se Exception('Found duplicate tasks')
	else:   
		pri nt 'No dupes'
		#

	from qshot.lib.gmail import GMail, Message
	gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
	message = Message(to = 'jo@qvisten.no,jojurgens@gmail.com', subject = 'QSHOT ERROR: Duplicate Tasks',
		              text = ('This is an auto generated massage from your friend Python.\n\n' 'There are duplicate tasks in the database. Please do something!\n\n'+\
	                          '\n'.join(dupes)), sender = 'Qshot <qshotmail@gmail.com>')
	gmail.send(message)
	"""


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
			PRINT( [r._thumbnail for r in result['records']])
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

PROJECT_COMMANDS = [
    'cleanup_task_users',
    'task_set_thumbnail_asset',
    'c',
    'note_set_thumbnail',
    'note_set_links', # slow
    'update_sequence_summaries',
    'version_set_shotseqname',# fuck slow
    'set_seq_tasks',
]


if __name__=='__main__':
	set_task_code('kutoppen')
	find_dupe_tasks()
	cleanup_task_users('olsenbanden_2017')
	task_set_thumbnail_asset('olsenbanden_2017')
	task_set_thumbnail_shot('olsenbanden_2017')
	task_set_thumbnail_shot('olsenbanden_2017')
	note_set_thumbnail('olsenbanden_2017')
	version_set_shotseqname('olsenbanden_2017')
	#version_set_shotseqname('solan3')
	#for prj in ('elias','hakkebakke'):
	#	cleanup_task_users(prj)
	#	note_set_thumbnail(projectname=prj)
	#	task_set_thumbnail_asset(prj)
	#	task_set_thumbnail_shot(prj) # slow
	#	update_sequence_summaries(prj)
	#	note_set_links('elias') # slow
	#	version_set_shotseqname(prj) # fuck slow

	cleanup_task_users('olsenbanden_2016') # fast
	#task_set_note_count() # slow but important
	##	#cleanup_files() # skip this