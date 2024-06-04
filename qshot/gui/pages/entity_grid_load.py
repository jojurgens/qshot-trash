__all__ = ['GridLoader']
from qshot.qsix import basestring, unicode, long, map2

import os, time
from copy import deepcopy
from qshot import TYPE_CHECKING
if TYPE_CHECKING:
	from . import entity_grid
	import qshot.gui.pages.entity_page_gui


import qshot
from qshot.lib import qdebug
from qshot import constants as c
import qshot.application
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.gui.readers as rd
from _init_qt import SPLASHSCREEN
from qshot import loggers
import qshot._timing as _timing
from qshot.qsix import map2

if qshot.TYPE_CHECKING:
	from qshot.api import entitylist_base

if _timing.OPTIONS['time_entity_grid_load']:
	_PRINT_TIMING = _timing.OPTIONS['print_entity_grid_load']
	_TIMING = _timing._EntityPage_load_TM
	PRTIME = _timing.print_timing
else:
	_TIMING = None
	_PRINT_TIMING = False
	del(_timing)

SEPARATE_THUMBNAIL_LOAD = True
SEPARATE_THUMBNAIL_DEBUG = False
STREAMLINED_VERSION_LOADING_BETA = False
_WINGDB_ACTIVE = os.getenv('WINGDB_ACTIVE') # avoid grief with Wing debugger when calling len on EntityList


