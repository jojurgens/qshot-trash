import time
import datetime as dt
import qshot
from qshot import sdict
from qshot.sql.model import Activity
from qshot.sql.helpers import execute
import qshot.sql.events
from qshot.api.project import ProjectCache

"""
UPDATE Activity SET `group` = 'version_purge'  WHERE CODE LIKE '%purged_version%' OR CODE LIKE '%version_already_purged%';
UPDATE Activity SET `group` = 'xsheet_create'  WHERE CODE LIKE '%Created Xsheet%';
UPDATE Activity SET `group` = 'audio_create'   WHERE CODE LIKE '%Exported audio%';
UPDATE Activity SET `group` = 'version_move'   WHERE CODE LIKE '%moved_version%';
UPDATE Activity SET `group` = 'shot_create'    WHERE CODE LIKE '%Created Shot%';
UPDATE Activity SET `group` = 'version_create' WHERE CODE LIKE '%Created version%';
UPDATE Activity SET `group` = 'take_create'    WHERE CODE LIKE '%Created Take%';
UPDATE Activity SET `group` = 'editorial_change_shot_length' WHERE CODE LIKE 'Changed length%';
UPDATE Activity SET `group` = 'schedule_week'  WHERE CODE LIKE '%schedule_week%';
UPDATE Activity SET `group` = 'sequence_tasks_update'  WHERE CODE LIKE 'update_sequence_tasks%';

SELECT COUNT(`group`), `group` FROM activity GROUP BY `group` ORDER BY COUNT(`group`) DESC

/*

DELETE FROM activity WHERE `group`='version_purge';
DELETE FROM activity WHERE `group`='sequence_tasks_update';
DELETE FROM activity WHERE `group`='take_create';
*/
"""

