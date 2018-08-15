import sys
import time
import datetime as dt
import cPickle

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(os, imp, startup)
# ------------------------------------------------------------------------------

import qshot
import qshot.icons2 as qicons
from qshot import sdict, Path
from qshot.sql.model import Activity
from qshot.sql.helpers import execute
import qshot.sql.events
from qshot.api.project import ProjectCache

from qshot.config_tasks import STATUSES, get_steps_all
STEPS = get_steps_all()

##    'project_gallery-add': [
##        'project_gallery', 'Project Gallery - Add items',
##        "{u} added {count} file{s} to {p}'s Project Gallery"],
##
##	'project_gallery-remove': [
##		'project_gallery', 'Project Gallery - Remove items',
##		"{u} removed {count} entries{s} from {p}'s Project Gallery"],
##
##    'gallery-show_as_imseq': [
##        'gallery', 'Show as image sequence',
##        "fisk"],

##    'shot-change_length': {
##        'name': 'Changed Length'
ACTIONS = {
    'water_purge': {
        'name': 'Purged Water {entity_code}',
        'text': ('Moved from <i>{data[sourcedir]}</i>'
                 '<br>to <i>{data[destdir]}</i>'),
        'icon': qicons.actions.kill,},

    'version_purge': {
        'name': 'Purged Version {entity_code}',
        'text': ('Moved from <i>{data[sourcedir]}</i>'
                 '<br>to <i>{data[destdir]}</i>'),
        'icon': qicons.actions.kill,},

    'shot_created': {
        'name':    'Created Shot',
        'group':   'shot_created',
        'code':    'created shot {projectname}/{code} ({id})',
        'text':    ('Length: {cut_duration} - '
                    'Cut: {cut_in}-{cut_out} - '
                    'Edit: {edit_in}-{edit_out}'),
        'icon': qicons.shotgun.Shot},

    'shot_renamed': {
        'name': 'Renamed Shot',
        'code': 'renamed Shot {projectname}/{code} ({id})',
        'text': 'From {old_value} to {new_value}',
        'icon': qicons.shotgun.Shot},

    'shot_length_changed': {
        'name': 'Changed Length',
        'code': 'shot changed length {id}',
        'text': 'From {old_value} to {new_value}',
        'icon': qicons.qshot.shot_length_change},

    'version_created': {
        'name': u'Created Version ({step})',
        'code': u'created Version {projectname}/{code} ({id})',
        'text': '{step} - Currently {length} frames, Newest frame: {newest_str}',
        'show_thumbnail': True,
        'icon': qicons.shotgun.Version},

    'link_shots':       {'icon': qicons.actions.link},
    'duplicate_shot':   {'icon': qicons.shotgun.Shot_duplicate},
    'import_edl':       {'icon': qicons.shotgun.Cut},
    'take_created':     {'icon': qicons.film.camera_negative},
    'take_shoot':       {'icon': qicons.film.camera_negative},
    'xsheet_create':    {'icon': qicons.filetypes.csv},
    'audio_create':     {'icon': qicons.filetypes.wav},
    'maya_scene_setup': {'icon': qicons.filetypes.ma},
    'version_move':     {'icon': qicons.actions.move_files},

    'take_create':       {'icon': qicons.film.camera_negative},
    # editorial_change_shot_length
    # import_shots
    # maya_create_reference
    # schedule_week
    # sequence_tasks_update
    # task_status
    # version_created
    # version_move
}

"""Dict of available activities. For example:
::

    {'shot_created': {
        'name': 'Created Shot',
        'code': 'created shot {projectname}/{code} ({id})',
        'text': ('Length: {cut_duration} - '
                 'Cut: {cut_in}-{cut_out} - '
                 'Edit: {edit_in}-{edit_out}')
    },
    'shot_renamed': {
        'name': 'Renamed Shot',
        'code': 'renamed Shot {projectname}/{code} ({id})',
        'text': 'From {old_value} to {new_value}'
    }}

"""
# UPDATE activity SET `group`='take_created' WHERE `name` LIKE 'Created Take%'


# maintenance:
"""
SELECT id,CODE,`group`,hide,retired,TEXT FROM activity WHERE TEXT LIKE '%set status on % to None'
UPDATE activity SET hide=1  WHERE TEXT LIKE '%set status on % to None'

SELECT id,CODE,`group`,hide,retired,TEXT FROM activity WHERE `entity_code` LIKE "%editorial%"
UPDATE activity SET hide=1  WHERE `entity_code` LIKE "%editorial%"
UPDATE activity SET hide=1  WHERE `entity_code` LIKE "%animatic%"
"""

def create_batch_update_activity(changes, result, what, uuid='', entities=None):
	u = username = qshot.LoggedInUser.name.capitalize()
	p = project = entities[0]['projectname'].capitalize()
	count = len(set([x['id'] for x in changes]))
	s = ['','s'][len(entities)>1]

	entry = ACTIONS.get(what)
	if not entry:
		raise qshot.ArgumentError('Unknown activity type: '+what)
	group, name, description = entry

	name = entry[0].format(**locals())
	description = entry[1].format(**locals())
	code = '%s-%s' % (group, dt.datetime.now())

	print '.'*80
	print '{group} - {code} - {name}\n{description}'.format(**locals())
	print '.'*80


