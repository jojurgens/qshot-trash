import datetime as dt
import qshot
from qshot import sdict
from qshot.sql.model import Activity
from qshot.sql.helpers import execute
import qshot.sql.events
from cache import ProjectCache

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
SELECT * FROM Activity WHERE `group` IS NULL;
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

	shots = execute("SELECT * FROM Shot WHERE projectname='hakkebakke' and retired=0")
	shots = map(sdict, shots)
	shots = dict((x.id, x) for x in shots)

	events = execute(("SELECT id,entity_id,user,created_at,entity_name FROM EventLog WHERE entity_type='Shot' "
	                  "AND event_type='create' AND projectname='hakkebakke'"))
	events = dict((x['entity_id'],x) for x in events)

	activities = execute("SELECT shot_id from activity "
	                     "WHERE projectname='hakkebakke' and name='Created Shot'")
	activities = [x['shot_id'] for x in activities]

	# get the OLDEST version for each shot, to use for thumbnail
	# Do we actually want thumbnails on the Create Shot entries?
	versions = execute("SELECT _thumbnail,shot_id FROM VERSION "
	                   "WHERE projectname='hakkebakke' "
	                   "GROUP BY shot_id ORDER BY created_at")
	versions = dict((x['shot_id'],x['_thumbnail']) for x in versions if x['_thumbnail'])

	new_records = []
	for shot_id, event in events.items():
		if shot_id in activities:
			continue
		shot = shots.get(shot_id)
		if not shot:
			# probably retired
			continue # shot = execute("SELECT * FROM Shot WHERE id=%i" % shot_id)

		code = action['code'].format(projectname=shot.projectname,
		                             code=event['entity_name'], id=shot_id),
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

	Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False


def shot_renamed(projectname, events=False):
	"""Create Activity records for cases where shots are renamed.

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

	activities = execute("SELECT text from activity WHERE projectname='%s' and name='Renamed Shot'")
	activities = [x['text'] for x in activities]

	new_records = []
	for event in events:
		shot = shots.get(event['entity_id'])
		if not shot:
			# retired?
			continue

		code = action['code'].format(projectname=shot.projectname,
		                             code=event['entity_name'], id=shot.id)
		text = action['text'].format(**event)
		if code in activities and activities[code]['text']==text:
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


def version_created(projectname):
	"""Extract activities from EventLog"""
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	action_name = 'version_created'
	action = ACTIONS[action_name]

	versions = execute('SELECT * FROM version WHERE projectname="%s"' % projectname)
	activities = execute('SELECT version_id FROM activity '
	                     'WHERE projectname="%s" AND name LIKE "Created Version%%"' % projectname)
	activities = [x['version_id'] for x in activities]

	for version in versions:
		version = sdict(**version)
		if version.id not in activities:
			data = version.__dict__
			for k in ('project','shot','ID'):
				data.pop(k, None)

			day ='%i' % int(version.newest.strftime('%d'))
			data['newest_str'] = version.newest.strftime('%d')
			data['newest_str'] = version.newest.strftime('%B ')+day+version.newest.strftime(', %Y')


			activity = 	Activity(action['code'].format(**version),
			                        name = ACTIONS['version_created']['name'].format(**version),
			                        _thumbnail  = version._thumbnail,
			                        entity_type = 'Version',
			                        entity_code = version.code,
			                        entity_id   = version.id,
			                        project_id  = version.project_id,
			                        projectname = version.projectname,
			                        shotname    = version.shotname,
			                        shot_id     = version.shot_id,
			                        version_code= version.code,
			                        version_id  = version.id,
			                        text        = ACTIONS['version_created']['text'],
			                        data        = data)

			activity.created_by_str = version.created_by_str
			activity.created_at = version.created_at
			activity.add_to_session()

	Activity.commit()
	qshot.sql.events.NO_EVENTS2 = False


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
		    AND entity_name LIKE 'q666%%'
		    ORDER BY entity_id, created_at""" % projectname
	events = execute(query)
	ACTION = ACTIONS['shot_length_changed']
	for event in events:
		code = ACTION['code'].format(**event)
##		print code
##		print event['entity_name'], event['user'], event['created_at']
##		print text.format(**event)+'\n'
		projectcache = ProjectCache()
		activity = 	Activity(code,
		                        name = 'Changed Length',
		                        entity_type = 'Shot',
		                        entity_code = event['entity_name'],
		                        entity_id   = event['entity_id'],
		                        project_id  = projectcache.get_project(projectname)['id'],
		                        projectname = projectname,
		                        shotname    = event['entity_name'],
		                        shot_id     = event['entity_id'],
		                        text        = ACTION['text'],
		                        data        = event)
		activity.created_by_str = event['user']
		activity.created_at = event['created_at']
		activity.add_to_session()

	Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False


def _add_shot_data(activity, shot):
	"""Helper"""
	activity.entity_type = 'Shot'
	activity.entity_code = shot.code
	activity.entity_id   = shot.id
	activity.project_id  = shot.project_id
	activity.projectname = shot.projectname
	activity.sequence_id = shot.sequence_id
	activity.seqname     = shot.seqname
	activity.shotname    = shot.code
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
	db.execute('DELETE FROM Activity', _kdowbfpo2bfol=True)

	shot_created('hakkebakke')
	version_created('hakkebakke')
	shot_renamed('hakkebakke')
	shot_length_changed('hakkebakke')

