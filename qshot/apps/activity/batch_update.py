from __future__ import print_function

import sys
import time
import datetime as dt

# ------------------------------------------------------------------------------
# set sys.path
if __name__=='__main__':
	import os, imp
	print('python "' + '" "'.join(sys.argv) + '"')
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(os, imp, startup)
# ------------------------------------------------------------------------------

import qshot
import qshot.constants as c
from qshot.qsix import cPickle, map2
if qshot._FEED:
	from qshot.sql.model import Feed as FEEDTABLE
	FEED = 'Feed'
else:
	from qshot.sql.model import Activity as FEEDTABLE
	FEED = 'Activity'

import qshot.icons2 as qicons
from qshot import sdict, Path, api
import qshot.sql.events
import qshot.sql.helpers as sqh
from qshot.api.cache import ProjectCache

from qshot.config.tasks import STATUSES, get_steps_all
STEPS = get_steps_all()
DRY_RUN = False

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


# Dict of available activities, with text templates, icon to show in gui and more.
# This thing does too much
ACTIONS = {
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

    'take_create':       {'icon': qicons.film.camera_negative}
}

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
		raise qshot.exc.ArgumentError('Unknown activity type: '+what)
	group, name, description = entry

	name = entry[0].format(**locals())
	description = entry[1].format(**locals())
	code = '%s-%s' % (group, dt.datetime.now())

	print('.'*80)
	print('{group} - {code} - {name}\n{description}'.format(**locals()))
	print('.'*80)


