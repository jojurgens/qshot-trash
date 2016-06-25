import time
import datetime as dt
import qshot
import qshot.icons2 as qicons
import cPickle
from qshot import sdict, Path
from qshot.sql.model import Activity
from qshot.sql.helpers import execute
import qshot.sql.events
from qshot.api.project import ProjectCache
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

'take_shoot': {
    'icon': qicons.film.camera_negative},

'xsheet_create': {'icon': qicons.filetypes.csv},
'audio_create':  {'icon': qicons.filetypes.wav},
'version_move':  {'icon': qicons.actions.move_files},
'take_create':   {'icon': qicons.film.camera_negative},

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
		projectname = "projectname='%s' AND " % projectname

	shots = execute(("SELECT id, code, project_id, projectname, created_by_str,"
	                 " created_by_id, sequence_id, seqname, created_at"
		             " FROM Shot WHERE %s retired=0") % projectname)

	activities = execute(("SELECT shot_id FROM Activity "
	                      " WHERE %s retired=0 "
	                      " AND `group`='%s'") % (projectname, group))
	activities = [x['shot_id'] for x in activities]
	print 'Found %i shots, %i activities' % (len(shots), len(activities))

	new_records = []
	for shot in shots:
		if shot['id'] in activities: # shot_id in import_shot_acvtvs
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
		activity.data = {'activity_created_by': 'batch %s' %qshot.__detailed_version__}

		# HACK: subtract one second from Shot.created_at, since it often has exact
		# same creation date as the first version. Just so it's oredred nicely in gui
		if shot['created_at']:
			activity.created_at     = shot['created_at'] - dt.timedelta(seconds=10)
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
	projectname = ''

	events_query = ("SELECT id,old_value,new_value,entity_id,user,created_at,entity_name,projectname"
	                " FROM EventLog WHERE entity_type='Shot' AND attribute_name='code'"
	                " AND old_value IS NOT NULL"
	                ' AND new_value NOT LIKE "%%RETIRED)\'"'
	                ' AND new_value NOT LIKE "%%DELETED\'" %s' % projectname)
	events_query = execute(events_query)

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


