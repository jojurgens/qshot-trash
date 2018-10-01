"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""
import time
import qshot
import qshot.api as api
import qshot.api.db as db
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
import qshot.sql.helpers as sqh
_NO_VALUE = qshot._NO_VALUE


LOAD_COLUMNS = {
    'Version': {
        'main': ['Version.id',
                 'Version.shot_id',
                 'Version.code',
                 'Version.step',
                 'Version.status',
                 'Version.newest',
                 'Version.oldest',
                 'Version._thumbnail',
                 'Version.missing_frameranges',
                 'Version.size',
                 'Version.length',

                 # some more, to make Shots work and all. Fix later
                 'Version.project_id', # could inject it, but fuckit
                 'Version.path_root',
                 'Version.path_base',
                 'Version._filetypes',

                 # The following is needed for Rv playback only. Should inject later
                 'Version.source_in',
                 'Version.source_out',
                 #'Version.path_proxy',
                 ]
    }
}
if CONFIG.VERSIONS_IN_SHOTLIST:
	LOAD_COLUMNS['Version']['main'].append('Version.movie_path')


def add_master_version_to_shot(entities,
                               step = 'date',
                               inject = False,
                               columns = None,
                               caller = '',
                               prnt = False,
                               map_entity = None,
                               **swallow):
	tm = time.time()
	if swallow:
		qshot.RAISE_HELL('unknown args')

	fancyfind_args = {'shot_id': [s['id'] for s in entities],
	                  'master': True}

	if step not in ('date','status','step'):# huh?
		# When filtering by date, status or step, we currently fetch all versions
		# and then figure out which one to use. This is of course very inefficient
		fancyfind_args['step'] = step

	qtm = time.time()
	elist = api.find('Version',
	                 columns = columns,
	                 project = entities[0]['project'],
	                 query_name = 'q::reader.add_master_version_to_shot',
	                 map_entity = map_entity,
	                 **fancyfind_args)
	versions = elist.execute(expire=True, query_name=caller)

	# figure out which version is the latest if step==date/step
	if step in ('date','step'):#'status',
		versions_by_shot = dict((v['shot_id'], []) for v in versions)
		for v in versions:
			versions_by_shot[v['shot_id']].append(v)
		if step == 'date':
			versions = []

			for shot_versions in versions_by_shot.values():
				shot_versions = sorted(shot_versions, key=lambda v: v['newest'])
				if shot_versions:
					versions.append(shot_versions[-1])

		elif step == 'step':
			versions = []
			from qshot.config_tasks import STEPS3
			for shot_versions in versions_by_shot.values():
				by_step = []

				# First we sort by step, then - usually - by newest frame.
				# Except on Hakkebakke we can't do that, because reasons
				secondary_sort_key = 'newest'
				if entities[0]['projectname'] == 'hakkebakke': # qvisten hack
					secondary_sort_key = 'code'

				for v in shot_versions:
					# Version has no step, or steps we don't want to use for playback. Put
					# them at end of list, so they're only played if nothing else exists
					if v['step'] in (None,'', 'vfx'):
						by_step.append((-1, v['step'], v[secondary_sort_key], v))

					elif step in ('step', 'STEP'):
						# Sometimes versions that are added manually get this.
						# Add them first so that we can see them in gui and fix it
						by_step.append((10000, v['step'], v[secondary_sort_key], v))

					else:
						if not STEPS3['Shot'].get(v['step']):
							by_step.append((666, v['step'], v[secondary_sort_key], v))
						else:
							step = STEPS3['Shot'][v['step']]
						by_step.append((step.weight, v['step'], v[secondary_sort_key], v))

				# this was in 2.3; probably not needed
				versions.append(sorted(by_step)[-1][-1])

	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in entities:
		latest_version = versions_by_shot_id.get(s['id'])

		if latest_version:
			versions[s['id']] = latest_version
			if inject:
				s['version_latest'] = latest_version
				##if inject_thumbnail:
				##	if s['version_latest'] and 'thumbnail' in latest_version:
				##		s['thumbnail'] = latest_version['thumbnail']
				##	else:
				##		s['thumbnail'] = {}
		else:
			if inject:
				# todo: Maybe should have empty version placeholder here
				# at least dict is better than None, so that shot.version_latest.get('key') wont fail
				s['version_latest'] = {}
				##if inject_thumbnail:
				##	s['thumbnail'] = {}
		_add_paths_to_versions(s['project'], versions.values())
	return versions

def _add_paths_to_versions(project, versions):
	projectcache = api.cache.ProjectCache()
	for v in versions:
		# Add project
		v['project'] = projectcache.get(project)
		v['projectname'] = v['project'].code

		# Add paths to the version
		if 'path_root' in v:
			v['path_proxy'] = api.version.get_path(v, fullres=False)
			v['path_fullres'] = api.version.get_path(v, fullres=True)


def READ_find_versions(filters, query_name='q::READ_find_versions'):
	"""Fetchs versions for the Version page. Injects some shot data and adds summary column"""
	import qshot.entities.version.summary as summary

	tm = time.time()
	versions = api._gui_find('Version',
	                         conditions = filters['conditions'],
	                         project = filters['project'],
	                         #linked = linked,
	                         query_name = query_name,
	                         text_search = filters.get('text_search'))

	# add some shot data
	# if we're filtering by shot related data, this could be optimized even
	# more, since we'll be asking for the same shots twice
	if versions:
		shot_ids = [v['shot_id'] for v in versions if v['shot_id']]
		if shot_ids:
			shot_ids = ','.join(map(str, set(shot_ids)))
			tm = time.time()
			shots_on_versions = db.execute(
				'SELECT code,id,seqname,cut_duration FROM Shot WHERE id IN (%s)' % shot_ids)
			##print '    Shots in versions query: %s sec' % round(time.time()-tm, 3)
			shots_on_versions = dict((sv['id'], sv) for sv in shots_on_versions)
			for v in versions:
				if qshot._QGRID_ENTITY: # @ent_or_dict
					v.set_relationship_attr('shot',
										    shots_on_versions.get(v['shot_id']))
					v.shot['entity_type'] = 'Shot'
				else:
					v['shot'] = shots_on_versions.get(v['shot_id'])
					if v['shot']:
						v['shot']['entity_type'] = 'Shot'
		else:
			for v in versions:
				v['shot'] = None

	for v in versions:
		summary.get_version_summary2(v)
		v['path_proxy'] = api.version.get_path(v, fullres=False)
		v['path_fullres'] = api.version.get_path(v, fullres=True)
	return versions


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
			entity['seconds'] = h.sec2str(float(entity['cut_duration']) / 24, shortname=True, decimals=1)

	if qshot._CUSTOM_COLUMNS and len(shotlist):
		shotlist.fetch_custom_columns()
	return shotlist


def find_tasks(filters, limit=None, query_name=''):
	"""Used by task page"""
	import qshot.sql.base as base
	import qshot.api.project as api_project

	filters = {'conditions': filters['conditions'],
		       'dates':       filters.get('dates'),
		       'text_search': filters.get('text_search')}

	result = api._gui_find('Task',
	                       caller='Main Grid.load',
	                       query_name=query_name,
	                       **filters)

	if CONFIG.TASK_LIMIT_BANG:
		if limit and result.count > limit: # ugly
			result.limit(limit) # gonna fail, fix later
			result._queryset.query.count()

	tm = time.time()
	import datetime
	from qshot import Path
	tasks = result.execute()
	#print 'find_tasks: execute %s sec #378383', round(time.time()-tm, 3)
	return result