def shot_created(project):
	"""Batch create Feed records for when shots are created.

	Information is extracted from the EventLog, so a new Feed will not be
	created automatically when renaming a shot"""
	group = 'shot_created'
	action = ACTIONS[group]
	qshot.sql.events .NO_EVENTS2 = True

	project = ProjectCache.get(project)
	project_clause = "project_id='%s' AND " % project.id
	print("shot_created('%s')" % project.code)

	shots = api.execute_query(("SELECT id, code, project_id, projectname, created_by_str,"
	                            " created_by_id, sequence_id, seqname, created_at"
	                            " FROM Shot WHERE %s retired=0") % project_clause)

	activities = api.execute_query(("SELECT shot_id FROM %s "
	                                " WHERE %s retired=0 "
	                                " AND `group`='%s'") % (FEED, project_clause, group))
	activities = [x['shot_id'] for x in activities]
	print('shot_created: Found %i shots, %i activities' % (len(shots), len(activities)))

	new_records = []
	for shot in shots:
		if shot['id'] in activities: ## shot_id in import_shot_acvtvs
			continue
		code = action['code'].format(projectname=project.code,
		                             code=shot['code'], id=shot['id'])
		activity = FEEDTABLE(code,
		                    group = group,
		                    #_thumb nail = versions.get(shot['id'], ''),
		                    name = action['name'],
		                    created_by_str = shot['created_by_str'],
		                    created_by_id = shot['created_by_id'])
		_add_shot_data(activity, shot)
		activity.data = {'activity_created_by': 'batch %s' % qshot.__version__}

		# HACK: subtract one second from Shot.created_at, since it often has exact
		# same creation date as the first version. Just so it's oredred nicely in gui
		if shot['created_at']:
			activity.created_at = shot['created_at'] - dt.timedelta(seconds=10)
		else:
			# huh? oh well, just give it an old date so it sorts correctly
			activity.created_at = '1940-04-09'
		if not DRY_RUN:
			activity.add_to_session()
		new_records.append(activity)

	if new_records:
		for ac in new_records:
			print('shot_created%s: %s (created_at=%s)'% (' (dry run)' if DRY_RUN else '',
			                                             ac, ac.created_at))
		if not DRY_RUN:
			FEEDTABLE.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def shot_renamed(project):
	"""
	Create Feed records for cases where shots are renamed.

	Information is extracted from the EventLog, so a new Feed record will not be
	created automatically when renaming a shot"""
	qshot.sql.events .NO_EVENTS2 = True
	group = 'shot_renamed'
	action = ACTIONS[group]

	project = ProjectCache().get(project)
	print("shot_renamed('%s')" % project.code)

	querystr = ("SELECT id,old_value,new_value,entity_id,user,created_at,entity_name,projectname"
	            " FROM EventLog"
	            " WHERE project_id=%s"
	            " AND old_value IS NOT NULL"
	            " AND entity_type='Shot'"
	            " AND attribute_name='code'") % project.id
	##print(querystr)
	events_query = api.execute_query(querystr)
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
		##print('{projectname} {entity_name} - {old_value} > {new_value}'.format(**e))

	shot_ids = ','.join(map2(str, [x['entity_id'] for x in events]))
	shots = api.execute_query(("SELECT id, code, project_id, projectname, seqname, sequence_id, retired "
	                           " FROM Shot WHERE id IN (%s)") % shot_ids)
	shots = map2(sdict, shots)
	shots = dict((x.id, x) for x in shots)

	activities = api.execute_query(("SELECT event_id from %s "
	                                "WHERE project_id=%i AND `group`='%s'")
	                               % (FEED, project.id, group))
	activities = [x['event_id'] for x in activities]

	new_records = []
	for event in events:
		if event['id'] in activities:
			continue
		shot = shots.get(event['entity_id'])
		if not shot:
			continue # huh?
		if shot['retired']:
			continue
		if not event['old_value'] or 's000.0' in event['old_value']:
			continue

		code = action['code'].format(projectname=project.code,
		                             code = shot['code'], id=shot['id'])
		text = action['text'].format(**event)

		activity = FEEDTABLE(code,
		                    name           = action['name'],
		                    group          = group,
		                    event_id       = event['id'],
		                    created_by_str = event['user'],
		                    created_at     = event['created_at'],
		                    #created_by_id = event['created_by_id'],
		                    text           = text)
		data = _add_shot_data(activity, shot)
		if not DRY_RUN:
			activity.add_to_session()
		new_records.append(activity)
		print('shot_renamed%s: %s (created_at=%s)'% (' (dry run)' if DRY_RUN else '',
			                                             activity, activity.created_at))

	if new_records and not DRY_RUN:
		FEEDTABLE.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def __version_fix_newest(projectname=''):
	qshot.sql.events .NO_EVENTS2 = True
	# hack fix, sync FEEDTABLE.updated, Version.newest

	group = 'version_created'
	action = ACTIONS[group]

	if projectname:
		project_clause = " AND projectname='%s'" % projectname

	version_columns = ','.join(['id', 'newest'])
	versions = api.execute_query(('SELECT id, newest FROM version WHERE retired=0 %s'
	                              % (project_clause)))
	print('%i VERSIONS' % len(versions))

	activities = FEEDTABLE.find(FEEDTABLE.projectname==projectname,
	                           FEEDTABLE.group=='version_created')
	activities = dict((x.version_id,x) for x in activities)
	print('%i ACTIVITIES' % len(activities))
	for i,v in enumerate(versions):
		ac = activities.get(v['id'])
		if ac:
			ac.date1 = v['newest']
			if i % 1000==0:
				print('%i %i' % (i, len(activities)))
	print('%i %i' % (i, len(activities)))
	ac.commit()


