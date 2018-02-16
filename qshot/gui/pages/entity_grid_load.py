import time
import pprint
import warnings

import qshot
import qshot.application
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.lib.helpers as h
from _qshot_bootstrap import SPLASHSCREEN

import qshot.loggers as loggers
import qshot._timing as _timing
_LOGNAME = loggers.get_logname(__file__)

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

class GridLoader(object):
	"""Handles all communication between grid and api"""
	_log = loggers.register_logger(_LOGNAME+'.GridLoader')
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

	def __init__(self, grid, APPX, project):
		self.parent = grid
		import entity_grid
		isinstance(grid, entity_grid.PageGrid)

		self.appx = qshot.core.connect_to_app2(self, APPX, 'GridLoader', False) # make restartable?
		self.project = project
		isinstance(self.appx, qshot.application.QshotApp)

		self.instaBitch = False

	def load17(self,
	           filters = None,
	           clear = False,
	           force = False,
	           maintain_selection = True,
	           clear_subtabs = True,
	           caller = '',
	           select_rows = None,
	           emit_selection_changed = False,
	           load_secret = '',
	           limit = None,
	           loadObject=None, **kwargs):
		self._loadlog("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		self._TIMING = _TIMING() if _TIMING else None

		#print("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'PageGrid.load >' # deprecate
		if SPLASHSCREEN.VISIBLE:
			SPLASHSCREEN.showMessage('Loading data', True)

		# get filters ----------------------------------------------------------
		if filters in (None, qshot.NO_VALUE, qshot.NULL):
			filters = {}
			if self.DADDY.isSubTab() and self.DADDY.page_type=='Take':
				# PageGrid reload BUG: `_current_filters` may not be set on page if it's a subtab.
				# It is also set on GridLoader. This caused Take subtab to load ALL takes ever created!
				raise Exception('Take subtab filter hack')

		if filters == self._current_filters and not force:
			# If filters haven't changed, normally we don't want to initiate a load.
			# When reloading with current filters, pass `force=True`
			#  todo: make sure we're passing `force` when doing reload from gui
			self._loadlog('filters havent changed- abort load')
			return
		else:
			self._current_filters = filters

		# Deprecating ugly old stuff -------------------------------------------
		_stupid_load_debug(load_secret, loadObject, kwargs, filters)

		# ======================================================================

		# Save current row selection and clear grid and subtabs
		self._beforeLoad(clear=clear,
		                 maintain_selection = maintain_selection,
		                 clear_subtabs = clear_subtabs,
		                 select_rows = select_rows)
		CONFIG.debug['load_time_total'] = time.time()

		if self.pageType in ('Asset', 'Shot', 'Sequence'): # , 'Sequence'
			if self.pageType in ('Asset', 'Shot')\
			   and (not filters\
			        or (sorted(filters.keys()) == ['text_search', 'uid'] and not filters['text_search'])\
			        or filters.keys() == ['uid']):
				# No filters, so clear grid and subtabs. Sequence page doesnt
				# currently have filters, so only if page is Asset/Shot
				self.DADDY.clear()
				return

			self._loadProgressively(self.pageType, filters,
			                        emit_selection_changed = emit_selection_changed,
			                        caller = caller,
			                        load_secret = load_secret,
			                        loadObject = loadObject)
		else:
			entity_list = self.GET_FUCKSHIT(filters,
			                                limit = limit,
			                                loadObject = loadObject,
			                                load_secret = load_secret,
			                                query_name = 'q::GridLoader.load %s' % self.pageType)

			if entity_list == 'FUCK OFF': # take hack
				warnings.warn("breakpoint 2015-07-06 - entity_list2 == 'FUCK OFF'")
				return
			else:
				entity_list2 = extract_entitylist(entity_list)

			if loadObject:
				# This does absolutely nothing - just some aborted refactor atttempt.
				# Leaving it here so I don't forget to get rid of it
				loadObject.grid_got_thing('gridLoader.load',
				                          gridLoader=self, entity_list2=entity_list2)

			_print_timing_9281(self, entity_list2)

			# Load results in grid
			self.fillGrid(entity_list2,
			              caller='PageGrid.load',
			              emit_selection_changed=emit_selection_changed)

			_print_timing_3145(self, entity_list2)


	def _loadProgressively(self, entity_type, filters, emit_selection_changed=False,
	                       caller='', loadObject=None, load_secret=''):
		self._log.debug("LOAD PROGRESSIVE")
		if _PRINT_TIMING:
			print("\n_loadProgressively('%s', filters)" % entity_type)
		TITS = _TIMING() if _TIMING else None

		import qshot.reader2 as read # lazy import - but why?

		# delay extracting thumbs if more thumbs than given value (?)
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0
		tm = time.time()
		entity_list_obj = self.GET_FUCKSHIT(filters,
		                                    caller = caller + 'PageGrid._loadProgressively > ',
		                                    load_secret =  load_secret,
		                                    query_name = ('q::GridLoader._loadProgressively %s'\
		                                                  % self.pageType),
		                                    reader_call_balooba = 'loadprog %s ' % entity_type)
		entity_list = extract_entitylist(entity_list_obj)

		_print_timing_3838(entity_list_obj, entity_type, self, entity_list, TITS, tm)

		if not entity_list:
			self.DADDY.page.clear()
			return
		#-----------------------------------------------------------------------

		# INSTA-LOAD VERSIONS
		# InstaLoad versions number of entities are less than whatever (default 100).
		# If it's more, we'll load the main entity data into the
		# grid first
		if self._instantLoadRelations('Version', entity_list):
			if SEPARATE_THUMBNAIL_LOAD:
				self._loadVersions(strategy='all', entity_list=entity_list, TITS=TITS)
			else:
				self._loadVersionsOLD(instantLoad=True, entity_list=entity_list, TITS=TITS)
			if _TIMING:
				TITS.tm = time.time()

		#-----------------------------------------------------------------------
		if self._instantLoadRelations('Task', entity_list):
			self._loadTasks(instantLoad=True, TITS=TITS, entity_list=entity_list,
			                read=read, entity_type=entity_type)
		else:
			for e in entity_list:
				# reader_new.find_shots() adds tasks = 'deferred_load'
				# This does not happen on assets. Maybe fix some day
				if 'tasks' in e:
					if e['tasks'] != 'deferred_load':
						raise qshot.FUCK_THIS_SHIT('entity has tasks')
					else:
						e['tasks'] = 'deferred_load'

		#-----------------------------------------------------------------------
		# main data loaded - fill grid
		tm = time.time()

		if not self._instantLoadRelations('Version', entity_list):
			# Don't show default shot thumbnails, since it will often be different
			# from the Version thumbnail, so we get annoying 'flashing' in the gui
			for e in entity_list:
				e['_thumbnail'] = ''

		self.fillGrid(entity_list, caller='PageGrid._loadProgressively',
		              emit_selection_changed=emit_selection_changed)

		print '[TIMING]: fillGrid %i rows: %s #28938-c'\
		      % (len(entity_list), round(time.time()-tm, 3))

		self.repaint()

		if _PRINT_TIMING:
			TITS.prnt('bgLoad build', self.pageType,
			          '*build %i rows #6598' % len(entity_list), time_build=True)
			self._loadlog(TITS.message)

		#-----------------------------------------------------------------------
		# Delayed loading versions/tasks
		tm = time.time()
		if entity_type=='Shot' and not self._instantLoadRelations('Version', entity_list):
			if SEPARATE_THUMBNAIL_LOAD:
				self._loadVersions(strategy='thumbnails', entity_list=entity_list,  TITS=TITS)
				self.repaint()
				self._loadVersions(strategy='rest_of_shit', entity_list=entity_list,  TITS=TITS)
			else:
				self._loadVersionsOLD(instantLoad=False, entity_list=entity_list,  TITS=TITS)
			self.repaint()

		if _TIMING:
			TITS.tm = time.time()

		if not self._instantLoadRelations('Task', entity_list):
			self._loadTasks(instantLoad=False, entity_list=entity_list,
			                read=read, entity_type=entity_type,
			                caller=caller, TITS=TITS)

		_print_timing_5621(TITS, entity_type)

		if entity_type=='Shot' and self.projectname != 'knutsen': # dbconfig
			assets = read.shot_fetch_assets(entity_list, self.injectAssets_callback)

		if entity_type=='Asset' \
		   and self.projectname in ('elias','solan','solan1','solan2','solan3','knutsen','odd'):
			assets = read.asset_fetch_shotcount(self.projectname, entity_list,
			                                    self._injectShotCount_callback)


	def _instantLoadRelations(self, what, entity_list):
		"""
		Decide whether to load versions or tasks right away, rather than in a
		separate thread. When showing a small amount of shots, this is generally a
		lot faster, but for hundreds of shots, delayed loading is better because
		the actual shots will appear faster.

		When sorting by any task/version columns, we'll need to fetch the tasks at the
		same time as shots or the sorting will be wrong.
		"""
		if what=='Task':
			#grouping, sorting = self.parent.CONTROLLER.grouping(), "parent.CONTROLLER.sorting()"
			# seq_has_tasks = self.appx.dbconfig.get_projects_with('sequence_has_tasks', True)
			import qshot.configg.step_status_config as cnf
			if self.projectname in cnf.NO_TASKS:
				return None

			grouping = self.parent.CONTROLLER.grouping()
			#sorting = self.parent.CONTROLLER.sorting()
			if grouping:
				if isinstance(grouping, basestring):
					return grouping.startswith('task')
				else:
					return any([c['column'].startswith('task') for c in grouping])
			return False
		elif what=='Version':
			if (self.pageType=='Shot' and CONFIG.FANCY_FASTLOAD_VERSIONS \
			    and len(entity_list) <= CONFIG.FANCY_FASTLOAD_VERSIONS):
				return True
			return False
		raise NotImplementedError('adkjasdkjfkdjf')


	def _loadTasks(self, instantLoad, entity_list, read, entity_type, caller, TITS):
		if instantLoad:
			if _TIMING:
				TITS.tm = time.time()

			self._log.debug('fetch tasks right away; sorting by '+\
			                self.parent.model().modelSortConfig['name'].split(':')[-1])

			tasks = read._fetch_linked_tasks(entity_type, entity_list,
			                                 caller='_loadTasks2')
			for e in entity_list:
				if qshot.QGRID_ENTITY:
					e.set_relationship_attr('tasks', tasks.get(e['id']), [])
				else:
					e['tasks'] = tasks.get(e['id'], [])

				_print_timing_8371(self, entity_list)

		else:
			tasks = read._fetch_linked_tasks(entity_type, entity_list, # fastgrid dont copy entity_list
			                                 caller='PageGrid._loadTasks')

			_print_timing_0931(self, tasks, caller)

			# inject tasks
			self.parent.gridUpdater.injectColumn2017('tasks', tasks['tasks_by_entity'],
			                                         caller = 'GridLoader._loadTasks')
			self.DADDY.CONTROLLER.refreshGrouping()
			self.repaint()

			_print_timing_1267(self, tasks, TITS)


	def _loadVersions(self, strategy, entity_list, TITS):
		import qshot.entities.version.summary as summary
		import qshot.api.cache as api_cache
		import qshot.api.version as api_version
		parent = self.parent
		self._loadlog('')
		import qshot.reader_new as read3 # lazy import

		tm1 = time.time()
		if strategy=='rest_of_shit':
			tm = time.time()
			columns = ['id',  'code',  'status', 'oldest', 'missing_frameranges',
			           'size', 'length', 'path_root', 'path_base', '_filetypes',
			           'source_in', 'source_out', 'project_id']
			from qshot.api import execute
			loaded_versions = dict((v['id'],v) for v in self.__last_version_fetch.values())
			del(self.__last_version_fetch)

			ids = map(str, loaded_versions.keys())
			query = 'SELECT %s FROM Version WHERE id IN (%s)' % (','.join(columns), ','.join(ids))
			versiondata = execute(query)

			for v in versiondata:
				loaded_versions[v['id']].update(v)

			versions = dict((v['shot_id'],v) for v in loaded_versions.values())

			if SEPARATE_THUMBNAIL_DEBUG:
				print 'VERSION DATA      ', round(time.time()-tm, 3)
				tm = time.time()

				# load the data again, the old way
				columns = read3.LOAD_COLUMNS['Version']['main']
				versions = read3.add_master_version_to_shot(entity_list, self.DADDY.step,
				                                            inject = False,
				                                            inject_thumbnail = False,
				                                            columns = columns,
				                                            caller = '_loadVersions')
				print 'VERSION OLD STYLE ', round(time.time()-tm, 3)
				print '-'*50

		else:
			if strategy=='thumbnails':
				tm = time.time()
				import qshot.sql.model as m
				V = m.Version
				columns = [V.id, V.shot_id, V.step, V.newest, V._thumbnail]
			else:
				columns = read3.LOAD_COLUMNS['Version']['main']

			versions = read3.add_master_version_to_shot(entity_list,
			                                            self.DADDY.page.step,
			                                            inject = False,
			                                            inject_thumbnail = False,
			                                            columns = columns,
			                                            caller = '_loadVersions')

			if strategy=='thumbnails' and SEPARATE_THUMBNAIL_DEBUG:
				print 'VERSION THUMBNAILS', round(time.time()-tm, 3)

		if not versions:
			return

		# Add project and path info
		tm = time.time()
		if strategy != 'thumbnails':
			for v in versions.values():
				# Add project
				v['project'] = api_cache.ProjectCache.get(v['project_id'])
				v['projectname'] = v['project']['code']
				# Add paths to the version
				v['path_proxy'] = api_version.get_path(v, fullres=False)
				v['path_fullres'] = api_version.get_path(v, fullres=True)

		_print_timing_9312(versions, self, TITS)

		if strategy=='thumbnails':
			self.__last_version_fetch = versions
			thumbnails = {}
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails[shot_id] = v['_thumbnail']
			parent.gridUpdater.injectColumn2017('_thumbnail', thumbnails,
			                                    'GridLoader._loadVersions>thumbnail')

		elif strategy=='rest_of_shit':
			parent.gridUpdater.injectColumn2017('version_latest', versions,
			                                    'GridLoader._loadVersions>version')

		elif strategy=='all':
			# Merge versions imediately into shots, when not doing delayed,
			# separate versions loading.
			shots_by_id = dict((e['id'],e) for e in entity_list)
			for shot_id, version in versions.items():
				shots_by_id[shot_id]['version_latest'] = version

				if CONFIG.VERSIONS_IN_SHOTLIST:
					if qshot.QGRID_ENTITY:
						for c in version._KoLuMnS:
							shots_by_id[shot_id]['Version>'+c] = version[c]
						else:
							for c in version.keys():
								shots_by_id[shot_id]['Version>'+c] = version[c]
				if version:
					shots_by_id[shot_id]['_thumbnail'] = version['_thumbnail']
				else:
					shots_by_id[shot_id]['_thumbnail'] = ''

		if _PRINT_TIMING:
			TITS.prnt("gLoad versions (strategy='%s')" % strategy, self.pageType,
			          'inject %i versions'  % len(versions), time_build=True)
			self._loadlog(TITS.message)




	def _loadVersionsOLD(self, instantLoad, entity_list, TITS):
		parent = self.parent
		self._loadlog('')
		tm = time.time()
		import qshot.reader_new as read3 # lazy import

		tm1 = time.time()
		columns = read3.LOAD_COLUMNS['Version']['main']
		versions = read3.add_master_version_to_shot(entity_list, self.DADDY.step,
		                                            inject = False,
		                                            inject_thumbnail = False,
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
					if qshot.QGRID_ENTITY:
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
			TITS.prnt('bgLoad versions (inject = %s)' % inject, self.pageType,
			          'inject %i versions'  % len(versions), time_build=True)
			self._loadlog(TITS.message)

	def injectAssets_callback(self, data):
		self._loadlog('')
		inject = {}

		locations = {}
		puppets = dict((x,{}) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for id, shotassets in data.items():
			inject[id] = {'id':id,
			              'set': '', 'locations': '',
			              qshot.RELX+'assets': shotassets}

			sets = [x for x in shotassets if x['type'].lower()=='set']
			if sets:
				inject[id]['set'] = sets[0]['code']
				locations[id] = sets[0]['code']

			if self.projectname.startswith('solan'):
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


		if self.projectname.startswith('solan'):
			# Per-character checkbox showing which chars are used in each shot.
			# Only implemented on Solan. We should either deprecate this or improve it.
			# Probably deprecate...
			for sn, values in puppets.items():
				self.parent.gridUpdater.injectColumn2017(sn, values, 'GridLoader.injectAssets_callback')
			self.parent.gridUpdater.injectColumn2017('set', locations, 'GridLoader.injectAssets_callback')
		else:
			self.parent.gridUpdater.injectColumn2017('location', locations, 'GridLoader.injectAssets_callback')

		self.parent.gridUpdater.updateChangedColumn(inject.values())
		self.parent.CONTROLLER.refreshGrouping()
		self.parent.CONTROLLER.signal_delayedLoad.emit('assets', data)

	def _injectShotCount_callback(self, data):
		self._loadlog('')
		for col, values in data.items():
			if col in self.parent.CONTROLLER.COLUMNS.getColumnNames():
				self.parent.gridUpdater.injectColumn2017(col, data[col],
				                                         'GridLoader._injectShotCount_callback')
		# eh...
		self.parent.CONTROLLER.refreshGrouping()
		self.parent.CONTROLLER.signal_delayedLoad.emit('shot_count', data)


	def GET_FUCKSHIT(self, filters, limit=CONFIG.TASK_TOTAL, query_name = '',
	                 caller='', reader_call_balooba='', loadObject=None, load_secret=''):
		"""margle!-banana-2003-@(!"""
		self._loadlog('')
		grid = self.parent
		import qshot.reader2
		import qshot.reader_compat as reader_compat

		if self.pageType=='Take':
			# totally lame, but load_takes() needs `self`, fix later
			reader_compat.load_takes(self, self.projectname, filters,
			                         step = grid.__dict__.get('STEPSTEPSTEP'),
			                         load_id = None)
			return 'FUCK OFF'

		return qshot.reader2.GET_FUCKSHIT(self.pageType,
		                                  self.projectname,
		                                  filters,
		                                  query_name = query_name,
		                                  load_secret = load_secret,
		                                  step = grid.__dict__.get('STEPSTEPSTEP'),
		                                  limit = limit,
		                                  caller = caller,
		                                  reader_call_balooba = reader_call_balooba,
		                                  loadObject = None)


	"""Dont make new load_id when just reloading""" # ???
	def reload17(self, caller='',
	             clear = False,
	             filters = None,
	             force_load = None, # decrepating
	             include_ids = None,
	             select_rows = None,
	             busyCursor = True,
	             emit_selection_changed = False,
	             load_secret = '',
	             limit = CONFIG.TASK_TOTAL):
		"""
		:param bool clear:         Clear grid before reloading. Default ``False``.
		:param list filters:       Usually none, then we use ``self._current_filters``.
		:param list force_load:    Decrepating. List of ids for shit that MUST be loaded. Useful if change excludes filters haha
		:param list include_ids:   List of ids for entities that *must* be loaded,
								   regardless of what other entities are returned by the query.
		                           Useful if change excludes filters, haha
		:param bool select_rows:   Specify what to select. Defailt ``None``, in which case already selected rows will be reselected
		:param bool emit_selection_changed: Force updating subtabs and such
		"""
		self._loadlog('')
		grid = self.parent

		if not load_secret:
			load_secret # breakpoint 2016-07-17
		if busyCursor:
			grid.view2().setCursor(Qt.BusyCursor)
		caller = ('reload', 'reload called by '+caller)[caller!='']
		filters = filters or self._current_filters
		if filters==qshot.NO_VALUE:
			filters
		# _current_filters isnt set on Note page

		if not filters or filters==qshot.NO_VALUE and self.entityList:
			# just reload ids. Maybe this should be a specific argument and raise hell if filters is none
			ids = [e['id'] for e in self.entityList]
			if force_load:
				ids.extend(force_load)
				ids = list(set(ids))
			filters = {'conditions': {'operator': 'and',
			                          'conditions': [['id', 'is', ids]]}}
		elif include_ids:
			filters['include_ids'] = include_ids

		self.load17(filters, caller=caller, force=True, clear=clear,
		            clear_subtabs=False, select_rows=select_rows,
		            emit_selection_changed = emit_selection_changed,
		            limit = limit,
		            load_secret = load_secret)
		if busyCursor:
			grid.view2().setCursor(Qt.ArrowCursor)


	def _beforeLoad(self, clear=True, maintain_selection=False,
	                select_rows=None, clear_subtabs=True):
		"""Save current row selection and clear grid and subtabs"""
		self._log.debug('')
		grid = self.parent
		self.DADDY.disableToolbar()

		if select_rows:
			grid._selected_rows = select_rows
		elif maintain_selection:
			grid._selected_rows = []

			# The following is incredibly clunky, but has to be this way until
			# qgrid.data refactor is done
			slected = grid.view().getSelected()
			oldstyle = []
			for x in slected:
				selectedIndex, selectedItem = (x['getSelected_REFACTORING_index'], x.treeItemx)
				if not selectedItem.isGroupingRow:
					if qshot.QGRID_ROWS:
						rowDataX = selectedItem.rowInfo('row', index2017=selectedIndex)
					else:
						itemX, colConfigX, rowDataX, cellDataX =  selectedItem.rowObject.getRowDataDeprecated(selectedIndex, selectedItem)
					grid._selected_rows.append(rowDataX['id'])
		else:
			grid._selected_rows = []

		if clear:
			# Clear grids. If loading incrementally in the future, this may not
			# be desired
			self.DADDY.page.clear()
			grid.view2().setCursor(Qt.ArrowCursor)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			self.DADDY.clearSubtabs()


	def fillGrid(self, entitylist=None, inject=False,
	             LOAD_ID_deprecated=None,
	             emit_selection_changed=False, caller='?',
	             selectRows=None,
	             highlight=0, highlightColor=None):
		grid = self.parent

		nonetype = type(None)
		from qshot.api import EntityList
		assert isinstance(entitylist, (list, nonetype)) \
		       or 'api.note.NoteList' in str(entitylist.__class__) \
		       or 'api.entitylist' in str(entitylist.__class__)
		assert isinstance(inject, bool)
		assert LOAD_ID_deprecated is None
		assert isinstance(emit_selection_changed, bool)
		assert isinstance(caller, str)
		assert isinstance(selectRows, (nonetype,list,tuple))
		assert isinstance(highlight, int)

		message =  ('%s.fillGrid() - %s entities; called from %s' \
		            % (self.__class__.__name__, len(entitylist), caller))
		self._loadlog(message)
##		if inject:
##			raise Exception('inject')
##		""" Temp hack while we decide whether to use api.Entity or just dicts for data"""
##		entitylist = extract_entitylist(entitylist)

		if not entitylist:
			if inject:
				raise Exception('CHECK THIS: inject no data; clear controller/sourcedata')

			if not hasattr(self.DADDY, 'page_type'):
				print 'filthy monkey bug'
			elif self.DADDY.page_type=='Take'\
			     and hasattr(self.DADDY, 'HACKSHIT_EntityTab'):
				# Fix Knut's load Qtake bug - entity_lists not cleared in all places
				# This must be implemented everywhere, but only Take subtab in 2.2.3
				#
				# We want to have the SAME entitylist everywhere. Lots of TODO
				id_grid = id(self.entityList)
				id_page = id(self.DADDY.ENTITY_LIST2)
				id_cont = id(grid.CONTROLLER.DATA.sourceData)

				grid.CONTROLLER.clear()

				del(self.entityList[:])
				id_grid2 = id(self.entityList)
				id_page2 = id(self.DADDY.ENTITY_LIST2)
				id_cont2 = id(grid.CONTROLLER.DATA.sourceData)
				if not (x is id_grid for x in [id_page,id_cont,id_grid2,id_page2,id_cont2]):
					print 'data mismatch after clear'
			else:
				grid.CONTROLLER.clear()
				#2.6.6# 2016 this so goddamn buggy. poor coding from 2014
				# self.DADDY.ENTITY_LIST2 is property method
				##self.ENTITY_LIST2 = grid.CONTROLLER.DATA.sourceData
			return

		tm = time.time()
		if inject and self.entityList: # huh wtf, extend?
			self.entityList.extend(entitylist)
		else:
			grid.ENTITY_LIST2 = entitylist
		_printtime_0292(self, tm)

		# ======================================================================
		# UPDATE VIEW data

		self._loadlog('PageGrid.fillGrid > call CONTROLLER.updateView')
##		self._log.debug2014__ID_DATA___afterLoad = id(entitylist)

		h = grid.CONTROLLER.VIEW.header()
		h.setStyleSheet('')
		grid.CONTROLLER.load(entitylist,
		                     emit_layout_changed = True,
		                     inject = inject)
		self._loadlog('PageGrid.fillGrid > CONTROLLER.updateView DONE')

		if self.entityList is not grid.CONTROLLER.sourceData():
			qshot.PRINT('WARNING 9856: Controller data mismatch', dev=True)
			self.__log.warn('9856: Controller data mismatch')

##		tm, xx = grid._PRTIME('2 - PageGrid.fillGrid - called controller.updateView', tm)

		# ======================================================================

##		# this doesnt work on Page, UserPage
##		if hasattr(self.DADDY, 'widget'):
##			self.DADDY.widget.signal_data_loaded.emit(self.entityList)
####		#tm, xx = grid._PRTIME('3 - PageGrid.fillGrid - called controller.updateView', tm)

		if selectRows or (grid._selected_rows and not inject):
			selectRows = selectRows or grid._selected_rows
			grid.select_rows_by_id(selectRows, emit_selection_changed,
			                       highlight, highlightColor)
			grid._selected_rows = None
			message = _printtime_2415(self, tm)

		grid.view2().setCursor(Qt.ArrowCursor)

		_printtime_3832(self, entitylist, tm)

		if SPLASHSCREEN.VISIBLE:
			SPLASHSCREEN.showMessage('Loaded data', True)
		#parent.CONTROLLER.signal_dataLoaded.emit(entitylist)

	@property
	def entityList(self):
		return self.parent.ENTITY_LIST2

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}

	def repaint(self):
		self.parent.view2().repaint()


##	def _printTiming(self, text, tm, bugfix='', time_build=None, time_load=None):
##		if bugfix:
##			bugfix
##		time_passed = round(time.time()-tm,3)
##		if time_build is not None:
##			time_build += time_passed
##		if time_load is not None:
##			time_load += time_passed
##
##		timed1 = '{0:>5}'.format(round(time.time()-tm,3))
##		timed2 = '{0:>5}'.format(round(time.time() - CONFIG.debug['load_time_total'],3))
##		#self._log.info('%s / %s - %s' % (timed1, timed2, text))
##		message = self.pageType+' load - time this/total:  %s / %s - %s' % (timed1, timed2, text)
##		if _PRINT_TIMING:
##			print message
##		loggers.TIMING_LOAD.append(message)
##
##		if time_build:
##			return time.time(), time_build, message
##		elif time_load:
##			return time.time(), time_load, message
##		else:
##			return time.time(), 0, message


# ==============================================================================

def _stupid_load_debug(load_secret, loadObject, kwargs, filters):
	if not load_secret:
		load_secret # 3.0 only - deprecate
	if not loadObject:
		loadObject # 3.0 only - deprecate
	if 'inject' in kwargs:
		kwargs # still passed to here, but not further
	if 'MEGALOAD' in kwargs:
		kwargs
	if 'LOAD_ID' in kwargs:
		kwargs

	if filters in (None, qshot.NO_VALUE, qshot.NULL):
		warnings.warn('load: filters=qshot.NO_VALUE')
		raise qshot.FilterError('load: filters=qshot.NO_VALUE')

	if filters and filters == {'custom_search_filter': False,
	                           'text_search': u''}:
		raise qshot.FilterError('custom_search_filter, text_search')

	if isinstance(filters, dict) and sorted(filters.keys()) == ['text_search', 'uid'] :
		raise qshot.FilterError('text_search, uid')





def _printtime_0292(self, tm):
	return
	if _TIMING:
		tm, xx, message = \
		    PRTIME('update entList', self.pageType,
		           'PageGrid.fillGrid - update entity_list #1', tm)
		self.TITS.prnt('update entList', self.pageType,
		               'PageGrid.fillGrid - update entity_list #2', time_load=tm)
		self._loadlog(message)

def _printtime_2415(self, tm):
	if _TIMING:
		tm,xx,message = PRTIME('select rows', self.pageType,
		                       '4 - PageGrid.fillGrid - select_rows_by_id', tm)
		self._loadlog(message)


def _printtime_3832(self, entitylist, tm):
	if _TIMING:
		tm,x,x = PRTIME('afterLoad', self.pageType,
		                '5A - PageGrid.fillGrid - LOADED %s %s'\
		                %(len(entitylist), self.pageType.lower()), tm)

		tm,xx,message = PRTIME('afterLoad', self.pageType,
		                       '5B - PageGrid.fillGrid - process'+'Events', tm)
		self._loadlog(message)


def _print_timing_9281(self, entity_list2):
	if self._TIMING:
		msg = self._TIMING.prnt('load 1', self.pageType, 'PageGrid.load: fetched %i %ss'\
		                   % (len(entity_list2), self.pageType.lower()), time_load=True)
		self._loadlog(msg)


def _print_timing_3838(entity_list_obj, entity_type, self, entity_list, TITS, tm):
	if _TIMING:
		print 'EntityList - execute: {0:.2f}, init ents: {1:.2f}'\
		      .format(entity_list_obj._timing['execute']['execute'],
		              entity_list_obj._timing['init entities'])
		TITS.prnt('bgLoad 1', self.pageType,
		          '*_loadProgressively-1: %i %sss' % (len(entity_list),entity_type.lower()),
		          time_load=True)
		self._loadlog(TITS.message)
	elif time.time()-tm > 0.5:
		print '[TIMING]: _loadProgressively db request: %s #393hr9' % round(time.time()-tm, 3)


def _print_timing_3145(self, entity_list2):
	if self._TIMING:
		msg = self._TIMING.prnt('load 2', self.pageType, 'PageGrid.load: loaded %i %ss'
		                        % (len(entity_list2), self.pageType.lower()))
		self._loadlog(msg)


def _print_timing_8371(self, entity_list):
	if self._TIMING:
		self._TIMING.prnt('bgLoad instaTasks', self.pageType,
		                  '*_loadProgressively-2: %i tasks' % len(entity_list), time_load=True)
		self._loadlog(TITS.message)

def _print_timing_0931(self, tasks, caller):
	if self._TIMING:
		self._TIMING.prnt('bgLoad lazyTasks (%s)'%caller, self.pageType,
		                  'TASKS: find %i tasks' % tasks['count'],
		                  time_load=True)

def _print_timing_1267(self, tasks, TITS):
	if _PRINT_TIMING:
		TITS.prnt('bgLoad injected tasks', self.pageType,
		          'TASKS: inject %i tasks' % tasks['count'], time_build=True)
		self._loadlog(TITS.message)

def _print_timing_5621(TITS, entity_type):
	if _PRINT_TIMING:
		print '      load {0:.2f}'.format(TITS.load)
		print '     build {0:.2f}'.format(TITS.build)
		print 'thumbnails', round(CONFIG.LOAD_SETTINGS['extract_thumbs'], 3)
		print entity_type+' TOTAL {0:.2f}'.format(time.time()-TITS.total)
				##import pprint
				##pprint.pprint(loggers.MAIN_TIMING['qgrid.data'])
		print ('-'*80) + '# 8788','\n'

def _print_timing_9312(versions, self, TITS):
	if _PRINT_TIMING:
		TITS.prnt('bgLoad versions', self.pageType, 'fetch %i versions' \
		          % len(versions), time_load=True)
		self._loadlog(TITS.message)



def extract_entitylist(entitylist):
	from qshot import api
	qshot.QGRID_ENTITY
	#if qshot.QGRID_ENTITY: # fastgrid
	assert isinstance(entitylist, api.EntityList)
	# Dont test this, as
	for x in entitylist:
		if qshot.QGRID_ENTITY:
			assert isinstance(x, api.Entity)
		else:
			assert isinstance(x, dict)
	return entitylist
##	if isinstance(entitylist[0], dict):
##		return entitylist
##	if 'entitylist' in str(type(entitylist)):
##		extract = []
##		for i, x in enumerate(entitylist):
##			extract.append(x.__dict__)
##		return extract
##	return entitylist