class GridLoader(object):
	_loadlog = loggers.getLogger('qshot.gui.LOAD.load')
	_loadprog = loggers.getLogger('qshot.gui.LOAD.loadprog')
	_loadtime = loggers.getLogger('qshot.gui.LOAD.time')

	def __init__(
		    self,
		    grid,     # type: entity_grid.PageGrid
		    APPX,     # type: qshot.core.Application | qshot.application.QshotApp
		    project,  # type: dict
		    parent,   # type: entity_grid.PageGrid
		    pageType, # type: str
		    DADDY     # type: qshot.gui.pages.entity_page_gui.EntityPage_Gui
		):
		self.daddyGrid = grid

		self.app18 = qshot.core.connect_app2018(self, APPX, 'GridLoader', False) # make restartable?
		self.project = project
		self.parent = parent
		self.pageType = pageType
		self.DADDY = DADDY
		self._setCurrentFilters(qshot.NULL, caller='GridLoader.__init__')
		#self._logTiming = _LogTiming(self.pageType)

	def load17(
		    self,
		    filters = None, # type: list | dict | None
		    clear = False,
		    force = False,
		    maintain_selection = True,
		    clear_subtabs = True,
		    caller = '',
		    select_rows = None, # type: list | None
		    emit_selection_changed = False,
		    limit = None, # type: int | None
		    injectRows2018 = False,
		    injectDataIntoRows = None,
		    **kwargs
		):

		for arg in (
			'injectRows2018',
			'injectDataIntoRows',
			):
			if locals()[arg]:
				qshot.RAISE_HELL('arg IS used: ' + arg)
		if 'inject' in kwargs:
			kwargs # still passed to here, but not further
		if 'gigaLoad' in kwargs:
			kwargs

		self._loadlog.info("%s.load() - page: %s, caller: %s"
		                   % (self.__class__.__name__, self.pageType, caller))

		self._timer = LoadTiming(self.pageType)

		self._timer.start_timer('main', 'Start loading %s' % self.pageType.lower())
		self._TIMING = _TIMING() if _TIMING else None

		caller += 'PageGrid.load >' # deprecate
		if SPLASHSCREEN.VISIBLE:
			SPLASHSCREEN._showSplashMessage('Loading data')

		# Check filters ----------------------------------------------------------
		if filters in (None, qshot._NO_VALUE, qshot.NULL):
			filters = {}

		if filters == self._currentFilters and not force:
			# If filters haven't changed, normally we don't want to initiate a load.
			# When reloading with current filters, pass `force=True`
			#  todo: make sure we're passing `force` when doing reload from gui
			self._loadlog.debug('filters havent changed- abort load')
			return

		# ======================================================================

		# Save current row selection and clear grid and subtabs
		if not injectRows2018:
			self._beforeLoad(clear=clear,
			                 maintain_selection = maintain_selection,
			                 clear_subtabs = clear_subtabs,
			                 select_rows = select_rows)
			self._setCurrentFilters(filters, caller='GridLoader.load17')

		if self.pageType in ('Asset', 'Shot', 'Sequence'): # , 'Sequence'
			if self.pageType in ('Asset', 'Shot'):
				if isinstance(filters, list):
					try:
						# raise and catch an error, so that the traceback gets reported to RollBar
						# @2022_shotdetails_assetsave_fail
						raise qshot.exc.FilterError('filters is list')
					except Exception as err:
						qdebug.report_exception()
					filters2 = filters[0] # fail on ShotForm paste assets
				else:
					filters2 = filters

				if (not filters2\
			         or (sorted(filters2.keys()) == ['text_search', 'uid']
			             and not filters2['text_search'])\
			         or list(filters2.keys()) == ['uid']):
					# No filters, so clear grid and subtabs.
					# Fixme: Clearing the page FROM HERE is completely incompetent and should NEVER happen
					self.DADDY.page._clearPage()
					return

			if injectRows2018:
				raise NotImplementedError('injectRows2018 on  progressively loaded suckers')

			self._loadProgressively(self.pageType, filters,
			                        emit_selection_changed = emit_selection_changed,
			                        injectDataIntoRows = injectDataIntoRows,
			                        caller = caller)
		else:
			entity_list = self.fetchData(
			    filters, limit = limit,
				query_name = 'q::GridLoader.load %s' % self.pageType
			)

			if entity_list == 'bloody reader_compat.load_takes hack': # take hack
				#qshot.RAISE_HELL("bloody reader_compat.load_takes hack 2015-07-06 - entity_list2 == 'FUCK OFF'")
				return
			_print_timing_9281(self, entity_list)

			# **************************************************************************
			# Load results in grid
			if injectRows2018 and self.daddyGrid.DATA:
				self.daddyGrid.updateRows(entity_list, insertNew=True)
			else:
				self.fillGrid(entity_list,
				              caller='PageGrid.load',
				              injectDataIntoRows = injectDataIntoRows,
				              emit_selection_changed=emit_selection_changed)

			_print_timing_3145(self, entity_list)

		self._timer.finish_timer('main', 'Done with whole thing')
		print(self._timer.table)

	def _setCurrentFilters(self, filters, caller=''):
		# @2022_shotdetails_assetsave_fail
		if isinstance(filters, list) and filters:
			try:
				assert filters[0][1] in ('is', 'is_not')
			except:
				if 'dev' in __file__.lower():
					raise qshot.exc.FilterError('_setCurrentFilters: Wrong filters format')
				else:
					qdebug.report_message('_setCurrentFilters: Wrong filters format',
										 'error', payload_data=filters)
					filters = None

		elif isinstance(filters, dict):
			if 'entity_type' in filters:
				if 'dev' in __file__.lower():
					raise qshot.exc.FilterError('_setCurrentFilters warning: Wrong conditions format')
				else:
					qdebug.report_message('_setCurrentFilters: Wrong conditions format',
										 'error', payload_data=filters)
					filters = None

		if isinstance(filters, (list, dict)):
			# Sometimes the filters object is cleared during load,
			# so store a copy of it rather than the original object
			filters = deepcopy(filters)
		self._currentFilters = filters

	def _loadProgressively(
		    self,
		    entity_type, # type: str
		    filters, # type: list | dict
		    injectDataIntoRows = None,
		    emit_selection_changed=False,
		    caller=''
		):
		self._loadprog.info('_loadProgressively %s (caller: %s)' % (entity_type, caller))
		self._timer.start_timer('progressive', '_loadProgressively %s (caller: %s)' % (entity_type, caller))

		TITS = _TIMING() if _TIMING else None
		tm = time.time()

		self._timer.start_timer('fetch_main', 'Fetch main data (progressive load)')
		entity_list = self.fetchData(
			filters,
			caller = caller + 'PageGrid._loadProgressively > ',
			query_name = ('q::GridLoader._loadProgressively %s' % self.pageType)
		)
		# x = self._logTiming.loadProgressively(entity_list, entity_type, TITS, tm)
		self._timer.finish_timer(
			'fetch_main', 'Fetched main data - %i entitiies' % len(entity_list))

		if not entity_list:
			self._loadprog.debug('Nothing found; clear grid and abort')
			self.DADDY.page._clearPage()
			return
		#-----------------------------------------------------------------------

		# INSTA-LOAD VERSIONS
		# InstaLoad versions number of entities are less than whatever (default 100).
		# If it's more, we'll load the main entity data into the
		# grid first
		if self._instantLoadRelations('Version', entity_list):
			if SEPARATE_THUMBNAIL_LOAD:
				self._loadprog.debug('Separate thumbnail load')
				self._loadVersions(strategy='all', entity_list=entity_list, TITS=TITS)
			else:
				self._loadprog.debug('Some old shit')
				self._loadVersionsOLD(instantLoad=True, entity_list=entity_list, TITS=TITS)
			if _TIMING:
				TITS.tm = time.time()

		#-----------------------------------------------------------------------
		if self._instantLoadRelations('Task', entity_list):
			self._loadprog.debug('Instaload tasks')
			self._loadTasks(instantLoad=True, TITS=TITS, entity_list=entity_list,
			                entity_type=entity_type, caller=caller)
		else:
			self._loadprog.debug("Delayed load tasks - set entity.tasks='deferred_load'")
			for e in entity_list:
				# rd.get_shots() adds tasks = 'deferred_load'
				# This does not happen on assets. Maybe fix some day
				if 'tasks' in e:
					if e['tasks'] != 'deferred_load':
						qshot.RAISE_HELL('entity has tasks')
					else:
						e['tasks'] = 'deferred_load'

		#-----------------------------------------------------------------------
		# main data loaded - fill grid
		tm = time.time()

		if entity_type == 'Shot' and not self._instantLoadRelations('Version', entity_list):
			self._loadprog.debug("Don't show default shot thumbnails")
			# Don't show default shot thumbnails, since it will often be different
			# from the Version thumbnail, so we get annoying 'flashing' in the gui.

			# Actually, this should be a project config, OR we could preserve the
			# thumbnail data and reinstate it if shot turns out to have no versions
			for e in entity_list:
				e['_thumbnail'] = ''

		self._loadprog.debug("Fill grid")
		self.fillGrid(entity_list, caller='PageGrid._loadProgressively',
		              injectDataIntoRows=injectDataIntoRows,
					  selectRowsAfterLoad = False,
		              emit_selection_changed=False)
		self._loadprog.debug('Fill grid DONE - %i rows: %s sec'\
		                   % (len(entity_list), round(time.time()-tm, 3)))

		self.repaint()

		if _PRINT_TIMING:
			TITS.prnt('bgLoad build', self.pageType,
			          '*build %i rows #6598' % len(entity_list), time_build=True)
			self._loadlog.debug(TITS.message)

		#-----------------------------------------------------------------------
		# Delayed loading versions/tasks
		tm = time.time()
		if entity_type=='Shot' and not self._instantLoadRelations('Version', entity_list):
			if SEPARATE_THUMBNAIL_LOAD:
				self._loadprog.debug("Do version thumbnails")
				self._loadVersions(strategy='thumbnails', entity_list=entity_list,  TITS=TITS)
				self.repaint()
				self._loadprog.debug("Do version - rest of the shit")
				self._loadVersions(strategy='rest_of_shit', entity_list=entity_list,  TITS=TITS)
			elif STREAMLINED_VERSION_LOADING_BETA:
				self._loadprog.debug("STREAMLINED_VERSION_LOADING_BETA")
				self._loadVersions(strategy='STREAMLINED_VERSION_LOADING_BETA', entity_list=entity_list,  TITS=TITS)
			else:
				self._loadprog.debug("Do version - old style (thumbnails and data at same time)")
				self._loadVersionsOLD(instantLoad=False, entity_list=entity_list,  TITS=TITS)
			self.repaint()

		if _TIMING:
			TITS.tm = time.time()

		if (
			not self._instantLoadRelations('Task', entity_list)
			and self.project['code'] != 'qvisten_assets'
		):
			self._loadprog.debug("Do tasks")
			self._loadTasks(
				instantLoad=False,
				entity_list=entity_list,
				entity_type=entity_type,
				caller=caller,
				TITS=TITS,
			)
		_print_timing_5621(TITS, entity_type)

		if entity_type=='Shot' and self.project['code'] != 'knutsen': # dbconfig
			self._loadprog.debug("Do assets")
			rd.shot_fetch_assets(entity_list, self.injectAssets_callback)

		if entity_type=='Shot' and self.project['code'] == 'kardemommeby': # dbconfig
			rd.shot_fetch_slates(entity_list, self.injectSlates_callback)

		if entity_type=='Asset' and self.project['code'] != 'qvisten_assets':
			self._loadprog.debug("Get asset/shotcount")
			rd.summaries.assets_shots(
				entity_list,
				self.project.get('fps') or c.FPS_DEFAULT,
				self._injectShotCount_callback
			)

		self._timer.finish_timer(
			'progressive', 'Finished progressive load - %i entities' % len(entity_list),
			add_row=False
		)
		self._selectRowsAfterLoad(emit_selection_changed=True)
		self.daddyGrid.finishedLoadingAllSignal.emit()


	def _instantLoadRelations(self, what, entity_list):
		"""
		Decide whether to load versions or tasks right away, rather than in a
		separate thread. When showing a small amount of shots, this is generally a
		lot faster, but for hundreds of shots, delayed loading is better because
		the actual shots will appear faster.

		When sorting by any task/version columns, we'll need to fetch the tasks at the
		same time as shots or the sorting will be wrong.
		"""
		if self.project['code']=='qvisten_assets':
			return False
		grouping = self.daddyGrid.gridGrouping()
		if what=='Task':
			import qshot.config.tasks.step_status_config as cnf
			if self.project['code'] in cnf.NO_TASKS:
				return None

			if grouping:
				if isinstance(grouping, basestring):
					return grouping.startswith('task')
				else:
					return any([x['column'].startswith('task') for x in grouping])
			return False
		elif what=='Version':
			try:
				groupingOnVersionColumn = any([gr['column'].startswith('Version>') for gr in grouping])
			except:
				groupingOnVersionColumn = False # oh never mind
			if groupingOnVersionColumn or (self.pageType=='Shot'
										   and CONFIG.FANCY_FASTLOAD_VERSIONS \
										   and len(entity_list) <= CONFIG.FANCY_FASTLOAD_VERSIONS):
				return True
			return False
		raise NotImplementedError('_instantLoadRelations')


	def _loadTasks(
		    self,
		    instantLoad,  # type: bool
		    entity_list,  # type: list[dict]
		    entity_type,  # type: str
		    caller,       # type: str
		    TITS          # type: _TIMING
		):
		self._timer.start_timer('fetch_tasks', 'Start fetching tasks...')
		if instantLoad:
			if _TIMING:
				TITS.tm = time.time()

			self._loadlog.debug('fetch tasks right away; sorting by '+\
			                self.daddyGrid.model().modelSortConfig['name'].split(':')[-1])
			tm = time.time()
			result = rd.fetch_linked_tasks(entity_type, entity_list,
										   caller='_loadTasks2')
			self._loadtime.debug('GET TASK SHIT: {0:.2f} sec'.format(time.time()-tm))
			for e in entity_list:
				e['tasks'] = result['tasks_by_entity'].get(e['id'], [])
			self._timer.finish_timer('fetch_tasks', 'Fetched %i tasks (instaload)' % len(tasks))
			_print_timing_8371(self, entity_list)
		else:
			tasks = rd.fetch_linked_tasks(entity_type, entity_list, # fastgrid dont copy entity_list
										  caller='PageGrid._loadTasks')
			self._timer.finish_timer(
				'fetch_tasks', 'Fetched %i tasks (progressive load)' % tasks['count']
			)
			_print_timing_0931(self, tasks, caller)

			# inject tasks
			self._timer.start_timer('inject_tasks', 'Start injecting tasks')
			self.daddyGrid.gridUpdater.injectColumn2017('tasks', tasks['tasks_by_entity'],
			                                            caller = 'GridLoader._loadTasks')
			self._timer.finish_timer('inject_tasks', 'Injected tasks')
			self.repaint()

			_print_timing_1267(self, tasks, TITS)

	def _loadVersions(self, strategy, entity_list, TITS):
		# This ridiculous method contains several different ways of loading versions.
		# The new way is to load thumbnails first, then the rest of the version data.
		# This will make thumbnails a liiiiittle faster - but the difference is just
		# 1/3 of a second. So unless we only load for visualIndexes first, it's a
		# bloody waste of time that just makes the code harder to understand.
		# Additionally - we still have the old way of loading (all data at once)
		# left in the code - in case we change our minds.
		# This needs to be cleaned up bigtime of course, but let's leave it as is
		# for the time being, since it's super stable.
		# 2021: This has been fixed in another branch, but not merged to devg/master
		# 2024: Yeah, I know

		self._timer.start_timer(
			'fetch_versions', 'Load versions (strategy: %s, %i entites' % (strategy, len(entity_list))
		)

		selected_step_only = self.app18.preferences2018.playPrefs\
		    .get(c.show_selected_step_only, False)
		parent = self.daddyGrid
		_tm1 = time.time()
