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
del(os,sys,imp, startup)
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
"""
UPDATE activity SET `group`='take_created' WHERE `name` LIKE 'Created Take%'
"""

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


def version_fix_newest(projectname=''):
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
	print 'COCKSHIT'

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



def version_updated(projectname=''):
	"""Extract activities from EventLog"""
	# DELETE FROM Activity WHERE  projectname='hakkebakke' AND NAME='Created Version'
	qshot.sql.events .NO_EVENTS2 = True
	group = 'version_created'
	action = ACTIONS[group]
##	version_columns = ','.join(['code', 'id', 'project_id', 'shotname', 'shot_id',
##		                        'newest','created_by_str','created_at','created_by_id',
##		                        'projectname','step', '_thumbnail', 'length'])
	versions = execute(("SELECT code, id, step, created_at, newest, newest, length"
	                    " FROM VERSION"
	                    " WHERE projectname='%s'"
	                    " AND newest > created_at") % projectname)

	activities = Activity.find(Activity.projectname==projectname,
	                           Activity.group=='version_created')
	activities = dict((x.version_id, x) for x in activities)

	updated = []
	for version in versions:
		ac = activities.get(version['id'])
		if ac:
			if ac.date1 == version['newest']:
				continue
			ac.name = ac.name.replace('Created ','Updated ')
			ac.code = ac.code.replace('created ','updated ')
			if ac.date1:
				print ac.name, version['newest'] -  ac.date1, ac.text
			else:
				print ac.name, ac.text
			ac.date1 = version['newest'] #
			updated.append(ac)

##			#version_data = dict((x, version[x]) for x in ['newest', 'step', 'length'])
##			day ='%i' % int(version['newest'].strftime('%d'))
##			newest_str = '{newest} {day}, {year}'.format(newest=version['newest'].strftime('%B'),
##			                                             day = int(version['newest'].strftime('%d')),
##			                                             year = version['newest'].strftime('%Y'))
			ac.text = ('{step} - {length} frames, Newest frame: {newest} {day}, {year}'\
					.format(step = version['step'],
			                length = version['length'],
			                newest=version['newest'].strftime('%B'),
			                day = int(version['newest'].strftime('%d')),
			                year = version['newest'].strftime('%Y')))
			print ac.name, ac.text

##			        version['newest'].strftime('%B ')+day+version['newest'].strftime(', %Y')
##
##			version_data['newest_str'] = version['newest'].strftime('%B ')+day+version['newest'].strftime(', %Y')
##			version_data['activity_created_by'] = 'batch %s' %qshot.__detailed_version__
##			text = '{step} - {length} frames, Newest frame: {newest_str}'\
##			    .format(step = version['step'],
##
##			            .format(**version_data)
##
##			version_data = dict((x, data[x]) for x in ['newest', 'step', 'length'])
##			day ='%i' % int(version['newest'].strftime('%d'))
##			#version_data['newest_str'] = version['newest'].strftime('%d')
##			version_data['newest_str'] = version['newest'].strftime('%B ')+day+version['newest'].strftime(', %Y')
##			version_data['activity_created_by'] = 'batch %s' %qshot.__detailed_version__


##			activity = 	Activity(action['code'].format(**version),
##						            group       = group,
##						            name        = ACTIONS[group]['name'].format(**version),
##						            _thumbnail  = version['_thumbnail'],
##						            entity_type = 'Version',
##						            entity_code = version['code'],
##						            entity_id   = version['id'],
##						            project_id  = version['project_id'],
##						            projectname = version['projectname'],
##						            shot_code   = version['shotname'],
##						            shotname    = version['shotname'],
##						            shot_id     = version['shot_id'],
##						            version_code= version['code'],
##						            version_id  = version['id'],
##						            text        = ACTIONS[group]['text'].format(**version_data),
##						            created_by_str = version['created_by_str'],
##						            created_at     = version['created_at'],
##						            created_by_id  = version['created_by_id'],
##						            )
##			version_data.pop('length')
##			activity.add_to_session()
##			new_records.append(activity)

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
		    AND old_value < 2000
		    AND new_value < 2000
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

