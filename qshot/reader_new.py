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

LOAD_COLUMNS = {
    'Version': {
        'thumbnails_only':  ['id', 'shot_id', 'step', 'newest',
                             '_thumbnail', 'length', 'master'],
        'main': ['Version.id',
                 'Version.shot_id',
                 'Version.code',
                 'Version.step',
                 'Version.layer',
                 'Version.status',
                 'Version.newest',
                 'Version.oldest',
                 'Version._thumbnail',
                 #'Version.missing_frameranges',
                 'Version.size',
                 'Version.length',
				 'Version.rotate',

                 # some more, to make Shots work and all. Fix later
                 'Version.project_id', # could inject it, but fuckit
                 'Version.path_root',
                 'Version.path_base',
				 'Version.path_movie',
				 'Version.movie_date',
				 #'Version.movie_outdated',
                 'Version._filetypes',
                 'Version._errors',
                 'Version.master',

                 # The following is needed for Rv playback only. Should inject later
                 'Version.source_in',
                 'Version.source_out',
                 'Version.head',
                 'Version.tail',
                 'Version.audio',
                 'Version.audio_offset',
                 'Version.blast_version',

				 'Version.date_proxy',
				 'Version.date_dnxhd'
                 ]
    }
}
if CONFIG.VERSIONS_IN_SHOTLIST:
	LOAD_COLUMNS['Version']['main'].append('Version.movie_path')


