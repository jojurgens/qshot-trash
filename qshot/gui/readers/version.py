"""
Manages communication between the qShot gui and the api.
All requests should go through here

* readers.version: Updates since July:
* Fallback to animatic when playback set to 'anim steps' and no corresponding versions exist
* Quick bugfixes on 'path_movie_resolved', so that animatic play on HES q702.0
* Version column fixes
* Doing playback range/handles refactor
* Cleanup version columns - added bunch of mov and imgseq metadata columns
* Basic playlists works

"""

import time
import datetime as dt
import qshot
from qshot import api, api2, constants as c
import qshot.config.dbconfig as dconf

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
                 'Version.size',
                 'Version.length',
				 'Version.rotate',

                 # some more, to make Shots work and all. Fix later
                 'Version.project_id', # could inject it, but fuckit
                 'Version.path_root',
                 'Version.path_base',
				 'Version.path_movie',
				 'Version.movie_date',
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
                 'Version.width',
				 'Version.height',
				 'Version.date_proxy',
				 'Version.date_dnxhd',
				 'Version._metadata'
                 ]
    }
}


class ShotVersions(object):
	"""Fetch versions on shot"""

	def __init__(
		    self,
		    shots, # type: list[int]
		    #shot_ids, # type: list[int]
		    step, # type: str
		    inject = False,
		    inject_thumbnail = False,
		    columns = None, # type: op[list[str]]
		    map_entity = False,
		    caller = '',
		    strategy = '',
		    show_selected_step_only = False,
		    show_master_only = False,
		    lazy = False,
		    api2 = False,
		    version_loading_options = None, # type: op[dict]
		    **swallow
		):
		# Debug: Reduce `shots` to the barest minimum of data that we need
		if swallow:
			qshot.RAISE_HELL('unknown args')
		self.shots = shots
		self.step = step
		self.api2 = api2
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
		self.version_loading_options = version_loading_options or {}
		self.all_versions_by_shot_id = None # type: dict(id, dict)
		if lazy:
			self.data = None
		else:
			self.data = self.main()

	def main(self):
		##qtm = time.time() # Fetch versions - filtered by shot ids
		filters = [['shot_id', 'is', [s['id'] for s in self.shots]]]
		if self.options['show_master_only']:
			# Limit to master versions (is this used?)
			qshot.RAISE_HELL('Yeah, its used'); filters.append(['master', 'is', True])

		if self.step=='animsteps':
			# Exclude anything that isnt an animation step
			filters.append(['step', 'is', ['animatic', 'previz', 'layout', 'block', 'anim']])
		elif self.step=='rendersteps':
			# Exclude anything that isnt an animation step
			filters.append(['step', 'is', ['light', 'preview', 'render', 'comp']])

		##tm = time.time()
		versions_all = api._fnd(
			'Version',
			filters,
			api2 = self.api2,
			columns = self.columns,
			query_name = 'q::reader.add_latest_version_to_shot',
			map_entity = self.options['map_entity']
		)
		##.execute() print('Fetched versions in {:1f} sec'.format(time.time()-tm))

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
				v['project']     = shots_by_id[v['shot_id']]['project']
				v['projectname'] = v['project']['code']
				v['project_id']  = v['project']['id']
		del versions_all

		versions_by_date = {}
		for shot_id, shot_versions in all_versions_by_shot.items():
			v = self._select_version_by_date(shot_versions)
			if v:
				versions_by_date[shot_id] = v

		# This is where the pigs get their wings:
		# Figure out which version to show if prioritizing by date or step
		shot_id, shot_versions, v, newest_step_version, step_versions = [
			None for i in range(5)
		]

		if self.step in ('date', 'animsteps', 'rendersteps'):
			# Figure out which version to show if prioritizing by date
			versions = list(versions_by_date.values())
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
					newest_step_version = self._select_version_by_date(step_versions)
				if newest_step_version:
					versions.append(newest_step_version)
					newest_step_version[c.VERSION_HACK_this_is_the_step_we_want] = True
				elif not self.options['show_selected_step_only']:
					newest_version = versions_by_date.get(shot_id)
					newest_version[c.VERSION_HACK_this_is_the_step_we_want] = False
					versions.append(newest_version)

		del shot_id, shot_versions, v, newest_step_version, step_versions

		if self.options['strategy']!='thumbnails':
			_add_data_to_versions(versions, extract_errors=True,
			                      get_summary=True, set_project=False)

		self.all_versions_by_shot_id = {v['shot_id']: v for v in versions}
		versions = []
		for shot_id, shot in shots_by_id.items():
			v = self.all_versions_by_shot_id.get(shot_id)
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
		#if qshot.DEBUGMODE:
		#	return self._select_version_by_date2(shot_versions)
		projectname = shot_versions[0]['projectname']
		# `sort_column` - Which column to sort versions by. Usually newest
		#(date of newest frame in image sequence)
		##sort_column = dconf.playback_by_date__order_by.getconf(projectname)

		# Playable steps that should be ignored (unless nothing else is available).
		# Usually vfx, cloth sim and other renders that only show parts of the image
		exclude_steps = dconf.playback_by_date__exclude_steps.getconf(projectname)

		version_lengths = [v['length'] for v in shot_versions if v['length']]
		max_length = max(version_lengths) if version_lengths else 0

		# How to prioritize versionstypes when showing versionstypes by date in shotlist
		priority_order = ['master', 'test_renders', 'excluded_steps']
		versionstypes = {pr: [] for pr in priority_order}

		shot_versions = sorted(
			shot_versions, key=lambda v: v['newest'] or dt.datetime(1940,4,9)
		)
		for v in shot_versions:
			if v['step'] in dconf.playback_by_date__exclude_steps.getconf(projectname):
				# Versions whose steps are ignored (usually Vfxm Cloth Sim, etc)
				versionstypes['excluded_steps'].append(v)

			elif (v['step'] in dconf.version_steps__has_preview_still.getconf(projectname)
				and v['length']==1 and max_length > 1):
				# looks like this is just as single frame test render.
				versionstypes['test_renders'].append(v)
			else:
				# 2024-08: Disregarding the master value from now on, just pretend its always True
				versionstypes['master'].append(v)

		for prio in priority_order:
			if versionstypes[prio]:
				return versionstypes[prio][-1]


	def _select_version_by_date2(self, shot_versions):
		"""
		**Summary of Differences:**

		1. **Priority Order:**
		   - NEW method: Uses `['standard', 'test_renders', 'rejected', 'purge', 'excluded_steps']`.
		   - OLD method: Uses `['master', 'not_master', 'test_renders', 'excluded_steps']`.

		2. **Handling Version Types:**
		   - NEW method: Includes handling of `rejected` and `purge` statuses, and uses a broader classification of `standard`.
		   - OLD method: Focuses on `master`, `not_master`, and includes logic related to the `master` attribute and the `show_master_only` option.

		3. **Config Check:**
		   - NEW method: Directly stores `exclude_steps` and `preview_still` outside the loop.
		   - OLD method: Repeatedly fetches `exclude_steps` and `preview_still` configurations within the loop.

		4. **Logic for Test Renders:**
		   - NEW method: Groups single frame tests under `test_renders` if a longer version exists.
		   - OLD method: Similar handling, but lacks specific grouping under `test_renders` for rejected or purged versions.

		5. **Master Logic:**
		   - NEW method: Does not check or handle `master` status.
		   - OLD method: Specifically checks if a version is `master` or not and handles based on a `show_master_only` flag.

		The NEW method is more generalized, handling different version statuses explicitly, while the OLD method is more focused on the master status of versions.
		"""
		projectname = shot_versions[0]['projectname']
		load_options = self.version_loading_options
		# `sort_column` - Which column to sort versions by.
		# Usually date of newest frame in image sequence
		##sort_column = dconf.playback_by_date__order_by.getconf(projectname)

		# Playable steps that should be ignored (unless nothing else is available).
		# Usually vfx, cloth sim and other renders that only show parts of the image
		exclude_steps = dconf.playback_by_date__exclude_steps.getconf(projectname)

		# playable steps that may consist of only a preview still Maybe we
		# should include these, perhaps only if this is the ONLY step
		# available, or may add a config to skip them
		preview_still = dconf.version_steps__has_preview_still.getconf(projectname)

		# all_steps = sorted(set([v['step'] for v in shot_versions]))

		version_lengths = [v['length'] for v in shot_versions if v['length']]
		max_length = max(version_lengths) if version_lengths else 0

		# How to prioritize versionstypes when showing versionstypes by date in shotlist
		priority_order = ['standard', 'test_renders', 'rejected', 'purge', 'excluded_steps']
		versionstypes = {pr: [] for pr in priority_order}

		shot_versions = sorted(
			shot_versions, key=lambda v: v['newest'] or dt.datetime(1940,4,9)
		)
		for v in shot_versions:
			if v['step'] in exclude_steps:
				# Versions whose steps are ignored (usually Vfx, Cloth Sim, etc)
				versionstypes['excluded_steps'].append(v)

			elif (
				v['step'] in preview_still
				and v['length']==1
				and max_length > 1
			):
				# Looks like this is just as single frame test render.
				versionstypes['test_renders'].append(v)

			elif (
				v['status'] in ('purge', 'purging', 'purged')
				and load_options.get('newest_skip_purged')
			):
				versionstypes['purge'].append(v)

			elif (
				v['status'] == 'rej'
				and load_options.get('newest_skip_rejected')
			):
				versionstypes['rejected'].append(v)

			else:
				versionstypes['standard'].append(v)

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


