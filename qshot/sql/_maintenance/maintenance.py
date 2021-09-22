from __future__ import division, print_function

import os
import sys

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
                 ' elias_animatic olsenbanden_2016 stratos_melky'
                 ' elias festlig_film fps_test knerten4 solan2_animatic2x knutsen2_pitch'
                 ' kongsberg_protector nsb_app_2017 olsenbanden_2017 pondus qvisten'
                 ' elias festlig_film fps_test solan2_animatic2x knutsen2_pitch'
                 ' skyggeprosjekt prj solan3_purgatory tmp'
                 ' kutoppen solan3 sabeltann knutsen2 kutoppen2 knerten4 knerten5'
                 ).split(' ') #
_SKIP_PROJECTS2 = ''.join(sorted(["'%s',"%x for x in SKIP_PROJECTS if x]))[:-1]
SKIP_PROJECT_IDS = [int(e['id']) for e in api.execute_query('SELECT id FROM project WHERE code IN (%s)' % _SKIP_PROJECTS2)]
_TIMING = {}

def PRINT(x):
	print(x)
	sys.stdout.flush()

_DEBUG_RAISE_ON_ALL = False
class MaintenanceError(Exception):
	pass

import qshot.core
class MaintenanceApp(qshot.core.Application):
	id_2018 = qshot.__id2__, 'MaintenanceApp'
	__name__ = 'MaintenanceApp'

	def __init__(self, errorlogging=True, projectnames=None, *args, **kwargs):
		super(MaintenanceApp, self).__init__(*args, **kwargs)

		projectquery = ("SELECT Project.id, Project.code, Project.status, Project.path_root,"
		                " Project.name, Project.project_type, Project.technique, Project.fps"
		                " FROM Project WHERE (`status`='active' OR id=943) AND retired=0"
		                " ORDER BY NAME")
		self.projects = api.execute_query(projectquery)
		self.projectnames = [x['code'] for x in self.projects]

		if errorlogging:
			self.debug.add_errorlogger('rollbar', attach=True)

	def _args(self, _locals):
		_locals = _locals.copy()
		del(_locals['self'])
		return _locals

	def find_dupe_tasks(self):
		return find_dupe_tasks(self)

	def cleanup_projectname(self, events=True):
		return cleanup_projectname(events=events)

	# Sequence
	def sequence_task_status(self):
		from qshot.sql.maintenance import sequence_task_status
		for prj in self.projectnames:
			print('sequence_task_status '+prj)
			sequence_task_status.run(prj)
	def task_set_notecount(self, events=False):
		return task_set_notecount(events=events)

	def sequence_set_notecount(self, events=False):
		from set_notecount import set_sequence_notecount
		qshot.sql.events.NO_EVENTS2 = not events
		# when user sets note step, tasks are passed. When running maintenance,
		# fetch all tasks for active projects
		projects_query, projects, project_ids = \
			_project_tasks_query('', precommit=True)

		for project_id in project_ids:
			set_sequence_notecount(project_id)

	def cleanup_task_users(self, events=True, print_=True):
		for prj in self.projectnames:
			cleanup_task_users(prj, events=events)
			sqh.replace_sessions(_log_warning=False)

	def update_sequence_summaries(self, events=True):
		for prj in self.projectnames:
			update_sequence_summaries(prj, events=events)

	def note_set_thumbnail(self, events=False):
		for project in self.projects:
			print(project['code'])
			note_set_thumbnail(projectname=project['code'], events=events)

	def note_set_links(self, events=True):
		for prj in self.projectnames:
			note_set_links(prj, events=events, print_=True)
			sqh.replace_sessions(_log_warning=False)

	def task_set_thumbnail_asset(self, events=False):
		for prj in self.projects:
			task_set_thumbnail_asset(prj, events=events)

	def task_set_thumbnail_shot(self, projectname='', events=False):
		for prj in self.projectnames:
			print('task_set_thumbnail_shot '+prj)
			task_set_thumbnail_shot(prj, events=events)
			sqh.replace_sessions(_log_warning=False)

	def version_set_shotseqname(self, events=True):
		for prj in self.projectnames:
			version_set_shotseqname(prj, events=events)

	def update_seqs(self):
		import update_seqs
		for prj in self.projectnames:
			update_seqs.do_it(prj, interactive=False)

	def set_sm_dop_animator(self, projectname='solan3'):
		import maintenance_sm
		maintenance_sm.set_sm_animator_dop(projectname)

	def set_shot_thumbnail(self):
		import maintenance_files
		for prj in self.projectnames:
			#if prj!='kardemommeby':
			maintenance_files.set_shot_thumbnail(prj)

