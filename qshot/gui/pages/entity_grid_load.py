import time
import traceback
import pprint
import warnings

import qshot
import qshot.application
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.lib.helpers as h
from qshot.gui.splashscreen import SPLASH

import qshot.loggers as loggers
PRTIME= loggers.print_timing
_LOGNAME = loggers.get_logname(__file__)

LOAD_LOGGING = True
PRINT_TIMING_OH_YEAH = CONFIG.debug['print_query_timing']
PRINT_TIMING_OH_YEAH = False

def _prettyprent(data):
	data = pprint.pformat(data).split('\n')
	data = ' >   ' + '\n >   '.join(data)
	print data

PROCESS_EVENTS = False

class GridLoader(object):
	"""Handles all communication between grid and api"""
	_log = loggers.register_logger(_LOGNAME+'.LoadGrid')
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

	def __init__(self, grid, APP, project):
		self.parent = grid
		import entity_grid
		isinstance(grid, entity_grid.Grid)

		self.APP = APP
		self.project = project
		isinstance(self.APP, qshot.application.QshotApp)

		self.instaBitch = False

	def load(self,
	         filters = None,
	         clear = False,
	         force = False,
	         inject = None,
	         maintain_selection = True,
	         clear_subtabs = True,
	         caller = '',
	         select_rows = None,
	         emit_selection_changed = False,
	         load_secret = '',
	         MEGALOAD = None,
	         LOAD_ID = None,
	         limit = None,
	         loadObject=None):
		self._loadlog("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		#print("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'Grid.load >'
		if load_secret:
			load_secret # 3.0 only
		if loadObject:
			loadObject # 3.0 only

		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loading data', True)

		if filters in (None, qshot.NO_VALUE, qshot.NULL):
			filters = {}
			if self.DADDY.isSubTab() and self.DADDY.page_type=='Take':
				# Grid reload BUG: `_current_filters` may not be set on page if it's a subtab.
				# It is also set on GridLoader. This caused Take subtab to load ALL takes ever created!
				raise Exception('Take subtab filter hack')
				filters = self._current_filters

		if filters == self._current_filters and not force:
			# todo: make sure we're passing `force` when doing reload from gui
			self._loadlog('filters havent changed- abort load')
			print ('filters havent changed- abort load')
			return # breakpoint 2015-05-31
		else:
			self._current_filters = filters

		# 2.6.6
		# why the hell did this suddenly happen 2016-01-13
		##if isinstance(filters, dict):
		##	warnings.warn("FilterError('uid')")
		if filters  and filters == {'custom_search_filter': False,
		                            'text_search': u''}:
			raise qshot.FilterError('self.DADDY.clear')
			self.DADDY.clear()

		# SEQ TASKS 2.6.5
		"""
			if self.page_type == 'Sequence':
				seq_has_tasks = self.APP.dbconfig.get_projects_with('sequence_has_tasks', True)
				if self.projectname in seq_has_tasks: # dbconfig
					# bug 8986: Sequence task query is very slow if the sequences have no tasks! 2014-05-02
					entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
				else:
					entity_list2 = self.GET_FUCKSHIT(filters)
		"""
		# 2.6.6
		"""
			seq_has_tasks = self.APP.dbconfig.get_projects_with('sequence_has_tasks', True)
			if self.projectname in seq_has_tasks: # dbconfig
				# bug 8986: Sequence task query is very slow if the sequences have no tasks! 2014-05-02
				entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
		"""


		# Save current row selection and clear grid and subtabs
		self._beforeLoad(clear=clear,
		                 maintain_selection = maintain_selection,
		                 clear_subtabs = clear_subtabs,
		                 select_rows = select_rows)
		CONFIG.debug['load_time_total'] = time.time()

		if filters in (None, qshot.NO_VALUE, qshot.NULL):
			warnings.warn('load: filters=qshot.NO_VALUE')
			raise qshot.FilterError('load: filters=qshot.NO_VALUE')

		if self.pageType in ('Asset', 'Shot'): # , 'Sequence'
			if not filters\
			   or (sorted(filters.keys()) == ['text_search', 'uid'] and not filters['text_search'])\
			   or filters.keys() == ['uid']:
				self.CONTROLLER.clear()
				return
			self._loadProgressively(self.pageType, filters,
			                        emit_selection_changed = emit_selection_changed,
			                        # 3.0:
			                        caller = caller,
			                        load_secret = load_secret,
			                        loadObject = loadObject)
		else:
			TITS = _TM()
			entity_list = self.GET_FUCKSHIT(filters,
			                                # 3.0:
			                                limit = limit,
			                                loadObject = loadObject,
			                                load_secret = load_secret,
			                                query_name = 'q::GridLoader.load %s' % self.pageType)
			entity_list2 = extract_entitylist(entity_list)

			if entity_list2 == 'FUCK OFF': # take hack
				warnings.warn("breakpoint 2015-07-06 - entity_list2 == 'FUCK OFF'")
				return

			if loadObject:
				loadObject.grid_got_thing('gridLoader.load',
				                          gridLoader=self, entity_list2=entity_list2)

			msg = TITS.prnt('load 1', self.pageType, 'Grid.load: fetched %i %ss'\
			                % (len(entity_list2), self.pageType.lower()), time_load=True)
			self._loadlog(msg)

			# Load search results in grid
			self._afterLoad(entity_list2,
			                caller='Grid.load',
			                emit_selection_changed=emit_selection_changed)

			msg = TITS.prnt('load 2', self.pageType, 'Grid.load: loaded %i %ss'
			                % (len(entity_list2), self.pageType.lower()))
			self._loadlog(msg)


	def _loadProgressively(self, entity_type, filters, emit_selection_changed=False,
	                       caller='', loadObject=None, load_secret=''):
		self._log.debug("LOAD PROGRESSIVE")
		if PRINT_TIMING_OH_YEAH:
			print("\n_loadProgressively('%s', %s)" % (entity_type, filters))
			reload(loggers)
		TITS = _TM()

		import qshot.reader2 as read # lazy import
		INSTALOAD_VERSIONS = INSTALOAD_TASKS = False

		# delay extracting thumbs if more thumbs than given value (?)
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0

		caller += 'Grid._loadProgressively > '
		entity_list_obj = self.GET_FUCKSHIT(filters,
		                                    caller = caller,
		                                    load_secret =  load_secret,
		                                    query_name = ('q::GridLoader._loadProgressively %s'\
		                                                  % self.pageType),
		                                    reader_call_balooba = 'loadprog %s ' % entity_type)
		entity_list = extract_entitylist(entity_list_obj)

		if PRINT_TIMING_OH_YEAH:
##			entity_list_obj.print_query()
			_prettyprent(entity_list_obj._timing)
			TITS.prnt('bgLoad 1', self.pageType,
			          '*_loadProgressively-1: %i %sss' % (len(entity_list),entity_type.lower()),
			          time_load=True)
			self._loadlog(TITS.message)

		if not entity_list:
			print '386734 No result - clear grid'
			self.DADDY.clear()
			return
		#-----------------------------------------------------------------------

		# INSTA-LOAD VERSIONS
		# InstaLoad versions number of entities are less than whatever (default 100).
		# If it's more, we'll load the main entity data into the
		# grid first
		if self._instaLoadVersions(entity_list):
			self._loadProgressively__versions(entity_list, inject=False, TITS=TITS)
			TITS.tm = time.time()

		#-------------------	----------------------------------------------------
		_DEBUG_INSTALOADED_TASKS = False
		if self._instaLoadTasks():
			_DEBUG_INSTALOADED_TASKS = True
			TITS.tm = time.time()
			self._log.debug('fetch tasks right away; sorting by '+\
			                self.parent.model().modelSortConfig['name'].split(':')[-1])
			tasks = read._fetch_linked_tasks(entity_type, entity_list,
			                                 caller='_loadProgressively (instaLoadTasks)')
			if qshot.QGRID2:
				relerr = False
				for e in entity_list:
					if qshot.QGRID_ENTITY:
						e.set_relationship_attr('tasks', tasks.get(e['id']), [])
					else:
						e['tasks'] = tasks.get(e['id'], [])


##					try:
##						e['_tasks'] =  tasks.get(e['id'])
##					except:
##						e.__dict__['_tasks'] =  tasks.get(e['id'])
##						relerr = True
##					if relerr:
##						print 'RelErr set tasks'
			else:
				for e in entity_list:
					e['tasks'] =  tasks.get(e['id'])

				if PRINT_TIMING_OH_YEAH:
					TITS.prnt('bgLoad instaTasks', self.pageType,
					          '*_loadProgressively-2: %i tasks' % len(entity_list), time_load=True)
					self._loadlog(TITS.message)
		else:
			for e in entity_list:
				if 'tasks' not in e:
					if not qshot.QGRID_ENTITY: # @ent_or_dict
						# Using plain dicts, not Entity - havent quite decided yet
						e['tasks'] = 'deferred_load' # @ent_or_dict

		#-----------------------------------------------------------------------
		# main data loaded - fill grid
		self._afterLoad(entity_list, caller='Grid._loadProgressively',
		                emit_selection_changed=emit_selection_changed)

		self.repaint()

		if PROCESS_EVENTS:
			QtGui.QApplication.processEvents()
			print '^     _afterLoad process'+'Events', round(time.time()-tm, 3)

		if PRINT_TIMING_OH_YEAH:
			TITS.prnt('bgLoad build', self.pageType,
		              '*build %i rows' % len(entity_list), time_build=True)
			self._loadlog(TITS.message)

		#-----------------------------------------------------------------------
		# load versions/tasks

		# Do it AFTER loading shots (unless sorting or grouping by a task column),
		# to speed up the initial load. This is real dirty and must be refactored
		if 1:#entity_list: # redundant
			if entity_type=='Shot' and not self._instaLoadVersions(entity_list):
				self._loadProgressively__versions(entity_list, inject=True,
				                                  TITS=TITS)
				self.repaint()
			TITS.tm = time.time()

			if not self._instaLoadTasks():
				if _DEBUG_INSTALOADED_TASKS:
					raise Exception('_DEBUG_INSTALOADED_TASKS')
				tasks = read._fetch_linked_tasks(entity_type, entity_list, # fastgrid dont copy entity_list
				                                 caller='Grid._loadProgressively')

				if PRINT_TIMING_OH_YEAH:
					TITS.prnt('bgLoad lazyTasks (%s)'%caller, self.pageType,
					          'TASKS: find %i tasks' % tasks['count'],
					          time_load=True)

				# inject tasks
				self.parent.inject_column('tasks', tasks['tasks_by_entity'])
				self.DADDY.CONTROLLER.refreshGrouping()
				self.repaint()

				if PRINT_TIMING_OH_YEAH:
					TITS.prnt('bgLoad injected tasks', self.pageType,
					          'TASKS: inject %i tasks' % tasks['count'], time_build=True)
					self._loadlog(TITS.message)

			if PRINT_TIMING_OH_YEAH:
				print '      load {0:.2f}'.format(TITS.load)
				print '     build {0:.2f}'.format(TITS.build)
				print 'thumbnails', round(CONFIG.LOAD_SETTINGS['extract_thumbs'], 3)
				print entity_type+' TOTAL {0:.2f}'.format(time.time()-TITS.total)
##				import pprint
##				pprint.pprint(loggers.MAIN_TIMING['qgrid.data'])
				print ('-'*80) + '# 8788','\n'

		if entity_type=='Shot' and self.projectname != 'knutsen': # dbconfig
			assets = read.shot_fetch_assets(entity_list, self.injectAssets_callback)

		if entity_type=='Asset' \
		   and self.projectname in ('elias','solan','solan1','solan2','solan3','knutsen','odd'):
			assets = read.asset_fetch_shotcount(self.projectname, entity_list,
			                                    self._injectShotCount_callback)
		# 2.6.5
		"""if LOAD_LOGGING:
			print '-'*80
			print 'loadProgressive   instaTasks', self._instaLoadTasks()
			print 'loadProgressive instaVersion', self._instaLoadVersions(entity_list)
			print 'loadProgressive         load', time_load
			print 'loadProgressive        build', time_build
			print 'loadProgressive    afterLoad', tm_afterLoad
			print 'loadProgressive assets/shots', time.time() - tm_shots_assets
			print 'loadProgressive   thumbnails', CONFIG.LOAD_SETTINGS['extract_thumbs']
			print 'loadProgressive '+entity_type+' TOTAL', time.time()-TM
		"""


	def _instaLoadTasks(self):
		"""	Get tasks right away if sorting by tasks
		Tasks are USUALLY loaded after main entity data, but if user is
		sorting or grouping by a task column, we need it right away"""
		#grouping, sorting = self.parent.CONTROLLER.grouping(), "parent.CONTROLLER.sorting()"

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

	def  _instaLoadVersions(self, entity_list):
		if (self.pageType=='Shot' and CONFIG.FANCY_FASTLOAD_VERSIONS \
		    and len(entity_list) <= CONFIG.FANCY_FASTLOAD_VERSIONS):
			return True
		return False

	def _loadProgressively__versions(self, entity_list, inject, TITS):
		parent = self.parent
		self._loadlog('')
		tm = time.time()
		import qshot.reader_new as read3 # lazy import

		columns = read3.LOAD_COLUMNS['Version']['main']
		versions = read3.add_master_version_to_shot(entity_list, self.DADDY.step,
		                                            inject = False,
		                                            inject_thumbnail = False,
		                                            columns = columns,
		                                            caller = '_loadProgressively__versions')
		if not versions:
			return

		TITS.prnt('bgLoad versions', self.pageType, 'fetch %i versions' \
		          % len(versions), time_load=True)
		self._loadlog(TITS.message)

		if inject:
			thumbnails = []
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails.append([shot_id, 'thumbnail', v['_thumbnail']])
			parent.inject2(thumbnails)

			parent.inject_column('version_latest', versions)
			if PRINT_TIMING_OH_YEAH:
				TITS.prnt('bgLoad versions inject 1', self.pageType,
				          'inject %i versions'  % len(versions), time_build=True)
		else:
			#isnta loading raise Exception('okay, gottit')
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

			if PRINT_TIMING_OH_YEAH:
				TITS.prnt('bgLoad versions inject 2', self.pageType,
			              'inject %i versions'  % len(versions), time_build=True)
				self._loadlog(TITS.message)


	def injectAssets_callback(self, data):
		self._loadlog('')
		#data = dict((k, {'assets': v}) fgor k,v in data
		self.parent.inject_column('assets', data)
		locations = {}
		puppets = dict((x,{}) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for id, shotassets in data.items():
			sets = [x for x in shotassets if x['type'].lower()=='set']
			shortnames = [x['shortname'] for x in shotassets if x['shortname']]
			if sets:
				locations[id] = sets[0]['code']
			#else:
			#	location['id'] =
			#dict((x['id'], x['code']) for x in data if x['type']=='set')
			if self.projectname.startswith('solan'):
				for sn in CONFIG.SOLAN3_PUPPET_COUNT:
					puppets[sn][id] = sn in shortnames

		if self.projectname.startswith('solan'):
			for sn, values in puppets.items():
				self.parent.inject_column(sn, values)

		self.parent.inject_column('set', locations)
		self.parent.CONTROLLER.refreshGrouping()
		self.parent.CONTROLLER.signal_delayedLoad.emit('assets', data)


	def _injectShotCount_callback(self, data):
		self._loadlog('')
		for col, values in data.items():
			if col in self.parent.CONTROLLER.COLUMNS.getColumnNames():
				self.parent.inject_column(col, data[col])
		# eh...
		self.parent.CONTROLLER.refreshGrouping()
		self.parent.CONTROLLER.signal_delayedLoad.emit('shot_count', data)


	def GET_FUCKSHIT(self, filters, limit=CONFIG.TASK_TOTAL, query_name = '',
	                 caller='', reader_call_balooba='', loadObject=None, load_secret=''):
		"""margle!-banana-2003-@(!"""
		self._loadlog('')
		grid = self.parent
		import qshot.reader2

		if self.pageType=='Take':
			# totally lame, but load_takes() needs `self`, fix later
			qshot.reader2.load_takes(self, self.projectname, filters,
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
	def reload(self, caller='',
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
		:param bool clear:       Clear grid before reloading. Default ``False``.
		:param list filters:     Usually none, then we use ``self._current_filters``.
		:param list force_load:  Decrepating. List of ids for shit that MUST be loaded. Useful if change excludes filters haha
		:param list include_ids: List of ids for entities that MUST be loaded,
		regardless of what other entities are returned by the query.
		Useful if change excludes filters haha
		:param bool select_rows: Specify what to select. Defailt ``None``, in which case already selected rows will be reselected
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
			filters = {'conditions': {
			    'operator': 'and',
			    'conditions': [['id', 'is', ids]]}}
		elif include_ids:
			filters['include_ids'] = include_ids

		self.load(filters, caller=caller, force=True, clear=clear,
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
		if hasattr(self.DADDY, 'disable_toolbar'):
			self.DADDY.disable_toolbar()

		if select_rows:
			grid._selected_rows = select_rows
		elif maintain_selection:
			grid._selected_rows = [x.treeItemx.getRowCellValue('id')\
			                       for x in grid.view().getSelected()\
			                       if not x.treeItemx.isGroupingRow]
		else:
			grid._selected_rows = []

		if clear:
			# clear grids. If loading incrementallly in the future, this may not
			# be desired
			self.DADDY.clear()
			grid.view2().setCursor(Qt.ArrowCursor)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			self.DADDY.clearSubtabs()


	def _afterLoad(self, entitylist=None, inject=False,
	               LOAD_ID_deprecated=None,
	               emit_selection_changed=False, caller='?',
	               selectRows=None,
	               highlight=0, highlightColor=None):
		grid = self.parent

		nonetype = type(None)
		from qshot.api import EntityList
		assert isinstance(entitylist, (list, nonetype)) \
		       or 'api.entitylist' in str(entitylist.__class__)
		assert isinstance(inject, bool)
		assert LOAD_ID_deprecated is None
		assert isinstance(emit_selection_changed, bool)
		assert isinstance(caller, str)
		assert isinstance(selectRows, (nonetype,list,tuple))
		assert isinstance(highlight, int)

		message =  ('%s._afterLoad() - %s entities; called from %s' \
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
		tm, xx, message = PRTIME('update entList', self.pageType,
		                         'Grid._afterLoad - update entity_list', tm)
		self._loadlog(message)

		# ======================================================================
		# UPDATE VIEW data

		self._loadlog('Grid._afterLoad > call CONTROLLER.updateView')
##		self._log.debug2014__ID_DATA___afterLoad = id(entitylist)

		h = grid.CONTROLLER.VIEW.header()
		h.setStyleSheet('')
		grid.CONTROLLER.load(entitylist,
		                     emit_layout_changed = True,
		                     inject = inject)
		self._loadlog('Grid._afterLoad > CONTROLLER.updateView DONE')

		if self.entityList is not grid.CONTROLLER.sourceData():
			qshot.PRINT('WARNING 9856: Controller data mismatch', dev=True)
			self.__log.warn('9856: Controller data mismatch')

##		tm, xx = grid._PRTIME('2 - Grid._afterLoad - called controller.updateView', tm)

		# ======================================================================

##		# this doesnt work on Page, UserPage
##		if hasattr(self.DADDY, 'widget'):
##			self.DADDY.widget.signal_data_loaded.emit(self.entityList)
####		#tm, xx = grid._PRTIME('3 - Grid._afterLoad - called controller.updateView', tm)

		if selectRows or (grid._selected_rows and not inject):
			selectRows = selectRows or grid._selected_rows
			grid.select_rows_by_id(selectRows, emit_selection_changed,
			                       highlight, highlightColor)
			grid._selected_rows = None
			tm,xx,message = PRTIME('select rows', self.pageType,
			                       '4 - Grid._afterLoad - select_rows_by_id', tm)
			self._loadlog(message)

		grid.view2().setCursor(Qt.ArrowCursor)


		#if PROCESS_EVENTS:

		tm,x,x = PRTIME('afterLoad', self.pageType,
		                '5A - Grid._afterLoad - LOADED %s %s'\
		                %(len(entitylist), self.pageType.lower()), tm)
			#print '\n' * 10

		if PROCESS_EVENTS:
			QtGui.QApplication.processEvents()
			print '^     _afterLoad process'+'Events', round(time.time()-tm, 3)


		tm,xx,message = PRTIME('afterLoad', self.pageType,
		                       '5B - Grid._afterLoad - process'+'Events', tm)
		self._loadlog(message)

		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loaded data', True)
		#parent.CONTROLLER.signal_dataLoaded.emit(entitylist)


	def _printTiming(self, text, tm, bugfix='', time_build=None, time_load=None):
		if bugfix:
			bugfix
		time_passed = round(time.time()-tm,3)
		if time_build is not None:
			time_build += time_passed
		if time_load is not None:
			time_load += time_passed

		timed1 = '{0:>5}'.format(round(time.time()-tm,3))
		timed2 = '{0:>5}'.format(round(time.time() - CONFIG.debug['load_time_total'],3))
		#self._log.info('%s / %s - %s' % (timed1, timed2, text))
		message = self.pageType+' load - time this/total:  %s / %s - %s' % (timed1, timed2, text)
		if PRINT_TIMING_OH_YEAH:
			print message
		loggers.TIMING_LOAD.append(message)

		if time_build:
			return time.time(), time_build, message
		elif time_load:
			return time.time(), time_load, message
		else:
			return time.time(), 0, message

	@property
	def entityList(self):
		return self.parent.ENTITY_LIST2

##	@property
##	def grid(self):
##		return self.parent.ENTITY_LIST2


	def length(self, entity_list=None):
		raise DeprecationWarning('sdjskjskjd')
		entity_list = entity_list or self.ENTITY_LIST2
		if isinstance(entity_list, list):
			return len(entity_list)
		else:
			return len(entity_list._raw) # query iter

	def inject_column(self, *x, **xx):
		raise Exception('self.parent.inject_column;')

	def inject2(self, *x, **xx):
		raise Exception('self.parent.inject2;')

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}

	def repaint(self):
		#print ('\n' + ('+' * 100)) * 15
		self.parent.view2().repaint()

def extract_entitylist(entitylist):
	return entitylist
	if qshot.QGRID_ENTITY: # fastgrid
		return entitylist
	if 'entitylist' in str(type(entitylist)):
		extract = []
		for i, x in enumerate(entitylist):
			extract.append(x.__dict__)
		return extract
	return entitylist

class _TM(object):
	def __init__(self):
		self.tm = self.total = time.time()
		self.load = self.build = 0

	def prnt(self, what, page_type, text, bugfix='',
	         time_build=None, time_load=None):

		if bugfix:
			raise Exception('BUGFIX %s'%bugfix)
		args = locals().copy()
		del(args['self'])

		time_passed = time.time()-self.tm
		loggers.MAIN_TIMING['load'].setdefault(what, 0.0)
		loggers.MAIN_TIMING['load'][what] = loggers.MAIN_TIMING['load'][what] + time_passed

		if time_build:
			self.build += time_passed
		if time_load:
			self.load += time_passed

		timed1 = '{0:>5}'.format(round(time.time()-self.tm,3))
		message = '    '+page_type+' load:  %s - %s' % (timed1, text)
		if PRINT_TIMING_OH_YEAH: # PRINT_TIMING_OH_YEAH:
			print traceback.extract_stack()[-2][1], message
		loggers.TIMING_LOAD.append(message)

		self.tm = time.time()
		self.message = message
		return message


##		if time_build:
##			assert time_build == self.build
##			tm, time_build, message = loggers.print_timing(**args)
##			# time.time(), time_build, message
##			return tm, time_build, message
##		elif time_load:
##			assert time_load == self.load
##			tm, time_load, message = loggers.print_timing(**args)# return time.time(), time_load, message
##			return tm, time_load, message
##		else:
##			tm, x, message = loggers.print_timing(**args)# return time.time(), time_load, message
##			return tm, 0, message