def add_latest_version_to_shots(
	    shots, # type: list[dict] | qshot.api.ShotList
	    step = '', # type: str
	    inject = False,
	    inject_thumbnail = False,
	    columns = None, # type: list[str] | None
	    map_entity = False,
	    caller = '',
	    strategy = '',
	    show_selected_step_only = False,
	    show_master_only = False,
		version_loading_options = None,
	    **swallow
	):
	# type: (...) -> dict[dict]
	"""
	Injects latest version into each shot.
	"""
	if version_loading_options is None:
		version_loading_options = {}
		qshot.RAISE_HELL('version_loading_options is None')
	if show_master_only:
		qshot.RAISE_HELL('deprecated 2024-08: show_master_only')

	args = {k: v for k, v in locals().copy().items() if k != 'swallow'}
	# Reduce `shots` arguments to only what wee need, for cleaner debugging and testing.
	# No! Stop! We'll be injecting the versions into the shots. Deal with this on next cleanup
	## shots2 = []
	## for s in shots:
	## 	shots2.append({
	## 		'id': s['id'],
	## 		'project': {'id': s['project']['id'], 'code': s['project']['code']}
	## 	})
	## args['shots'] = shots2
	shotversions = ShotVersions(**args)
	return {v['shot_id']: v for v in shotversions.data}