STYLE = {
    'headline': 'color:#B3CFFF; font-weight:bold',
    'light': 'color:rgb(230,230,230);',
    'greyspan': '<span style="color:#b7b7bb">',
    'nowrap': '<span style="white-space: nowrap;">',
    'box': '<div style="margin-bottom:10px;">',
    'box2': ('<div style="margin-bottom:10px; padding:5px;'+
            'border:1px solid rgb(80,80,80);">')
}
TEMPLATE_VERSION_W_THUMBNAIL = """
	%(box)s
    %(nowrap)s {typethumb} <SPAN STYLE="%(headline)s">{name}</SPAN>
    %(greyspan)s({ago})</span><BR>
	<table STYLE="%(light)s; margin-left:10px;">
	    <TR>
	        <TD valign=top>
	            {thumbnail}
	        </TD>
	        <TD STYLE="font-family:arial; font-size:12px">
	            %(nowrap)s <B>{shotname---entity_name}</B></span>
                <!--%(greyspan)s {created_by_str} - {prettyday}</SPAN>-->
                <BR>
	            <SPAN STYLE="font-size:11px; white-space: nowrap;">{text}</SPAN>
	        </TD>
	    </TR>
	</table></div>""" % STYLE

TEMPLATE_1 = """
	%(box)s
	%(nowrap)s
      {typethumb} <SPAN STYLE="%(headline)s">{name}</SPAN>
       %(greyspan)s({ago})<BR></span></span>
	<div style="%(light)s; font-family:arial; font-size:12px; margin-left:10px; white-space: wrap;">
	    <B>{shotname---entity_name}</B> - %(greyspan)s{created_by_str} - {prettyday}</FONT><BR>
	    <SPAN STYLE="%(light)s; font-size:11px"> {text} </SPAN>
	</div></div>""" % STYLE

TEMPLATE_TASK = """
	%(box)s
	<!--<IMG SRC="{task_icon}">-->
	%(nowrap)s
      <SPAN STYLE="%(headline)s">Changed <i>{step}</i> status</SPAN>
      %(greyspan)s({ago})<SPAN>
    </span>
	<BR>
	<DIV STYLE="%(light)s; font-family:arial;
                font-size:12px; margin-left:10px; white-space: nowrap;">
	    {step_icon} <B>{entity_code}</B> -
        %(greyspan)s{created_by_str} - {prettyday}</span>
	    <BR>
	  {status_icon} {new_status_name}
	</div></div>""" % STYLE


def get_html(entity_type, entities, options=None):
	options = options or {}
	tm = time.time()
	if isinstance(entities, (int,long)):
		entities = [entities] # bah
	if entity_type=='Task':
		ids = [x['shot_id'] for x in entities]
		query = ('SELECT id, _thumbnail, name, `group`, entity_code, text, created_by_str,'
		         ' created_at, data, shotname'
		         ' FROM Activity WHERE shot_id IN (%s) AND `group`="task_status"'
		         ' ORDER BY created_at DESC') % ','.join(map(str, ids))
		task_step = entities[0]['step']
	else:
		ids = [x['id'] for x in entities]
		query = (('SELECT _thumbnail, name, `group`, entity_code, text, created_by_str,'
			      ' created_at, data, shotname'
			      ' FROM Activity WHERE %s_id IN (%s) ORDER BY created_at DESC')\
			     % (entity_type.lower(), ','.join(map(str, ids))))

	result = execute(query, scoped_session=True)
	#print query
	#print round(time.time()-tm, 3)
	#print '-'*80

	html = []
	import datetime
	task_fuckers = {}
	other_fuckers = []
	SKIP_SETTING_WTG = True

	for x in result:
		x['created_by_str'] = x['created_by_str'].capitalize()
		if x['group'] == 'task_status':
			_unpickle(x)
			if not x['data']:
				print 'NO DATA', x
			elif x['data']['task_step'] not in task_fuckers:
				if SKIP_SETTING_WTG and (x['data']['old_value'] in (None,'')
				                         and x['data']['new_value'] in ('',None,'wtg')):
					continue
				#task_fuckers.setdefault(x['data']['task_step'], [])
				if entity_type=='Task' and x['data']['task_step']==task_step:
					# If the Activity panel is showing on the Task page, we'll want
					# to show *all* activities for selected step, and the latest
					# activity for other steps
					task_fuckers[x['id']] = x
				else:
					task_fuckers[x['data']['task_step']] = x
		else:
			other_fuckers.append(x)

	filterered = task_fuckers.values() + other_fuckers
	filterered = sorted(filterered, key=lambda x: x['created_at'])
	filterered.reverse()

	for x in filterered:
		x['datestr'] = x['created_at'].strftime
		x['prettyday'], x['ago'] = prettyday(x['created_at'])

		if x['group'] == 'task_status':
			#_unpickle(x)
			x.update({
			    'task_icon': qicons.shotgun.Task.url,
			    'step':   x['data']['task_step'],
			    'new_status_name': _get_status_name(x['data']['new_value']),
			    'transparent': qicons.gui.transparent.url,
			    'status': x['data']['new_value']})

			stepConfig = STEPS.get(x['step'])
			if stepConfig:
				x['step_icon'] = '<IMG SRC="%s">' % stepConfig.icon.url
				x['step'] = stepConfig.name
			else:
				x['step_icon'] = '<IMG SRC="%s">' % qicons.shotgun.Task.url
				x['step'] = x['step'].capitalize()

			if not x['status']:
				x['new_status_name'] = 'none'
				x['status_icon'] = ''
			else:
				x['new_status_name']
				x['status_icon'] = '<IMG SRC="%s">' % STATUSES.get(x['status']).icon.url
			x['headline'] = ('Changed status on {step_icon} {step}'
			                 ' to {status_icon} {new_status_name}').format(**x)
			x['headline'] = ('Changed status on <i>{step}</i>'
			                 ' to {status_icon} {new_status_name}').format(**x)