_TASK_USERS_API_TEST = False
def _cleanup_task_users_get_stuff(projectname):
	tm = time.time()
	if projectname:
		tasks = m.Task.find(m.Task.projectname==projectname,
	                        #m.Task.usernames != '',
	                        joinedload=['users'])
	else:
		tasks = m.Task.find(m.not_(m.Task.projectname.in_(SKIP_PROJECTS)),
	                        joinedload=['users'])
	PRINT('Found %i db  tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3)))


	##if _TASK_USERS_API_TEST:
	##	tm = time.time()
	##	if projectname:
	##		api_tasks  = api._fnd('Task', [['projectname','is',projectname]])
	##	else:
	##		api_tasks  = api._fnd('Task', [['projectname','is_not',SKIP_PROJECTS]])
	##	api_tasks.execute()
	##	PRINT('Found %i api tasks in %s seconds' % (len(tasks), round(time.time()-tm, 3)))
    ##
	##	api_tasks._fetch_many_to_many('User')
	##	api_tasks.users

	users = m.User.find(precommit=qshot._NOCOMMIT)
	users = dict((usr.shortname.lower(), usr) for usr in users)

	##if _TASK_USERS_API_TEST:
	##	api_users = api._fnd('User')
    ##
	##	assert len(api_tasks) == len(tasks)
	##	assert len(api_users) == len(users)
	##	assert sorted([x.id for x in users.values()]) == sorted([x.id for x in api_users])
	##	assert sorted([x.id for x in tasks]) == sorted([x.id for x in api_tasks])
	##	usrs = api_tasks.users
	##	return (tasks, users,
	##	        dict((x.id, x) for x in api_tasks),
	##	        dict((x.id, x) for x in api_users))
	return tasks, users, [], []


def cleanup_task_users(projectname='', commit=True, events=False, print_=False):
	"""This makes a really big and heavy query, oh man"""
	qshot.sql.events.NO_EVENTS2 = not events
	tasks, users, api_tasks, api_users = _cleanup_task_users_get_stuff(projectname)

	changed = []
	errors = []
	for i, t in enumerate(tasks):
		task_usernames = t.usernames.lower()
		task_user_records = t.users
		##if _TASK_USERS_API_TEST:
		##	t2 = api_tasks[t.id]
		##	assert sorted([x.id for x in t.users]) == sorted([x.id for x in t2.users])
		##	assert t.usernames == t2.usernames
		##usr_0_shortname = t.users[0].shortname.lower()
		if task_usernames and ',' in task_usernames:
			continue
		if t.users: # if task_usernames=='ola.haldor'
			if not t.usernames:
				if t.link_type!='Sequence':
					PRINT(('ERROR: usernames not set on %s/%s - link_type: %s, status: %s, users: %s, retired: %s')
						   % (t.projectname,  t, t.link_type, t.status, t.users, t.retired))
					continue
			if t.usernames != t.users[0].shortname:
				if task_usernames == t.users[0].shortname.lower():
					# Fix upper/lowercase difference
					setattr(t, 'usernames', t.users[0].shortname) # (u'ola.haldor', u'Ola.Haldor')
					##if _TASK_USERS_API_TEST:
					##	t2.setattr('usernames', t2.users[0].shortname)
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
							setattr(t, 'users', [user_records]) # print( t.usernames, t.users, user_records)
							##if _TASK_USERS_API_TEST:
							##	t2.setattr('users', [user_records])
						elif t.users != []:
							setattr(t, 'users', [])
							##if _TASK_USERS_API_TEST:
							##	t2.setattr('users', [])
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
				qshot.PRINT("SKIP %s/%s - usernames:'%s' - User record not found"
							% (t.projectname, t, t.usernames))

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


def cleanup_projectname(events=False, commit=True):
	def clean(table):
		changed = 0
		if table.__tablename__ == 'media':
			return
		print(' cleanup_projectname: '+table.__tablename__)
		result = api._fnd(table.__tablename__,
				          expressions=[table.projectname == None,
		                               m.not_(table.project_id.in_(SKIP_PROJECT_IDS))])
		entities = result.execute()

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
					api.execute_query(statement)

	for table in m._PROJECTABLE:
		clean(table)

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('cleanup_projectname')


def task_set_notecount(tasks=None, prnt=True, commit=True, events=False, precommit=True):
	from set_notecount import set_task_notecount
	# when user sets note step, tasks are passed. When running maintenance,
	# fetch all tasks for active projects
	projects_query, projects, project_ids = \
        _project_tasks_query('', precommit=precommit)

	for project_id in project_ids:
		set_task_notecount(tasks=None, project_id=project_id,
			               prnt=True, commit=True,
			               events=events, precommit=qshot.constants.precommit_false)


def set_task_code(projectname):
	tasks = api._fnd('Task', projectname=projectname)
	tasks.fetch_assets()
	tasks.fetch_sequences()
	tasks.fetch_shots()
	mismatch = []
	for t in tasks:
		entity = t.entity
		if entity:
			code = entity.code+'_'+t.step
			if t.code != code:
				PRINT('set_task_code: %s > %s' % (t.code, code))
				mismatch.append({'task': t, 'entity': entity,
				                 'old_name': t.code, 'new_name': code})
				t.setattr('code', code)
	if mismatch:
		t.commit()
	return mismatch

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
				                                ("WHERE Project.status='Active'"
		                                         " AND Task.project_id NOT IN (%s)\n\tGROUP BY"
		                                        % str(SKIP_PROJECT_IDS)[1:-1]))

	projects = api.execute_query(projects_query, scoped_session=precommit)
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