##		logMsg = '_loadVersions, strategy: %s, %i entites' % (strategy, len(entity_list))
##		_HELLO = 0
		if strategy=='rest_of_shit':
			self._loadprog.info('_loadVersions, strategy: %s, %i entites' % (strategy, len(entity_list)))

			_tm = time.time()
##			columns = ['id',  'code',  'status', 'oldest', 'missing_frameranges',
##			           'size', 'length', 'path_root', 'path_base', '_filetypes',
##			           'source_in', 'source_out', 'project_id', 'shot_id', 'step']

			#ids = map(str, loaded_versions.ke ys())
			#query = 'SELECT %s FROM Version WHERE id IN (%s)' % (','.join(columns), ','.join(ids))
			#versiondata = execute(query)
			#rn._add_paths_to_versions(self.project, versiondata)

			versions_all = \
				rd.add_latest_version_to_shots(entity_list,
											   self.DADDY.page.step,
											   inject = False,
											   columns = None,
											   map_entity = False,
											   show_selected_step_only=selected_step_only,
											   caller = '_loadVersions - rest_of_shit')

			loaded_versions = dict((v['id'],v)
			                       for v in self.__last_version_fetch.values())
			for shot_id, v in versions_all.items():
				loaded_versions[v['id']].update(v)
##			del self.__last_version_fetch, loaded_versions, shot_id, v,

			#versions = dict((v['shot_id'],v) for v in loaded_versions.values())

