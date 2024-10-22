# MERGE MESS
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
from qshot.qsix import map2
from qshot import Path
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events

SKIP_PROJECTS = (
	'amnesty_international assetlib_demo atkins_2012_advantage '
	'aukrust_maaneferd aukrust_maaneferd aukrust_maaneferd big_buck_bunny boblemix coop_bygg_container'
	' coop_bygg_truck dmt elias elias elias_animatic elkjop_2010_jul festlig_film festlig_film'
	' fjordland_alver fps_test fps_test hakkebakke hakkebakke_pilot hakkebakke_purgatory'
	' hunderfossen_felleskjopet hydro_seeds idun_mindre_sukker jotun knerten4 knerten4 knerten5 knerten_02 knerten_03'
	' knutsen knutsen2 knutsen2_pitch knutsen2_pitch kongsberg kongsberg_ics kongsberg_kda kongsberg_protector kongsberg_uae'
	' kutoppen kutoppen2 kutoppen_tv matrevolusjon nsb_app_2017 odd olsenbanden_2016 olsenbanden_2017'
	' pelle1_kill pelle2 pelle2_animatic1 pombar_2010_watermonster pondus prj qvisten rulletrappen'
	' sabeltann skyggeprosjekt slipphaminn solan solan2 solan2_animatic solan2_animatic2 solan2_animatic2x'
	' solan2_animatic2x solan2_animatic3 solan2_animatic35 solan2_animatic4 solan3 solan3_purgatory solan_temp'
	' sorlandschips2013 storplate_tagon stratos_madcon stratos_melky test_project tmp'
	' kardemommeby heltsuper'
).split(' ') #

_SKIP_PROJECTS2 = ''.join(sorted(["'%s',"%x for x in SKIP_PROJECTS if x]))[:-1]
SKIP_PROJECT_IDS = [int(e['id']) for e in api.execute_query('SELECT id FROM project WHERE code IN (%s)' % _SKIP_PROJECTS2)]
del _SKIP_PROJECTS2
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
		self.projectnames = [
			x['code'] for x in self.projects if x['code'] not in SKIP_PROJECTS
		]

		if errorlogging:
			from qshot.core.application import _add_errorlogger
			_add_errorlogger('rollbar', attach=True)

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

	def sequence_set_thumbnail(self, events=False):
		import qshot.thumbnail.maintenance.sequence_thumbnails as seqthumb
		for prj in self.projects:
			seqthumb.run(prj['code'])
			sqh.replace_sessions()

	def sequence_summaries(self):
		import qshot.sql.maintenance.sequence_summaries as summ
		for prj in self.projectnames:
			summ.run(prj)
			sqh.replace_sessions()

	def sequence_bid_days(self):
		import qshot.apps.bid_days.old.sequence_bid_days_old as bid
		for prj in self.projectnames:
			if prj in ('spermageddon', 'bukkene'):
				continue
			for step in ('layout', 'anim'):
				sqh.replace_sessions()
				bid.update_bid_days(
					project = prj,
					step = step,
					update_sequence_length = True
				)

	def task_set_notecount(self, events=False):
		return task_set_notecount(events=events)

	def sequence_set_notecount(self, events=False):
		from .set_notecount import set_sequence_notecount
		qshot.sql.events.NO_EVENTS2 = not events
		# when user sets note step, tasks are passed. When running maintenance,
		# fetch all tasks for active projects
		projects_query, projects, project_ids = \
			_project_tasks_query('', precommit=True)

		for project_id in project_ids:
			set_sequence_notecount(project_id)

	def cleanup_task_users(self, events=True, print_=True):
		from qshot.sql._maintenance.cleanup_task_users import cleanup_task_users
		for prj in self.projectnames:
			cleanup_task_users(prj, events=events)
			sqh.replace_sessions()

	def note_set_thumbnail(self, events=False):
		for project in self.projects:
			print(project['code'])
			note_set_thumbnail(projectname=project['code'], events=events)

	def note_set_links(self, events=True):
		for prj in self.projectnames:
			note_set_links(prj, events=events, print_=True)
			sqh.replace_sessions()

	def task_set_thumbnail_asset(self, events=False):
		for prj in self.projects:
			task_set_thumbnail_asset(prj, events=events)

	def task_set_thumbnail_shot(self, projectname='', events=False):
		for prj in self.projectnames:
			print('task_set_thumbnail_shot '+prj)
			task_set_thumbnail_shot(prj, events=events)
			sqh.replace_sessions()

	def version_set_shotseqname(self, events=True):
		for prj in self.projectnames:
			version_set_shotseqname(prj, events=events)

	def version_set_sizes(self, events=False):
		from qshot.entities.version.mediainfo import basj
		for prj in self.projectnames:
			basj(prj, events=events)
			sqh.replace_sessions()

	def set_sm_dop_animator(self, projectname='solan3'):
		import maintenance_sm
		maintenance_sm.set_sm_animator_dop(projectname)

	def set_shot_thumbnail(self):
		from . import maintenance_files
		for prj in self.projectnames:
			maintenance_files.set_shot_thumbnail(prj)