def task_set_thumbnail_asset(project, commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	assets = m.Asset.find(m.Asset.project_id==project['id'],
		                  joinedload=['tasks'],
		                  precommit=qshot._NOCOMMIT)
	print("Check thumbnails on tasks for %i assets on project '%s'"
	      % (len(assets), project['code']))
	updates = []
	for ass in assets:
		for t in ass.tasks:
			assthumb, taskthumb = map(qshot.thumbnail.extract_thumbnail, (ass, t))
			if not assthumb:
				continue
			if assthumb != taskthumb:
				setattr(t, '_thumbnail', ass._thumbnail)
				updates.append(t)
				try:
					PRINT('%s - %s' % (t.code, ass.thumbnail['thumbnail_path']))
				except:
					PRINT(t.id)

	if commit and updates:
		print('Commit changes on %i tasks' % len(updates))
		_commit()

	qshot.sql.events.NO_EVENTS2 = False
	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('task_set_thumbnail_asset')


# HEAVY! - maybe use limits and clear session?
def task_set_thumbnail_shot(projectname = '',
                            skip_projects = None,
                            declarative = False,
                            execute_raw_sql = True,
                            commit = True,
                            events = None,
                            printt = False,
                            return_records = False):
	qshot.sql.events.NO_EVENTS2 = not events
	# old style: only gets projects that have tasks
	##projects_query, projects, project_ids = _project_tasks_query(projectname)

	# new style, just get specified or active minus skip_projects
	project_ids = [x.id for x in _get_projects(projectname, skip_projects)]

	tm = time.time()
	shots = api._fnd('Shot', project_id=project_ids)
	shots.tasks
	shots.versions
	tm = time.time() - tm
	if tm > 0.5:
		print('API query: %02f' % tm)
		#tm = time.time()
		#m.Shot.find(m.Shot.project_id==project_ids[0],
		#            joined_load=['tasks', 'versions'])
		#print('SQL query: %02f' % (time.time() - tm))
		"""
SELECT `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.projectname, `Shot`._thumbnail, `Shot`._thumbnail2, `Shot`.id, `Shot`.seqname, `Shot`.scenename, `Shot`.title, `Shot`.description, `Shot`.tagstr, `Shot`.status, `Shot`.priority, `Shot`.time_of_day, `Shot`.location, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.audio, `Shot`.audio_offset, `Shot`.dialogue, `Shot`.dialogue_english, `Shot`.parent_id, `Shot`._cache_parent_child, `Shot`.sec_per_day, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_framing, `Shot`.sm_focuspull, `Shot`.sm_focallength, `Shot`.sm_vfx, `Shot`.sm_mattepaint, `Shot`.slatenames, `Shot`.slate_count, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.shotgroup_id, `Shot`.sequence_id, `Shot`.scene_id, `Version_1`.id, `Version_1`.code, `Version_1`.created_by_str, `Version_1`.updated_by_str, `Version_1`.created_at, `Version_1`.updated_at, `Version_1`.retired, `Version_1`.projectname, `Version_1`._thumbnail, `Version_1`._thumbnail2, `Version_1`.name, `Version_1`.shotname, `Version_1`.seqname, `Version_1`.step, `Version_1`.version_number, `Version_1`.master, `Version_1`.layer, `Version_1`.status, `Version_1`.source_in, `Version_1`.source_out, `Version_1`.head, `Version_1`.tail, `Version_1`.length, `Version_1`.rotate, `Version_1`.path_root, `Version_1`.path_base, `Version_1`.path_movie, `Version_1`.movie_path, `Version_1`.audio, `Version_1`.audio_offset, `Version_1`.oldest, `Version_1`.newest, `Version_1`.size, `Version_1`.comment, `Version_1`.tagstr, `Version_1`._filetypes, `Version_1`._render_passes, `Version_1`._errors, `Version_1`._metadata, `Version_1`.missing_frameranges, `Version_1`.updated_by_id, `Version_1`.created_by_id, `Version_1`.project_id, `Version_1`.shot_id, `Version_1`.sequence_id, `Version_1`.take_id, `Task_1`.id, `Task_1`.created_by_str, `Task_1`.updated_by_str, `Task_1`.created_at, `Task_1`.updated_at, `Task_1`.retired, `Task_1`.projectname, `Task_1`._thumbnail, `Task_1`._thumbnail2, `Task_1`.code, `Task_1`.step, `Task_1`.status, `Task_1`.status_changed, `Task_1`.status_changed_by, `Task_1`.usernames, `Task_1`.start_date, `Task_1`.due_date, `Task_1`.bid_days, `Task_1`.days_adjust, `Task_1`.worked, `Task_1`.remaining, `Task_1`.priority, `Task_1`.link_type, `Task_1`.asset_type, `Task_1`.custom_task, `Task_1`.master_task, `Task_1`._note_count, `Task_1`._metadata, `Task_1`.updated_by_id, `Task_1`.created_by_id, `Task_1`.project_id, `Task_1`.sequence_id, `Task_1`.scene_id, `Task_1`.shot_id, `Task_1`.asset_id, `Task_1`.slate_id
FROM `Shot`
	LEFT OUTER JOIN `Version` AS `Version_1` ON `Shot`.id = `Version_1`.shot_id
	LEFT OUTER JOIN `Task` AS `Task_1` ON `Shot`.id = `Task_1`.shot_id
WHERE `Shot`.retired = FALSE
	AND `Shot`.project_id = 1008		"""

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

	CHANGES = []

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

			task_thumb = qshot.thumbnail.extract_thumbnail(task['_thumbnail']) # thumb-json-2021

			version_thumb = None
			if step in version_by_step:
				version_thumb = qshot.thumbnail.extract_thumbnail(version_by_step[step]['_thumbnail']) # thumb-json-2021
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
					version_thumb = qshot.thumbnail.extract_thumbnail(previous_versions['_thumbnail']) # thumb-json-2021

			if task_thumb in (None, '')  and version_thumb not in (None, ''):
				task
			if task_thumb not in (None, '')  and version_thumb in (None, '') :
				task
			thumb_date_task = task_thumb.get('thumbnail_created_at') if task_thumb else None
			thumb_date_vers = version_thumb.get('thumbnail_created_at') if version_thumb else None
			if thumb_date_task != thumb_date_vers:
				task.setattr('_thumbnail', str(version_thumb))
				CHANGES.append((task, version_thumb))
				if printt:
					PRINT('Set version thumbnail on', api.repr_(task))
	PRINT('LEN CHANGES 2 %s' %len(CHANGES))

	if CHANGES:
		api.TaskEntity.commit()

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('task_set_thumbnail_shot')
	qshot.sql.events.NO_EVENTS2 = False
	return CHANGES


def note_set_thumbnail(notes=None,
                       projectname='',
                       skip_projects=None,
                       commit=True,
                       events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	if isinstance(projectname, bool):
		raise TypeError('bool')

	##Note.attachment != None, Note.attachment != '',
	if notes:
		if not isinstance(notes, (list, tuple)):
			notes = [notes]
		notes = api.resolve('Note', notes, precommit=qshot._NOCOMMIT)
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


def note_set_links(projectname='', skip_projects=None,
                   commit=True, events=False, print_=False):
	qshot.sql.events.NO_EVENTS2 = not events
	tm = time.time()
	projects = _get_projects(projectname, skip_projects)

	notes = m.Note.find(m.Note.type != 'bug',
	                    m.Note.step != 'shoot',
	                    m.Note.project_id.in_([p.id for p in projects]),
	                    joinedload=['tasks','shots','assets'])

	PRINT('  note_set_links - %i notes, %s sec - projects: %s' \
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

	if no_entity or no_tasks or no_project:
		qshot._BREAKPOINT

	for n in no_entity: # breakpoint:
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
				print(' '.join((link_type, n.step, 'shots:', str(n.shots), 'assets:', str(n.assets))))
			if n.shots or n.assets:
				_link_note_to_task(link_type, n, print_=print_)
		elif print_:
			qshot.PRINT('Not linked to task %s %s %s %s'
			            % (n.link_code, n.step, n.projectname, n),
			            error_text='Not linked to task %s' % n.id)

	for n in no_project:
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
				PRINT('WARNING: No tasks exist for parent entity')
		else:
			note.tasks = tasks


def update_sequence_summaries(projectname, commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events

	seqs = m.Sequence.find(m.Sequence.projectname==projectname, joinedload=['shots'])
	for seq in seqs:
		has_frames = True
		framecount = 0
		for s in seq.shots:
			if s.seqname != seq.code:
				PRINT('seqname mismatch %s %s' % (s.seqname, seq.code))
			if s.cut_duration:
				framecount += s.cut_duration
			else:
				has_frames = False
		if has_frames:
			if seq.cut_duration != framecount:
				PRINT('Change frame_count on %s/%s from %s to %s' \
					  % (seq.projectname, seq.code, seq.cut_duration, framecount))
				setattr(seq, 'cut_duration', framecount)
				setattr(seq, 'seconds', str(framecount // 24))

		shot_count = len(seq.shots)
		if seq.shot_count != shot_count:
			PRINT('Change shot_count on %s/%s from %s to %s' \
				  % (seq.projectname, seq.code, seq.shot_count, shot_count))
			setattr(seq, 'shot_count', len(seq.shots))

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
				PRINT('   %s %s > %s' % (st, st.bid_days, bid_days))
				st.bid_days = bid_days

	for t in tasks:
		bid_days = t.sequence.cut_duration / 24 / trip.SEC_PER_DAY[t.step]
		if t.bid_days:
			if round(bid_days,3) != round(t.bid_days,3):
				PRINT('%s %s > %s' % (t.code, t.bid_days, bid_days))
				t.bid_days = bid_days
				_update_shots(t, bid_days)

		else:
			if t.bid_days != bid_days:
				PRINT('%s %s > %s' % (t.code, t.bid_days, bid_days))
				t.bid_days = bid_days
				_update_shots(t, bid_days)

	Task.commit()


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
	if not projectnames:
		projects = api.execute_query("SELECT projectname FROM `Version` GROUP BY projectname")
		projects = [pr['projectname'] for pr in projects]
	else:
		projects = projectnames

	for pr in projects:
		shots = m.Shot.find(m.Shot.projectname==pr, joinedload=['versions'])
		y = 0
		for s in shots:
			try:
				doBANG(s)
			except Exception as err:
				PRINT(err)
				PRINT(s)
				PRINT('')

			if y == 100:
				_commit()
				y = 0
			y += 1
	_commit()
	qshot.sql.events.NO_EVENTS2 = False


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
				PRINT("Version.seqname: %s - '%s' > '%s'" % (v.code, v.seqname, s.seqname))
				setattr(v, 'seqname', s.seqname)
			if v.shotname != s.code:
				PRINT("Version.shotname: %s - '%s' > '%s'" % (v.code, v.shotname, s.code))
				setattr(v, 'shotname', s.code)
			if v.projectname != s.projectname:
				PRINT("Version.projectname: %s - '%s' > '%s'" % (v.code, v.projectname, s.projectname))
				setattr(v, 'projectname', s.projectname)

	m.Shot.commit()
	qshot.sql.events.NO_EVENTS2 = False

	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('version_set_shotseqname')


def find_dupe_tasks(app=None, project_ids=None):
	if project_ids is None:
		projects_query, projects, project_ids = _project_tasks_query('')

	dupes = []
	dupe_names = []
	dupes_dict = {}

	for project in projects:
		tm = time.time()
		all_tasks = api._fnd('Task',
			                 project_id=project['id']).execute()
		print('Fetched %i tasks on project %s in %02f sec'
		      % (len(all_tasks), project['code'], time.time()-tm))
		tasks = {}
		for t in all_tasks:
			if t.id in (84708, 63880, 45705, 45706, 51854, 24819):
				continue
			if not t.custom_task:
				key = (t['sequence_id'], t['shot_id'], t['asset_id'], t['step'])
				tasks.setdefault(key, [])
				tasks[key].append(t)

		for key, tt in tasks.items():
			if len(tt)>1:
				if tt[0].code not in ('vase_texture','sewer_texture','office_ext_texture'):
					dupes.append(tt)
					for x in tt:
						dupe_names.append('%s/%s (%s)' % (x.projectname, x.code, x.id))
					dupes_dict[key] = tt

	dupe_ids = {}
	if dupes:
		PRINT('Found duplicate tasks')
		for dupe_set in dupes:
			PRINT(dupe_set)
		PRINT('')
		all_ids = []
		for dupe_set in dupes:
			PRINT("SELECT id, projectname, code, link_type, status, usernames, retired, updated_at from Task WHERE id IN (%s);"
		          % ','.join(map(str, [x['id'] for x in dupe_set])))
			for t in dupe_set:
				key = (t['projectname'], t['code'], t['step'])
				dupe_ids.setdefault(key, [])
				dupe_ids[key].append(t)
				all_ids.append(t['id'])
		PRINT('')
		PRINT("SELECT id, projectname, code, link_type, status, usernames, retired, updated_at from Task WHERE id IN (%s)"
	          % ','.join(map(str, all_ids)))

		raise MaintenanceError('Duplicate tasks: %s' % all_ids)
	else:
		PRINT('Found no dupe tasks')
	if _DEBUG_RAISE_ON_ALL:
		raise MaintenanceError('find_dupe_tasks')

	#tasks = m.Task.find(m.Task.id.in_([219207L, 219208L]))
	#print('\n'.join(['{id}: {code} ({status})'.format(**t.DATA) for t in tasks]))
	#notes0 = tasks[0].notes
	#notes1 = tasks[1].notes
	tasks[0].notes = []

def _commit():
	m.Project.commit()


if __name__=='__main__':
	#task_set_thumbnail_asset({'code': 'kardemommeby', 'id': 1008})
	find_dupe_tasks()