##			if SEPARATE_THUMBNAIL_DEBUG:
##				self._loadtime.notice('SEPARATE_THUMBNAIL_DEBUG - VERSION DATA %s' % round(time.time()-_tm, 3))
##				_tm = time.time()
##
##				# Load the data again, the old way
##				columns = rd.VERSION_LOAD_COLUMNS['Version']['main']
##				versions = rd.add_latest_version_to_shots(entity_list,
##				                                            self.DADDY.page.step,
##				                                            inject = False,
##				                                            columns = columns,
##				                                            caller = '_loadVersions')
##				self._loadtime.notice('SEPARATE_THUMBNAIL_DEBUG - VERSION OLD STYLE %s'
##				                      % round(time.time()-_tm, 3))
		else:
			if strategy=='thumbnails':
				#self._loadprog.info(logMsg)
				#_tm = time.time()
				#import qshot.sql.model as m
				#V = m.Version
				columns = rd.VERSION_LOAD_COLUMNS['Version']['thumbnails_only']
			else:
				# Loading whole versions at once. Use default columns
				columns = rd.VERSION_LOAD_COLUMNS['Version']['main']

##			else:
##				columns = None # use default
##			#	self._loadprog.info(logMsg)
##			#	columns = read3.LOAD_COLUMNS['Version']['main']

			versions_all = \
				rd.add_latest_version_to_shots(entity_list,
											   self.DADDY.page.step,
											   inject = False,
											   columns = columns,
											   map_entity = False,
											   strategy = strategy,
											   show_selected_step_only=selected_step_only,
											   caller = '_loadVersions')
		self._timer.finish_timer