##			    .format(task_icon = qicons.shotgun.Task.url,
##			            step_icon = STEPS.get(x['data']['task_step']),
##			            status    = STATUSES.get(x['data']['new_value']),
##			            step      = STEPS.get(x['data']['task_step']),
##			            status_icon = STATUSES.get('Shot', x['data']['new_value']))
# /end x['group'] == 'task_status':

		if x['name'] == 'Created Version (shoot)':
			continue

##		if 'Created Version' in x['name'] or 'Created Shot' in x['name']:
##			thumbnail = ''
##			if x['_thumbnail']:
##				thumbnail = qshot._extract_thumbnail(x)
##				x['thumbnail'] = '<IMG SRC="file:///%s">' % (thumbnail['thumbnail_path'] % 64)
##			else:
##				x['thumbnail'] = ''

		# Refactoring this so that eventually all activity types use templates;
		# not whatever is set on the record for `name` and `text`
		if x['group'] in ('version_purge',):
			_unpickle(x)
			action = ACTIONS[x['group']]
			x['typethumb'] = action['icon']
			if x['typethumb']:
				x['typethumb'] = '<IMG SRC="%s">' % x['typethumb']
			x['name'] = action['name'].format(**x)
			if x['data']:
				x['text'] = action['text'].format(**x)
			else:
				x['text'] = ''
			x['shotname---entity_name'] = x['entity_code']
			html.append(TEMPLATE_1.format(**x))
		else:
			name = x['name'].lower()
			x['typethumb'] = ACTIONS.get(x['group'], {}).get('icon', '')
			if x['typethumb']:
				x['typethumb'] = '<IMG SRC="%s">' % x['typethumb']
			x['event_thumb'] = ''

			if x['entity_code']:
				x['shotname---entity_name'] = x['entity_code']
			else:
				x['shotname---entity_name'] = x['shotname']

			if x['text']:
				x['text'] = x['text'].replace('\n','<BR>')
				_unpickle(x)
			else:
				x['text'] = ''

			#x['time_ago'] = time_ago(x['created_at'])

			if 'Created Version' in x['name'] or 'Updated Version' in x['name']:
				#elif 'Created Version' in x['name'] or 'Updated Version' in x['name'] or 'Created Shot' in x['name']:
				if x['_thumbnail']:
					thumbnail = qshot._extract_thumbnail(x)
					x['thumbnail'] = '<IMG SRC="file:///%s">' % (thumbnail['thumbnail_path'] % 64)
				else:
					x['thumbnail'] = ''
				x['text'] = x['text'].split(' - ')[-1] # dont show step name
				html.append(TEMPLATE_VERSION_W_THUMBNAIL.format(**x))
			elif x['group'] == 'task_status':
				html.append(TEMPLATE_TASK.format(**x))
			else:
				html.append(TEMPLATE_1.format(**x))

	header = '<body style="color:rgb(230,230,230); font-family:arial; font-size:12px">'
	#print 'GENERATED HTML', round(time.time()-tm, 3)
	if 'qshot-dev' in __file__:
		html.append('<i>Generated in %s seconds</i>' % round(time.time()-tm, 3))
	return header + '\n'.join(html)

