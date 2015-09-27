"""
The activity table is used for storing arbitrary log data about thisngs that have happened.

This module isn't used yet, and hasn't been tested. It can be called by ``db.batch_update``.

Sql Activity example, from ``set_bid_days``:
::

  Activity(code = 'update_bid_days_'+dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'),
           name = 'Update task default days',
           project_id = shots.records[0].project_id,
           projectname = 'knutsen',
           text = '\n'.join(text),
           data = CHANGES)
"""
import datetime as dt
import qshot

ACTIONS = {
    'project_gallery-add': [
        'project_gallery', 'Project Gallery - Add items',
        "{u} added {count} file{s} to {p}'s Project Gallery"],

	'project_gallery-remove': [
		'project_gallery', 'Project Gallery - Remove items',
		"{u} removed {count} entries{s} from {p}'s Project Gallery"],

    'gallery-show_as_imseq': [
        'gallery', 'Show as image sequence',
        "fisk"]
}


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


def _shot_versions_entries():
	from qshot.sql.model import Shot, Activity
	from qshot.sql.helpers import execute
	shots = Shot.find(Shot.projectname=='hakkebakke',
	                  #Shot.seqname=='q007.0',
	                  joinedload = ['versions'])
	activities = execute('SELECT code from activity WHERE projectname="hakkebakke"')
	activities = [x['code'] for x in activities]

	for shot in shots:
		for version in shot.versions:
			code = 'Created Version %s/%s/%s' % (shot.projectname, version.code, version.id)
			text = '{step} - {length} frames, Newest frame: {newest_str}'
			data = version.extract(extract_thumbnails=False)
			for k in ('project','shot','ID'):
				data.pop(k, None)

			day ='%i' % int(version.newest.strftime('%d'))
			data['newest_str'] = version.newest.strftime('%d')
			data['newest_str'] = version.newest.strftime('%B ')+day+version.newest.strftime(', %Y')

			if code not in activities:
				activity = 	Activity(code,
					                name = 'Created Version',
				                    entity_type = 'Version',
					                entity_code = version.code,
					                entity_id   = version.id,
					                project_id  = shot.project_id,
					                projectname = shot.projectname,
					                shotname    = shot.code,
					                shot_id     = shot.id,
					                version_code= version.code,
					                version_id  = version.id,
					                text        = text,
				                    data        = data)
				activity.created_by_str = version.created_by_str
				activity.created_at = version.created_at
				activity.add_to_session()
				version.extract()

		code = 'Created Shot %s/%s/%s' % (shot.projectname, shot.code, shot.id)
		if code not in activities:
			data = {}
			for k, v in shot.extract(extract_thumbnails=False).items():
				if k in ['_thumbnail',
				         'audio',
				         'audio_offset',
				         'created_at',
				         'created_by_id',
				         'created_by_str',
				         'cut_duration',
				         'cut_in',
				         'cut_order',
				         'cut_out',
				         'edit_in',
				         'edit_out',
				         'id',
				         'path_root',
				         'project_id',
				         'seconds',
				         'sequence_id',
				         'status',
				         'title']:
					data[k] = v

			activity = 	Activity(code,
		                        name = 'Created Shot',
			                    entity_type = 'Shot',
			                    entity_code = shot.code,
			                    entity_id   = shot.id,
		                        project_id  = shot.project_id,
		                        projectname = shot.projectname,
		                        shotname    = shot.code,
		                        shot_id     = shot.id,
		                        text = ('Length: {cut_duration} - '
			                            'Cut: {cut_in}-{cut_out} - '
			                            'Edit: {edit_in}-{edit_out}'),
			                    data = data)
			activity.created_by_str = shot.created_by_str
			activity.created_at = shot.created_at
			activity.add_to_session()

	activity.commit()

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
