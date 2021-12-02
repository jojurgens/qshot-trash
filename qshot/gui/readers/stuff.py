"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""
import time
import qshot
from qshot import api, constants as c
import qshot.config.dbconfig as dconf
import qshot.lib.helpers as h
from qshot.lib.qpath import pathstr
import qshot.config as CONFIG
from qshot.projectpaths.fix_paths import join_projectdir




def find_shots(conditions = None,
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
		    'hello':     'reader_new.find_shots(92921)',
		    'hello-defer':'reader_new.find_shots(98989899)',
		    'tasks':     'deferred_load',
		    'versions':  'deferred_load',
		    'thumbnail': 'deferred',
		    'version_latest': 'deferred_load'
		})

		try:
			if sequences:
				# what's this good for?
				if ('solan' not in project or project=='solan2')\
				   or sequences[0]['code']=='q349.8':
					entity['_thumbnail'] = 'deferred' # b
			elif ('solan' not in project or project=='solan2'):
				entity['_thumbnail'] = 'deferred'
		except:
			pass

		entity['audio_offset_frames'] = entity['audio_offset'] # do we neeed this?
		if entity['cut_duration'] in (None, ''):
			entity['seconds'] = ''
		else:
			try:
				entity['seconds'] = h.sec2str(float(entity['cut_duration']) / 24,
				                              shortname=True, decimals=1)
			except:
				h.sec2str(float(entity['cut_duration']) / 24,
				          shortname=True, decimals=1)

	if len(shotlist):
		assert c.CUSTOM_COLUMNS # ide helper
		shotlist.fetch_custom_columns()
	return shotlist

def find_cutitems(**kwargs):
	return _find_play_cut_items('CutItem', **kwargs)

def find_playitems(**kwargs):
	return _find_play_cut_items('PlayItem', **kwargs)

def _find_play_cut_items(entity_type,
                         conditions = None,
                         project = None,
                         caller = '',
                         query_name = ''):
	items = api._gui_find(entity_type, conditions=conditions)
	version_ids = [x['version_id'] for x in items]

	versions = api._gui_find('Version', [['id', 'is', version_ids]])
	_add_data_to_versions(versions)
	versions = dict((v['id'], v) for v in versions)

	if entity_type=='CutItem':
		try:
			cutlist_id = conditions['conditions']['conditions'][0]
			assert '' in cutlist_id[0]
			cutlist_id = cutlist_id[2]
			cutlist = api._gui_find('Cutlist', id=cutlist_id)
		except Exception:
			cutlist = None
		if cutlist and len(cutlist)==1:
			cl = cutlist[0]
			for item in items:
				for k in ['audio', 'audio_date', 'edl', 'edl_date', 'movie',
					      'movie_date', 'revision_number', 'xml', 'xml_date']:
					if k in ('audio', 'edl', 'movie', 'xml'):
						item['Cutlist.'+k] = (cl[k] or '').replace('\\', '/')\
						                                  .replace('N:/sabeltann/','')\
						                                  .replace('N:/knerten5/','')
					else:
						item['Cutlist.'+k] = cl[k]
				item['link_type'] = None # hack
		else:
			for item in items:
				for k in ['audio', 'audio_date', 'edl', 'edl_date', 'movie',
					      'movie_date', 'revision_number', 'xml', 'xml_date', 'link_type']:
					item['Cutlist.'+k] = None

	for item in items:
		item['seconds'] = '{0:.1f}'.format(item['duration'] / 24.0) if item['duration'] else ''
		item['cut_duration'] = item['duration']
		item['version'] = versions.get(item['version_id'])
		if item['version']:
			for k in  ['code', 'layer', 'length', 'master', 'movie_path', 'name', 'newest', 'oldest',
			           'path_base', 'path_fullres', 'path_proxy', 'path_root',
			           'rotate', 'size', 'source_in', 'source_out', 'status', 'step', 'tagstr']:
				if item['version'][k] and k in ('audio', 'path_base', 'path_root',
				                                'path_proxy', 'path_fullres'):
					item['Version.'+k] = item['version'][k].replace('\\', '/').replace('N:/sabeltann/','')
				else:
					item['Version.'+k] = item['version'][k]

	from . import tasks as readtasks
	shotlist = [{'id': x['shot_id'], 'projectname': x['projectname'],
	             'project': x['project'], 'code': x['shotname']}
	            for x in items if x['shot_id']]
	tasks = readtasks.fetch_linked_tasks('Shot', shotlist)

	for item in items:
		item['_tasks'] = tasks['tasks_by_entity'].get(item['shot_id'], [])
		for t in item['_tasks']:
			item['task:%s'%t['step']] = t
	return items