def cleanup_projectname(events=False, commit=True):
	# Maybe deprecate this...
	def clean(table):
		if table.__tablename__ in ('media', 'CustomColumn'):
			return
		print(' cleanup_projectname: ' + table.__tablename__)
		result = api._fnd(
			table.__tablename__,
			expressions=[
				m.or_(table.projectname == '', table.projectname == None),
				m.not_(table.project_id.in_(SKIP_PROJECT_IDS)),
			],
		)
		entities = result.execute()

		CHANGED = []
		for e in entities:
			if e['project']:
				if e['projectname'] != e['project']['code']:
					PRINT(
						"%s('%s', %s) - '%s'/'%s'"
						% (e['entity_type'], e['code'][:20], e['id'],
							e['projectname'], e['project']['code'])
					)
					CHANGED.append([e['entity_type'], e['project']['code'], e['id']])

		if CHANGED:
			PRINT('-' * 80)
			statements = []
			for entity_type, projectname, id in CHANGED:
				statements.append(
					"UPDATE %s SET projectname='%s' WHERE id=%i;"
					% (entity_type, projectname, id)
				)
			PRINT('\n'.join(statements))
			if commit:
				for statement in statements:
					api.execute_query(statement)

	for table in m._PROJECTABLE:
		clean(table)


def task_set_notecount(tasks=None, prnt=True, commit=True, events=False, precommit=True):
	from .set_notecount import set_task_notecount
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
	projects_query = (
		'SELECT Project.project_type, Project.name, Project.code, Project.id,'
		'\nCOUNT(Task.id) AS task_count, Project.status'
		'\nFROM Task'
		'\nINNER JOIN Project ON Task.project_id = Project.id'
		'\nINNER JOIN TaskGroup ON Task.taskgroup_id = TaskGroup.id'
		'\nGROUP BY Project.name ORDER BY Project.name'
	)
	if projectname:
		projects_query = projects_query.replace(
			'GROUP BY',
			(
				"WHERE projectname='%s'"
				#" AND TaskGroup.qshot_type IN ('sequence', 'asset')"
				"\n\tGROUP BY" % projectname
			),
		)
	else:
		projects_query = projects_query.replace(
			'GROUP BY',
			(
				"WHERE Project.status='Active'"
				#" AND TaskGroup.qshot_type IN ('sequence', 'asset')"
				" AND Task.project_id NOT IN (%s)\n\tGROUP BY"
				% str(SKIP_PROJECT_IDS)[1:-1]
			),
		)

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
			assthumb, taskthumb = map2(qshot.thumbnail.extract_thumbnail, (ass, t))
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
	"""
	Sets the thumbnail of a task to the corresponding thumbnail of its latest version, if the task and the version have different thumbnail_created_at timestamps.
	Args:
	    ``projectname`` (str):
		    The name of the project to set the task thumbnail. Defaults to an empty string,
			in which case the function is run on all active projects
	    ``skip_projects`` (list):
		    A list of project names to skip. Defaults to None.
	    ``declarative`` (bool):
		    Whether to execute the SQL command declaratively. Defaults to False.
	       execute_raw_sql (bool): Whether to execute the SQL command directly. Defaults to True.
	    ``commit`` (bool):
		    Whether to commit the changes. Defaults to True.
	    ``events`` (bool):
		    Whether to log events. Defaults to None.
	    ``printt`` (bool):
		     Whether to print debug information. Defaults to False.
	    ``return_records`` (bool):
		    Whether to return the modified tasks. Defaults to False.

	Returns:
	    list: A list of tuples, each containing the modified task and its new thumbnail,
		if any changes have been made. Empty list otherwise.
	""" # chatgpt comments/doc
	tm = time.time()
	qshot.sql.events.NO_EVENTS2 = not events

	# Get the IDs of the projects
	project_ids = [x.id for x in _get_projects(projectname, skip_projects)]

	# Get the shots, tasks and versions from the API
	shots = api._fnd('Shot', project_id=project_ids)
	shots.tasks
	shots.versions

	# Measure the time elapsed for the API query and print it if it exceeds 0.5 seconds
	tm = time.time() - tm
	if tm > 0.5:
		print('API query: %02f' % tm)

	changes = []

	# Iterate over the shots and their tasks
	for shot in shots:
		if not shot['tasks']:
			continue

		# Create a dict of tasks by step
		tasks_by_step = dict(((t['id'], t['step']), t) for t in shot._tasks)

		# Create a dict of versions by step
		version_by_step = dict((v['step'], v) for v in shot._versions if v['master'])

		# Iterate over each task and its step in the shot
		for (task_id, step), task in tasks_by_step.items():
			# Replace missing steps with 'anim'
			missing_steps = ('layout', 'block', 'previz', 'setup')
			for st in missing_steps:
				if step == st and step not in version_by_step:
					step = 'anim'
					break

			# Adjust the step if necessary
			if step == 'vfx' and 'vfx' not in version_by_step:
				step = 'light'

			# Fixme: Fallback to earlier step if no version  exists for a step

			# Extract the thumbnails for the task and its corresponding version
			task_thumb = qshot.thumbnail.extract_thumbnail(task['_thumbnail'])
			version_thumb = None
			if step in version_by_step:
				version_thumb = qshot.thumbnail.extract_thumbnail(
				    version_by_step[step]['_thumbnail']
				)
			else:
				# If there is no version for the current task step, find an older version
				# based on step name priority
				previous_versions = version_by_step.get('light',
				                                        version_by_step.get('anim',
				                                            version_by_step.get('block',
				                                                version_by_step.get('layout',
				                                                        version_by_step.get('animatic')))))
				if previous_versions:
					version_thumb = qshot.thumbnail.extract_thumbnail(
					    previous_versions['_thumbnail']
					)

			##if task_thumb in (None, '') and version_thumb not in (None, ''):
			##	qshot._BREAKPOINT
			##if task_thumb not in (None, '') and version_thumb in (None, ''):
			##	qshot._BREAKPOINT

			# Compare the creation dates of the task and version thumbnails
			thumb_date_task = \
				task_thumb.get('thumbnail_created_at') if task_thumb else None
			thumb_date_vers = \
				version_thumb.get('thumbnail_created_at') if version_thumb else None

			# Set the version thumbnail on the task if the thumbnails differ
			if thumb_date_task != thumb_date_vers:
				task.setattr('_thumbnail', version_thumb)
				changes.append((task, version_thumb))
				if printt:
					PRINT('Set version thumbnail on %s' % api.repr_(task))

	if changes:
		api.TaskEntity.commit()

	qshot.sql.events.NO_EVENTS2 = False
	return changes