def shot_created(projectname=''):
	"""Batch create Activity records for when shots are created.

	Information is extracted from the EventLog, so a new Activity will not be
	created automatically when renaming a shot"""
	group = 'shot_created'
	action = ACTIONS[group]
	qshot.sql.events .NO_EVENTS2 = True
	if projectname:
		projectstr = "projectname='%s' AND " % projectname

	shots = execute(("SELECT id, code, project_id, projectname, created_by_str,"
	                 " created_by_id, sequence_id, seqname, created_at"
	                 " FROM Shot WHERE %s retired=0") % projectstr)

	activities = execute(("SELECT shot_id FROM Activity "
	                      " WHERE %s retired=0 "
	                      " AND `group`='%s'") % (projectstr, group))
	activities = [x['shot_id'] for x in activities]
	print 'Found %i shots, %i activities' % (len(shots), len(activities))

	new_records = []
	for shot in shots:
		if shot['id'] in activities: ## shot_id in import_shot_acvtvs
			continue
		code = action['code'].format(projectname=projectname,
		                             code=shot['code'], id=shot['id'])
		activity = 	Activity(code,
		                    group = group,
		                    #_thumbnail = versions.get(shot['id'], ''),
		                    name = action['name'],
		                    created_by_str = shot['created_by_str'],
		                    created_by_id = shot['created_by_id'])
		_add_shot_data(activity, shot)
		activity.data = {'activity_created_by': 'batch %s' % qshot.__detailed_version__}

		# HACK: subtract one second from Shot.created_at, since it often has exact
		# same creation date as the first version. Just so it's oredred nicely in gui
		if shot['created_at']:
			activity.created_at = shot['created_at'] - dt.timedelta(seconds=10)
		else:
			# huh? oh well, just give it an old date so it sorts correctly
			activity.created_at = '1940-04-09'
		activity.add_to_session()
		new_records.append(activity)

	if new_records:
		Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def shot_renamed(projectname='', events=False):
	"""
	Create Activity records for cases where shots are renamed.

	Information is extracted from the EventLog, so a new Activity will not be
	created automatically when renaming a shot"""
	qshot.sql.events .NO_EVENTS2 = True
	group = 'shot_renamed'
	action = ACTIONS[group]
	if projectname:
		projectname = " AND projectname='%s'" % projectname

	querystr = ("SELECT id,old_value,new_value,entity_id,user,created_at,entity_name,projectname"
	            " FROM EventLog WHERE entity_type='Shot' AND attribute_name='code'"
	            " AND old_value IS NOT NULL"
	            ' AND new_value NOT LIKE "%%RETIRED)\'"'
	            ' AND new_value NOT LIKE "%%DELETED\'" %s' % projectname)
	events_query = execute(querystr)
	if not events_query:
		return []

	events = []
	for e in events_query:
		e['old_value'] = e['old_value'].replace("'",'')
		e['new_value'] = e['new_value'].replace("'",'')
		if e['new_value'].endswith('DELETED')\
		   or e['new_value'].endswith('RETIRED'):
			continue
		events.append(e)
		print '{projectname} {entity_name} - {old_value} > {new_value}'.format(**e)

	shot_ids = ','.join(map(str, [x['entity_id'] for x in events]))
	shots = execute(("SELECT id,code,projectname,project_id,seqname,sequence_id,retired "
	                 " FROM Shot WHERE id IN (%s)") % shot_ids)
	shots = map(sdict, shots)
	shots = dict((x.id, x) for x in shots)

	activities = execute(("SELECT event_id from Activity "
	                      "WHERE `group`='%s' %s") % (group, projectname))
	activities = [x['event_id'] for x in activities]

	new_records = []
	for event in events:
		shot = shots.get(event['entity_id'])
		if shot['retired']:
			continue
		if not shot:
			continue # huh?

		code = action['code'].format(projectname=shot['projectname'],
		                             code = shot['code'], id=shot['id'])
		text = action['text'].format(**event)

		if event['id'] in activities:
			continue

		activity = 	Activity(code,
		                        name           = action['name'],
		                    group          = group,
		                    event_id       = event['id'],
		                    created_by_str = event['user'],
		                    created_at     = event['created_at'],
		                    #created_by_id = event['created_by_id'],
		                    text           = text)
		data = _add_shot_data(activity, shot)

		activity.add_to_session()
		new_records.append(activity)

	if new_records:
		Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def __version_fix_newest(projectname=''):
	qshot.sql.events .NO_EVENTS2 = True
	# hack fix, sync Activity.updated, Version.newest
	from qshot.sql.model import Activity

	group = 'version_created'
	action = ACTIONS[group]

	if projectname:
		projectstr = " AND projectname='%s'" % projectname

	version_columns = ','.join(['id', 'newest'])
	versions = execute(('SELECT id, newest FROM version WHERE retired=0 %s'
	                    % (projectstr)))
	print '%i VERSIONS' % len(versions)

	activities = Activity.find(Activity.projectname==projectname,
	                           Activity.group=='version_created')
	activities = dict((x.version_id,x) for x in activities)
	print '%i ACTIVITIES' % len(activities)
	for i,v in enumerate(versions):
		ac = activities.get(v['id'])
		if ac:
			ac.date1 = v['newest']
			if i % 1000==0:
				print i, len(activities)
	print i, len(activities)
	ac.commit()

##	activities = execute('SELECT version_id,  FROM activity '
##		                 "WHERE `group`='%s' %s" % (group, projectname))
##	activities = [x['version_id'] for x in activities]

