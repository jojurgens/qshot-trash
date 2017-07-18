import time
from copy import deepcopy
import qshot
import qshot.application
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.lib.helpers as h
import entity_grid_load
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
else:
	import qshot.qgrid2.data as qgrid_data

import qshot.loggers as loggers
PRTIME= loggers.print_timing
_LOGNAME = loggers.get_logname(__file__)

LOAD_LOGGING = True
PRINT_TIMING_OH_YEAH = True

THREAD = False
if THREAD:
	_base_class = QtCore.QThread
else:
	_base_class = QtCore.QObject
class DataLoader(_base_class):
	received_data = QtCore.Signal(object, object)

	def __init__(self, parent, app):
		self._app = app
		self._running = False
		self._calls = []
		super(DataLoader, self).__init__(parent)

	def pushLoad(self, entity_type, project_id, projectname,
	             filters, conditions, load_options):
		self._entity_type = entity_type
		self._project_id = project_id
		self._projectname = projectname
		self._load_id = time.time()

		if filters:
			filters = deepcopy(filters)
		if conditions:
			conditions = deepcopy(conditions)
		if load_options:
			load_options = deepcopy(load_options)

		self._filters = filters
		self._conditions = conditions
		self._load_options = load_options or {}

		loc = locals().copy()
		del(loc['self'])
		self._calls.append(loc)

	def run(self):
		self._running = True
		self.do_dingdang()
		self._running = False

	def do_dingdang(self):
		import qshot.api as api # lazy import
		options = self._load_options
		load_id = self._load_id

		INSTALOAD_VERSIONS = False
		INSTALOAD_TASKS = False

		entities = api.find(self._entity_type,
		                    fancyfilters = self._filters,
		                    conditions = self._conditions,
		                    project = self._project_id,
		                    query_name = options.get('query_name', 'q::entgridload2.DataLoader'))

		#print load_id == self._load_id, (load_id, self._load_id), '%s entities' % len(entities)
		if load_id != self._load_id:
			print 'NEW QUERY RUNNING; ABORT'
			print self._filters
			self.do_dingdang()
			return
##		options = self._load_options
##		entties = qshot.reader2.GET_FUCKSHIT(self._entity_type,
##		                                     self._project['code'],
##		                                     self._filters,
##		                                     query_name = options.get('query_name'),
##		                                     load_secret = options.get('load_secret'),
##		                                     limit = options.get('limit'),
##		                                     caller = options.get('caller'),
##		                                     reader_call_balooba=options.get('reader_call_balooba'))

		self._running = False
		insta_load_tasks = False
		if self._entity_type=='Sequence':
			# just trying this task loading thing
			projectname = list(set([x.projectname for x in entities]))
			if projectname and projectname[0] in ('elias','odd','hakkebakke','solan2'):
				insta_load_tasks = True
		if insta_load_tasks:
			tasks = entities.tasks

		self.received_data.emit(entities, self._load_options)

	if not THREAD:
		start = run

##	def _instaLoadTasks(self):
##		"""	Get tasks right away if sorting by tasks
##		Tasks are USUALLY loaded after main entity data, but if user is
##		sorting or grouping by a task column, we need it right away"""
##		#grouping, sorting = self.parent.CONTROLLER.grouping(), "parent.CONTROLLER.sorting()"
##		options = self._load_options
##		grouping = self._load_options['grouping']
##
##		if grouping:
##			if isinstance(grouping, basestring):
##				return grouping.startswith('task')
##			else:
##				if self.parent.CONTROLLER.__version__ == 1:
##					return any([c.startswith('task') for c in grouping['columns']])
##				else:
##					return any([c['column'].startswith('task') for c in grouping])
##		return False



