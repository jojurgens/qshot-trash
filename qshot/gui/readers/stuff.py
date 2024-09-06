"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""
from __future__ import division # check

import time
import qshot
from qshot import api, constants as c
import qshot.lib.helpers as h
from qshot.config.tasks.status import STATUSES


def get_shots(
	    conditions = None,
	    project = None,
	    qq_linked = None,
	    text_search = '',
	    fancyfilters = None,
	    include_ids = None,
	    caller = '',
	    query_name = '',
	    api2 = False,
		api2_compare = False,
	):

	# bug 2015-07-06: conditions are emptied during query execution
	args = dict(
	    conditions = conditions,
	    fancyfilters = fancyfilters,
	    include_ids = include_ids,
	    project = project,
	    qq_linked = qq_linked,
	    text_search = text_search,
	    caller = caller,
	    query_name = query_name
	)

	if api2:
		# Ap2 2 enabled in prefs (debug menu)
		if qshot._NAVIGATION_HELPER:
			qshot._API2_SWITCH
		from qshot import api2 as api_2
		shotlist = api_2._gui_find('Shot', **args).execute() # type: api.ShotList
		if api2_compare:
			# Do same query in order to compare results
			shitlist = api._gui_find('Shot', **args).execute()
	else:
		# Standard boring shit
		shotlist = api._gui_find('Shot', **args) # type: api.ShotList
		if api2_compare:
			# Do same query in order to compare results
			from qshot import api2 as api_2
			shitlist = api_2._gui_find('Shot', **args)

	if api2_compare:
		assert sorted([s['id'] for s in shotlist]) == sorted([s['id'] for s in shitlist])
	return add_more_data_to_shots(shotlist)

def add_more_data_to_shots(shotlist):
	for entity in shotlist:
		#func = entity.update_data if qshot._QGRID_ENTITY else entity.update
		entity.update({
		    'hello':     'reader.get_shots(92921)',
		    'hello-defer':'reader.get_shots(98989899)',
		    'tasks':     'deferred_load',
		    'versions':  'deferred_load',
		    'thumbnail': 'deferred',
		    'version_latest': 'deferred_load'
		})

		entity['audio_offset_frames'] = entity['audio_offset'] # do we neeed this?
		if entity['cut_duration'] in (None, ''):
			entity['seconds'] = ''
		else:
			entity['seconds'] = h.seconds_to_string(
				entity['cut_duration'] / 24
			)

	if shotlist._listcount():
		assert c.CUSTOM_COLUMNS # ide helper
		shotlist.fetch_custom_columns()
	return shotlist


def get_cutitems(**kwargs):
	return _get_play_cut_items('CutItem', **kwargs)

def get_playitems(**kwargs):
	return _get_play_cut_items('PlayItem', **kwargs)

def _get_play_cut_items(
	    entity_type,
	    conditions = None,
	    project = None,
	    caller = '',
	    query_name = ''
	):
	from qshot import api2
	from .task import fetch_linked_tasks
	from .version import _add_data_to_versions

	if not conditions:
		return []

	# Fetch the CutItems or PlayItems
	entitylist = api2._fnd(
		entity_type, conditions=conditions, map_entity=True
	) # type: api2.entitylist.PlayItemList
	entitylist.execute()

	if not entitylist:
		return []

	versions = entitylist.versions
	_add_data_to_versions(versions)

	shotlist = entitylist.linked_shots
	tasks = fetch_linked_tasks('Shot', shotlist)
	for t in tasks['data']:
		for k in ('timelogs',
			    '_goddamn_qore_tripletex_qclock_pain',
			    '_HASH',
			    'worked1_days',
			    'worked1_hours',
			    'remain1_days',
			    'remain1_hours',
			    'worked2_hours',
			    'remain2_hours',
			    'worked2_days',
			    'remain2_days',
			):
			t.pop(k, None)

	items = entitylist

	if entity_type == 'CutItem':
		# Some extra editorial stuff for CutLists. Not really supported
		_add_editorial_data(conditions, items)

	# Attempt to extract the entity data to dicts
	# Should have used entity.extract() for this, but it's kind'a broken
	items = []
	for i, entity in enumerate(entitylist):
		data = entity.DATA
		data['linked_shot'] = entity.linked_shot
		[data.pop(k, None) for k in ('_HASH', '_thumbnail2')]
		data['tasks'] = tasks['tasks_by_entity'][entity.linked_shot.id]
		items.append(data)

	# Add a bunch of version data to the Cut/PlayItem columns.
	# This is keyed as 'Version.{column}' - eg Version.code
	version_columns = [
		'code', 'name', 'layer', 'status', 'step', 'tagstr', 'rotate', 'size',
		'length', 'source_in', 'source_out', 'master','newest', 'oldest',
		'path_base', 'path_movie', 'path_fullres', 'path_proxy', 'path_root',
		'_metadata'
	]
	for item in items:
		# Copy data from connected version into item data
		if item['duration']:
			fps = item['project']['fps'] or qshot.constants.FPS_DEFAULT
			item['seconds'] = '{0:.1f}'.format(float(item['duration']) / fps)
		else:
			item['seconds'] = ''

		item['cut_duration'] = item['duration']
		version = item['version']
