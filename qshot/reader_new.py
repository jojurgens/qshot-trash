"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""
import time
import qshot
import qshot.api as api
import qshot.api.db as db
import qshot.config.dbconfig as dconf
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
import qshot.sql.helpers as sqh
_NO_VALUE = qshot._NO_VALUE
PRINT = False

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
                 'Version._errors',
                 'Version.master',

                 # The following is needed for Rv playback only. Should inject later
                 'Version.source_in',
                 'Version.source_out',
                 #'Version.path_proxy',
                 ]
    }
}
if CONFIG.VERSIONS_IN_SHOTLIST:
	LOAD_COLUMNS['Version']['main'].append('Version.movie_path')


class ShotVersions(object):
	"""Fetch versions on shot"""
	def __init__(self, shots, step, inject=False, inject_thumbnail=None,
	             columns=None, map_entity = False, caller='', strategy='',
	             show_selected_step_only=None, **sqwasds):
		self.shots = shots
		self.step = step
		self.columns = columns
		self.options = {
		    'caller': caller,
		    'inject': inject,
		    'strategy': strategy,
		    'map_entity': map_entity,
		    'inject_thumbnail': inject_thumbnail,
		    'show_selected_step_only': show_selected_step_only
		}
		#if swallow:
		#	qshot.RAISE_HELL('unknown args')
		self.data = self.main()

	def main(self):
		import qshot.entities.version.model as vmodel
		import qshot.entities.version.summary as summary
		tm = time.time()

		filters = {'shot_id': [s['id'] for s in self.shots]} ##'master': True
		##if self.step not in ('date','status','step'):# huh?
		##	# When filtering by date, status or self.step, we currently fetch all versions
		##	# and then figure out which one to use. This is of course very inefficient
		##	filters['step'] = self.step

		qtm = time.time()
		elist = api.find('Version',
			             columns = self.columns,
			             project = self.shots[0]['project'],
			             query_name = 'q::reader.add_master_version_to_shot',
			             map_entity = self.options['map_entity'],
			             **filters)
		versions_all = elist.execute(expire=True, query_name=self.options['caller'])
		shots_by_id = dict((s['id'],s) for s in self.shots)

		# 2.7
		# */*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*
		# .-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-# Diff anchor

		# Always figure out what versions to display when prioritizing by date, so
		# that we can fall back to the latest version if no version exists for selected step
		versions_all_by_shot = {}
		for v in versions_all:
			versions_all_by_shot.setdefault(v['shot_id'], [])
			versions_all_by_shot[v['shot_id']].append(v)
		del versions_all

		versions_by_date = {}
		for shot_id, shot_versions in versions_all_by_shot.items():
			v = self._select_version_by_date(shot_versions)
			if v:
				versions_by_date[shot_id] = v

		# this is where the pigs get wings Figure out which version to show
		# if prioritizing by date or self.step
		shot_id, shot_versions, v, newest_step_version, step_versions \
		    = [None for i in range(5)]

		if self.step=='date':
			# Figure out which version to show if prioritizing by date
			versions = versions_by_date.values()
		elif self.step == 'step':
			# Same, if prioritizing by self.step
			versions = self._select_versions_by_step(versions_all_by_shot)
		else:
			# User specified self.step
			versions = []
			for shot_id, shot_versions in versions_all_by_shot.items():
				newest_step_version = None
				step_versions = [v for v in shot_versions if v['step']==self.step]
				if step_versions:
					newest_step_version = \
						self._select_version_by_date(step_versions)
				if newest_step_version:
					versions.append(newest_step_version)
					newest_step_version[qshot.C.VERSION_HACK_this_is_the_step_we_want] = True
				elif not self.options['show_selected_step_only']:
					newest_version = versions_by_date.get(v['shot_id'])
					newest_version[qshot.C.VERSION_HACK_this_is_the_step_we_want] = False
					versions.append(newest_version)

		del(self.step, shot_id, shot_versions, v, newest_step_version, step_versions)

		if self.options['strategy']!='thumbnails':
			for v in versions:
				v['errors'] = vmodel._extract_error_list(v)
				summary.get_version_summary2(v)
				#v['project'] = shots_by_id[v['shot_id']]['project']
				#v['projectname'] = v['project']['code']

				#project = shots_by_id[v['shot_id']]['project']
				self._add_paths_to_version(v)

		versions_all_by_shot_id = dict((v['shot_id'],v) for v in versions)
		versions = {}
		for shot_id, shot in shots_by_id.items():
			v = versions_all_by_shot_id.get(shot_id)
			if v:
				versions[shot_id] = v
				#if not versions[shot_id]:
				#	versions[shot_id] = 'FUCK YOUR UGLY FACE'
				if self.options['inject']:
					shot['version_latest'] = versions[shot_id]
					#s['_thumbnail'] = versions[s['id']]['_thumbnail']
					######################if self.options['inject_thumbnail']:
					######################	_add_thumbnaildata(s, versions)

		#_add_paths_to_versions(s['project'], versions.values())
		return versions

	def _select_version_by_date(self, shot_versions):
		projectname = shot_versions[0]['projectname']
		# `sort_column` - Which column to sort versions by. Usually newest
		#(date of newest frame in image sequence)
		sort_column = dconf.playback_by_date__order_by.getconf(projectname)

		# Playable steps that should be ignored (unless nothing else is available).
		# Usually vfx, cloth sim and other renders that only show parts of the image
		exclude_steps = dconf.playback_by_date__exclude_steps.getconf(projectname)

		max_length = max([v['length'] for v in shot_versions])

		# How to prioritize versionstypes when showing versionstypes by date in shotlist
		priority_order = ['master', 'not_master', 'test_renders', 'excluded_steps']
		versionstypes = dict((pr, []) for pr in priority_order)

		for v in sorted(shot_versions, key=lambda v: sort_column):
			if v['step'] in dconf.playback_by_date__exclude_steps.getconf(projectname):
				# Versions whose steps are ignored (usually Vfxm Cloth Sim, etc)
				versionstypes['excluded_steps'].append(v)

			elif (v['step'] in dconf.version_steps__has_preview_still.getconf(projectname)
				and v['length']==1 and max_length > 1):
				# looks like this is just as single frame test render.
				versionstypes['test_renders'].append(v)

			elif v['master']:
				# This is what we want!
				versionstypes['master'].append(v)

			else:
				# Version.master has been set to False. We only show these when no
				# masters can be found
				versionstypes['not_master'].append(v)

		for prio in priority_order:
			if versionstypes[prio]:
				return versionstypes[prio][-1]

	def _select_versions_by_step(self, versions_all_by_shot):
		versions = []
		from qshot.config_tasks import STEPS3
		for shot_versions in versions_all_by_shot.values():
			by_step = []
			# First we sort by self.step, then - usually - by newest frame.
			# But on Hakkebakke we can't do that, because reasons
			secondary_sort_key = 'newest'
			if shot_versions[0]['projectname'] == 'hakkebakke':
				secondary_sort_key = 'code'
			for v in shot_versions:
				# No self.step, or steps we don't really want. Put them at end of
				# list, so they're only played if nothing else exists
				if v['step'] in (None,'', 'vfx'): # WHAAAAT, sim or vfx
					by_step.append((-1, v['step'], v[secondary_sort_key], v))
				elif self.step in ('step', 'STEP'):
					# Sometimes versions that are added manually get this.
					# Add them first so that we can see them in gui and fix it
					# No idea if this bug still exists, actually...
					by_step.append((10000, v['step'], v[secondary_sort_key], v))
				else:
					if not STEPS3['Shot'].get(v['step']):
						by_step.append((666, v['step'], v[secondary_sort_key], v))
					else:
						self.step = STEPS3['Shot'][v['step']]
					by_step.append((self.step.weight, v['step'], v[secondary_sort_key], v))
			versions.append(sorted(by_step)[-1][-1])
		return versions

	def _add_paths_to_version(self, v):
		#import qshot.api.project as api_project
		import qshot.projectpaths.version_path as version_path
		#project = api_project.ProjectCache().get_project(v['project_id'])
		#projectcache = api_project.ProjectCache()

		#for v in versions:
		#	v['project']      = project
		#	v['path_proxy']   = version_path.get_path(v)
		#	v['path_fullres'] = version_path.get_path(v, fullres=True)

		#for v in versions:
		# Add project
		#v['project'] = project
		#v['projectname'] = v['project']['code']

		# Add paths to the version
		if 'path_root' in v:
			v['path_proxy']   = version_path.get_path(v, fullres=False)
			v['path_fullres'] = version_path.get_path(v, fullres=True)

	def _add_thumbnaildata(self, s, versions):
		if s['version_latest'] and 'thumbnail' in versions[s['id']]:
			s['thumbnail'] = versions[s['id']]['thumbnail']
		elif s['version_latest'] and versions[s['id']].get('_thumbnail'):
			from qshot import Path
			import datetime
			try:
				versions[s['id']]['thumbnail'] = qshot._extract_thumbnail(versions[s['id']])
				s['thumbnail'] = versions[s['id']]['thumbnail']
			except:
				s['thumbnail'] = {}
		else:
			s['thumbnail'] = {}

	def _add_paths_to_versions(self, project, versions):
		projectcache = api.cache.ProjectCache()
		for v in versions:
			# Add project
			v['project'] = projectcache.get(project)
			v['projectname'] = v['project'].code

			# Add paths to the version
			if 'path_root' in v:
				v['path_proxy'] = api.version.get_path(v, fullres=False)
				v['path_fullres'] = api.version.get_path(v, fullres=True)


def add_master_version_to_shot(shots,
                               step = 'date',
                               inject = False,
                               columns = None,
                               caller = '',
                               map_entity = None,
                               strategy = 'all',
                               show_selected_step_only = False,
                               **swallow):
	if 1:
		args = locals().copy(); del args['swallow']
		shotversions = ShotVersions(**args)
		return shotversions.data# dict((v['shot_id'], v) for v in shotversions.data)
	#except:
	#	return {}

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