##			if strategy=='thumbnails' and SEPARATE_THUMBNAIL_DEBUG:
##				self._loadtime.nag('Loaded Version thumbnails: %i versions, %s sec' % (len(versions_all), round(time.time()-_tm, 3)))

		if _PRINT_TIMING:
			_print_timing_9312(versions_all, self, TITS)

		self._timer.finish_timer(
			'fetch_versions', 'Loaded versions (strategy: %s, %i entites' % (strategy, len(entity_list))
		)

		self._timer.start_timer(
			'populate_versions', 'Injecting versions into grid'
		)

		if strategy=='thumbnails':
			self.__last_version_fetch = versions_all
			thumbnails = {}
			for shot_id, v in versions_all.items():
				if v and v['_thumbnail']:
					thumbnails[shot_id] = v['_thumbnail']

			self._loadprog.info('Inject thumbnails (%i versions)' % len(versions_all))
			self.daddyGrid.gridUpdater.injectColumn2017('_thumbnail', thumbnails,
			                                    'GridLoader._loadVersions>thumbnail')
			del thumbnails

		elif strategy=='rest_of_shit':
			self.daddyGrid.gridUpdater.injectColumn2017('version_latest', versions_all,
			                                            'GridLoader._loadVersions>version')

			# Inject version columns into shots. Same as below - gonna merge:
			try:
				# Jens' playlist bug
				update_shots = []
				shots_by_id = {e['id']: e for e in entity_list}
				for shot_id, v in versions_all.items():
					entry = {'id': shot_id}
					shot = shots_by_id[shot_id]
					if v and CONFIG.VERSIONS_IN_SHOTLIST:
						for col in v.keys():
							shot['Version>'+col] = v[col]
					update_shots.append(entry)
				self.daddyGrid.DATA.updateRows(update_shots, secret='skdjksjd')
			except Exception as err:
				qshot.report_exception()

		else:
			# Merge versions immediately into shots, when not doing delayed,
			# separate versions loading.
			shots_by_id = dict((e['id'],e) for e in entity_list)
			for shot_id, v in versions_all.items():
				shot = shots_by_id[shot_id]
				shot['version_latest'] = v

				if v:
					if CONFIG.VERSIONS_IN_SHOTLIST:
						for col in v.keys():
							shot['Version>'+col] = v[col]
					shot['_thumbnail'] = v['_thumbnail']
				else:
					shot['_thumbnail'] = ''

		for s in entity_list:
			if s.get('version_latest') in (None, 'deferred_load'):
				for col in self.daddyGrid.COLUMNS:
					if col.code.startswith('Version>'):
						s[col.code] = ''

		if _PRINT_TIMING:
			TITS.prnt("gLoad versions (strategy='%s')" % strategy, self.pageType,
			          'inject %i versions'  % len(versions_all), time_build=True)
			self._loadlog.debug(TITS.message)

		self._timer.finish_timer(
			'populate_versions', 'Injecting versions into grid'
		)

	def _loadVersionsOLD(self, instantLoad, entity_list, TITS):
		parent = self.daddyGrid
		self._loadlog.debug('')

		tm1 = time.time()
		columns = rd.VERSION_LOAD_COLUMNS['Version']['main']
		versions = rd.add_latest_version_to_shots(entity_list,
												  self.DADDY.page.step,
												  inject = False,
												  columns = columns,
												  caller = '_loadVersions')
		tm1 = time.time()-tm1
		if not versions:
			return

		_print_timing_9312(versions, self, TITS)

		if instantLoad:
			# Merge versions imediately into shots, when not doing delayed,
			# separate versions loading.
			shots_by_id = dict((e['id'],e) for e in entity_list)
			for shot_id, version in versions.items():
				shots_by_id[shot_id]['version_latest'] = version

				if CONFIG.VERSIONS_IN_SHOTLIST:
					if qshot._QGRID_ENTITY:
						for c in version._KoLuMnS:
							shots_by_id[shot_id]['Version>'+c] = version[c]
					else:
						for c in version.keys():
							shots_by_id[shot_id]['Version>'+c] = version[c]

				if version:
					if version['_thumbnail']:
						shots_by_id[shot_id]['_thumbnail'] = version['_thumbnail']
					else:
						shots_by_id[shot_id]['_thumbnail'] = 'no thumbnail on version'
				else:
					shots_by_id[shot_id]['_thumbnail'] = 'no damn version'
		else:
			thumbnails = {}
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails[shot_id] = v['_thumbnail']

			parent.gridUpdater.injectColumn2017('_thumbnail', thumbnails,
			                                    'GridLoader._loadVersions>thumbnail')

			parent.gridUpdater.injectColumn2017('version_latest', versions,
			                                    'GridLoader._loadVersions>version')

		if _PRINT_TIMING:
			TITS.prnt('bgLoad versions', self.pageType,
			          'inject %i versions'  % len(versions), time_build=True)
			self._loadlog.debug(TITS.message)

	def injectAssets_callback(self, data):
		self._loadlog.debug('')
		self._timer.start_timer('inject_assets', 'injectAssets_callback')
		inject = {}

		locations = {}
		puppets = dict((x,{}) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for id, shotassets in data.items():
			assets_by_type = dict((x, [])  for x in ['asset:char', 'asset:prop',
													 'asset:set', 'asset:setext',
													 'asset:setprop', 'asset:vehicle',
													 'asset:vfx'])
			for ass in shotassets:
				key = 'asset:' + ass['type'].lower()
				if key in assets_by_type:
					assets_by_type[key].append(ass)
			inject[id] = {
				'id':id,
				qshot.RELX+'assets': shotassets
			}
			inject[id].update(assets_by_type)

			#sets = [x for x in shotassets if x['type'].lower()=='set']
			#if sets:
			#	inject[id]['set'] = sets[0]['code']
			#	locations[id] = sets[0]['code']

			if self.project['code'].startswith('solan'):
				shortnames = [x['shortname'] for x in shotassets if x['shortname']]
				for sn in CONFIG.SOLAN3_PUPPET_COUNT:
					inject[id][sn] = sn in shortnames
					puppets[sn][id] = sn in shortnames

		# Put empty values in any remaining cells. Not really necessary.
		for ent in self.entityList:
			if ent['id'] not in data.keys():
				inject[ent['id']] = {'id':ent['id'],
				                     'set': '<28912>', 'locations': '<28912>',
				                     qshot.RELX+'assets': []}


		if self.project['code'].startswith('solan'):
			# Per-character checkbox showing which chars are used in each shot.
			# Only implemented on Solan. We should either deprecate this or improve it.
			# Probably deprecate...
			for sn, values in puppets.items():
				self.daddyGrid.gridUpdater.injectColumn2017(sn, values, 'GridLoader.injectAssets_callback')
			self.daddyGrid.gridUpdater.injectColumn2017('set', locations, 'GridLoader.injectAssets_callback')
		else:
			self.daddyGrid.gridUpdater.injectColumn2017('location', locations, 'GridLoader.injectAssets_callback')

		self.daddyGrid._gridUpdateRows(list(inject.values()), caller='GridLoader.injectAssets_callback')
		self.daddyGrid.signal_delayedLoad.emit('assets', data)
		self._timer.finish_timer('inject_assets', 'injectAssets_callback')

	def injectSlates_callback(self, data):
		def joiny(key, linked, split=''):
			values = []
			for ent in linked:
				value = ent[key]
				if value not in (None, ''):
					if split:
						values.extend(value.split(','))
					else:
						values.append(value)
			return ' '.join(sorted(set(map2(unicode, values))))

		self._loadlog.debug('')
		inject = {}
		#columns = list(data.values())[0][0].k eys()
		for this_id, linked in data.items():
			entry = inject[this_id] = {'id': this_id}
			#entry['slates'] = joiny('code', linked)
			entry['slate_status'] = joiny('status', linked)
			entry['slate_takes'] = joiny('takenames', linked, ',')
			entry['slate_moco'] = any([x['moco'] for x in linked])
			entry['slate_lens'] = joiny('lens', linked)
			entry['slate_shots'] = joiny('shotnames', linked, ',')

			for k in ('shoot_start', 'shoot_end'):
				dt = [x[k] for x in linked if x[k]]
				if dt:
					dt = sorted(set(dt))
					datestr = ('%s\n%s'
						       % (dt[0].strftime('%Y-%m-%d %H:%M'),
						          qshot.helpers.time_ago(dt[0])))
					entry[k] = datestr
				else:
					entry[k] = ''

		slate_columns = ('slate_status', 'slate_takes', 'slate_moco', 'slate_lens',
						 'slate_shots', 'shoot_start', 'shoot_end')
		for ent in self.entityList:
			if ent['id'] not in data.keys():
				placeholderData = dict((k, '') for k in slate_columns)
				placeholderData['id'] = ent['id']
				inject[ent['id']] = placeholderData

		self.daddyGrid._gridUpdateRows(list(inject.values()),
									   caller='GridLoader.injectAssets_callback')
		self.daddyGrid.signal_delayedLoad.emit('slates', data) # doesnt do anything, only used by ShotForm

	def _injectShotCount_callback(self, data):
		self._timer.start_timer('inject_shotcount', '_injectShotCount_callback')
		self._loadlog.debug('')
		for col, values in data.items():
			if col in self.daddyGrid.COLUMNS.getColumnNames():
				self.daddyGrid.gridUpdater.injectColumn2017(col, data[col],
				                                         'GridLoader._injectShotCount_callback')
		self.daddyGrid.signal_delayedLoad.emit('shot_count', data)
		self._timer.finish_timer('inject_shotcount', '_injectShotCount_callback')


	def fetchData(self, filters, limit=CONFIG.TASK_TOTAL, query_name='', caller=''):
		"""margle!-banana-2003-@(!"""
		self._timer.start_timer('"margle!-banana-2003-@(!', 'Fetch more stuff')
		self._loadlog.debug('')
		grid = self.daddyGrid
		import qshot.gui.readers.take as readtake

		if self.pageType=='Take':
			# Totally lame, but load_takes() needs `self`, fix later
			result = readtake.load_takes(
				self, self.project['code'], filters,
				step = grid.__dict__.get('STEPSTEPSTEP'),
				load_id = None
			)
			return 'bloody reader_compat.load_takes hack'

		result = rd.get_stuff(
			self.pageType,
			self.project['code'],
			filters,
			query_name = query_name,
			step = grid.__dict__.get('STEPSTEPSTEP'),
			limit = limit,
			caller = caller
		)
		self._timer.finish_timer('"margle!-banana-2003-@(!', 'Fetch more stuff')
		return result


	"""Dont make new load_id when just reloading""" # ???
	def reload17(
		    self,
			caller='',
		    clear = False,
		    filters = None,
		    force_load = None,  # decrepating
		    include_ids = None, # type: list[int] | None
		    select_rows = None, # type: list[int] | None
		    busyCursor = True,
		    emit_selection_changed = False,
		    limit = CONFIG.TASK_TOTAL # type: int
		):
		"""
		:param bool clear:         Clear grid before reloading. Default ``False``.
		:param list filters:       Usually none, then we use ``self._currentFilters``.
		:param list force_load:    Decrepating. List of ids for shit that MUST be loaded. Useful if change excludes filters haha
		:param list include_ids:   List of ids for entities that *must* be loaded,
								   regardless of what other entities are returned by the query.
		                           Useful if change excludes filters, haha
		:param bool select_rows:   Specify what to select. Defailt ``None``, in which case already selected rows will be reselected
		:param bool emit_selection_changed: Force updating subtabs and such
		"""
		if force_load:
			qshot.RAISE_HELL('force_load')
		self._loadlog.debug('')
		grid = self.daddyGrid
		if busyCursor:
			grid.view3().setCursor(Qt.BusyCursor)
		caller = ('reload', 'reload called by '+caller)[caller!='']

		# @2022_shotdetails_assetsave_fail
		filters2 = deepcopy(filters or self._currentFilters)

		if (
			include_ids or force_load
			or (
				not filters2
				or filters2 == qshot._NO_VALUE
				and getattr(self, 'entityList', None)
			)
		):
			# just reload ids. Maybe this should be a specific argument and raise hell if filters is none
			ids = [e['id'] for e in self.entityList]

			if force_load:
				qshot.RAISE_HELL('force_load')
				ids.extend(force_load)
				ids = list(set(ids))

			if include_ids:
				if isinstance(include_ids, (int, long)):
					ids.append(include_ids)
				else:
					ids.extend(include_ids)
					ids = list(set(ids))
			if ids:
				cond = {'conditions': {'operator': 'and',
									   'hello': '2w02hj20',
									   'conditions': [['id', 'is', ids]]}}
				filters2 = cond
			else:
				if self.DADDY.config_page.show_all_when_no_filters:
					cond = {'operator': 'and',
							'hello': '238892u2',
							'conditions': [
								['project_id', 'is', self.DADDY.config_page.project['id']]]}
					filters2 = {'conditions': cond}

		elif include_ids:
			if 'include_ids_2021' in filters2:
				filters2['include_ids_2021'].extend(include_ids)
			else:
				filters2['include_ids_2021'] = include_ids

		self.load17(filters2, caller=caller, force=True, clear=clear,
		            clear_subtabs=False, select_rows=select_rows,
		            emit_selection_changed = emit_selection_changed,
		            limit = limit)

		if busyCursor:
			grid.view3().setCursor(Qt.ArrowCursor)


	def _beforeLoad(self, clear=True, maintain_selection=False,
	                select_rows=None, clear_subtabs=True):
		"""Save current row selection and clear grid and subtabs"""
		self._loadlog.debug('')
		grid = self.daddyGrid
		self.DADDY.disableToolbar()

		# Deprecate this shit:
		if select_rows:
			grid._selected_rows = select_rows
		elif maintain_selection:
			grid._selected_rows = []

			# The following is incredibly clunky, but has to be this way until
			# qgrid.data refactor is done
			slected = grid.view3().getSelected()
			oldstyle = []
			for x in slected:
				selectedIndex, selectedItem = (x['getSelected_REFACTORING_index'], x.treeItemx)
				if not selectedItem.isGroupingRow:
					rowDataX = selectedItem.rowInfo('row', index2017=selectedIndex,
					                                caller='Grid._beforeLoad')
					grid._selected_rows.append(rowDataX['id'])
		else:
			grid._selected_rows = []

		# Simplified 2020
		if select_rows:
			# fixed stupdid bug 2021
			grid._selectedRowIds = select_rows
		else:
			grid._selectedRowIds = [x['id'] for x in grid.selectedData()]
			if sorted(grid._selected_rows) != sorted(grid._selectedRowIds):
				self._loadlog.warn('qshot.RAISE_HELL 2021 preserve row selection mismatch')

		if clear:
			# Clear grids. If loading incrementally in the future, this may not
			# be desired
			self.DADDY.page._clearPage(clearSubtabs=clear_subtabs)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			qshot.RAISE_HELL('self.DADDY.clearSubtabs')
			self.DADDY.clearSubtabs()


	def fillGrid(
		    self,
		    entities = None,                # type: list[dict] | entityList.EntityList | list[entitylist_base.Entity]
		    inject = False,
		    emit_selection_changed = None,  # type: bool | None
		    caller = '?',
		    selectRows = None,              # type: list | None
		    injectDataIntoRows = None,      # type: dict | None
		    selectRowsAfterLoad = True,
		    highlight = 0,
		    highlightColor = None           # Qtgui.QColor | list(int) | str
		):
		# FixMe: rename `inject` to append_rows or something
		if hasattr(self, '_timer'):
			self._timer.start_timer(
				'load_grid',
				'%s.fillGrid() - %s entities; called from %s' % (
					self.__class__.__name__, len(entities), caller
				)
			)

		grid = self.daddyGrid

		if hasattr(entities, '_listcount') and _WINGDB_ACTIVE:
			# Avoid grief with Wing debugger when calling len on EntityList
			entityCount = entities._listcount() # type: int # type: ignore
		else:
			entityCount = len(entities)
		if not entityCount:
			if inject or injectDataIntoRows:
				raise Exception('CHECK THIS: inject no data; clear controller/sourcedata')

			if not hasattr(self.DADDY, 'page_type'):
				qshot.RAISE_HELL('filthy monkey bug')

			elif self.DADDY.page_type=='Take' and hasattr(self.DADDY, 'HACKSHIT_EntityTab'):
				# Fix Knut's load Qtake bug - entity_lists not cleared in all places
				# This must be implemented everywhere, but only Take subtab in 2.2.3
				#
				# We want to have the SAME entities everywhere. Lots of TODO
				id_grid = id(self.entityList)
				id_page = id(self.DADDY.ENTITY_LIST2)
				id_cont = id(grid.DATA.gridRows18)

				grid._clearGrid()

				del(self.entityList[:])
				id_grid2 = id(self.entityList)
				id_page2 = id(self.DADDY.ENTITY_LIST2)
				id_cont2 = id(grid.DATA.gridRows18)
				if not (x is id_grid for x in [id_page, id_cont, id_grid2, id_page2, id_cont2]):
					qshot.RAISE_HELL('data mismatch after clear')
			else:
				grid._clearGrid()
			return

		tm = time.time()
		if injectDataIntoRows:
			# Add extra values to each row's data
			entdict = dict((e['id'], e) for e in entities)
			for id, entry in injectDataIntoRows.items():
				if id in entdict:
					entdict[id].update(entry)

		if inject and self.entityList:
			self.entityList.extend(entities) # breakpoint 2018-09-20
		_printtime_0292(self, tm)

		# ======================================================================
		# UPDATE VIEW data

		self._loadlog.debug('PageGrid.fillGrid > call grid.load')

		h = grid.VIEW.header()
		h.setStyleSheet('')

		grid._loadGrid(entities,
					   emit_layout_changed = True,
					   inject = inject)
		if hasattr(self, '_timer'):
			self._timer.finish_timer('load_grid', 'Populating grid done')
		self._loadlog.debug('PageGrid.fillGrid > grid.load DONE')

		if self.entityList is not grid.sourceData():
			self._loadlog.warn('9856: Controller data mismatch')

		# ======================================================================
		if selectRows or selectRowsAfterLoad:
			# We auto select the first row in grid - or whatever stored selection we
			# may have if `selectRowsAfterLoad` is True. For grid that are loaded
			# progressively - like when we first load shot list and then load versons,
			# tasks and assets we don't do it until all loading has been done by
			# self._loadProgressively() This is so that the Shot Details page etc has
			# access to ALL data, including assets
			self._selectRowsAfterLoad(selectRows, emit_selection_changed,
									  highlight, highlightColor)
			self.daddyGrid.finishedLoadingAllSignal.emit()
		_printtime_2415(self, tm)

		grid.view3().setCursor(Qt.ArrowCursor)

		_printtime_3832(self, entities, tm)

		if SPLASHSCREEN.VISIBLE:
			SPLASHSCREEN._showSplashMessage('Loaded data')

	def _selectRowsAfterLoad(
		    self,
		    selectRows=None, # type: list[int]
		    emit_selection_changed=None, # type: bool | None
		    highlight=None,
		    highlightColor=None
		):
		grid = self.daddyGrid

		if not selectRows:
			selectRows = []
			# Stupid unfinished refactor: We have both grid._selected_rows and grid._selectedRowIds
			previouslySelectedRows = (getattr(grid, '_selectedRowIds', [])
									  or getattr(grid, '_selected_rows', []))
			if previouslySelectedRows:
				# See if any of the ids previously listed are present in the current entitylist
				for e in self.entityList:
					if e['id'] in previouslySelectedRows:
						selectRows.append(e['id'])

		if not selectRows and emit_selection_changed is not False:
			# Make Randi happy - auto select the first row
			# FixMe: This isn't always the best way to go
			m = grid.model()
			root = m.rootItem
			first = root.child(0)
			while first.isGroupingRow:
				first = first.child(0)
			if 'id' in first.itemRowSourceData:
				selectRows = [first.itemRowSourceData['id']]
				emit_selection_changed = True

		if selectRows:
			grid._slectRowsById(selectRows,
								emitSelectionChanged=False,
								highlight=highlight,
								highlightColor=highlightColor)

			grid._selected_rows = None
			if emit_selection_changed:
				grid.viewManager.currentView._emitSelectionChange('afterSelectionChanged', caller='GridLoader.fillGrid')


	@property
	def entityList(self):
		return self.daddyGrid.ENTITY_LIST2

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}

	def repaint(self):
		self.daddyGrid.view3().repaint()