def version_created(projectname=''):
	"""Extract activities from EventLog"""
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created'
	action = ACTIONS[group]
	if projectname:
		projectstr = " AND projectname='%s'" % projectname

	version_columns = ','.join(['code', 'id', 'project_id', 'shotname', 'shot_id',
	                            'newest','created_by_str','created_at','created_by_id',
	                            'projectname','step', '_thumbnail', 'length'])
	versions = execute(('SELECT %s FROM version WHERE retired=0 %s'
	                    % (version_columns, projectstr)))

	activities = execute('SELECT version_id FROM activity '
	                     "WHERE `group`='%s' %s" % (group, projectstr))
	activities = [x['version_id'] for x in activities]

	new_records = []
	for version in versions:
		if version['id'] not in activities:
			version_data = dict((x, version[x]) for x in ['newest', 'step', 'length'])
			version_data['newest_str'] = \
			    '{newest} {day}, {year}'.format(newest = version['newest'].strftime('%B'),
			                                    day = int(version['newest'].strftime('%d')),
			                                    year = version['newest'].strftime('%Y'))
			version_data['activity_created_by'] = 'batch %s' %qshot.__detailed_version__

			activity = 	Activity(action['code'].format(**version),
			                        group       = group,
			                        name        = ACTIONS[group]['name'].format(**version),
			                        _thumbnail  = version['_thumbnail'],
			                        entity_type = 'Version',
			                        entity_code = version['code'],
			                        entity_id   = version['id'],
			                        project_id  = version['project_id'],
			                        projectname = version['projectname'],
			                        shot_code   = version['shotname'],
			                        shotname    = version['shotname'],
			                        shot_id     = version['shot_id'],
			                        version_code= version['code'],
			                        version_id  = version['id'],
			                        text        = ACTIONS[group]['text'].format(**version_data),
			                        created_by_str = version['created_by_str'],
			                        created_at     = version['created_at'],
			                        created_by_id  = version['created_by_id'],
			                        )
			activity.add_to_session()
			new_records.append(activity)

	if new_records:
		Activity.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return new_records


def version_updated(projectname=''):
	"""Extract activities from EventLog"""
	# We don't create a new Activity for Version updates, since this would
	# just give us thousand of nearly identical activities. instead, we simply
	# update the existing Activity with the date and current length of the
	# version

	# fixme: What's date1?
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created'
	action = ACTIONS[group]
	if projectname:
		project_clause = " AND projectname='%s'" % projectname
	version_columns = ','.join(['code', 'id', 'project_id', 'shotname', 'shot_id',
	                            'newest','created_by_str','created_at','created_by_id',
	                            'projectname','step', '_thumbnail', 'length'])

	versions = execute(("SELECT %s FROM VERSION WHERE newest > created_at %s")
	                   % (version_columns, project_clause))

	activities = Activity.find(Activity.projectname==projectname,
	                           Activity.group=='version_created')
	activities = dict((x.version_id, x) for x in activities)

	updated = []
	for version in versions: ## version=versions[0]
		ac = activities.get(version['id'])
		if ac and ac.date1 != version['newest']:
			print 'update %s, %s - %s, %s' % (ac.name, version['newest'], ac.date1, ac.text)

			ac.name = ac.name.replace('Created ','Updated ')
			ac.code = ac.code.replace('created ','updated ')
			ac.date1 = version['newest'] #
			updated.append(ac)

			version_data = dict((x, version[x]) for x in ['step', 'length'])
			version_data['newest_str'] = \
			    '{newest} {day}, {year}'.format(newest = version['newest'].strftime('%B'),
			                                    day = int(version['newest'].strftime('%d')),
			                                    year = version['newest'].strftime('%Y'))
			version_data['activity_created_by'] = 'batch %s' %qshot.__detailed_version__

			ac.text = ('{step} - {length} frames,'
			           ' Newest frame: {newest_str}').format(**version_data)
			print ac.name, ac.text

	if updated:
		Activity.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return updated

def take_shoot(projectname):
	"""Extract activities from EventLog"""
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created'
	action = ACTIONS[group]