class ShotVersions(object):
	"""Fetch versions on shot"""
	def __init__(self, shots, step, inject=False, inject_thumbnail=None,
	             columns=None, map_entity = False, caller='', strategy='',
	             show_selected_step_only=None, show_master_only=False, **swallow):
		if swallow:
			qshot.RAISE_HELL('unknown args')
		self.shots = shots
		self.step = step
		if columns=='this_is_so_lame_but_need_it_for_backwards_compatibility':
			self.columns = None
		elif columns:
			self.columns = columns
		else:
			self.columns = LOAD_COLUMNS['Version']['main']

		self.options = {
		    'caller': caller,
		    'inject': inject,
		    'strategy': strategy,
		    'map_entity': map_entity,
		    'inject_thumbnail': inject_thumbnail,
		    'show_selected_step_only': show_selected_step_only,
			'show_master_only': show_master_only
		}
		self.data = self.main()

	def main(self):
		tm = time.time()
		##qtm = time.time() # Fetch versions - filtered by shot ids
		filters = [['shot_id', 'is', [s['id'] for s in self.shots]]]
		if self.options['show_master_only']: # Limit to master versions (is this used?)
			filters.append(['master', 'is', True])

		if self.step=='animsteps':
			# Exclude anything that isnt an animation step
			filters.append(['step', 'is', ['animatic', 'previz', 'layout', 'block', 'anim']])
		elif self.step=='rendersteps':
			# Exclude anything that isnt an animation step
			filters.append(['step', 'is', ['light', 'preview', 'render', 'comp']])

		versions_all = api._fnd('Version', filters,
								columns = self.columns,
								project = self.shots[0]['project'],
								query_name = 'q::reader.add_master_version_to_shot',
								map_entity = self.options['map_entity'])
		##versions_all = elist.execute(expire=False, query_name=self.options['caller'])

		# Always decide which versions to display when prioritizing by date, so
		# that we can fall back to the latest version if none exists for selected step
		all_versions_by_shot = {}
		animatic_versions_by_shot = {}
		shots_by_id = dict((s['id'],s) for s in self.shots)
		for v in versions_all:
			if v['step'] == 'animatic' and self.step=='animsteps':
				animatic_versions_by_shot.setdefault(v['shot_id'], [])
				animatic_versions_by_shot[v['shot_id']].append(v)
			else:
				all_versions_by_shot.setdefault(v['shot_id'], [])
				all_versions_by_shot[v['shot_id']].append(v)

			if self.options['strategy']=='thumbnails':
				# Only fetching a couple of columns, so need to add project here, as
				# it is not done by api:
				v['project'] = shots_by_id[v['shot_id']]['project']
				v['projectname'] = v['project'].code
				v['project_id'] = v['project'].id
		del versions_all

		versions_by_date = {}
		for shot_id, shot_versions in all_versions_by_shot.items():
			v = self._select_version_by_date(shot_versions)
			if v:
				versions_by_date[shot_id] = v

		# This is where the pigs get their wings:
		# Figure out which version to show if prioritizing by date or step
		shot_id, shot_versions, v, newest_step_version, step_versions \
		    = [None for i in range(5)]

		if self.step in ('date', 'animsteps', 'rendersteps'):
			# Figure out which version to show if prioritizing by date
			versions = versions_by_date.values()
		elif self.step == 'step':
			# Same, if prioritizing by step
			versions = self._select_versions_by_step(all_versions_by_shot)
		else:
			# User specified step
			versions = []
			for shot_id, shot_versions in all_versions_by_shot.items():
				newest_step_version = None
				step_versions = [v for v in shot_versions if v['step']==self.step]
				if step_versions:
					newest_step_version = \
						self._select_version_by_date(step_versions)
				if newest_step_version:
					versions.append(newest_step_version)
					newest_step_version[c.VERSION_HACK_this_is_the_step_we_want] = True
				elif not self.options['show_selected_step_only']:
					newest_version = versions_by_date.get(v['shot_id'])
					newest_version[c.VERSION_HACK_this_is_the_step_we_want] = False
					versions.append(newest_version)

				##if self.step=='animstep' and not versions:
				##	# No anim versions exist. Try with animatic as a last resort
				##	matic = animatic_versions_by_id.get(shot_id, [])
				##	if matic:
				##		versions

		del shot_id, shot_versions, v, newest_step_version, step_versions

		if self.options['strategy']!='thumbnails':
			_add_data_to_versions(versions, extract_errors=True,
			                      get_summary=True, set_project=False)

		all_versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
		versions = []
		for shot_id, shot in shots_by_id.items():
			v = all_versions_by_shot_id.get(shot_id)
			if v:
				versions.append(v)
			else:
				# No version was found. Do different fallback solutions
				if self.step=='animsteps':
					# Playing blast steps, but nothing found, so all back to animatic
					matics = animatic_versions_by_shot.get(shot_id)
					if matics:
						matics = sorted(matics, key=lambda x: x['newest'])
						versions.append(matics[-1])
			if self.options['inject']:
				shot['version_latest'] = v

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

		shot_versions = sorted(shot_versions, key=lambda v: v[sort_column])
		for v in shot_versions:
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
				if self.options['show_master_only']:
					self
				versionstypes['not_master'].append(v)

		for prio in priority_order:
			if versionstypes[prio]:
				return versionstypes[prio][-1]

	def _select_versions_by_step(self, all_versions_by_shot):
		versions = []
		from qshot.config.tasks import STEPS3
		for shot_versions in all_versions_by_shot.values(): # [v['code'] for v in shot_versions]
			by_step = []
			# First we sort by step, then by newest frame.
			secondary_sort_key = 'newest'
			if shot_versions[0]['projectname'] == 'hakkebakke':
				# But on Hakkebakke we can't do that, because reasons
				secondary_sort_key = 'code'

			for v in shot_versions:
				# No step, or steps we don't really want. Put them at end of
				# list, so they're only played if nothing else exists
				if v['step'] in (None,'', 'assetsim', 'vfx'): # WHAAAAT, sim or vfx
					by_step.append((-1, v['step'], v[secondary_sort_key], v))
				elif v['step'] in ('step', 'STEP'):
					# Sometimes versions that are added manually get this.
					# Add them first so that we can see them in gui and fix it
					# No idea if this bug still exists, actually...
					by_step.append((10000, v['step'], v[secondary_sort_key], v))
				else:
					if not STEPS3['Shot'].get(v['step']):
						by_step.append((666, v['step'], v[secondary_sort_key], v))
					else:
						step = STEPS3['Shot'][v['step']]
						# Step weigts are decided by order of steps in STEP_STATUS_CONFIG.tasks.all.steps.Shot
						by_step.append((step.weight, v['step'], v[secondary_sort_key], v))
			versions.append(sorted(by_step)[-1][-1])
		return versions


def add_master_version_to_shot(shots,
                               step = 'date',
                               inject = False,
                               columns = None,
                               caller = '',
                               map_entity = None,
                               strategy = 'all',
							   show_master_only = False,
                               show_selected_step_only = False,
                               **swallow):
	args = locals().copy(); del args['swallow']
	shotversions = ShotVersions(**args)
	return dict((v['shot_id'], v) for v in shotversions.data)


def READ_find_versions(filters, query_name='q::READ_find_versions'):
	"""
	Fetches versions for the Version page. Injects some shot data
	and adds summary column
	"""

	tm = time.time()
	qq_linked = filters.pop('qq_linked', None)
	if qq_linked:
		# OH GOD, such free and spirited hacking. Just you WAIT for Qshot 4!

		# When running this from Version page (when filtering by Shot/Tasks), we get this SqlAlchemy error:
		# "Don't know how to join from Shot.id; please use select_from() to establish the left entity/selectable of this join"
		#shots = api.QuerySet('Shot', qq_linked=qq_linked,
		#                     #columns=['Shot.id'],
		#                     query_name='q::findVersions_filterShotTasks',
		#                     secret_argument='findVersions_filterShotTasks')
		#shot_ids = [s[0] for s in shots.query_all()]
		#shot_ids = [s['id'] for s in shots.query_all()]
		shots = api._fnd('Shot', qq_linked=qq_linked, map_entity=False)
		shot_ids = [s['id'] for s in shots]
		filters['conditions']['conditions'].append(['shot_id', 'is', shot_ids])

	versions = api._gui_find('Version',
	                         conditions = filters['conditions'],
	                         project = filters['project'],
	                         qq_linked = filters.get('qq_linked'),
	                         query_name = query_name,
	                         text_search = filters.get('text_search'))

	_add_data_to_versions(versions, get_summary=True)
	return versions