ACTIONS = {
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

'shot_created': {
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
    },
'shot_length_changed': {
    'name': 'Changed Length',
    'code': 'shot changed length {id}',
    'text': 'From {old_value} to {new_value}',
    },
'version_created': {
    'name': 'Created Version ({step})',
    'code': 'created Version {projectname}/{code} ({id})',
    'text': '{step} - {length} frames, Newest frame: {newest_str}',
    },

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

##"""
##/*
##SELECT count(entity_type),entity_type,
##	count(attribute_name),attribute_name
## FROM EventLog
## WHERE projectname='hakkebakke'
##	and entity_type NOT IN ('Asset', 'Assetfile', 'Activity', 'Sequence', 'Note', 'ShotGroup')
##	group by entity_type, attribute_name
##*/
##
##SELECT * FROM EventLog WHERE entity_type='Shot' AND event_type = 'create' AND projectname='hakkebakke'
##
##SELECT id,old_value,new_value,entity_id,USER,created_at FROM EventLog WHERE entity_type='Shot' AND attribute_name='code' AND old_value IS NOT NULL AND projectname='hakkebakke'
##
##SELECT description,id,old_value,new_value,entity_id,USER,created_at
##FROM EventLog WHERE entity_type='Task' AND attribute_name='usernames' AND projectname='hakkebakke'
##AND NOT (old_value IS NULL AND new_value="''")
##ORDER BY id
##
##SELECT `user`, old_value,new_value,entity_id,created_at,description,id
##FROM EventLog WHERE entity_type='Task' AND attribute_name='status'
##AND projectname='hakkebakke'
##AND entity_name LIKE 'q%.%_s%.%'
##AND entity_name NOT LIKE '%xsheet'
##AND NOT (`user` = 'jo' AND new_value IN ("''","'rdy'","'wtg'"))
##AND NOT (old_value IS NULL AND new_value="''")
##AND NOT (old_value = "''" AND new_value="wtg")
##/*AND NOT (old_value IS NULL AND new_value="wtg")
##
##AND NOT (old_value = 'wtg' AND new_value iS NULL)*/
##ORDER BY id
##
##
##DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
##
##SELECT id,_thumbnail FROM VERSION WHERE projectname='knutsen' AND CODE LIKE 'q002.0%' GROUP BY shot_id ORDER BY created_at
##"""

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


def shot_created(projectname):
	"""Batch create Activity records for when shots are created.

	Information is extracted from the EventLog, so a new Activity will not be
	created automatically when renaming a shot"""
	action_name = 'shot_created'
	action = ACTIONS[action_name]
	qshot.sql.events .NO_EVENTS2 = True

	# get all shots in project
	shots = execute(("SELECT * FROM Shot "
		             "WHERE projectname='%s' and retired=0") % projectname)
	shots = map(sdict, shots)
	shots = dict((x.id, x) for x in shots)

	# see if import_animatic entries exist, no point in showing both, or what do I know
	import_shot_acvtvs = execute(("SELECT id, shot_id FROM Activity "
		                          " WHERE projectname='%s' and retired=0 "
		                          " AND `group`='import_shots'") % projectname)
	import_shot_acvtvs = [x['shot_id'] for x in import_shot_acvtvs]

	# get create shot EventLog entries
	events = execute(("SELECT id,entity_id,user,created_at,entity_name "
		              " FROM EventLog WHERE entity_type='Shot' "
		              " AND event_type='create' AND projectname='%s'")
		             % projectname)
	events = dict((x['entity_id'],x) for x in events)

	activities = execute(("SELECT event_id from activity "
		                  " WHERE `group`='%s' AND projectname='%s'")
		                 % (action_name, projectname))
	activities = [x['event_id'] for x in activities]

	# Get the OLDEST version for each shot, to use for thumbnail
	# Do we actually want thumbnails on the Create Shot entries?
	versions = execute("SELECT _thumbnail,shot_id FROM VERSION "
		               "WHERE projectname='hakkebakke' "
		               "GROUP BY shot_id ORDER BY created_at")
	versions = dict((x['shot_id'],x['_thumbnail']) for x in versions if x['_thumbnail'])

	new_records = []
	for shot_id, event in events.items():
		if event['id'] in activities: # shot_id in import_shot_acvtvs
			continue
		shot = shots.get(shot_id)
		if not shot:
			# probably retired
			continue # shot = execute("SELECT * FROM Shot WHERE id=%i" % shot_id)

		code = action['code'].format(projectname=shot.projectname,
				                     code=event['entity_name'], id=shot_id)
		activity = 	Activity(code,
				                group = action_name,
				                _thumbnail = versions.get(shot.id, ''),
				                name = action['name'],
				                event_id = event['id'],
				                text = ('Length: {cut_duration} - '
				                        'Cut: {cut_in}-{cut_out} - '
				                        'Edit: {edit_in}-{edit_out}'))
		data = _add_shot_data(activity, shot)

		activity.data = data
		activity.entity_code    = event['entity_name']
		activity.shotname       = event['entity_name']
		activity.created_by_str = shot.created_by_str

		# HACK: subtract one second from Shot.created_at, since it often has exact
		# same creation date as the first version. Just so it's oredred nicely in gui
		activity.created_at     = shot.created_at - dt.timedelta(seconds=1)

		activity.add_to_session()
		new_records.append(activity)

	if new_records:
		#for ac in new_records:
		#	print ac
		Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def shot_renamed(projectname, events=False):
	"""
	Create Activity records for cases where shots are renamed.

	Information is extracted from the EventLog, so a new Activity will not be
	created automatically when renaming a shot"""
	qshot.sql.events .NO_EVENTS2 = True
	action_name = 'shot_renamed'
	action = ACTIONS[action_name]

	events = execute("SELECT id,old_value,new_value,entity_id,user,created_at,entity_name "
		             "FROM EventLog WHERE entity_type='Shot' AND attribute_name='code' "
		             "AND old_value IS NOT NULL AND projectname='%s'" % projectname)
	shot_ids = ','.join(map(str, [x['entity_id'] for x in events]))

	shots = execute("SELECT * FROM Shot WHERE id IN (%s)" % shot_ids)
	shots = map(sdict, shots)
	shots = dict((x.id, x) for x in shots)

	activities = execute(("SELECT event_id from Activity WHERE projectname='%s' "
		                  " AND `group`='%s'") % (projectname, action_name))
	activities = [x['event_id'] for x in activities]

	new_records = []
	for event in events:
		shot = shots.get(event['entity_id'])
		if not shot:
			# retired?
			continue

		code = action['code'].format(projectname=shot.projectname,
				                     code=event['entity_name'], id=shot.id)
		text = action['text'].format(**event)
		if event['id'] in activities:
			continue

		activity = 	Activity(code,
				                name = action['name'],
				                group = action_name,
				                event_id = event['id'],
				                text = text)
		data = _add_shot_data(activity, shot)

		activity.created_by_str = event['user']
		activity.created_at = event['created_at']

		activity.add_to_session()
		new_records.append(activity)

	Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def version_created(projectname):
	"""Extract activities from EventLog"""
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	action_name = 'version_created'
	action = ACTIONS[action_name]

	version_columns = ','.join(['code', 'id', 'project_id', 'shotname', 'shot_id',
		                        'newest','created_by_str','created_at','created_by_id',
		                        'projectname','step', '_thumbnail', 'length'])
	versions = execute(('SELECT %s FROM version WHERE projectname="%s"'
		                % (version_columns, projectname)))
	activities = execute('SELECT version_id FROM activity '
		                 'WHERE projectname="%s" AND name LIKE "Created Version%%"' % projectname)
	activities = [x['version_id'] for x in activities]
	new_records = []

	for version in versions:
		version = sdict(**version)
		if version.id not in activities:
			data = version.__dict__
			#for k in ('project','shot','ID'):
			#	data.pop(k, None)

			version_data = dict((x, data[x]) for x in ['newest', 'step', 'length'])
			day ='%i' % int(version.newest.strftime('%d'))
			version_data['newest_str'] = version.newest.strftime('%d')
			version_data['newest_str'] = version.newest.strftime('%B ')+day+version.newest.strftime(', %Y')


			activity = 	Activity(action['code'].format(**version),
						            group = 'version_created',
						            name = ACTIONS['version_created']['name'].format(**version),
						            _thumbnail  = version._thumbnail,
						            entity_type = 'Version',
						            entity_code = version.code,
						            entity_id   = version.id,
						            project_id  = version.project_id,
						            projectname = version.projectname,
						            shot_code   = version.shotname,
						            shotname    = version.shotname,
						            shot_id     = version.shot_id,
						            version_code= version.code,
						            version_id  = version.id,
						            created_by_str = version.created_by_str,
						            created_at = version.created_at,
						            created_by_id = version.created_by_id,
						            text        = ACTIONS['version_created']['text'].format(**version_data),
						            )
			version_data.pop('length')
			activity.add_to_session()
			new_records.append(activity)

	Activity.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return new_records

def take_shoot_started(projectname):
	"""Extract activities from EventLog"""
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	action_name = 'version_created'
	action = ACTIONS[action_name]

##	columns = ','.join(['code', 'id', 'project_id', 'shotname', 'started', 'finished',
##	                            'layer','takenum','exposures','length_xsheet',
##	                            'length_real'])
##	versions = execute(('SELECT %s FROM Take WHERE projectname="%s"'
##	                    % (columns, projectname)))
	from qshot.sql.model import Take
	takes = Take.find(Take.projectname==projectname,
		              joinedload=['shots'])
	take_shot_ids = {}
	for t in takes:
		if t.shots:
			take_shot_ids[t.id] = t.shots[0].id
		else:
			take_shot_ids[t.id] = None

	activities = execute('SELECT take_id FROM activity '
		                 'WHERE projectname="%s" '
		                 'AND `group` = "take_shoot_started"' % projectname)
	activities_started = [(x['take_id'],'started') for x in activities]

	activities = execute('SELECT take_id FROM activity '
		                 'WHERE projectname="%s" '
		                 'AND `group` = "take_shoot_finished"' % projectname)
	activities_finished = [(x['take_id'],'finished') for x in activities]

	new_records = []

	for take in takes: # take = takes[0]
		for operation in ('started', 'finished'):
			if (operation=='started' \
				and (take.started is None\
					 or (take.id,'started') in activities_started)):
				continue
			if (operation=='finished' \
				and (take.finished is None\
					 or (take.id,'finished') in activities_finished)):
				continue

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

			text = '{length_real} frames - Animator: {animator} - DOP: {lighting_camera}'.format(**data)

			activity = 	Activity('take_shoot_%s: %s' % (take.code, operation),
			                    group = 'take_shoot_%s' % operation,
			                    name = ('%s Shooting %s'
			                            % ('Started' if operation=='started' else 'Finished',
			                               take.layer)),
			                    _thumbnail  = take._thumbnail,
			                    entity_type = 'Take',
			                    entity_code = take.code,
			                    entity_id   = take.id,
			                    project_id  = take.project_id,
			                    projectname = take.projectname,
			                    shot_code   = take.shotname,
			                    shotname    = take.shotname,
			                    shot_id     = take_shot_ids[take.id],
			                    take_code   = take.code,
			                    take_id     = take.id,
			                    created_by_str = take.created_by_str,
			                    created_at     = take.created_at,
			                    created_by_id  = take.created_by_id,
			                    text        = text,)
			activity.add_to_session()
			new_records.append(activity)

	Activity.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return new_records


def shot_length_changed(projectname):
	"""Extract changes to ``Shot.cut_duration`` activities from EventLog"""
	query = """SELECT id, user,entity_name,old_value,new_value,entity_id,created_at FROM eventlog
		WHERE projectname = '%s'
		AND entity_type='Shot'
		AND attribute_name = 'cut_duration'
		    AND old_value < 2000
		    AND new_value < 2000
		    AND old_value > -1
		    AND new_value > -1
		AND old_value IS NOT NULL
		    ORDER BY entity_id, created_at""" % projectname
	events = execute(query)
	ACTION = ACTIONS['shot_length_changed']

	activities = execute(('SELECT shot_id, created_by_str, created_at FROM activity '
		                  'WHERE projectname="%s" '
		                  'AND `group` = "editorial_change_shot_length"') % projectname)
	activities = [(x['created_at'],x['shot_id']) for x in activities]
	new_records = []
	for event in events:
		code = ACTION['code'].format(**event)
		if (event['created_at'],event['entity_id']) in activities:
			#print 'skip',event
			continue
##		print code
##		print event['entity_name'], event['user'], event['created_at']
##		print text.format(**event)+'\n'
		projectcache = ProjectCache()
		activity = 	Activity(code,
				                name = 'Changed Length',
				                group = 'editorial_change_shot_length',
				                entity_type = 'Shot',
				                entity_code = event['entity_name'],
				                entity_id   = event['entity_id'],
				                project_id  = projectcache.get_project(projectname)['id'],
				                projectname = projectname,
				                shotname    = event['entity_name'],
				                shot_code   = event['entity_name'],
				                shot_id     = event['entity_id'],
				                text        = ACTION['text'],
				                data        = event)
		activity.created_by_str = event['user']
		activity.created_at = event['created_at']
		new_records.append(activity)
		activity.add_to_session()

	Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False
	return new_records


def _add_shot_data(activity, shot):
	activity.entity_type = 'Shot'
	activity.entity_code = shot.code
	activity.entity_id   = shot.id
	activity.project_id  = shot.project_id
	activity.projectname = shot.projectname
	activity.sequence_id = shot.sequence_id
	activity.seqname     = shot.seqname
	activity.shotname    = shot.code
	activity.shot_code   = shot.code
	activity.shot_id     = shot.id
	data = {}
	for k, v in shot.items():
		if k in ('_thumbnail audio audio_offset created_at created_by_id'
				 ' created_by_str cut_duration cut_in cut_order cut_out'
				 ' edit_in edit_out id projectname seconds seqname').split(' '):
			data[k] = v
	return data

if __name__=='__main__':
	import db as db
	#db.execute('DELETE FROM Activity', _kdowbfpo2bfol=True) oh god
	result = {}
##	PROJECT = 'hakkebakke'
##
##	tm = time.time()
##	result['take_shoot_started'] = take_shoot_started(PROJECT)
##	print "take_shoot_started('%s'): %s sec - %i entries" \
##		  % (PROJECT, round(time.time()-tm, 3), len(result['take_shoot_started']))
##	tm = time.time()
##
##
##	tm = time.time()
##	result['shot_created'] = shot_created(PROJECT)
##	print "shot_created('%s'): %s sec - %i entries" \
##		  % (PROJECT, round(time.time()-tm, 3), len(result['shot_created']))
##	tm = time.time()
##
##	result['version_created'] = version_created(PROJECT)
##	print "version_created('%s'): %s sec - %i entries" \
##		  % (PROJECT, round(time.time()-tm, 3), len(result['version_created']))
##	tm = time.time()
##
##	result['shot_renamed'] = shot_renamed('hakkebakke')
##	print "shot_renamed('%s'): %s sec - %i entries" \
##		  % (PROJECT, round(time.time()-tm, 3), len(result['shot_renamed']))
##	tm = time.time()
##
##	result['shot_length_changed'] = shot_length_changed(PROJECT)
##	print "shot_length_changed('%s'): %s sec - %i entries" \
##		  % (PROJECT, round(time.time()-tm, 3), len(result['shot_length_changed']))
##	tm = time.time()



for PROJECT in ('olsenbanden_2016','odd', 'hakkebakke'):
	if PROJECT=='hakkebakke':
		tm = time.time()
		result['take_shoot_started'] = take_shoot_started(PROJECT)
		print "take_shoot_started('%s'): %s sec - %i entries" \
			  % (PROJECT, round(time.time()-tm, 3), len(result['take_shoot_started']))
		tm = time.time()

	tm = time.time()
	result['shot_created'] = shot_created(PROJECT)
	print "shot_created('%s'): %s sec - %i entries" \
		  % (PROJECT, round(time.time()-tm, 3), len(result['shot_created']))
	tm = time.time()

	result['version_created'] = version_created(PROJECT)
	print "version_created('%s'): %s sec - %i entries" \
		  % (PROJECT, round(time.time()-tm, 3), len(result['version_created']))
	tm = time.time()

	result['shot_renamed'] = shot_renamed('hakkebakke')
	print "shot_renamed('%s'): %s sec - %i entries" \
		  % (PROJECT, round(time.time()-tm, 3), len(result['shot_renamed']))
	tm = time.time()

	result['shot_length_changed'] = shot_length_changed(PROJECT)
	print "shot_length_changed('%s'): %s sec - %i entries" \
		  % (PROJECT, round(time.time()-tm, 3), len(result['shot_length_changed']))
	tm = time.time()