def _unpickle(x):
	if x['data']:
		try:
			x['data'] = cPickle.loads(x['data'])
			x['text'] = x['text'].format(**x['data'])
		except:
			x['data'] = None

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

_TODAY = dt.date.today()
def prettyday(day):
	import datetime as dt
	from qshot.lib.helpers import time_ago
	def is_yesterday(day):
		return day.isocalendar()[1] == (_TODAY - dt.timedelta(days=1)).isocalendar()[1]
	def is_this_week(day):
		return day.isocalendar()[1] == _TODAY.isocalendar()[1]
	def is_last_week(day):
		return day.isocalendar()[1] == _TODAY.isocalendar()[1]-1
	def is_this_year(day):
		return day.isocalendar()[0] == _TODAY.isocalendar()[0]

	date = '%i' % int(day.strftime('%d'))
	ago = time_ago(day)
	timeofday = day.strftime('%H:%M')

	if str(day).split(' ')[0] == str(dt.datetime.now()).split(' ')[0]: # ha ha cheap
		return 'Today, %s' % timeofday,  ago
	elif is_yesterday(day):
		return day.strftime('%b {0}, %H:%M').format(date), 'Yesterday'
	elif is_this_week(day):
		return day.strftime('%b {0}, %H:%M').format(date), day.strftime('%A')
	elif is_last_week(day):
		return day.strftime('%b {0}').format(date), day.strftime('%A last week')
	elif is_this_year(day):
		return day.strftime('%b {0}').format(date), time_ago(day)
	else:
		return day.strftime('%b {0} %Y').format(date), time_ago(day)