# =============================================================================

def poop_barf():
	qshot
def _printtime_0292(self, tm):
	if _TIMING:
		tm, xx, message = \
		    PRTIME('update entList', self.pageType,
		           'PageGrid.fillGrid - update entity_list #1', tm)
		self._loadlog.debug(message)

def _printtime_2415(self, tm):
	if _TIMING:
		tm,xx,message = PRTIME('select rows', self.pageType,
		                       '4 - PageGrid.fillGrid - select_rows_by_id', tm)
		self._loadlog.debug(message)




def _printtime_3832(self, entitylist, tm):
	# type: (GridLoader, list[dict], float) -> None
	poop_barf()
	if _TIMING:
		tm,x,x = PRTIME('afterLoad', self.pageType,
		                '5A - PageGrid.fillGrid - LOADED %s %s'\
		                %(len(entitylist), self.pageType.lower()), tm)

		tm,xx,message = PRTIME('afterLoad', self.pageType,
		                       '5B - PageGrid.fillGrid - process'+'Events', tm)
		self._loadlog.debug(message)

def _print_timing_9281(self, entity_list2):
	# type: (GridLoader, list[dict]) -> None
	poop_barf()
	if self._TIMING:
		msg = self._TIMING.prnt('load 1', self.pageType, 'PageGrid.load: fetched %i %ss'\
		                   % (len(entity_list2), self.pageType.lower()), time_load=True)
		self._loadlog.debug(msg)