##	columns = ','.join(['code', 'id', 'project_id', 'shotname', 'started', 'finished',
##	                            'layer','takenum','exposures','length_xsheet',
##	                            'length_real'])
##	versions = execute(('SELECT %s FROM Take WHERE projectname="%s"'
##	                    % (columns, projectname)))
	from qshot.sql.model import Take
	takes = Take.find(Take.projectname==projectname,
	                  Take.started != None,
	                  joinedload=['shots'])
	takes = [t.extract() for t in takes]
	takes = map(sdict, takes) # avoid a million extra Sqa queries

	take_shot_ids = {}
	for t in takes:
		if t.shots:
			take_shot_ids[t.id] = t.shots[0]['id']
		else:
			take_shot_ids[t.id] = None

	activities = Activity.find(Activity.group=='take_shoot',
	                           Activity.code.notlike('Finished%'),
	                           Activity.projectname=='solan3')
	by_take = {}
	for ac in activities:
		if ac.entity_id in by_take:
			print 'ERROR: duplicate entries'
		by_take[ac.entity_id] = ac

	new_records, updated_records = [], []

	for take in takes: # entity = takes[0]
		#for operation in ('started', 'finished'):
		#if not take.started and not take.finished:
		ac = by_take.get(take.id)
		UPDATE = False
		if not ac:
			ac = Activity('take_shoot %s' % take.code,
			              group = 'take_shoot',
			              name        = '',
			              _thumbnail  = take['_thumbnail'],
			              entity_type = 'Take',
			              entity_code = take['code'],
			              entity_id   = take['id'],
			              project_id  = take['project_id'],
			              projectname = take['projectname'],
			              shot_code   = take['shotname'],
			              shotname    = take['shotname'],
			              take_code   = take['code'],
			              take_id     = take['id'],
			              #created_by_str = ake['created_by_str'],
			              #created_at     = ake['created_at'],
			              #created_by_id  = ake['created_by_id'],
			              )
			if take.shots:
				ac.shot_id = take.shots[0]['id']
			UPDATE = True

		if take.finished:
			if not ac.name.startswith('Finished'):
				ac.name = 'Finished shooting %s, take %i' % (take.layer, take.takenum)
				ac.text = ('{length_real} frames -'
				           ' Animator: {animator} -'
				          ' DOP: {lighting_camera}').format(**take)
				UPDATE = True
			ac.created_by_str = ''
			ac.created_at     = take.finished
			ac.created_by_id  = None
		elif take.started:
			#if not ac.name.startswith('Shooting'):
			ac.name = 'Shooting %s, take %i' % (take.layer, take.takenum)
			ac.text = '{length_real} frames - Animator: {animator} - DOP: {lighting_camera}'.format(**take)

			ac.created_by_str = ''
			ac.created_at     = take.started
			ac.created_by_id  = None

		if UPDATE:
			data = dict((k, take[k]) for k in ['animator',
			                                   'code',
			                                     'finished',
			                                     'layer',
			                                     'length_real',
			                                     'length_xsheet',
			                                     'lighting_camera',
			                                     'path_base',
			                                     'sequence_id',
			                                     'shotname',
			                                     'started',
			                                     'takenum',])

			ac.data = data

			print take.code, ac.name, '-', ac.text
			if not ac.id:
				ac.add_to_session()
				new_records.append(ac)
			else:
				updated_records.append(ac)

	Activity.commit(catch_errors=False)
	qshot.sql.events.NO_EVENTS2 = False
	return new_records, updated_records




def shot_length_changed(projectname):
	"""Extract changes to ``Shot.cut_duration`` activities from EventLog"""

	query = """SELECT id, user,entity_name,old_value,new_value,entity_id,created_at FROM eventlog
		WHERE projectname = '%s'
		AND entity_type='Shot'
		AND attribute_name = 'cut_duration'
		    AND old_value > 0
		    AND new_value > -1
		AND old_value IS NOT NULL
		    ORDER BY entity_id, created_at""" % projectname
	events = execute(query)
	group = 'shot_length_changed'
	ACTION = ACTIONS[group]

	activities = execute(('SELECT shot_id, created_by_str, created_at FROM activity '
	                      'WHERE projectname="%s" '
	                      'AND `group` = "%s"') % (projectname, group))
	activities = [(x['created_at'],x['shot_id']) for x in activities]

	new_records = []
	for event in events:
		code = ACTION['code'].format(**event)
		if (event['created_at'], event['entity_id']) in activities:
			continue
		projectcache = ProjectCache()
		activity   =   Activity(code,
		                        name        = ACTION['name'],
		                        group       = group,
		                        entity_type = 'Shot',
		                        entity_code = event['entity_name'],
		                        entity_id   = event['entity_id'],
		                        project_id  = projectcache.get_project(projectname)['id'],
		                        projectname = projectname,
		                        shotname    = event['entity_name'],
		                        shot_code   = event['entity_name'],
		                        shot_id     = event['entity_id'],
		                        text        = ACTION['text'].format(**event),
		                        data        = event,
		                        created_by_str = event['user'],
		                        created_at     = event['created_at'])
		event['activity_created_by'] = 'batch ' + qshot.__detailed_version__
		new_records.append(activity)
		activity.add_to_session()
		print 'shot_length_changed:', projectname, event['entity_name'], ACTION['text'].format(**event)

	if new_records:
		Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def _add_shot_data(activity, shot):
	activity.entity_type = 'Shot'
	activity.entity_code = shot['code']
	activity.entity_id   = shot['id']
	activity.project_id  = shot['project_id']
	activity.projectname = shot['projectname']
	activity.sequence_id = shot.get('sequence_id')
	activity.seqname     = shot.get('seqname')
	activity.shotname    = shot['code']
	activity.shot_code   = shot['code']
	activity.shot_id     = shot['id']
	data = {}
	for k, v in shot.items():
		if k in ('_thumbnail audio audio_offset created_at created_by_id'
		         ' created_by_str cut_duration cut_in cut_order cut_out'
		         ' edit_in edit_out id projectname seconds seqname').split(' '):
			data[k] = v
	return data

	return header + '\n'.join(html)

##def _event_cleanup(event):
##	if event['old_value']:
##		event['old_value'] = event['old_value'].replace("'",'')
##	if event['new_value']:
##		event['new_value'] = event['new_value'].replace("'",'')

def _get_status_name(code):
	status = STATUSES.get(code)
	if status:
		return status.name# or e['new_status'].code
	else:
		return code

def _get_step_name(code):
	step = STEPS.get(code)
	if step:
		return step.name# or e['new_status'].code
	else:
		return code


