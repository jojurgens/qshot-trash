import qshot.sql.events
import datetime as dt
import qshot
from qshot import sdict
ACTIONS = {
    'project_gallery-add': [
        'project_gallery', 'Project Gallery - Add items',
        "{u} added {count} file{s} to {p}'s Project Gallery"],

	'project_gallery-remove': [
		'project_gallery', 'Project Gallery - Remove items',
		"{u} removed {count} entries{s} from {p}'s Project Gallery"],

    'gallery-show_as_imseq': [
        'gallery', 'Show as image sequence',
        "fisk"],


}

"""
/*
SELECT count(entity_type),entity_type,
	count(attribute_name),attribute_name
 FROM EventLog
 WHERE projectname='hakkebakke'
	and entity_type NOT IN ('Asset', 'Assetfile', 'Activity', 'Sequence', 'Note', 'ShotGroup')
	group by entity_type, attribute_name
*/

SELECT * FROM EventLog WHERE entity_type='Shot' AND event_type = 'create' AND projectname='hakkebakke'

SELECT id,old_value,new_value,entity_id,USER,created_at FROM EventLog WHERE entity_type='Shot' AND attribute_name='code' AND old_value IS NOT NULL AND projectname='hakkebakke'

SELECT description,id,old_value,new_value,entity_id,USER,created_at
FROM EventLog WHERE entity_type='Task' AND attribute_name='usernames' AND projectname='hakkebakke'
AND NOT (old_value IS NULL AND new_value="''")
ORDER BY id

SELECT description,id,old_value,new_value,entity_id,USER,created_at
FROM EventLog WHERE entity_type='Task' AND attribute_name='status' AND projectname='hakkebakke'
AND entity_name LIKE 'q%.%_s%.%'
AND entity_name NOT LIKE '%xsheet'
AND NOT (old_value IS NULL AND new_value="''")
AND NOT (old_value IS NULL AND new_value="wtg")
ORDER BY id



DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'

SELECT id,_thumbnail FROM VERSION WHERE projectname='knutsen' AND CODE LIKE 'q002.0%' GROUP BY shot_id ORDER BY created_at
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


def version_created(projectname, events=False):
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = not events
	from qshot.sql.model import Shot, Activity
	from qshot.api.db import execute
	#shots = Shot.find(Shot.projectname==projectname,
	#                  joinedload = ['versions'])
	versions = execute('SELECT * FROM version WHERE projectname="%s"' % projectname)
	activities = execute('SELECT version_id FROM activity '
	                     'WHERE projectname="%s" AND name LIKE "Created Version%%"' % projectname)
	activities = [x['version_id'] for x in activities]

	for version in versions:
		version = sdict(**version)
		if version.id in activities:
			continue

		code = 'Created Version %s/%s (%s)' % (version.projectname, version.code, version.id)
		text = '{step} - {length} frames, Newest frame: {newest_str}'
		data = version.__dict__
		for k in ('project','shot','ID'):
			data.pop(k, None)

		day ='%i' % int(version.newest.strftime('%d'))
		data['newest_str'] = version.newest.strftime('%d')
		data['newest_str'] = version.newest.strftime('%B ')+day+version.newest.strftime(', %Y')

		if code not in activities:
			activity = 	Activity(code,
		                        name = 'Created Version (%s)' % version.step,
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
		                        text        = text,
		                        data        = data)

			activity.created_by_str = version.created_by_str
			activity.created_at = version.created_at
			activity.add_to_session()

	activity.commit()
	qshot.sql.events.NO_EVENTS2 = False


def shot_created(projectname, events=False):
	qshot.sql.events .NO_EVENTS2 = True
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Shot'
	from qshot.sql.model import Shot, Activity
	from qshot.sql.helpers import execute

	shots = execute("SELECT * FROM Shot WHERE projectname='hakkebakke' and retired=0")
	shots = map(sdict, shots)
	shots = dict((x.id, x) for x in shots)

	events = execute(("SELECT id,entity_id,user,created_at,entity_name FROM EventLog WHERE entity_type='Shot' "
	                  "AND event_type='create' AND projectname='hakkebakke'"))
	events = dict((x['entity_id'],x) for x in events)

	activities = execute("SELECT code,id,shot_id from activity "
	                     "WHERE projectname='hakkebakke' and name='Created Shot'")
	activities = [x['shot_id'] for x in activities]

	# get the OLDEST version for each shot, to use for thumbnail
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
			continue
##			shot = execute("SELECT * FROM Shot WHERE id=%i" % shot_id)
##			if not shot:
##				continue
##			shot = sdict(**shot[0])
		code = 'Created Shot %s/%s (%s)' % (shot.projectname, event['entity_name'], shot_id)

		qshot
		if code not in activities:
			activity = 	Activity(code,
			                     _thumbnail = versions.get(shot.id, ''),
			                     name = 'Created Shot',
			                     event_id = event['id'],
			                     text = ('Length: {cut_duration} - '
			                             'Cut: {cut_in}-{cut_out} - '
			                             'Edit: {edit_in}-{edit_out}'),
			                     )
			data = _add_shot_data(activity, shot)

			activity.data = data
			activity.entity_code    = event['entity_name']
			activity.shotname       = event['entity_name']
			activity.created_by_str = shot.created_by_str
			# HACK: subtract one second from Shot.created_at, since it's often same as
			# corresponding version
			activity.created_at     = shot.created_at - dt.timedelta(seconds=1)

			activity.add_to_session()
			new_records.append(activity)

	for ac in new_records:
		print ac.code
	Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False


def shot_renamed(projectname, events=False):
	qshot.sql.events .NO_EVENTS2 = True
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Shot'
	from qshot.sql.model import Shot, Activity
	from qshot.sql.helpers import execute

	events = execute("SELECT id,old_value,new_value,entity_id,user,created_at "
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
		text = 'From %s to %s' % (event['old_value'], event['new_value'])
		if text in activities:
			continue
		shot = shots.get(event['entity_id'])
		if not shot:
			# retired?
			continue

		code = 'Renamed Shot %s/%s (%s)' % (shot.projectname, shot.code, shot.id)

		if code not in activities:
			activity = 	Activity(code,
			                     name = 'Renamed Shot',
			                     event_id = event['id'],
			                     text = text)
			data = _add_shot_data(activity, shot)

			activity.created_by_str = event['user']
			activity.created_at = event['created_at']

			activity.add_to_session()
			new_records.append(activity)

	for ac in new_records:
		print ac.code
	Activity.commit()
	qshot.sql.events .NO_EVENTS2 = False



def _add_shot_data(activity, shot):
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
	shot_renamed('hakkebakke')
	version_created('hakkebakke')
	shot_created('hakkebakke')


def _edit_shit():
	from qshot.sql.model import Shot, Activity
	from qshot.sql.helpers import execute

	query = """SELECT id, user,entity_name,old_value,new_value,entity_id,created_at FROM eventlog
		WHERE projectname = 'hakkebakke'
		AND entity_type='Shot'
		AND attribute_name = 'cut_duration'
		    AND old_value < 2000
		    AND new_value < 2000
		    AND old_value > -1
		    AND new_value > -1
		AND old_value IS NOT NULL
		    AND entity_name LIKE 'q666%'
		    ORDER BY entity_id, created_at"""
	events = execute(query)

	for event in events:
		code = 'Changed length %s/%s' % (event['entity_id'], event['created_at'])
		text = ('From {old_value} to {new_value}')
		print code
		print event['entity_name'], event['user'], event['created_at']
		print text.format(**event)+'\n'

		activity = 	Activity(code,
	                        name = 'Changed Length',
	                        entity_type = 'Shot',
	                        entity_code = event['entity_name'],
	                        entity_id   = event['entity_id'],
	                        project_id  = 958,
	                        projectname = 'hakkebakke',
	                        shotname    = event['entity_name'],
	                        shot_id     = event['entity_id'],
	                        text = ('From {old_value} to {new_value}'),
	                        data = event)
		activity.created_by_str = event['user']
		activity.created_at = event['created_at']
		activity.add_to_session()
	activity.commit()

if __name__=='__main__':
	_edit_shit()