def _print_timing_3145(self, entity_list2):
	poop_barf()
	if self._TIMING:
		msg = self._TIMING.prnt('load 2', self.pageType, 'PageGrid.load: loaded %i %ss'
		                        % (len(entity_list2), self.pageType.lower()))
		self._loadlog.debug(msg)

def _print_timing_8371(self, entity_list):
	poop_barf()
	if self._TIMING:
		self._TIMING.prnt('bgLoad instaTasks', self.pageType,
		                  '*_loadProgressively-2: %i tasks' % len(entity_list), time_load=True)
		self._loadlog.debug(TITS.message)

def _print_timing_0931(self, tasks, caller):
	poop_barf()
	if self._TIMING:
		self._TIMING.prnt('bgLoad lazyTasks (%s)'%caller, self.pageType,
		                  'TASKS: find %i tasks' % tasks['count'],
		                  time_load=True)

def _print_timing_1267(self, tasks, TITS):
	poop_barf()
	if _PRINT_TIMING:
		TITS.prnt('bgLoad injected tasks', self.pageType,
		          'TASKS: inject %i tasks' % tasks['count'], time_build=True)
		self._loadlog.debug(TITS.message)

def _print_timing_5621(TITS, entity_type):
	poop_barf()
	if _PRINT_TIMING:
		print('      load {0:.2f}'.format(TITS.load))
		print('     build {0:.2f}'.format(TITS.build))
		print(entity_type+' TOTAL {0:.2f}'.format(time.time()-TITS.total))
				##import pprint
				##pprint.pprint(loggers.MAIN_TIMING['qgrid.data'])
		print(('-'*80) + '# 8788\n')