##import qshot
##from qshot.sql.helpers import execute
##from qshot.api.project import ProjectCache
##from qshot.sql.model import Activity
##from qshot.config_tasks import STATUSES, get_steps_all
##STEPS = get_steps_all()

class TaskStatus(object):
	_eventlog_query = """
    SELECT 	EventLog.projectname,
            EventLog.id,
            EventLog.created_at,
            EventLog.user,
            EventLog.old_value,
            EventLog.new_value,
            EventLog.entity_id AS task_id,
            Task.{link_type}_id AS linked_entity_id,
            Task.code    AS task_code,
            Task.step    AS task_step
    FROM EventLog, Task
    WHERE EventLog.entity_type    = 'Task'
      AND EventLog.attribute_name = 'status'
      AND EventLog.entity_id      = Task.id
      AND Task.{link_type}_id IS NOT NULL
     {project}{latest}
    """ # AND Task.code LIKE 'q012.0_s001.0%'

	def __init__(self, projectname, link_type, dry_run=False):
		if projectname:
			self.project = ProjectCache().get_project(projectname)
		else:
			self.project = None

		self.events = None
		self.dry_run = dry_run
		self.link_type = link_type
		self.result = {'activity_count': 0, 'event_count': 0}


	def get_latest_activity_id(self):
		"""
		Get the EventLog id for the latest event that has been saved as an Activity.
		We will create Activity entries for all events newr than that one.
		"""
##		if self.project:
##			project_clause = (" AND project_id='%s' " % self.project['id']
##			                  if self.project else '')
##		else:
##			project_clause = ''

		querystr = ("SELECT event_id FROM Activity"
		            "\n WHERE `group`='task_status'"
		            "\n AND {link_type}_id IS NOT NULL {project_clause}"
		            "\n ORDER BY event_id DESC LIMIT 1"
		            ).format(link_type = self.link_type.lower(),
		                     project_clause = (" AND project_id=%s " % self.project['id']
		                                       if self.project else ''))
		latest_logged = execute(querystr)

		self.start_at_id = (latest_logged[0]['event_id']
		                    if latest_logged else None)
		return self.start_at_id

	def get_events(self, start_at=None):
		"""
		Get all task EventLog records whose id is higher than the latest one that
		has been registered as an Activity.
		"""
		start_at = start_at or self.get_latest_activity_id()

		querystr = self._eventlog_querystr(start_at)
		events = execute(querystr.strip())

		self.events = events
		return events

	def _eventlog_querystr(self, start_at):
		project = (" AND EventLog.project_id=%i " % self.project['id']
		           if self.project else '')
		latest = (('AND EventLog.id > %i' % start_at)
		          if start_at else '')
		querystr = self._eventlog_query.format(project=project,
		                                       latest=latest,
		                                       link_type=self.link_type)
		return '\n'.join([x.replace('\t', '', 1) for x in querystr.split('\n')])

	def execute(self, start_at=None, latest_only=True):
		if start_at or not latest_only:
			activity_query = ('SELECT event_id FROM Activity WHERE project_id=%i AND `group`="task_status"'
			                  % self.project['id'])
			activities = execute(activity_query)
			activities = [x['event_id'] for x in activities]
		else:
			activities = None

		if not latest_only:
			events = self.get_events(-1)
		else:
			events = self.events or self.get_events(start_at)

		if not events:
			print 'TaskStatus: No new events'
			return []

		new_activities = []
		booger = 0
		for i,e in enumerate(events):
			if activities and e['id'] in activities:
				# An Activity entry already exists for this event
				print 'SKIP %s %s %s' % (e['task_code'], e['created_at'], e['user'])
				continue

			project = ProjectCache().get_project(e['projectname'])
			e['step_name'] = _get_step_name(e['task_step'])
			e['User'] = e['user'].capitalize()

			if e['old_value']:
				e['old_value'] = e['old_value'].replace("'",'')
			if e['new_value']:
				e['new_value'] = e['new_value'].replace("'",'')
				e['new_status_name'] = _get_status_name(e['new_value'])

			if e['old_value'] in ('', None) and  e['new_value'] in ('', None):
				continue

			e['action'] = 'changed' if e['old_value'] else 'set'
			text = '{task_code} - {User} {action} status on {step_name} to {new_status_name}'.format(**e)

			name = 'Changed status on Task %s/%s' % (e['projectname'], e['task_code'])
			activity = 	Activity(name,
			                        group = 'task_status',
			                    entity_type = 'Shot',
			                    entity_code = e['task_code'],
			                    entity_id   = e['task_id'],
			                    project_id  = project['id'],
			                    projectname = e['projectname'],
			                    text        = text,
			                    data        = e,
			                    event_id    = e['id'],
			                    created_by_str = e['user'],
			                    created_at = e['created_at'])
			if self.link_type=='Shot':
				activity.shot_id = e['linked_entity_id']
			elif self.link_type=='Asset':
				activity.asset_id = e['linked_entity_id']
			else:
				self

			new_activities.append(activity)
			qshot.PRINT(name, 'Activity on task %s' % e['task_id'])

			for k in ('new_status_name','projectname','step_name','User'):
				activity.data.pop(k,'')
			print '\n%s\n    %s'% (activity, text)
			if self.dry_run:
				print '\n%s\n    %s'% (activity, text)
			else:
				activity.add_to_session()
				if i>0 and i % 1000 == 0:
					print i,'of',len(events)
					activity.commit()

		if not self.dry_run and new_activities:
			Activity.commit()
		self.new_activities = new_activities
		self.result = {
		    'activity_count': len(new_activities),
		    'event_count': len(events)}
		return new_activities