def get_versions(filters, query_name='q::READ_find_versions', api2=False):
	"""
	Fetches versions for the Version page. Injects some shot data
	and adds summary column
	"""
	qq_linked = filters.pop('qq_linked', None)
	if qq_linked:
		# OH GOD, such free and spirited hacking. Just you WAIT for Qshot 4!

		# 2019: When running this from Version page (when filtering by Shot/Tasks),
		#  we get this SqlAlchemy error:
		#    "Don't know how to join from Shot.id; please use select_from()
		#     to establish the left entity/selectable of this join"
		## shots = api.QuerySet('Shot', qq_linked=qq_linked,
		##                      #columns=['Shot.id'],
		##                      query_name='q::findVersions_filterShotTasks',
		##                      secret_argument='findVersions_filterShotTasks')
		## shot_ids = [s[0] for s in shots.query_all()]
		## shot_ids = [s['id'] for s in shots.query_all()]
		shots = api._fnd('Shot', qq_linked=qq_linked, map_entity=False)
		shot_ids = [s['id'] for s in shots]
		filters['conditions']['conditions'].append(['shot_id', 'is', shot_ids])

	versions = api._gui_find(
		'Version',
		conditions  = filters['conditions'],
		project     = filters['project'],
		qq_linked   = filters.get('qq_linked'),
		query_name  = query_name,
		text_search = filters.get('text_search'),
		api2 = api2
	)
	_add_data_to_versions(versions, get_summary=True)
	return versions


def _add_data_to_versions(
	    versions, # type: list[dict] | qshot.api.VersionList
	    set_project = False,
	    get_summary = False,
	    add_linked_shots = False,
	    extract_errors = False
	):
	"""
	Gather various behind-the-scenes setting of data on version in one place.
	Used by ``ShotVersions``, ``get_versions`` and ``find_playlist``."""
	import qshot.filesys.version_path as version_path
	import qshot.entities.version.summary as vsummary
	import qshot.entities.version.model as vmodel
	projectcache = api.cache.ProjectCache

	for v in versions:
		v['entity_type'] = 'Version'
		if set_project:
			project = projectcache.get(v['project_id'])
			v['project'] = project
			v['projectname'] = project.code
		else:
			project = None

		if get_summary:
			vsummary.get_version_summary2(v)

		if extract_errors:
			v['errors'] = vmodel._extract_error_list(v)

		# Add paths to the version
		# JESUS! MEGABUG HERE. SORRY YAPRAK
		if 'path_root' in v:
			v['path_proxy']   = version_path.get_path(v, fullres=False)
			v['path_fullres'] = version_path.get_path(v, fullres=True)

		if  v.get('path_movie'):
			v['path_movie_resolved'] = version_path.get_path(v, movie=True)
		else:
			v['path_movie_resolved'] = ''

		if not v['path_movie_resolved'] and v['_filetypes']=='mov':
			if not project:
				project = projectcache.get(v['project_id'])
			import  qshot.lib.qtemplates as qtp
			v['path_movie_resolved'] = qtp.join_rootdir(
				project['path_root'],  v['path_base']
			)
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
			#tm = time.time()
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