def note_set_thumbnail(notes=None,
                       projectname='',
                       skip_projects=None,
                       commit=True,
                       events=False):
	# FixMe overlap between...
	if qshot._NAVIGATION_HELPER:
		from qshot.sql.model import Note; Note.set_thumbnail
		from qshot.api.note import _set_thumbnail_from_entity
		from qshot.sql._maintenance.maintenance import note_set_thumbnail # (uses the api function)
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

def __shot_set_thumbnail_from_version(projectnames=None, commit=False, events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	from qshot.entities.version.version_helpers import get_latest_version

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
			s._thumbnail.set_thumbnail(master['_thumbnail'])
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
			#if projectname=='solan3' and v.step=='animatic':
			#	if 'animatic4' in v.path_base:
			#		v.layer = 'animatic4'
			#		v.name = 'animatic4'
			#		v.code = v.shotname + '_animatic4'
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
	ignore = (
		312874,312877,312931,312922,312843,312923,312941,313550,312873,312878,312932,312858,312879,312924,312945,312845,312876,312925,312948,312846,312942,312860,312926,312946,312847,312927,312947,312848,312943,312944,
		312872,312883,312824,312816,312821,312815, # kajsa
		312934,312910,312853, # lystig
		314370,314352, # dykkervideo
		312856, 312935, 312851, 312936, 312829, 312852, 312903, 312949, 312819, 312906, 312912, 312862, 312828, 312854, 312826, 312938, 312822,
		312855, 312902, 312950, 314114, 314117, 317729, 317174, 317178, 312841, 313391, 312882, 312900, 312916

	)

##	['sabeltann2/hatFemaleB_model/None']
##	['spermageddon/q015.0_s003.0_cache_anim/None']


	if project_ids is None:
		projects_query, projects, project_ids = _project_tasks_query('')

	dupes = []
	dupe_names = []
	dupes_dict = {}
	all_taskgroup = {tg.id: tg for tg in api.find('TaskGroup')} # refactor this to use proper joins!

	for project in projects:
		tm = time.time()
		all_tasks = api._fnd('Task', project_id=project['id']).execute()
		print('Fetched %i tasks on project %s in %02f sec'
			  % (len(all_tasks), project['code'], time.time() - tm))
		tasks = {}
		for t in all_tasks:
			if t.id in ignore:
				continue
			tg = all_taskgroup.get(t.taskgroup_id)
			if tg and tg.qshot_type.lower() not in ('sequence', 'asset'):
				continue

			if not t.custom_task:
				key = (t['taskgroup_id'], t['sequence_id'], t['shot_id'], t['asset_id'], t['step'])
				tasks.setdefault(key, [])
				tasks[key].append(t)

		for key, tt in tasks.items():
			if len(tt) > 1:
				##if tt[0].code not in ('vase_texture', 'sewer_texture', 'office_ext_texture', ):
				dupes.append(tt)
				for x in tt:
					dupe_names.append('%s/%s (%s)' % (x.projectname, x.code, x.id))
				dupes_dict[key] = tt

	dupe_ids = {}
	if dupes:
		# _delete_dupe_tasks(dupes)
		PRINT('Found duplicate tasks')
		for dupe_set in dupes:
			if list(set([t.link_type for t in dupe_set])) in (['Asset'], ['Shot']):
				print(sorted(set(
				    [u'%s/%s/%s' % (x.projectname, x.code, x.taskgroup_id) for x in dupe_set]
				)))
			#PRINT(dupe_set)
		PRINT('')
		all_ids = []
		for dupe_set in dupes:
			PRINT("SELECT id, projectname, code, link_type, status, usernames,"
				  " retired, updated_at from Task WHERE id IN (%s);"
				  % ','.join(map2(str, [x['id'] for x in dupe_set])))
			for t in dupe_set:
				key = (t['projectname'], t['code'], t['step'])
				dupe_ids.setdefault(key, [])
				dupe_ids[key].append(t)
				all_ids.append(t['id'])
		PRINT('')
		PRINT("SELECT id, projectname, code, link_type, status, usernames, retired,"
			  " updated_at from Task WHERE id IN (%s)"
			  % ','.join(map2(str, all_ids)))

		task_ids = []
		for poop in ('asset_id', 'sequence_id', 'shot_id', 'slate_id'):
			for dupe_set in dupes:
				t = dupe_set[0]
				if all([getattr(t, poop) for t in dupe_set]):
					print(dupe_set)
					task_ids.append([t.id for t in dupe_set])
		raise MaintenanceError('Duplicate tasks: %s' % all_ids)
	else:
		PRINT('Found no dupe tasks')

def set_version_wh():
	from qshot.sql.model import Version, Project
	versions_wo_dimensions = Version.query(
		).join(
			Project
			).filter(
		Project.status=='Active',
		Version.height<2
	)
	from qshot.entities.version.mediainfo import set_version_info
	for v in versions_wo_dimensions:
		set_version_info(v)


"""
def _delete_dupe_tasks(taskgroups):
	mismatch = []
	groups = []
	for tasks in taskgroups:
		identical = True
		keys = ('status', 'usernames', 'bid_days', 'worked', 'comment', 'priority')
		values = [tasks[0][k] for k in keys]
		notes = api.
		for t in tasks[1:]:
			values2 = [t[k] for k in keys]
			if values!=values2:
				identical = False
		if identical:
			groups.append(tasks)
		else:
			mismatch.append(tasks)
	tasks
"""
def _commit():
	m.Project.commit()


if __name__=='__main__':
	find_dupe_tasks()
	task_set_thumbnail_shot()
	#task_set_thumbnail_asset({'code': 'kardemommeby', 'id': 1008})
	#cleanup_projectname()