def asset_published():
	qshot.sql.events.NO_EVENTS2 = True
	group = 'asset_published'

	# PublishEvent.query(joinedload=['assets']).filter(PublishEvent.message=='publish', PublishEvent.link_type=='Asset')
	querystr = """
SELECT `Asset_1`.id AS asset_id, `Asset_1`.code AS asset_code, `publishevent`.*
FROM   `publishevent`
       LEFT OUTER JOIN (`x_asset_publishevent` AS `x_Asset_PublishEvent_1`
                        INNER JOIN `asset` AS `Asset_1`
                                ON `Asset_1`.id = `x_Asset_PublishEvent_1`.`asset_id`)
                    ON `publishevent`.id = `x_Asset_PublishEvent_1`.`publishevent_id`
WHERE  ( `publishevent`.retired != 1 OR `publishevent`.retired IS NULL )
       AND `publishevent`.message = 'publish'
       AND `publishevent`.link_type = 'Asset'"""
	publishes = execute(querystr)

	activities = execute("SELECT publishevent_id FROM Activity WHERE publishevent_id IS NOT NULL")
	activities = [x['publishevent_id'] for x in activities]

	new_records = []
	for pub in publishes: # pub=publishes[0]
		#if 'zebrajenta' not in pub['filename']:
		#	continue
		if pub['id'] not in activities:
			text = 'Published %s' % pub['filename']
			##_unpickle(pub)
			new_records.append(pub['data'])
			print 'published %s' % pub['code']

			pubdata = dict((k,pub[k]) for k in ('sourcefile_date','step','message','filename',
			                                    'software', 'path_base','snapshot_dir'))

			data  = dict(code       = 'published %s' % pub['code'],
			             #text        = 'Published %s' % qshot.Path(pub['path_full']).name,
			             group       = group,
			             data        = pubdata,
			             _thumbnail  = pub['_thumbnail'],
			             entity_type = 'PublishEvent',
			             entity_code = pub['code'],
			             entity_id   = pub['id'],
			             publishevent_id = pub['id'],
			             asset_id    = pub['asset_id'],
			             projectname = pub['projectname'],
			             created_by_str = pub['created_by_str'],
			             created_at     = pub['created_at'],
			             created_by_id  = pub['created_by_id'])
			activity = 	Activity(**data)
			activity.add_to_session()
			new_records.append(activity)

	if new_records:
		Activity.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return new_records


def main(what):
	import qshot.sql.model as m
	DRY_RUN = False
	active_projects = ['qshot_test_project', 'sabeltann']
	active_projects = ['qshot_test_project']#, 'kutoppen', 'solan3', 'sabeltann']
	#active_projects = ['solan3']
	CONFIG = {
	    'task_status':         active_projects,
	    'asset_published':     active_projects,
	    'take_shoot':          ['solan3'],
	    'shot_created':        active_projects,
	    'version_created':     active_projects,
	    'version_updated':     active_projects,
	    'shot_length_changed': active_projects,
	    'shot_renamed':        active_projects
	}

	result = dict((k, {}) for k in CONFIG.keys())

	if what==['all'] or 'task_status' in what:
		tm_task_status = time.time()
		for project in CONFIG['task_status']:
			tm = time.time()

			ts = TaskStatus(project, 'Shot', DRY_RUN)
			result['task_status/%s/Shot' % project] = ts.execute()
			m.Activity._replace_sessions(print_=False)

			print "\nACTIVITY: task_status('%s', 'Shot'): %s sec - %i entries" \
				  % (project, round(time.time()-tm, 3), ts.result['activity_count'])
			tm = time.time()

			ts = TaskStatus(project, 'Asset', DRY_RUN)
			result['task_status/%s/Asset' % project] = ts.execute()
			m.Activity._replace_sessions(print_=False)

			print "\nACTIVITY: task_status('%s', 'Asset'): %s sec - %i entries" \
				      % (project, round(time.time()-tm, 3), ts.result['activity_count'])
		print "\nACTIVITY: task_status total: %s" % round(time.time()-tm_task_status, 3)

	# No more SM activities :-(
	##if what==['all'] or 'take_shoot' in what:
	##	for project in CONFIG['take_shoot']:
	##		tm = time.time()
	##		result['take_shoot'] = take_shoot(project)
	##		print "\nACTIVITY: take_shoot('%s'): %s sec - Created %i, updated %i entries" \
	##			  % (project, round(time.time()-tm, 3),
	##			     len(result['take_shoot'][0]),
	##			     len(result['take_shoot'][1]))
	##		m.Activity._replace_sessions(print_=False)

	# shot_created
	if what==['all'] or 'shot_created' in what:
		for project in CONFIG['shot_created']:
			tm = time.time()
			result['shot_created'] = shot_created(project)
			print "\nACTIVITY: shot_created('%s'): %s sec - %i entries" \
				  % (project, round(time.time()-tm, 3), len(result['shot_created']))
			m.Activity._replace_sessions(print_=False)


	# version_created
	if what==['all'] or 'version_created' in what:
		for project in CONFIG['version_created']:
			tm = time.time()
			result['version_created'] = version_created(project)
			print "\nACTIVITY: version_created('%s'): %s sec - %i entries" \
				  % (project, round(time.time()-tm, 3), len(result['version_created']))
			m.Activity._replace_sessions(print_=False)


	# version_updated
	if what==['all'] or 'version_updated' in what:
		for project in CONFIG['version_updated']:
			tm = time.time()
			result['version_updated'] = version_updated(project)
			print round(time.time()-tm, 3)
			print "\nACTIVITY: version_updated('%s'): %s sec - %i entries" \
				  % (project, round(time.time()-tm, 3), len(result['version_updated']))
			m.Activity._replace_sessions(print_=False)


	if what==['all'] or 'asset_published' in what:
		tm = time.time()
		result['asset_published'] = asset_published()
		print "\nACTIVITY: asset_published(): %s sec - %i entries" \
			  % (round(time.time()-tm, 3), len(result['asset_published']))
		m.Activity._replace_sessions(print_=False)

	for project in CONFIG['shot_renamed']:
		tm = time.time()
		result['shot_renamed'] = shot_renamed(project)
		print "shot_renamed('%s'): %s sec - %i entries" \
			  % (project, round(time.time()-tm, 3), len(result['shot_renamed']))
		tm = time.time()

	for project in CONFIG['shot_length_changed']:
		tm = time.time()
		result['shot_length_changed'] = shot_length_changed(project)
		print "shot_length_changed('%s'): %s sec - %i entries" \
			  % (project, round(time.time()-tm, 3), len(result['shot_length_changed']))
		tm = time.time()