def version_created(projectname=''):
	"""Extract activities from EventLog"""
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created'
	action = ACTIONS[group]
	if projectname:
		projectname = " AND projectname='%s'" % projectname

	version_columns = ','.join(['code', 'id', 'project_id', 'shotname', 'shot_id',
		                        'newest','created_by_str','created_at','created_by_id',
		                        'projectname','step', '_thumbnail', 'length'])
	versions = execute(('SELECT %s FROM version WHERE retired=0 %s'
	                    % (version_columns, projectname)))

	activities = execute('SELECT version_id FROM activity '
		                 "WHERE `group`='%s' %s" % (group, projectname))
	activities = [x['version_id'] for x in activities]

	new_records = []
	for version in versions:
		#version = sdict(**version)
		if version['id'] not in activities:
			data = version.copy()
			#for k in ('project','shot','ID'):
			#	data.pop(k, None)

			version_data = dict((x, data[x]) for x in ['newest', 'step', 'length'])
			day ='%i' % int(version['newest'].strftime('%d'))
			#version_data['newest_str'] = version['newest'].strftime('%d')
			version_data['newest_str'] = version['newest'].strftime('%B ')+day+version['newest'].strftime(', %Y')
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
			version_data.pop('length')
			activity.add_to_session()
			new_records.append(activity)

	Activity.commit()
	qshot.sql.events.NO_EVENTS2 = False
	return new_records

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
		              joinedload=['shots'])
	takes = [t.extract() for t in takes]
	takes = map(sdict, takes) # avoid a million extra Sqa queries

	take_shot_ids = {}
	for t in takes:
		if t.shots:
			take_shot_ids[t.id] = t.shots[0]['id']
		else:
			take_shot_ids[t.id] = None

	activities = execute('SELECT take_id, name FROM activity '
		                 'WHERE projectname="%s" '
		                 'AND `group` = "take_shoot"' % projectname)
	activities = [(x['take_id'],'name') for x in activities]

	new_records = []

	for entity in takes: # entity = takes[0]
		#for operation in ('started', 'finished'):
		if not entity.started and not entity.finished:
			operation = 'created'
			name ='Created %s entity' % entity.layer
		elif entity.finished:
			operation = 'finished'
			name = 'Finished shooting %s' % entity.layer
		else:
			operation = 'started'
			name = 'Started shooting %s' % entity.layer

		if operation=='created':
			text = ''
		else:
			text = '{length_real} frames - Animator: {animator} - DOP: {lighting_camera}'.format(**entity)

		data = dict((k, entity[k]) for k in ['animator',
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

		activity = 	Activity('take_shoot %s' % entity.code,
	                        group = 'take_shoot',
	                        name        = name,
	                        _thumbnail  = entity['_thumbnail'],
	                        entity_type = 'Take',
	                        entity_code = entity['code'],
	                        entity_id   = entity['id'],
	                        project_id  = entity['project_id'],
	                        projectname = entity['projectname'],
	                        shot_code   = entity['shotname'],
	                        shotname    = entity['shotname'],
	                        shot_id     = take_shot_ids[entity.id],
	                        take_code   = entity['code'],
	                        take_id     = entity['id'],
	                        created_by_str = entity['created_by_str'],
	                        created_at     = entity['created_at'],
	                        created_by_id  = entity['created_by_id'],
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
		activity = 	Activity(code,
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


def get_html(entity_type, ids):
	query = (('SELECT _thumbnail, name, `group`, entity_code, text, created_by_str,'
	          ' created_at, data, shotname'
	          ' FROM Activity WHERE shot_id IN (%s) ORDER BY created_at DESC')\
	         % ','.join(map(str, ids)))
	#print query
	result = execute(query)
	#{shotname} - <font color=#b7b7bb>{created_by_str}, {created_at} ({time_ago}):</font><br>

	entry_html_thumbnail = """
	{typethumb} <font color=#B3CFFF><b>{name}</b></font><br>
	<table style="color:rgb(230,230,230); margin-left:10px;">
	    <tr>
	        <td valign=top>
	            {thumbnail}
	        </td>
	        <td style="font-family:arial; font-size:12px">
	            <b>{shotname---entity_name}</b> - <font color=#b7b7bb>{created_by_str} - {prettyday}</font><br>
	            <span style="font-size:11px"> {text} </span>
	        </td>
	    </tr>
	</table>"""
	entry_html = """
	{typethumb} <font color=#B3CFFF><b>{name}</b></font><br>
	<div style="color:rgb(230,230,230); font-family:arial; font-size:12px; margin-left:10px">
	    <b>{shotname---entity_name}</b> - <font color=#b7b7bb>{created_by_str} - {prettyday}</font><br>
	    <span style="color:rgb(230,230,230);; font-size:11px"> {text} </span>
	    <br><br>
	</div>"""

##		if 'qshot-dev' in __file__:
##			entry_html = entry_html.replace('<hr style="color:grey">',
##			                                ('<br><font color=grey>{created_at}/{id}</font><br><br>'))
##		if 'qshot-dev' in __file__:
##			entry_html = entry_html.replace('<hr style="color:grey">',
##			                                (''))
	html = []
	import datetime
	for x in result:
		if x['name'] == 'Created Version (shoot)':
			continue
		if 'Created Version' in x['name'] or 'Created Shot' in x['name']:
			thumbnail = ''
			if x['_thumbnail']:
				thumbnail = eval(x['_thumbnail'])
				x['thumbnail'] = '<img src="file:///%s">' % (thumbnail['thumbnail_path'] % 64)
			else:
				x['thumbnail'] = ''

		name = x['name'].lower()
		x['typethumb'] = ACTIONS.get(x['group'], {}).get('icon', '')
		if x['typethumb']:
			x['typethumb'] = '<img src="%s">' % x['typethumb']
		x['event_thumb'] = ''

		if x['entity_code']:
			x['shotname---entity_name'] = x['entity_code']
		else:
			x['shotname---entity_name'] = x['shotname']

		if x['text']:
			x['text'] = x['text'].replace('\n','<br>')
			if x['data']:
				try:
					x['data'] = cPickle.loads(x['data'])
					x['text'] = x['text'].format(**x['data'])
				except:
					x['data'] = None
		else:
			x['text'] = ''

		#x['time_ago'] = time_ago(x['created_at'])
		x['datestr'] =x['created_at'].strftime
		x['prettyday'] = nice_day_lalala(x['created_at'])

		if 'Created Version' in x['name'] or 'Created Shot' in x['name']:
			html.append(entry_html_thumbnail.format(**x))
		else:
			html.append(entry_html.format(**x))

	header = '<body style="color:rgb(230,230,230); font-family:arial; font-size:12px">'
	return header + '\n'.join(html)

def nice_day_lalala(day):
	import datetime as dt
	from qshot.lib.helpers import time_ago
	def is_this_week(day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]
	def is_last_week(day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]-1

	date = '%i' % int(day.strftime('%d'))
	ago = time_ago(day)
	timeofday = day.strftime('%H:%M')

	if str(day).split(' ')[0] == str(dt.datetime.now()).split(' ')[0]: # ha ha cheap
		return 'Today, %s (%s)' % (timeofday, ago)

	if is_this_week(day):
		return day.strftime('%A - %H:%M')
	elif is_last_week(day):
		return day.strftime('%A last week')# - %H:%M
	else:
		return day.strftime('%B') + ' %s (%s)' % (date, time_ago(day)) # timeofday,







"""
UPDATE Activity SET `group` = 'version_purge'  WHERE CODE LIKE '%purged_version%' OR CODE LIKE '%version_already_purged%';
UPDATE Activity SET `group` = 'xsheet_create'  WHERE CODE LIKE '%Created Xsheet%';
UPDATE Activity SET `group` = 'audio_create'   WHERE CODE LIKE '%Exported audio%';
UPDATE Activity SET `group` = 'version_move'   WHERE CODE LIKE '%moved_version%';
UPDATE Activity SET `group` = 'shot_create'    WHERE CODE LIKE '%Created Shot%';
UPDATE Activity SET `group` = 'version_created' WHERE CODE LIKE '%Created version%';
UPDATE Activity SET `group` = 'take_create'    WHERE CODE LIKE '%Created Take%';
UPDATE Activity SET `group` = 'editorial_change_shot_length' WHERE CODE LIKE 'Changed length%';
UPDATE Activity SET `group` = 'schedule_week'  WHERE CODE LIKE '%schedule_week%';
UPDATE Activity SET `group` = 'sequence_tasks_update'  WHERE CODE LIKE 'update_sequence_tasks%';

SELECT COUNT(`group`), `group` FROM activity GROUP BY `group` ORDER BY COUNT(`group`) DESC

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

if __name__=='__main__':
	result = {}

	tm = time.time()
	for project in ('hakkebakke',):
		result['take_shoot'] = take_shoot(project)
		print "take_shoot('%s'): %s sec - %i entries" \
			  % (project, round(time.time()-tm, 3), len(result['take_shoot']))
	PROJECT = ''

	tm = time.time()
	result['shot_created'] = shot_created(PROJECT)
	print "shot_created('%s'): %s sec - %i entries" \
          % (PROJECT, round(time.time()-tm, 3), len(result['shot_created']))
	tm = time.time()

	result['version_created'] = version_created(PROJECT)
	print "version_created('%s'): %s sec - %i entries" \
          % (PROJECT, round(time.time()-tm, 3), len(result['version_created']))
	tm = time.time()

	result['shot_renamed'] = shot_renamed(PROJECT)
	print "shot_renamed('%s'): %s sec - %i entries" \
          % (PROJECT, round(time.time()-tm, 3), len(result['shot_renamed']))
	tm = time.time()

	result['shot_length_changed'] = shot_length_changed(PROJECT)
	print "shot_length_changed('%s'): %s sec - %i entries" \
          % (PROJECT, round(time.time()-tm, 3), len(result['shot_length_changed']))
	tm = time.time()