def _add_data_to_versions(versions, set_project=False, get_summary=False,
                          add_linked_shots = False,
                          extract_errors=False):
	"""
	Gather various behind-the-scenes setting of data on version in one place.
	Used by ``ShotVersions``, ``READ_find_versions`` and ``find_playlist``."""
	import qshot.projectpaths.version_path as version_path
	import qshot.entities.version.summary as vsummary
	import qshot.entities.version.model as vmodel
	if set_project:
		projectcache = api.cache.ProjectCache()

	for v in versions:
		if set_project:
			assert 'projectname' not in v
			v['project'] = projectcache.get(v['project']['id'])
			v['projectname'] = v['project'].code
		else:
			assert all([x in v for x in ('project', 'project_id', 'projectname')])

		if get_summary:
			vsummary.get_version_summary2(v)

		if extract_errors:
			v['errors'] = vmodel._extract_error_list(v)

		# Add paths to the version
		# JESUS! MEGABUG HERE. SORRY YAPRAK
		if 'path_root' in v:
			v['path_proxy']   = version_path.get_path(v, fullres=False)
			v['path_fullres'] = version_path.get_path(v, fullres=True)
		#if not v.get(''):
		if  v.get('path_movie'):
			v['path_movie_resolved'] = version_path.get_path(v, movie=True)
		else:
			v['path_movie_resolved'] = ''

		if not v['path_movie_resolved'] and v['_filetypes']=='mov':
			# fuuuuuck HES q702.0
			from qshot.projectpaths.fix_paths import join_projectdir
			v['path_movie_resolved'] = join_projectdir(v['project']['path_root'],
														 v['path_base'])
			if '%s' in v['path_movie_resolved']:
				v['path_movie_resolved'] = v['path_movie_resolved'] % 'mov'

		##v['has_movie'] = v['path_movie'] not in (None, '')
		##v['has_fullres'] = v['path_movie'] != ''
		##v['has_proxy'] = v['path_proxy'] != ''

	if add_linked_shots:
		# Add some shot data
		# if we're filtering by shot related data, this could be optimized even
		# more, since we'll be asking for the same shots twice
		shot_ids = [v['shot_id'] for v in versions if v['shot_id']]
		if shot_ids:
			shot_ids = ','.join(map(str, set(shot_ids)))
			tm = time.time()
			shots_on_versions = api.execute_query(
		        'SELECT code,id,seqname,cut_duration FROM Shot WHERE id IN (%s)' % shot_ids)
			##print '    Shots in versions query: %s sec' % round(time.time()-tm, 3)
			shots_on_versions = dict((sv['id'], sv) for sv in shots_on_versions)
			for v in versions:
				v['shot'] = shots_on_versions.get(v['shot_id'])
				if v['shot']:
					v['shot']['entity_type'] = 'Shot'
		else:
			for v in versions:
				v['shot'] = None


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
			for k in  ['code', 'layer', 'length', 'master', 'path_movie', 'name', 'newest', 'oldest',
			           'path_base', 'path_fullres', 'path_proxy', 'path_root',
			           'rotate', 'size', 'source_in', 'source_out', 'status', 'step', 'tagstr']:
				if item['version'][k] and k in ('audio', 'path_base', 'path_root',
				                                'path_proxy', 'path_fullres'):
					item['Version.'+k] = item['version'][k].replace('\\', '/').replace('N:/sabeltann/','')
				else:
					item['Version.'+k] = item['version'][k]
		else:
			for k in ['code', 'layer', 'length', 'master', 'path_movie', 'name', 'newest', 'oldest',
					  'path_base', 'path_fullres', 'path_proxy', 'path_root',
					  'rotate', 'size', 'source_in', 'source_out', 'status', 'step', 'tagstr']:
				item['Version.'+k] = ''


	import reader2
	shotlist = [{'id': x['shot_id'], 'projectname': x['projectname'],
	             'project': x['project'], 'code': x['shotname']}
	            for x in items if x['shot_id']]
	tasks = reader2._fetch_linked_tasks('Shot', shotlist)

	for item in items:
		item['_tasks'] = tasks['tasks_by_entity'].get(item['shot_id'], [])
		for t in item['_tasks']:
			item['task:%s'%t['step']] = t
	return items