if __name__=='__main__':
	while 1:
		what = ['all'] if len(sys.argv)==1 else sys.argv[1:]
		main(what)
		print dt.datetime.now()
		time.sleep(600)



"""
shot_length_changed('sabeltann'): 24.952 sec - 114 entries
shot_length_changed: sabeltann q005.0_s002.0 From 24 to 33
shot_length_changed: sabeltann q005.0_s002.0 From 33 to 24
shot_length_changed: sabeltann q005.0_s003.0 From 145 to 152
shot_length_changed: sabeltann q005.0_s003.0 From 152 to 154
shot_length_changed: sabeltann q005.0_s003.0 From 154 to 145
shot_length_changed: sabeltann q005.0_s004.0 From 55 to 62
shot_length_changed: sabeltann q005.0_s004.0 From 62 to 55
shot_length_changed: sabeltann q005.0_s004.0 From 62 to 55
shot_length_changed: sabeltann q005.0_s005.0 From 28 to 249
shot_length_changed: sabeltann q005.0_s022.0 From 85 to 95
shot_length_changed: sabeltann q005.0_s022.0 From 95 to 85
shot_length_changed: sabeltann q005.0_s025.0 From 221 to 87
shot_length_changed: sabeltann q005.0_s029.0 From 82 to 228
shot_length_changed: sabeltann q005.0_s030.0 From 147 to 146
shot_length_changed: sabeltann q005.0_s030.0 From 202 to 147
shot_length_changed: sabeltann q005.0_s031.0 From 13 to 70
shot_length_changed: sabeltann q005.0_s031.0 From 70 to 69
shot_length_changed: sabeltann q005.0_s034.0 From 37 to 34
shot_length_changed: sabeltann q005.0_s035.0 From 42 to 136
shot_length_changed: sabeltann q005.0_s041.0 From 32 to 122
shot_length_changed: sabeltann q007.0_s012.0 From 36 to 77
shot_length_changed: sabeltann q012.0_s002.0 From 21 to 30
shot_length_changed: sabeltann q012.0_s011.0 From 90 to 182
shot_length_changed: sabeltann q024.0_s001.0 From 122 to 22
shot_length_changed: sabeltann q024.0_s001.0 From 122 to 92
shot_length_changed: sabeltann q024.0_s001.0 From 22 to 122
shot_length_changed: sabeltann q024.0_s001.0 From 92 to 93
shot_length_changed: sabeltann q024.0_s001.0 From 93 to 122
shot_length_changed: sabeltann q024.0_s002.0 From 100 to 170
shot_length_changed: sabeltann q024.0_s003.0 From 155 to 85
shot_length_changed: sabeltann q024.0_s003.0 From 85 to 77
shot_length_changed: sabeltann q024.0_s004.0 From 107 to 115
shot_length_changed: sabeltann q024.0_s010.0 From 39 to 267
shot_length_changed: sabeltann q026.0_s001.0 From 56 to 141
shot_length_changed: sabeltann q026.0_s008.0 From 42 to 38
shot_length_changed: sabeltann q026.0_s009.0 From 70 to 43
shot_length_changed: sabeltann q026.0_s009.5 From 31 to 30
shot_length_changed: sabeltann q026.0_s010.0 From 35 to 157
shot_length_changed: sabeltann q026.0_s018.0 From 35 to 32
shot_length_changed: sabeltann q026.0_s019.0 From 39 to 32
shot_length_changed: sabeltann q026.0_s020.0 From 24 to 17
shot_length_changed: sabeltann q026.0_s021.0 From 18 to 12
shot_length_changed: sabeltann q026.0_s028.0 From 177 to 91
shot_length_changed: sabeltann q026.0_s029.0 From 60 to 52
shot_length_changed: sabeltann q026.0_s031.0 From 42 to 66
shot_length_changed: sabeltann q028.0_s001.0 From 168 to 248
shot_length_changed: sabeltann q030.0_s001.0 From 100 to 85
shot_length_changed: sabeltann q030.0_s002.0 From 24 to 156
shot_length_changed: sabeltann q030.0_s002.0 From 43 to 24
shot_length_changed: sabeltann q030.0_s003.0 From 109 to 132
shot_length_changed: sabeltann q030.0_s004.0 From 149 to 142
shot_length_changed: sabeltann q030.0_s005.0 From 209 to 63
shot_length_changed: sabeltann q030.0_s007.0 From 102 to 126
shot_length_changed: sabeltann q035.0_s016.0 From 74 to 66
shot_length_changed: sabeltann q035.0_s018.0 From 85 to 80
shot_length_changed: sabeltann q035.0_s019.0 From 57 to 37
shot_length_changed: sabeltann q036.0_s001.0 From 152 to 170
shot_length_changed: sabeltann q036.0_s001.0 From 170 to 152
shot_length_changed: sabeltann q036.0_s001.0 From 170 to 188
shot_length_changed: sabeltann q036.0_s001.0 From 188 to 198
shot_length_changed: sabeltann q036.0_s001.0 From 198 to 170
shot_length_changed: sabeltann q036.0_s001.0 From 209 to 170
shot_length_changed: sabeltann q036.0_s001.0 From 227 to 209
shot_length_changed: sabeltann q036.0_s001.0 From 84 to 227
shot_length_changed: sabeltann q038.0_s001.0 From 86 to 143
shot_length_changed: sabeltann q038.0_s003.0 From 292 to 278
shot_length_changed: sabeltann q038.0_s004.0 From 248 to 262
shot_length_changed: sabeltann q038.0_s004.0 From 262 to 179
shot_length_changed: sabeltann q038.0_s004.5 From 200 to 84
shot_length_changed: sabeltann q038.0_s004.5 From 84 to 83
shot_length_changed: sabeltann q039.0_s001.0 From 58 to 74
shot_length_changed: sabeltann q039.0_s002.0 From 108 to 124
shot_length_changed: sabeltann q039.0_s015.0 From 143 to 155
shot_length_changed: sabeltann q039.0_s016.0 From 62 to 50
shot_length_changed: sabeltann q039.0_s021.0 From 116 to 309
shot_length_changed: sabeltann q039.0_s021.0 From 309 to 250
shot_length_changed: sabeltann q041.0_s007.0 From 118 to 119
shot_length_changed: sabeltann q041.0_s007.0 From 32 to 118
shot_length_changed: sabeltann q041.0_s009.0 From 148 to 106
shot_length_changed: sabeltann q041.0_s018.0 From 86 to 363
shot_length_changed: sabeltann q063.0_s002.0 From 45 to 79
shot_length_changed: sabeltann q063.0_s003.0 From 85 to 51
shot_length_changed: sabeltann q063.0_s004.0 From 36 to 60
shot_length_changed: sabeltann q063.0_s014.0 From 28 to 256
shot_length_changed: sabeltann q063.0_s016.0 From 180 to 76
shot_length_changed: sabeltann q063.0_s016.5 From 103 to 104
shot_length_changed: sabeltann q064.0_s005.0 From 74 to 88
shot_length_changed: sabeltann q064.0_s006.0 From 114 to 52
shot_length_changed: sabeltann q064.0_s006.0 From 128 to 114
shot_length_changed: sabeltann q090.0_s002.0 From 222 to 345
shot_length_changed: sabeltann q090.0_s005.0 From 123 to 363
shot_length_changed: sabeltann q502.0_s002.0 From 15 to 240
shot_length_changed: sabeltann q502.0_s004.0 From 101 to 150
shot_length_changed: sabeltann q502.0_s014.5 From 401 to 201
shot_length_changed: sabeltann q502.0_s015.0 From 600 to 40
shot_length_changed: sabeltann q502.0_s017.0 From 24 to 93
shot_length_changed: sabeltann q502.0_s018.0 From 1000 to 201
shot_length_changed: sabeltann q502.0_s024.0 From 40 to 56
shot_length_changed: sabeltann q502.0_s026.0 From 1300 to 200
shot_length_changed: sabeltann q502.0_s026.0 From 200 to 117
shot_length_changed: sabeltann q502.0_s026.0 From 300 to 1300
shot_length_changed: sabeltann q502.0_s032.0 From 116 to 131
shot_length_changed: sabeltann q502.0_s032.0 From 116 to 16
shot_length_changed: sabeltann q502.0_s032.0 From 131 to 116
shot_length_changed: sabeltann q502.0_s032.0 From 16 to 116
shot_length_changed: sabeltann q502.0_s035.0 From 24 to 25
shot_length_changed: sabeltann q502.0_s035.0 From 25 to 41
shot_length_changed: sabeltann q502.0_s035.0 From 25 to 41
shot_length_changed: sabeltann q502.0_s035.0 From 25 to 99
shot_length_changed: sabeltann q502.0_s035.0 From 41 to 25
shot_length_changed: sabeltann q502.0_s035.0 From 41 to 25
shot_length_changed: sabeltann q502.0_s038.0 From 401 to 121
shot_length_changed: sabeltann q502.0_s051.0 From 266 to 227
shot_length_changed: sabeltann q502.0_s064.0 From 200 to 70
"""