def version_created(project):
	"""Extract activities from EventLog"""
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created' # version_created() and version_updated() both use group name 'version_created'. Not quite sure why
	action = ACTIONS[group]

	project = ProjectCache().get(project)
	project_clause = " AND project_id='%s'" % project.id
	print("version_created('%s')" % project.code)

	version_columns = ','.join(['code', 'id', 'project_id', 'shotname', 'shot_id',
	                            'newest','created_by_str', 'created_at', 'created_by_id',
	                            'step', c.THUMBNAIL, 'length'])
	versions = api.execute_query(('SELECT %s FROM version WHERE retired=0 %s'
	                              % (version_columns, project_clause)))

	activities = api.execute_query('SELECT version_id FROM activity '
	                               "WHERE `group`='%s' %s" % (group, project_clause))
	activities = [x['version_id'] for x in activities]

	print('version_created: Found %i versions, %i activities'
	      % (len(versions), len(activities)))

	new_records = []
	for version in versions:
		if version['id'] not in activities:
			version_data = dict((x, version[x]) for x in ['newest', 'step', 'length'])
			version_data['newest_str'] = \
			    '{newest} {day}, {year}'.format(newest = version['newest'].strftime('%B'),
			                                    day = int(version['newest'].strftime('%d')),
			                                    year = version['newest'].strftime('%Y'))
			version_data['activity_created_by'] = 'batch %s' %qshot.__version__

			activity = FEEDTABLE(action['code'].format(projectname=project.code, **version),
			                        group       = group,
			                        name        = ACTIONS[group]['name'].format(**version),
			                        _thumbnail  = version[c.THUMBNAIL], # ok
			                        entity_type = 'Version',
			                        entity_code = version['code'],
			                        entity_id   = version['id'],
			                        project_id  = version['project_id'],
			                        projectname = project.code,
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
			if not DRY_RUN:
				activity.add_to_session()
			new_records.append(activity)
			print('version_created%s: %s (created_at=%s)'
			      % (' (dry run)' if DRY_RUN else '',
			         activity, activity.created_at))

	if new_records and not DRY_RUN:
		FEEDTABLE.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return new_records


def version_updated(project):
	"""Extract activities from EventLog"""
	# We don't create a new Feed record for Version updates, since this would
	# just give us thousand of nearly identical activities. Instead, we simply
	# update the existing Feed record with the date and current length of the
	# version

	# fixme: What's date1?
	# DELETE FROM SOME_TABLE WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created' # version_created() and version_updated() both use group name 'version_created'. Not quite sure why
	action = ACTIONS[group]

	project = ProjectCache().get(project)
	project_clause = " AND project_id='%s'" % project.id
	print("version_updated('%s')" % project.code)

	version_columns = ','.join(['code', 'id', 'project_id', 'shotname', 'shot_id',
	                            'newest','created_by_str','created_at','created_by_id',
	                            'step', c.THUMBNAIL, 'length'])

	versions = api.execute_query(("SELECT %s FROM VERSION WHERE newest > created_at %s")
	                             % (version_columns, project_clause))

	activities = FEEDTABLE.query().filter(FEEDTABLE.projectname==project.code,
	                                     FEEDTABLE.group=='version_created')
	##from qshot.sql.helpers import print_query
	##print_query(activities)
	activities = dict((x.version_id, x) for x in activities.all())

	print('version_updated: Found %i versions, %i activities'
	      % (len(versions), len(activities)))

	updated = []
	for version in versions: ## version=versions[0]
		ac = activities.get(version['id'])
		if ac and ac.date1 != version['newest']:
			print('update %s, %s - %s, %s' % (ac.name, version['newest'], ac.date1, ac.text))

			ac.name = ac.name.replace('Created ','Updated ')
			ac.code = ac.code.replace('created ','updated ')
			ac.date1 = version['newest'] #
			updated.append(ac)

			version_data = dict((x, version[x]) for x in ['step', 'length'])
			version_data['newest_str'] = \
			    '{newest} {day}, {year}'.format(newest = version['newest'].strftime('%B'),
			                                    day = int(version['newest'].strftime('%d')),
			                                    year = version['newest'].strftime('%Y'))
			version_data['activity_created_by'] = 'batch %s' %qshot.__version__

			ac.text = ('{step} - {length} frames,'
			           ' Newest frame: {newest_str}').format(**version_data)
			print('%s %s' % (ac.name, ac.text))

	if updated:
		FEEDTABLE.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return updated

def take_shoot(projectname):
	"""Extract activities from EventLog"""
	# DELETE FROM SOME_TABLE WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created'
	action = ACTIONS[group]

	from qshot.sql.model import Take
	takes = Take.find(Take.projectname==projectname,
	                  Take.started != None,
	                  joinedload=['shots'])
	takes = [t.extract() for t in takes]
	takes = map2(sdict, takes) # avoid a million extra Sqa queries

	take_shot_ids = {}
	for t in takes:
		if t.shots:
			take_shot_ids[t.id] = t.shots[0]['id']
		else:
			take_shot_ids[t.id] = None

	activities = FEEDTABLE.find(FEEDTABLE.group=='take_shoot',
	                           FEEDTABLE.code.notlike('Finished%'),
	                           FEEDTABLE.projectname=='solan3')
	by_take = {}
	for ac in activities:
		if ac.entity_id in by_take:
			print('ERROR: duplicate entries')
		by_take[ac.entity_id] = ac

	new_records, updated_records = [], []

	for take in takes: # entity = takes[0]
		#for operation in ('started', 'finished'):
		#if not take.started and not take.finished:
		ac = by_take.get(take.id)
		UPDATE = False
		if not ac:
			ac = FEEDTABLE('take_shoot %s' % take.code,
			              group = 'take_shoot',
			              name        = '',
			              _thumbnail  = take[c.THUMBNAIL],
			              entity_type = 'Take',
			              entity_code = take['code'],
			              entity_id   = take['id'],
			              project_id  = take['project_id'],
			              projectname = take['projectname'],
			              shot_code   = take['shotname'],
			              shotname    = take['shotname'],
			              take_code   = take['code'],
			              take_id     = take['id']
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

			print('%s %s %s - %s' % (take.code, ac.name, ac.text))
			if not ac.id:
				if not DRY_RUN:
					ac.add_to_session()
				new_records.append(ac)
			else:
				updated_records.append(ac)

	if not DRY_RUN:
		FEEDTABLE.commit(catch_errors=False)
	qshot.sql.events.NO_EVENTS2 = False
	return new_records, updated_records


def shot_length_changed(project):
	"""Extract changes to ``Shot.cut_duration`` activities from EventLog"""
	project = ProjectCache().get(project)
	projectname = project.code

	query = """SELECT id, user,entity_name,old_value,new_value,entity_id,created_at FROM eventlog
		WHERE project_id= %i
		AND entity_type='Shot'
		AND attribute_name = 'cut_duration'
		    AND old_value > 0
		    AND new_value > -1
		AND old_value IS NOT NULL
		    ORDER BY entity_id, created_at""" % project.id
	events = api.execute_query(query)
	group = 'shot_length_changed'
	ACTION = ACTIONS[group]

	activities = api.execute_query(('SELECT shot_id, created_by_str, created_at FROM activity '
	                                'WHERE projectname="%s" '
	                                'AND `group` = "%s"') % (projectname, group))
	activities = [(x['created_at'],x['shot_id']) for x in activities]

	new_records = []
	for event in events:
		code = ACTION['code'].format(**event)
		if (event['created_at'], event['entity_id']) in activities:
			continue
		projectcache = ProjectCache()
		activity   =   FEEDTABLE(code,
		                        name        = ACTION['name'],
		                        group       = group,
		                        entity_type = 'Shot',
		                        entity_code = event['entity_name'],
		                        entity_id   = event['entity_id'],
		                        project_id  = projectcache.get(projectname)['id'],
		                        projectname = projectname,
		                        shotname    = event['entity_name'],
		                        shot_code   = event['entity_name'],
		                        shot_id     = event['entity_id'],
		                        text        = ACTION['text'].format(**event),
		                        data        = event,
		                        created_by_str = event['user'],
		                        created_at     = event['created_at'])
		event['activity_created_by'] = 'batch ' + qshot.__version__
		new_records.append(activity)
		if not DRY_RUN:
			activity.add_to_session()
		print('shot_length_changed: %s - %s %s %s' % (event['created_at'], projectname, event['entity_name'],
		                                         ACTION['text'].format(**event)))

	if new_records and not DRY_RUN:
		FEEDTABLE.commit()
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
		if k in (c.THUMBNAIL + ' audio audio_offset created_at created_by_id'
		         ' created_by_str cut_duration cut_in cut_order cut_out'
		         ' edit_in edit_out id projectname seconds seqname').split(' '):
			data[k] = v
	return data

	return header + '\n'.join(html)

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

	def __init__(self, projectname, link_type, dry_run=DRY_RUN):
		if projectname:
			self.project = ProjectCache().get(projectname)
			print("TaskStatus('%s', '%s', %s)" % (self.project.code, link_type, dry_run))
		else:
			self.project = None

		self.events = None
		self.dry_run = dry_run
		self.link_type = link_type
		self.result = {'activity_count': 0, 'event_count': 0}


	def get_latest_activity_id(self):
		"""
		Get the EventLog id for the latest event that has been saved as a Feed record.
		We will create Feed entries for all events newr than that one.
		"""
		querystr = ("SELECT event_id FROM {table}"
		            "\n WHERE `group`='task_status'"
		            "\n AND {link_type}_id IS NOT NULL {project_clause}"
		            "\n ORDER BY event_id DESC LIMIT 1"
		            ).format(table = FEED,
							 link_type = self.link_type.lower(),
		                     project_clause = (" AND project_id=%s " % self.project['id']
		                                       if self.project else ''))
		latest_logged = api.execute_query(querystr)

		self.start_at_id = (latest_logged[0]['event_id']
		                    if latest_logged else None)
		return self.start_at_id

	def get_events(self, start_at=None):
		"""
		Get all task EventLog records whose id is higher than the latest one that
		has been registered as an Feed entry.
		"""
		start_at = start_at or self.get_latest_activity_id()

		querystr = self._eventlog_querystr(start_at)
		events = api.execute_query(querystr.strip())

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
			activity_query = ('SELECT event_id FROM %s WHERE project_id=%i AND `group`="task_status"'
			                  % (FEED, self.project['id']))
			activities = api.execute_query(activity_query)
			activities = [x['event_id'] for x in activities]
		else:
			activities = None

		if not latest_only:
			events = self.get_events(-1)
		else:
			events = self.events or self.get_events(start_at)

		if not events:
			print('TaskStatus: No new events')
			return []

		new_activities = []
		booger = 0
		for i,e in enumerate(events):
			if activities and e['id'] in activities:
				# A Feed entry already exists for this event
				print('SKIP %s %s %s' % (e['task_code'], e['created_at'], e['user']))
				continue

			project = ProjectCache().get(e['projectname'])
			e['step_name'] = _get_step_name(e['task_step'])
			e['User'] = (e['user'] or 'Unknown User').capitalize()

			if e['old_value']:
				e['old_value'] = e['old_value'].replace("'",'')
			if e['new_value']:
				e['new_value'] = e['new_value'].replace("'",'')
				e['new_status_name'] = _get_status_name(e['new_value'])
			else:
				e['new_status_name'] = ''

			if e['old_value'] in ('', None) and  e['new_value'] in ('', None):
				continue

			e['action'] = 'changed' if e['old_value'] else 'set'
			text = u'{task_code} - {User} {action} status on {step_name} to {new_status_name}'.format(**e)

			name = 'Changed status on Task %s/%s' % (e['projectname'], e['task_code'])
			activity = FEEDTABLE(name,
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

			new_activities.append(activity)
			qshot.PRINT(name, 'Feed on task %s' % e['task_id'])

			for k in ('new_status_name','projectname','step_name','User'):
				activity.data.pop(k,'')
			print('\n%s\n    %s'% (activity, text))
			if self.dry_run:
				print('\n%s\n    %s (%s)'% (activity, text, e['created_at']))
			else:
				activity.add_to_session()
				if i>0 and i % 1000 == 0:
					print('%i of %i' % (i, len(events)))
					activity.commit()

		if not self.dry_run and new_activities:
			FEEDTABLE.commit()
		self.new_activities = new_activities
		self.result = {
		    'activity_count': len(new_activities),
		    'event_count': len(events)}
		return new_activities

def asset_published():
	print('asset_published()')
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
	publishes = api.execute_query(querystr)

	activities = api.execute_query("SELECT publishevent_id"
								   " FROM %s WHERE publishevent_id IS NOT NULL"
								   % FEED)
	activities = [x['publishevent_id'] for x in activities]

	new_records = []
	for pub in publishes:
		if pub['id'] not in activities:
			text = 'Published %s' % pub['filename']
			##_unpickle(pub)
			new_records.append(pub['data'])

			pubdata = dict((k,pub[k]) for k in ('sourcefile_date','step','message','filename',
			                                    'software', 'path_base','snapshot_dir'))

			data  = dict(code       = 'published %s' % pub['code'],
			             #text        = 'Published %s' % qshot.Path(pub['path_full']).name,
			             group       = group,
			             data        = pubdata,
			             c.THUMBNAIL= pub[c.THUMBNAIL],
			             entity_type = 'PublishEvent',
			             entity_code = pub['code'],
			             entity_id   = pub['id'],
			             publishevent_id = pub['id'],
			             asset_id    = pub['asset_id'],
			             projectname = pub['projectname'],
			             created_by_str = pub['created_by_str'],
			             created_at     = pub['created_at'],
			             created_by_id  = pub['created_by_id'])

			activity = FEEDTABLE(**data)
			if not DRY_RUN:
				activity.add_to_session()
			new_records.append(activity)
			print('%s: %s' % (group, activity))

	if new_records and not DRY_RUN:
		FEEDTABLE.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return new_records


def _print_timing(what, project, tm, count, args=''):
	tm = time.time()-tm
	if args:
		args = ", '%s'" % args
	print("Executed {what}('{project}'{args}) "
          " in {tm:.2f} sec - {count} entries\n{sep}".format(sep='-'*100, **locals()))

def main(what):
	import qshot.sql.model as m
	active_projects =  [x.code for x in m.Project.find(m.Project.status=='Active')]
	#active_projects = ['sabeltann']
	CONFIG = {
	    'task_status':         active_projects[:],
	    'asset_published':     active_projects[:],
	    'shot_created':        active_projects[:],
	    'version_created':     active_projects[:],
	    'version_updated':     active_projects[:],
	    'shot_length_changed': active_projects[:],
	    'shot_renamed':        active_projects[:]
	}
	result = dict((k, {}) for k in CONFIG.keys())

	if what==['all'] or 'task_status' in what:
		tm_task_status = time.time()
		for project in CONFIG['task_status']:
			tm = time.time()

			ts = TaskStatus(project, 'Shot', DRY_RUN)
			result['task_status/%s/Shot' % project] = ts.execute()
			sqh.replace_sessions(caller=__name__)
			_print_timing('task_status', project, tm, ts.result['activity_count'], args='Shot')

			# .................................................................

			tm = time.time()
			ts = TaskStatus(project, 'Asset', DRY_RUN)
			result['task_status/%s/Asset' % project] = ts.execute()
			sqh.replace_sessions(caller=__name__)
			_print_timing('task_status', project, tm, ts.result['activity_count'], args='Asset')

		print("\nACTIVITY: task_status total: {:.2f}".format(time.time()-tm_task_status))

	# No more SM activities :-(
	# ToDo 2020: Fix this for Kardemommeby
	# DidntDo 2022: Never got around to this, and now Kardemomme shoot is done :-(
	##if what==['all'] or 'take_shoot' in what:
	##	for project in CONFIG['take_shoot']:
	##		tm = time.time()
	##		result['take_shoot'] = take_shoot(project)
	##		print "\nACTIVITY: take_shoot('%s'): %s sec - Created %i, updated %i entries" \
	##			  % (project, round(time.time()-tm, 3),
	##			     len(result['take_shoot'][0]),
	##			     len(result['take_shoot'][1]))
	##		sqh.replace_sessions(caller=__name__)

	# shot_created
	if what==['all'] or 'shot_created' in what:
		for project in CONFIG['shot_created']:
			tm = time.time()
			result['shot_created'] = shot_created(project)
			_print_timing('shot_created', project, tm, len(result['shot_created']))
			sqh.replace_sessions(caller=__name__)

	# version_created
	if what==['all'] or 'version_created' in what:
		for project in CONFIG['version_created']:
			tm = time.time()
			result['version_created'] = version_created(project)
			_print_timing('version_created', project, tm, len(result['version_created']))
			sqh.replace_sessions(caller=__name__)

	# version_updated
	if what==['all'] or 'version_updated' in what:
		for project in CONFIG['version_updated']:
			tm = time.time()
			result['version_updated'] = version_updated(project)
			_print_timing('version_created', project, tm, len(result['version_updated']))
			sqh.replace_sessions(caller=__name__)

	if what==['all'] or 'asset_published' in what:
		tm = time.time()
		result['asset_published'] = asset_published()
		_print_timing('asset_published', '', tm, len(result['asset_published']))
		sqh.replace_sessions(caller=__name__)

	if what==['all'] or 'shot_renamed' in what:
		for project in CONFIG['shot_renamed']:
			tm = time.time()
			result['shot_renamed'] = shot_renamed(project)
			_print_timing('shot_renamed', project, tm, len(result['shot_renamed']))
			tm = time.time()

	if what==['all'] or 'shot_length_changed' in what:
		for project in CONFIG['shot_length_changed']:
			tm = time.time()
			result['shot_length_changed'] = shot_length_changed(project)
			_print_timing('shot_length_changed', project, tm, len(result['shot_length_changed']))
			tm = time.time()


if __name__=='__main__':
	what = ['all'] if len(sys.argv)==1 else sys.argv[1:]
	main(what)