class GridLoader(entity_grid_load.GridLoader):
	"""Handles all communication between grid and api"""
	_log = loggers.register_logger(_LOGNAME+'.LoadGrid')
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

	def __init__(self, grid, APP, project):
		self.parent = grid
		import entity_grid
		isinstance(grid, entity_grid.Grid)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'GridLoader', False) # make restartable?
		self.project = project

		self.loader = DataLoader(self.appx.window, self.appx)
		self.loader = DataLoader(None, None)
		self.loader.received_data.connect(self.onDataLoaded)

		#self.appx.loader.data_loaded.connect(self.onDataLoaded
		isinstance(self.appx, qshot.application.QshotApp)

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
	         limit = None,
	         loadObject=None):
		self._loadlog("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		#print("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'Grid.load > '
		if not load_secret:
			self._loadlog("WARNING: GridLoader load_secret")
			qshot.PRINT("WARNING: GridLoader load_secret", dev=True)

		if filters == self._current_filters and not force:
			# todo: make sure we're passing `force` when doing reload from gui
			self._loadlog('filters havent changed- abort load')
			return # breakpoint 2015-05-31
		else:
			self._current_filters = filters

		# Save current row selection and clear grid and subtabs
		self._beforeLoad(clear=clear,
		                 maintain_selection = maintain_selection,
		                 clear_subtabs = clear_subtabs,
		                 select_rows = select_rows)

		# timing
		CONFIG.debug['load_time_total'] = time.time()

		if filters:
			conditions = filters.get('conditions')
			filters = filters.get('filters')
		else:
			conditions = None

		self.loader.pushLoad(entity_type  = self.pageType,
		                     project_id   = self.project['id'],
		                     projectname  = self.project['code'],
		                     filters      = filters,
		                     conditions   = conditions,
		                     load_options = {'caller': caller,
		                                     'select_rows': select_rows,
		                                     'emit_selection_changed': emit_selection_changed,
		                                     'load_secret': load_secret,
		                                     'inject': inject,
		                                     'grouping': self.parent.CONTROLLER.grouping(),
		                                     'limit': limit})
		if not self.loader._running:
			self.loader.start()


	def _loadProgressively(self, entity_type, filters, emit_selection_changed=False,
	                       caller='', loadObject=None, load_secret=''):
		self._log.debug("LOAD PROGRESSIVE")
		import qshot.reader2 as read # lazy import
		parent = self.parent

		INSTALOAD_VERSIONS = False
		INSTALOAD_TASKS = False

		# delay extracting thumbs if more thumbs than given value (?)
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0

		tm = TM = time.time()
		time_load, time_build, shot = 0, 0, 1

		caller += 'Grid._loadProgressively > '
		try:
			reader_call_balooba = 'loadprog %s %s' % (entity_type,
			                                          ','.join([x['code'] for x in filters['sequences']]))
			print 'breakpoint 2015-07-06'
		except:
			reader_call_balooba = 'loadprog %s ' % entity_type

		entity_list = self.GET_FUCKSHIT(filters,
		                                caller = caller,
		                                load_secret =  load_secret,
		                                query_name = ('q::GridLoader._loadProgressively %s'\
		                                              % self.pageType),
		                                reader_call_balooba = reader_call_balooba)
		entity_list = extract_entitylist(entity_list)
		for e in entity_list:
			e['  _loadProgressively 1'] = {entity_list.__class__.__name__: '%s - %s' % (id(entity_list),h.address(entity_list)),
			                               e.__class__.__name__:  '%s - %s' % (id(e),h.address(e))}

		tm, time_load, message = PRTIME('loadProgressive 1', self.pageType,
		                                '_loadProgressively-1: %i %sss' % (len(entity_list),entity_type.lower()),
		                                tm, time_load=time_load, print_=PRINT_TIMING_OH_YEAH)
		self._loadlog(message)

		if not entity_list:
			print '386734 No result - clear grid'
			self.DADDY.clear()
			return
		#-----------------------------------------------------------------------
		# INSTA-LOAD VERSIONS - if number of entities are less than whatever
		# (default 100). If it's more, we'll load the main entity data into the
		# grid first
		if entity_type=='Shot' and CONFIG.FANCY_FASTLOAD_VERSIONS \
		   and len(entity_list) <= CONFIG.FANCY_FASTLOAD_VERSIONS:
			INSTALOAD_VERSIONS = True
			self._loadProgressively__versions(entity_list, False, time_load, time_build)
			tm = time.time()

		#-----------------------------------------------------------------------

		if self._instaLoadTasks():
			tm = time.time()
			self._log.debug('fetch tasks right away; sorting by '+\
			                self.parent.model().modelSortConfig['name'].split(':')[-1])
			tasks = read._fetch_linked_tasks(entity_type, entity_list,
			                                 caller='_loadProgressively (instaLoadTasks)')
			if qshot.QGRID2:
				relerr = False
				for e in entity_list:
					try:
						e['tasks'] =  tasks.get(e['id'])
					except:
						e.__dict__['tasks'] =  tasks.get(e['id'])
						relerr = True
					if relerr:
						print 'RelErr set tasks'
			else:
				for e in entity_list:
					e['tasks'] =  tasks.get(e['id'])

				tm, time_load, message = PRTIME('loadProgressive instaTasks', self.pageType,
				                                '_loadProgressively-2: %i tasks' % len(entity_list),
				                                tm, time_load=time_load,
				                                print_=PRINT_TIMING_OH_YEAH)
			self._loadlog(message)
		else:
			for e in entity_list:
				# fastgrid-------------------------------------------------------------------------------
				if 'tasks' not in e:
					if not qshot.QGRID_ENTITY: # @ent_or_dict
						# Using plain dicts, not Entity - havent quite decided yet
						e['tasks'] = 'deferred_load' # @ent_or_dict
				# fastgrid-------------------------------------------------------------------------------

		#-----------------------------------------------------------------------
		# main data loaded - fill grid
		self._afterLoad(entity_list, caller='Grid._loadProgressively',
		                emit_selection_changed=emit_selection_changed)
		QtGui.QApplication.processEvents()


		tm, time_build, message = PRTIME('loadProgressive build',
		                                 self.pageType, 'build %i rows'
		                                 % len(entity_list), tm, time_build=time_build)
		self._loadlog(message)

		#-----------------------------------------------------------------------
		# load versions/tasks

		# Do it AFTER loading shots (unless sorting or grouping by a task column),
		# to speed up the initial load. This is real dirty and must be refactored
		if entity_list: # redundant
			if entity_type=='Shot' and not INSTALOAD_VERSIONS:
				self._loadProgressively__versions(entity_list, inject=True,
				                                  time_load=time_load, time_build=time_build)
				tm = time.time()

			if not self._instaLoadTasks():
				tm = time.time()
				tasks = read._fetch_linked_tasks(entity_type, entity_list, # fastgrid dont copy entity_list
				                                 caller='Grid._loadProgressively')

				tm, time_load, msg = PRTIME('loadProgressive lazyTasks', self.pageType,
				                            '_loadProgressively-3: %i tasks' % tasks['count'],
				                            tm, time_load=time_load,
				                            print_=PRINT_TIMING_OH_YEAH)

				# inject tasks
				parent.inject_column('tasks', tasks['tasks_by_entity'])

				tm, time_build, message = PRTIME('loadProgressive injected tasks', self.pageType,
				                                 'inject %i tasks' % tasks['count'], tm, time_build=time_build)
				self._loadlog(message)

			if CONFIG.debug['print_query_timing']:
				print '      load', time_load
				print '     build', time_build
				print 'thumbnails', round(CONFIG.LOAD_SETTINGS['extract_thumbs'], 3)
				print entity_type+' TOTAL', time.time()-TM
				print ('-'*80) + '# 8788','\n'

			koj30 = '%s time load: ' % entity_type
			self._loadlog(koj30+'load: %s' % time_load)
			self._loadlog(koj30+'build: %s' % time_build)
			self._loadlog(koj30+'thumbnails: %s' % round(CONFIG.LOAD_SETTINGS['extract_thumbs'], 3))
			self._loadlog(koj30+'TOTAL: %s' % round(time.time()-TM, 3))

		if entity_type=='Shot' and self.projectname != 'knutsen': # 2.5
			def callback(data):
				self.parent.inject_column('assets', data)
				locations = {}
				for id, shotassets in data.items():
					sets = [x for x in shotassets if x['type'].lower()=='set']
					if sets:
						locations[id] = sets[0]['code']
					#else:
					#	location['id'] =
					#dict((x['id'], x['code']) for x in data if x['type']=='set')
				self.parent.inject_column('location', locations)
				self.parent.CONTROLLER.signal_delayedLoad.emit('assets', data)
			assets = read.shot_fetch_assets(entity_list, callback)

		if entity_type=='Asset' and self.projectname in ('solan2', 'hakkebakke'): # 2.5
			def callback(data):
				self.parent.inject_column('shot_count', data)
				self.parent.CONTROLLER.signal_delayedLoad.emit('shot_count', data)
			assets = read.asset_fetch_shotcount(entity_list, callback)


	def _instaLoadTasks(self):
		"""	Get tasks right away if sorting by tasks
		Tasks are USUALLY loaded after main entity data, but if user is
		sorting or grouping by a task column, we need it right away"""
		#grouping, sorting = self.parent.CONTROLLER.grouping(), "parent.CONTROLLER.sorting()"
		grouping = self.parent.CONTROLLER._grouping
		if grouping:
			if isinstance(grouping, basestring):
				return grouping.startswith('task')
			else:
				if self.parent.CONTROLLER.__version__ == 1:
					return any([c.startswith('task') for c in grouping['columns']])
				else:
					return any([c['column'].startswith('task') for c in grouping])
		return False

	def _loadProgressively__versions(self, entity_list, inject, time_load, time_build):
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

		if LOAD_LOGGING:
			tm, time_load, message = PRTIME('loadProgressive versions', self.pageType,
			                                'fetch %i versions'  % len(versions),
			                                tm, time_load=time_load,
			                                print_=PRINT_TIMING_OH_YEAH)
			self._loadlog(message)
			#parent._log.info(message)

		if self.projectname=='knutsen'\
		   and all([x is None for x in versions.values()]):
			versions # breakpoint 2015-07-06 - # bug 387

		if inject:
			thumbnails = []
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails.append([shot_id, 'thumbnail', v['_thumbnail']])
			parent.inject2(thumbnails)
##			# pro2cessEvents doesnt seem to make any difference on thumbnails showing up
##			tm = time.time()
##			QtGui.QApplication.pro2cessEvents()
##			print 'thumbnails pro2cessEvents', round(time.time()-tm, 3)
			parent.inject_column('version_latest', versions)
			PRTIME('loadProgressive versions inject 1', self.pageType,
			       'inject %i versions'  % len(versions), tm, time_build=time_build)
		else:
			shots_by_id = dict((e['id'],e) for e in entity_list)
			for shot_id, version in versions.items():
				shots_by_id[shot_id]['version_latest'] = version

				if CONFIG.VERSIONS_IN_SHOTLIST:
					for c in version._KoLuMnS:
						shots_by_id[shot_id]['Version>'+c] = version[c]

				if version:
					if version['_thumbnail']:
						shots_by_id[shot_id]['_thumbnail'] = version['_thumbnail']
					else:
						shots_by_id[shot_id]['_thumbnail'] = 'no thumbnail on version'
				else:
					shots_by_id[shot_id]['_thumbnail'] = 'no damn version'

				PRTIME('loadProgressive versions inject 2', self.pageType,
				       'inject %i versions'  % len(versions), tm, time_build=time_build)
			self._log.info(message)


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


	def onDataLoaded(self, entitylist, load_options):
##		, inject=False, LOAD_ID=None,
##	                  emit_selection_changed=False, caller='?'):
		message =  ('%s._afterLoad() - %s entities; called from %s' \
		            % (self.__class__.__name__, len(entitylist), load_options['caller']))
		self._loadlog(message)
		grid = self.parent
		inject = load_options['inject']
		if inject:
			raise Exception('inject')
		""" Temp hack while we decide whether to use api.Entity or just dicts for data"""
		entitylist = extract_entitylist(entitylist)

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
		grid.CONTROLLER.updateView(entitylist,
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


		if grid._selected_rows and not inject:
			grid.select_rows_by_id(grid._selected_rows,
			                         emit_selection_changed=load_options['emit_selection_changed'])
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

		def _processEvents():
			if CONFIG.debug['print_query_timing']:
				print 'data_loaded process'+'Events <start>'
			QtGui.QApplication.processEvents() # ?
			if CONFIG.debug['print_query_timing']:
				print 'data_loaded process'+'Events DONE', round(time.time()-tm, 3)
		_processEvents()


		tm,xx,message = PRTIME('afterLoad', self.pageType,
		                       '5B - Grid._afterLoad - process'+'Events', tm)
		self._loadlog(message)

##		if SPLASH.VISIBLE:
##			SPLASH.showMessage('Loaded data', True)
##		#grid.CONTROLLER.signal_dataLoaded.emit(entitylist)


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
		if CONFIG.debug['print_query_timing']:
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

def extract_entitylist(entitylist):
	if qshot.QGRID_ENTITY: # fastgrid
		return entitylist
	if 'entitylist' in str(type(entitylist)):
		extract = []
		for i, x in enumerate(entitylist):
			extract.append(x.__dict__)
		return extract
	return entitylist