def _print_timing_9312(versions, self, TITS):
	poop_barf()
	if _PRINT_TIMING:
		TITS.prnt('bgLoad versions', self.pageType, 'fetch %i versions' \
		          % len(versions), time_load=True)
		self._loadlog.debug(TITS.message)

'''
class _LogTiming(object):
	"""
	Moving functionality for timing logging to here. Only implemented one
	method, but works fine, so let's do it properly when we have the time."""
	log = loggers.getLogger('qshot.gui.LOAD.time')
	_prefix = 't1: '

	def __init__(self, pageType):
		self.pageType = pageType
		self.tm = time.time()

	def loadProgressively(self, entity_list_obj, entity_type, TITS, tm):
		messages = []
		if _TIMING:
			messages.append([
				loggers.DEBUG, (
					self._prefix + 'EntityList - execute: {0:.2f}, init ents: {1:.2f}'.format(
						entity_list_obj._timing['execute']['execute'],
						entity_list_obj._timing['init entities'],
				))
			])

			messages.append([
				loggers.DEBUG,
				self.timing.prnt(
					what = 'bgLoad 1',
					page_type = self.pageType,
					text = self._prefix + '*_loadProgressively-1: %i %ss' % (
						len(entity_list_obj), entity_type.lower()
					),
					time_load=True,
				)]
			)

		time_passed = time.time()-tm
		if time_passed > 1.5:
			if time_passed > 5:
				level = loggers.WARN
			elif time_passed > 3:
				level = loggers.NOTICE
			else:
				level = loggers.INFO
			messages.append([level,
				'[TIMING]: Slow Load - _loadProgressively db request: %s #393hr9' % round(time.time()-tm, 3)])

		for level, msg in messages:
			self.log._log(level, msg, None)
		return messages
'''
from qshot.lib import prettytable
PRINT_TIMING = False # 'dev' in __file__.lower()

class LoadTiming(object):
	def __init__(self, pageType):
		self.pageType = pageType
		self.messages = []
		self.timers = {'main': time.time()}
		self.result = {}
		self.table = prettytable.PrettyTable([ 'total', 'what', 'time', 'message'])
		self.table.align['what'] = 'r'
		self.table.align['message'] = 'l'

	def start_timer(self, what, message):
		self.timers[what] = time.time()
		self.result['main'] = time.time() - self.timers['main']
		if message and PRINT_TIMING:
			print('**{:>30}: {:.2f} - {}'.format(
				what, self.result['main'], message
			))

	def finish_timer(self, what, message='', add_row=True):
		self.result[what] = time.time() - self.timers[what]
		self.result['main'] = time.time() - self.timers['main']
		if add_row:
			self._add_table_row(what, self.result['main'], self.result[what], '', message)

	def _add_table_row(self, what, total, time, subload, message):
		self.table.add_row({
			'what': what,
			'total': _format_float(total),
			'time': _format_float(time),
			'subload': _format_float(subload),
			'message': message
		})

	"""
	def start_subtimer(self, parent, what, message=''):
		self.timers[what] = time.time()
		if message and PRINT_TIMING:
			print('**{:>30}: {:.2f} - {}'.format(
				what, self.result['main'], message
			))
	def finish_subtimer(self, parent, what, message=''):
		for key in (what, parent, 'main'):
			self.result[key] = time.time() - self.timers[key]
		self._add_table_row(
			what, self.result['main'], self.result[parent], self.result[what], message
		)
		if message and PRINT_TIMING:
			print('**{:>30}: {:.2f} - {}'.format(
				what, self.result['main'], message
			))
	"""

def _format_float(value):
	if not value:
		return ''
	value = '{:>6.2f}'.format(value)
	if value=='0.00':
		value = '   0'
	return value
