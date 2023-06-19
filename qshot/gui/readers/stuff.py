"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""
from __future__ import division
import time
import qshot
from qshot import api, constants as c
import qshot.config.dbconfig as dconf
import qshot.lib.helpers as h
from qshot.lib.qpath import pathstr
import qshot.config as CONFIG
from qshot.projectpaths.fix_paths import join_projectdir
from qshot.config.tasks.status import STATUSES


def get_shots(conditions = None,
			  project = None,
			  qq_linked = None,
			  text_search = '',
			  fancyfilters = None,
			  include_ids = None,
			  caller = '',
			  query_name = ''):
	tm = time.time()

	# bug 2015-07-06: conditions are emptied during query execution
	args = dict(conditions = conditions,
		        fancyfilters = fancyfilters,
		        include_ids = include_ids,
		        project = project,
		        #sequences = sequences,
		        qq_linked = qq_linked,
		        text_search = text_search,
	            caller = caller,
		        query_name = query_name)

	# do query
	shotlist = api._gui_find('Shot', **args)
	isinstance(shotlist, api.ShotList)

##	import reader4
##	shotlist = reader4.find_2018_w_properties('Shot', **args)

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
			try:
				entity['seconds'] = h.sec2str(float(entity['cut_duration']) // 24,
				                              shortname=True, decimals=1)
			except:
				h.sec2str(entity['cut_duration'] / 24, # float
				          shortname=True, decimals=1)

	if len(shotlist):
		assert c.CUSTOM_COLUMNS # ide helper
		shotlist.fetch_custom_columns()
	return shotlist


def get_cutitems(**kwargs):
	return _get_play_cut_items('CutItem', **kwargs)

def get_playitems(**kwargs):
	return _get_play_cut_items('PlayItem', **kwargs)

def _get_play_cut_items(entity_type,
						conditions = None,
						project = None,
						caller = '',
						query_name = ''):
	from .task import fetch_linked_tasks
	from .version import _add_data_to_versions

	items = api._gui_find(entity_type, conditions=conditions)
	version_ids = [x['version_id'] for x in items]

	versions = api._gui_find('Version', [['id', 'is', version_ids]])
	_add_data_to_versions(versions)
	versions = dict((v['id'], v) for v in versions)

	if entity_type == 'CutItem':
		# Some extra editorial stuff for CutLists. Not really supported
		_add_editorial_data(conditions, items)

	version_columns = [
		'code', 'name', 'layer', 'status', 'step', 'tagstr',
		'length', 'source_in', 'source_out',
		'master','newest', 'oldest',
		'path_base', 'path_movie', 'path_fullres', 'path_proxy', 'path_root',
		'rotate', 'size'
	]
	for item in items:
		# Copy data from connected version into item data
		item['seconds'] = (
			'{0:.1f}'.format(item['duration'] // 24.0) if item['duration'] else ''
		)
		item['cut_duration'] = item['duration']
		version = versions.get(item['version_id'])
		item['version'] = version
		item['shot_id'] = version['shot_id']
		item['shotname'] = version['shotname']
		if version:
			for k in version_columns:
				if version[k] and k in ('audio', 'path_base',
										'path_root', 'path_proxy', 'path_fullres'):
					# Cleanup paths hack
					item['Version.' + k] = version[k].replace('\\', '/')
				else:
					item['Version.' + k] = item['version'][k]
		else:
			for k in version_columns:
				item['Version.' + k] = ''

	# fetch corresponding tasks
	# fixme: we shouldn't need to get ALL tasks for the shots in question here
	shotlist = [
	    {'id': x['shot_id'], 'projectname': x['projectname'],
	     'project': x['project'], 'code': x['shotname']}
	    for x in items if x['shot_id']
	]
	tasks = fetch_linked_tasks('Shot', shotlist)
	##shotlist = []
	##for x in items:
	##	if x['shot_id']:
	##		shotlist.append({
	##			'id': x['shot_id'],
	##			'projectname': x['projectname'],
	##			'project': x['project'],
	##			'code': x['shotname'],
	##		})
    ##
	task_columns = (
	    'code', 'id', 'usernames', 'bid_days',
	    c.TASK_WORKED, c.TASK_REMAIN,
	    'status_changed', 'status_changed_by'
	)
	for item in items:
		shot_tasks = tasks['tasks_by_entity'].get(item['shot_id'], [])
		item[qshot.RELX+'tasks'] = shot_tasks
		current_step_tasks = [t for t in shot_tasks if t['step'] == item['Version.step']]
		if current_step_tasks:
			if len(current_step_tasks) == 1:
				item['task'] = current_step_tasks[0] # singletask
				for k in task_columns:
					item['Task.' + k] = current_step_tasks[0][k]
				status = current_step_tasks[0]['status']
				#item['Task.status'] = STATUSES.get(status)
				try:
					item['Task.status'] = STATUSES.get(status).name
				except:
					item['Task.status'] = status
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