##		version = versions.get(item['version_id'])
##		item['version'] = version
##		item['shot_id'] = version['shot_id']
		item['shotname'] = version['shotname']
		item['name'] = '%s/%s' % (version['shotname'], version['newest'])
		if version:
			for k in version_columns:
				if version[k] and k in (
					'audio', 'path_base', 'path_root', 'path_proxy', 'path_fullres'
				):
					# Cleanup paths hack
					item['Version.' + k] = version[k].replace('\\', '/')
				else:
					item['Version.' + k] = item['version'][k]
		else:
			for k in version_columns:
				item['Version.' + k] = ''

	# fetch corresponding tasks
	# fixme: we shouldn't need to get ALL tasks for the shots in question here
	shitlist = []

	task_columns = (
	    'code', 'id', 'usernames', 'bid_days',
	    c.TASK_WORKED, c.TASK_REMAIN,
	    'status_changed', 'status_changed_by'
	)

	for item in items:
		item[qshot.RELX+'tasks'] = item.pop('tasks')
		current_step_tasks = [
			t for t in item[qshot.RELX+'tasks'] if t['step'] == item['Version.step']
		]
		if current_step_tasks:
			if len(current_step_tasks) == 1:
				item[qshot.RELX + 'task'] = current_step_tasks[0] # singletask
				for k in task_columns:
					item['Task.' + k] = current_step_tasks[0][k]
				status = current_step_tasks[0]['status']
				#item['Task.status'] = STATUSES.get(status)
				try:
					item['Task.status'] = STATUSES.get(status).name
				except:
					item['Task.status'] = status
			else:
				item[qshot.RELX + 'task'] = {}
				item['Task.status'] = 'ERROR-#39272'
		else:
			item['task'] = {}
			item['Task.status'] = ''

	return items

def _add_editorial_data(conditions, items):
	columns1 = [
		'audio', 'audio_date',
		'edl', 'edl_date',
		'movie', 'movie_date',
		'revision_number',
		'xml', 'xml_date',
		'link_type',
	]
	try:
		cutlist_id = conditions['conditions']['conditions'][0]
		assert '' in cutlist_id[0]
		cutlist_id = cutlist_id[2]
		cutlist = api._gui_find('Cutlist', id=cutlist_id)
	except Exception:
		cutlist = None
	if cutlist and len(cutlist) == 1:
		cl = cutlist[0]
		for item in items:
			for k in columns1:
				if k in ('audio', 'edl', 'movie', 'xml'):
					item['Cutlist.' + k] = (
						(cl[k] or '')
						.replace('\\', '/')
						.replace('N:/sabeltann/', '')
						.replace('N:/knerten5/', '')
					)
				else:
					item['Cutlist.' + k] = cl[k]
			item['link_type'] = None  # hack
	else:
		for item in items:
			for k in columns1:
				item['Cutlist.' + k] = None