def _event_cleanup(event):
	if event['old_value']:
		event['old_value'] = event['old_value'].replace("'",'')
	if event['new_value']:
		event['new_value'] = event['new_value'].replace("'",'')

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
	        EventLog.entity_id,
	        Task.shot_id AS shot_id,
	        Task.code    AS task_code,
	        Task.step    AS task_step
	FROM EventLog, Task
	WHERE EventLog.entity_type    = 'Task'
	  AND EventLog.attribute_name = 'status'
	  AND EventLog.entity_id      = Task.id
	  AND Task.shot_id IS NOT NULL
	 {project}{latest}
	""" # AND Task.code LIKE 'q012.0_s001.0%'
	def __init__(self, projectname, dry_run=False):
		if projectname:
			self.project = ProjectCache().get_project(projectname)
		else:
			self.project = None
		self.dry_run = dry_run
		self.events = None
		self.result = {'activity_count': 0, 'event_count': 0}


	def get_latest_activity_id(self):
		"""
		Get the EventLog id for the latest event that has been saved as an Activity.
		We will create Activity entries for all events newr than that one.
		"""
		if self.project:
			project_clause = " AND project_id='%s' " % self.project['id']
		else:
			project_clause = ''
		querystr = ("SELECT event_id FROM Activity"
		            " WHERE `group`='task_status'%s"
		            " ORDER BY event_id DESC LIMIT 1"
		            % (" AND project_id=%i " % self.project['id']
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
		querystr = self._eventlog_query.format(project=project, latest=latest)
		return '\n'.join([x.replace('\t', '', 1) for x in querystr.split('\n')])

	def execute(self, start_at=None):
		if start_at:
			activities = execute('SELECT event_id FROM Activity WHERE project_id=%i'
			                     % self.project['id'])
			activities = [x['event_id'] for x in activities]
		else:
			activities = None

		events = self.events or self.get_events(start_at)
		if not events:
			print 'TaskStatus: No new events'
			return
		new_activities = []
		booger = 0
		for i,e in enumerate(events):
			if activities and e['id'] in activities:
				# An Activity entry already exists for this event
				continue

			project = ProjectCache().get_project(e['projectname'])
			e['step_name'] = _get_step_name(e['task_step'])
			e['User'] = e['user'].capitalize()

			if e['old_value']:
				e['old_value'] = e['old_value'].replace("'",'')
			if e['new_value']:
				e['new_value'] = e['new_value'].replace("'",'')
				e['new_status_name'] = _get_status_name(e['new_value'])

			e['action'] = 'changed' if e['old_value'] else 'set'
			text = '{task_code} - {User} {action} status on {step_name} to {new_status_name}'.format(**e)

			name = 'Changed status on Task %s/%s' % (e['projectname'], e['task_code'])
			activity = 	Activity(name,
				                name = name,
				                group = 'task_status',
				                entity_type = 'Shot',
				                entity_code = e['task_code'],
				                entity_id   = e['entity_id'],
				                project_id  = project['id'],
				                projectname = e['projectname'],
				                shot_id     = e['shot_id'],
				                text        = text,
				                data        = e,
				                event_id    = e['id'],
				                created_by_str = e['user'],
				                created_at = e['created_at'])
			new_activities.append(activity)
			qshot.PRINT(name, 'Activity on task %s' % e['entity_id'])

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


def task_status(projectname, dry_run=False):
	doobah = TaskStatus(projectname, dry_run)
	doobah.execute()
	return doobah

def main():
	import qshot.sql.model as m
	DRY_RUN = False
	active_projects = ['olsenbanden_2017', 'knerten4', 'elias', 'solan3']
	active_projects = ['kutoppen']
	CONFIG = {
	    'task_status':         active_projects, # ('elias','odd','knutsen','hakkebakke')
	    'take_shoot':          ['solan3'],
	    'shot_created':        active_projects,
	    'version_created':     active_projects,#['kongsberg_protector', 'knerten4'],
	    'version_updated':     active_projects,#['kongsberg_protector', 'knerten4'],
	    #'take_shoot':          [],
	    #'shot_created':        [], #'version_created':     [],
	    'shot_length_changed': active_projects}

	result = dict((k, {}) for k in CONFIG.keys())

	# task_status
	for project in CONFIG['task_status']:
		tm = time.time()
		result['task_status'] = task_status(project, DRY_RUN)
		print "\nACTIVITY: task_status(): %s sec - %i entries" \
			  % (round(time.time()-tm, 3),
		         result['task_status'].result['activity_count'])
		m.Activity._replace_sessions(print_=False)

	project
	return
	# take_shoot
	for project in CONFIG['take_shoot']:
		tm = time.time()
		result['take_shoot'] = take_shoot(project)
		print "\nACTIVITY: take_shoot('%s'): %s sec - Created %i, updated %i entries" \
	          % (project, round(time.time()-tm, 3),
		         len(result['take_shoot'][0]),
		         len(result['take_shoot'][1]))
		m.Activity._replace_sessions(print_=False)


	# shot_created
	for project in CONFIG['shot_created']:
		tm = time.time()
		result['shot_created'] = shot_created(project)
		print "\nACTIVITY: shot_created('%s'): %s sec - %i entries" \
	          % (project, round(time.time()-tm, 3), len(result['shot_created']))
		m.Activity._replace_sessions(print_=False)


	# version_created
	for project in CONFIG['version_created']:
		tm = time.time()
		result['version_created'] = version_created(project)
		print "\nACTIVITY: version_created('%s'): %s sec - %i entries" \
		        % (project, round(time.time()-tm, 3), len(result['version_created']))
		m.Activity._replace_sessions(print_=False)


	# version_updated
	for project in CONFIG['version_updated']:
		tm = time.time()
		result['version_updated'] = version_updated(project)
		print round(time.time()-tm, 3)
		print "\nACTIVITY: version_updated('%s'): %s sec - %i entries" \
		        % (project, round(time.time()-tm, 3), len(result['version_updated']))
		m.Activity._replace_sessions(print_=False)

	# shot_length_changed
	for project in CONFIG['shot_length_changed']:
		tm = time.time()
		result['shot_length_changed'] = shot_length_changed(project)
		print "shot_length_changed('%s'): %s sec - %i entries" \
	          % (project, round(time.time()-tm, 3), len(result['shot_length_changed']))
		tm = time.time()



##	result['shot_renamed'] = shot_renamed(PROJECT)
##	print "shot_renamed('%s'): %s sec - %i entries" \
##          % (PROJECT, round(time.time()-tm, 3), len(result['shot_renamed']))
##	tm = time.time()

if __name__=='__main__':
	#doobah = TaskStatus('kutoppen')
	#doobah.execute(start_at=1)
	while 1:
		print 'RUN ACTIVITY'
		main()
		time.sleep(600)
