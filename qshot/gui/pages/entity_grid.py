import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot._config as CONFIG
import qshot.reader2 as read
import qshot.reader_new as read3
import qshot.qgrid.controller
from qshot.gui.splashscreen import SPLASH

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
LOAD_LOGGING = False

def listlength(data):
	if isinstance(data, list):
		return len(data)
	else:
		return len(data.raw) # query iter


class Grid(object):
	__debug = loggers.register_logger(_LOGNAME+'.Grid').debug
	__info = loggers.register_logger(_LOGNAME+'.Grid').info
	__critical = loggers.register_logger(_LOGNAME+'.Grid').critical
	__signal = loggers.register_logger(_LOGNAME+'.Grid.signals').warn
	__error = loggers.register_logger(_LOGNAME+'.Grid').error
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2


	def __init__(self,
	             DADDY = None,
	             page_type = '',
	             projectname = '',
	             name = '',
	             app_id_REFACTOR_2015 = None,
	             parent_widget = None,
	             classes = None,
	             gridConfig = None
	             ):
		self.DADDY = DADDY
		self.gridConfig = gridConfig
		self.page_type = page_type
		self.projectname = projectname
		self._name = name
		self._parent_widget = parent_widget
		self._classes = classes
		self._app_id_REFACTOR_2015 = app_id_REFACTOR_2015
		self.ENTITY_LIST2 = []
		self.RECEIVED = []
		self._current_filters = qshot.NO_VALUE
		self._selected_rows = None

	@property
	def sourceData(self):
		id_grid = id(self.ENTITY_LIST2)
		id_page = id(self.DADDY.ENTITY_LIST2)
		id_cont = id(self.CONTROLLER.DATA.sourceData)
		if not id_grid == id_page and id_page is id_cont:
			print 'sourcedata mismatch'
		return self.ENTITY_LIST2

	def add_view(self):
		self.__debug('')
		columnconfig_module = qshot._get_page_module(self.page_type,
		                                             self.projectname, 'columns')
		if CONFIG.IS_DEV:
			columnconfig = columnconfig_module.ColumnConfig(
			    projectname=self.projectname,
			    gridConfig = self.gridConfig,
			    junior=self.gridConfig.get('junior', False))
		else:
			try:
				columnconfig = columnconfig_module.ColumnConfig(
				    projectname=self.projectname,
				    gridConfig = self.gridConfig,
				    junior=self.gridConfig.get('junior', False))
			except Exception:
				print '3831 columnconfig_module.ColumnConfig argument error'
				columnconfig = columnconfig_module.ColumnConfig(
				    projectname=self.projectname,
				    junior=self.gridConfig.get('junior', False))

		self.CONTROLLER = qshot.qgrid.controller.Controller(
		    name = '%s/%s' % (self._name, self.projectname),
		    #app_id = self._app_id,
		    app_id_REFACTOR_2015 = self._app_id_REFACTOR_2015,
		    parent = self._parent_widget,
		    classes = self._classes,
		    columnConfig = columnconfig.columns,
		    **self.gridConfig
		)
		self._views = self.CONTROLLER.viewManager

		self.CONTROLLER.signal_modelDataEdited.connect(
		    lambda *x: self._on_data_edited(*x))

		def modelSorted(*x):
			# not sure what this does, something that happens after grouping
			try:
				self.DADDY.widget.model_sorted.emit(*x) # does nothing
			except:
				pass
		self.CONTROLLER.signal_modelSorted.connect(modelSorted)

		if CONFIG.TASK_TOTAL:
			self.CONTROLLER.signal_reload_no_limit_for_fucks_sake.connect(
			    lambda *x: self.reload(limit=qshot.NO_VALUE))

	def __load(): pass

	def load(self,
	         filters = None,
	         clear = False,
	         force = False,
	         inject = None,
	         maintain_selection = True,
	         clear_subtabs = True,
	         _caller = '',
	         select_rows = None,
	         emit_selection_changed = False,
	         LOAD_ID = None,
	         limit = CONFIG.TASK_TOTAL):
		self._loadlog2("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		#print("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		_caller += 'Grid.load > '

		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loading data', True)
		self.LOAD_ID = LOAD_ID or time.time() # eh...

##		if self.auto_load and not filters:
##			# hack to ensure that this is only touched once, even if the changed
##			# signals are fired multiple times
##			#if self._current _filters == qshot.NO_VALUE:
##			#	return
##			self._current _filters = qshot.NO_VALUE
##
##			# We need to reset this after a short while. Otherwise, if load fails
##			# for some reason, _current _filters will remain qshot.NO_VALUE and no more loading
##			# will happen
##			QtCore.QTimer.singleShot(1000,
##			                    lambda: setattr(self, '_current _filters', None))

		if filters == self._current_filters and not force:
			# todo: make sure we're passing `force` when doing reload from gui
			self._loadlog('filters havent changed- abort load')
			return
		else:
			self._current_filters = filters

		self._before_load(clear=clear,
		                  maintain_selection=maintain_selection,
		                  clear_subtabs=clear_subtabs,
		                  new_rows=select_rows)
		self.current_load_id = time.time()

# 2.4 dont set filters, lets see how it goes
##		if filters==qshot.NO_VALUE:
##			filters = {}

		if CONFIG.debug['print_query_timing']:
			print ('-'*80) + '# 8787'
			CONFIG.debug['load_time_total'] = time.time()

		if self.page_type in ('Asset', 'Shot'):
			if filters != qshot.NO_VALUE\
			   and (sorted(filters.keys()) == ['text_search', 'uid'] and not filters['text_search']\
			   or filters.keys() == ['uid']):
				#self.CONTROLLER.clear()
				return
			self._load_progressively(self.page_type, filters,
			                         emit_selection_changed=emit_selection_changed,
			                         caller=_caller)
##		elif self.page_type == 'Asset': # removed in 2.4
##			self._load_progressively(self.page_type, filters,
##			                         emit_selection_changed=emit_selection_changed)

		else:
			tm = time.time()
			if self.page_type == 'Sequence':
				if self.projectname in ('big_buck_bunny', 'elkjop_2010_jul',
				                        'knutsen',  'solan2',
				                        'solan2_animatic3', 'kutoppen', 'pelle2',
				                        'pelle2_animatic1', 'slipphaminn'):
					# big bug: This query is goddamn slow if the sequences have no tasks! 2014-05-02
					entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
				else:
					entity_list2 = self.GET_FUCKSHIT(filters)

##			elif self.page_type == 'Asset':
##				entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])

			else:
				entity_list2 = self.GET_FUCKSHIT(filters, limit=limit)#, 'versions'
			if entity_list2 == 'FUCK OFF':
				return

			tm, xx, msg = self._print_timing2('Grid.load: fetched %i %ss'
			            % (listlength(entity_list2), self.page_type.lower()), tm)
			self._loadlog(msg)

			# Load search results in grid
			self._on_data_loaded(entity_list2,
			                     caller='Grid.load',
			                     emit_selection_changed=emit_selection_changed)

			tm, xx, msg = self._print_timing2('Grid.load: loaded %i %ss'
			            % (listlength(entity_list2), self.page_type.lower()), tm)
			self._loadlog(msg)


	def _load_progressively(self, entity_type, filters, emit_selection_changed=False,
	                        caller=''):
		self.__debug("LOAD PROGRESSIVE")
##		print '\n','*'*80
##		print '_load_progressively', entity_type
		INSTALOAD_VERSIONS = False
		INSTALOAD_TASKS = False

		# delay extracting thumbs if more thumbs than given value (?)
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0

		tm = TM = time.time()
		time_load = 0
		time_build = 0
		shot = 1
		caller += 'Grid._load_progressively > '
		try:
			reader_call_balooba = 'loadprog %s %s' % (entity_type,
			                                  ','.join([x['code'] for x in filters['sequences']]))
		except:
			reader_call_balooba = 'loadprog %s ' % entity_type
		entity_list = self.GET_FUCKSHIT(filters,
		                                joinedload=qshot.NO_VALUE_WHY,
		                                caller=caller,
										reader_call_balooba=reader_call_balooba)

		tm, time_load, message = self._print_timing2(
	                          '202: fetched %i {0}s'.format(entity_type.lower())
		                      % self.length(entity_list), tm, time_load=time_load)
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
		   and self.length(entity_list) <= CONFIG.FANCY_FASTLOAD_VERSIONS:
			INSTALOAD_VERSIONS = True
			self._load_progressively__versions(entity_list, False)
			tm = time.time()

		#-----------------------------------------------------------------------
		# get tasks right away if sorting by tasks
		# Tasks are USUALLY loaded after main entity data, but if user is
		# sorting or grouping by a task column, we need it right away
		# 2.3 > 2.4
		def instaLoadTasks():
			grouping, sorting = self.CONTROLLER.grouping(), "self.CONTROLLER.sorting()"
			if grouping and any([c.startswith('task') for c in grouping['columns']]):
				return True

		if instaLoadTasks(): # end 2.3 > 2.4
			self.__debug('fetch tasks right away; sorting by '+\
		                  self.model().modelSortConfig['name'].split(':')[-1])
			tasks = read._fetch_linked_tasks(entity_type, entity_list[:])
			for e in entity_list:
				e['tasks'] =  tasks.get(e['id'])
				if LOAD_LOGGING:
					tm, time_load, message = self._print_timing2(
					    'fetched %i tasks' % len(tasks), tm, time_load=time_load)
		else:
			for e in entity_list:
				if 'tasks' not in e:
					e['tasks'] =  'deferred_load'

		#-----------------------------------------------------------------------
		# main data loaded - fill grid

		self._on_data_loaded(entity_list, caller='Grid._load_progressively',
		                     emit_selection_changed=emit_selection_changed)

		tm, time_build, message = self._print_timing2('build %i rows'
		                    % self.length(entity_list), tm, time_build=time_build)
		self._loadlog(message)

		#-----------------------------------------------------------------------
		# load versions/tasks

		# Do it AFTER loading shots (unless sorting or grouping by a task column),
		# to speed up the initial load. This is real dirty and must be refactored
		if entity_list: # redundant
			if entity_type=='Shot' and not INSTALOAD_VERSIONS:
				self._load_progressively__versions(entity_list, True)
				tm = time.time()

			#if not INSTALOAD_TASKS:

			if not instaLoadTasks():
				tm = time.time()
				tasks = read._fetch_linked_tasks(entity_type, entity_list[:],
				                                 caller='Grid._load_progressively')

				tm, time_load, msg = self._print_timing2('fetch %i tasks'
				                                         % len(tasks), tm, time_load=time_load)

				# inject tasks
				self.inject_column('tasks', tasks)

				tm, time_build, message = self._print_timing2(
			        'inject %i tasks' % len(tasks), tm, time_build=time_build)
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


	def _load_progressively__versions(self, entity_list, inject):
		self._loadlog('')
		# add versions
		#versions = read3.add_master_version_to_shot(entity_list, self.DADDY.step)
		import qshot.reader_new as reader
		columns = reader.LOAD_COLUMNS['Version']['main']
		versions = entity_list.fetch_master_versions(step = self.DADDY.step,
		                                             columns = columns,
		                                             inject = False)
		if not versions:
			return

##		if LOAD_LOGGING:
##			tm, time_load, message = self._print_timing2(
##		        'fetch %i versions'  % len(versions), tm, time_load=time_load)
##			self.__info(message)

		if self.projectname=='knutsen'\
		   and all([x is None for x in versions.values()]):
			versions # bug 387

		if inject:
			thumbnails = []
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails.append([shot_id, 'thumbnail', v['_thumbnail']])
			self.inject2(thumbnails)
##			# processEvents doesnt seem to make any difference on thumbnails showing up
##			tm = time.time()
##			QtGui.QApplication.processEvents()
##			print 'thumbnails processEvents', round(time.time()-tm, 3)
			self.inject_column('version_latest', versions)
		else:
			shots_by_id = dict((e['id'],e) for e in entity_list)
			for shot_id, version in versions.items():
				shots_by_id[shot_id]['version_latest'] = version

				if CONFIG.VERSIONS_IN_SHOTLIST:
					# this is where the shit gets silly (makes more sense in 2.3)
					for k, v in version.items():
						shots_by_id[shot_id]['Version>'+k] = v

				if version:
					if version['_thumbnail']:
						shots_by_id[shot_id]['_thumbnail'] = version['_thumbnail']
					else:
						shots_by_id[shot_id]['_thumbnail'] = 'no thumbnail on version'
				else:
					shots_by_id[shot_id]['_thumbnail'] = 'no damn version'

##		if LOAD_LOGGING:
##			tm, time_build, message = self._print_timing2(
##		        'inject %i versions'  % len(versions), tm, time_build=time_build)
##			self.__info(message)
##		return time_load


	def GET_FUCKSHIT(self, filters, joinedload=None, limit=CONFIG.TASK_TOTAL,
	                 caller='', reader_call_balooba=''):
		"""margle!-banana-2003-@(!"""
		self._loadlog('')
		import qshot.reader2

		if self.page_type=='Take':
			# totally lame, but load_takes() needs `self`, fix later
			import qshot.scratch as scratch
			if CONFIG.debug['reload_take_find']:
				reload(scratch)#
			scratch.load_takes(self, self.projectname, filters,
			                   step = self.__dict__.get('STEPSTEPSTEP'),
			                   load_id = self.LOAD_ID)
			return 'FUCK OFF'

		return qshot.reader2.GET_FUCKSHIT(self.page_type,
		                                  self.projectname,
		                                  filters,
		                                  joinedload,
		                                  step = self.__dict__.get('STEPSTEPSTEP'),
		                                  LOAD_ID = self.LOAD_ID,
		                                  limit = limit,
		                                  caller=caller,
		                                reader_call_balooba=reader_call_balooba)


	"""Dont make new load_id when just reloading""" # ???
	def reload(self, _caller='',
	           clear = False,
	           filters = None,
	           force_load = None, # decrepating
	           include_ids = None,
	           select_rows = None,
	           busyCursor = True,
	           emit_selection_changed = False,
	           limit = CONFIG.TASK_TOTAL):
		"""
		:param bool clear: Clear grid before reloading. Default ``False``.
		:param list filters: Usually none, then we use ``self._current_filters``.
		:param list force_load: Decrepating. List of ids for shit that MUST be loaded. Useful if change excludes filters haha
		:param list include_ids: List of ids for shit that MUST be loaded. Useful if change excludes filters haha
		:param bool select_rows: Specify what to select. Defailt ``None``, in which case already selected rows will be reselected
		:param bool emit_selection_changed: Force updating subtabs and such
		"""
		self._loadlog('')

		if busyCursor:
			self.view2().setCursor(Qt.BusyCursor)
		_caller = ('reload', 'reload called by '+_caller)[_caller!='']
		filters = filters or self._current_filters
		if filters==qshot.NO_VALUE:
			filters
		# _current_filters isnt set on Note page


		if not filters or filters==qshot.NO_VALUE and self.ENTITY_LIST2:
			# just reload ids. Maybe this should be a specific argument and raise hell if filters is none
			ids = [e['id'] for e in self.ENTITY_LIST2]
			if force_load:
				ids.extend(force_load)
				ids = list(set(ids))
			filters = {'conditions': {
			    'operator': 'and',
			    'conditions': [['id', 'is', ids]]}}
		elif include_ids:
			filters['include_ids'] = include_ids

		self.load(filters, _caller=_caller, force=True, clear=clear,
		          clear_subtabs=False, select_rows=select_rows,
		          emit_selection_changed=emit_selection_changed, limit=limit)
		if busyCursor:
			self.view2().setCursor(Qt.ArrowCursor)


	def _before_load(self, clear=True, maintain_selection=False,
	                 new_rows=None, clear_subtabs=True):
		self.__debug('')
		if hasattr(self.DADDY, 'disable_toolbar'):
			self.DADDY.disable_toolbar()

		if new_rows:
			self._selected_rows = new_rows
		elif maintain_selection:
			self._selected_rows = [x.treeItemx.get('id')['value']\
			                       for x in self.view().getSelected()\
			                       if not x.treeItemx.isGroupingRow]
		else:
			self._selected_rows = []

		if clear:
			# clear grids. If loading incrementallly in the future, this may not
			# be desired
			self.DADDY.clear()
			self.view2().setCursor(Qt.ArrowCursor)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			self.DADDY.clear_subtabs()


	def _on_data_loaded(self, entitylist=None, inject=False, LOAD_ID=None,
	                    emit_selection_changed=False, caller='?'):
		message =  ('%s._on_data_loaded() - %s entities; called from %s' \
		            % (self.__class__.__name__, listlength(entitylist), caller))
		self._loadlog2(message)

		self.view().setEnabled(True)

		if not entitylist:
			if inject:
				print 'CHECK THIS: inject no data; clear controller/sourcedata'

			if not hasattr(self.DADDY, 'page_type'):
				print 'filthy monkey bug'
			elif self.DADDY.page_type=='Take'\
			     and hasattr(self.DADDY, 'HACKSHIT_EntityTab'):
				# Fix Knut's load Qtake bug - entity_lists not cleared in all places
				# This must be implemented everywhere, but only Take subtab in 2.2.3
				#
				# We want to have the SAME entitylist everywhere. Lots of TODO
				id_grid = id(self.ENTITY_LIST2)
				id_page = id(self.DADDY.ENTITY_LIST2)
				id_cont = id(self.CONTROLLER.DATA.sourceData)

				self.CONTROLLER.clear()

				del(self.ENTITY_LIST2[:])
				id_grid2 = id(self.ENTITY_LIST2)
				id_page2 = id(self.DADDY.ENTITY_LIST2)
				id_cont2 = id(self.CONTROLLER.DATA.sourceData)
				if not (x is id_grid for x in [id_page,id_cont,id_grid2,id_page2,id_cont2]):
					print 'data mismatch after clear'
			else:
				self.CONTROLLER.clear()
			return

		tm = time.time()
		if inject and self.ENTITY_LIST2: # huh wtf, extend?
			self.ENTITY_LIST2.extend(entitylist)
		else:
			self.ENTITY_LIST2 = entitylist
		tm, xx, message = self._print_timing2('Grid._on_data_loaded - update entity_list', tm)
		self._loadlog(message)

		# ======================================================================
		# UPDATE VIEW data

		self._loadlog('Grid._on_data_loaded > CONTROLLER.updateView')
		self.__debug2014__ID_DATA___on_data_loaded = id(entitylist)
		self.CONTROLLER.updateView(entitylist,
		                           emit_layout_changed = True,
		                           inject = inject)
		self._loadlog('Grid._on_data_loaded > CONTROLLER.updateView DONE')

##		if self.ENTITY_LIST2 is not self.CONTROLLER.sourceData():
##			print 'WARNING 9856: Controller data mismatch'

##		tm, xx = self._print_timing('2 - Grid._on_data_loaded - called controller.updateView', tm)

		# ======================================================================

##		# this doesnt work on Page, UserPage
##		if hasattr(self.DADDY, 'widget'):
##			self.DADDY.widget.signal_data_loaded.emit(self.ENTITY_LIST2)
####		#tm, xx = self._print_timing('3 - Grid._on_data_loaded - called controller.updateView', tm)


		if self._selected_rows and not inject:
			self.select_rows_by_id(self._selected_rows,
			                       emit_selection_changed=emit_selection_changed)
			tm,xx,message = self._print_timing2('4 - Grid._on_data_loaded - select_rows_by_id', tm)
			self._loadlog(message)

		self.view2().setCursor(Qt.ArrowCursor)

		#if PROCESS_EVENTS:
		self.__debug('Grid._on_data_loaded > processEvents start')
		tm = time.time()
		#print 'PROCESS EVENTS <start>',
		QtGui.QApplication.processEvents()
		#print '<end>'
		self.__debug('Grid._on_data_loaded > processEvents done')
		if CONFIG.FANCY_PRINT:
			print 'data_loaded processEvents', round(time.time()-tm, 3)

		tm,xx,message = self._print_timing2('5 - Grid._on_data_loaded - LOADED %s %s'\
		                                    %(self.length(entitylist), self.page_type.lower()), tm)
		self._loadlog(message)

		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loaded data', True)
		#self.CONTROLLER.signal_dataLoaded.emit(entitylist)


	def _print_timing2(self, text, tm, bugfix='', time_build=None, time_load=None):
		if bugfix:
			bugfix
		time_passed = round(time.time()-tm,3)
		if time_build is not None:
			time_build += time_passed
		if time_load is not None:
			time_load += time_passed

		timed1 = '{0:>5}'.format(round(time.time()-tm,3))
		timed2 = '{0:>5}'.format(round(time.time() - CONFIG.debug['load_time_total'],3))
		#self.__info('%s / %s - %s' % (timed1, timed2, text))
		message = self.page_type+' load - time this/total:  %s / %s - %s' % (timed1, timed2, text)
		if CONFIG.debug['print_query_timing']:
			print message
		loggers.TIMING_LOAD.append(message)

		if time_build:
			return time.time(), time_build, message
		elif time_load:
			return time.time(), time_load, message
		else:
			return time.time(), 0, message

	def __data(): pass

	def length(self, entity_list=None):
		entity_list = entity_list or self.ENTITY_LIST2
		if isinstance(entity_list, list):
			return len(entity_list)
		else:
			return len(entity_list._raw) # query iter


	def iter(self, entity_list=None):
		entity_list = entity_list or self.ENTITY_LIST2
		if isinstance(entity_list, list):
			return iter(entity_list)
		else:
			return iter(entity_list._raw) # query iter


	def __save(): pass

	def _on_data_edited(self, column, rowdata, value, bugfixwhore, MULTI_SAVE=False):
		import qshot.sql.save
		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 1'

		# validate_save entity_type  key
		#               Asset        code
		#               Take         status
		if self.page_type=='Asset' and column.code=='code':
			message = ('Are you absolutely sure that you want to rename this asset?\n'
			           'If any work has been done on it, or tasks have already been\n'
			           'this may cause a lot of problems.\n\n'
			           'If you\'re currently setting up a new project, or are simply \n'
			           'adding some thingamaboob that you\'ve just modeled, you\'ll\n'
			           'probably be fine. Otherwise, talk to Jo first.')
			reply = QtGui.QMessageBox.question(self.view(),
			                                   'Careful, young Skywalker', message,
			                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			                                   QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.No:
				self.reload()
				return

		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 2'
		print '\n',('-'*80),'Grid._on_data_edited()\n'

		if isinstance(rowdata, dict):
			# Appearently, this is called with list when saving multiple rows, and
			# just single row otherwise. Clean up later
			rowdata = [rowdata]
		if bugfixwhore and bugfixwhore in self.RECEIVED:
			# are we still using bugfixwhore?
			self.__critical('bugfixwhore - already received, abort')
			self.RECEIVED.append(bugfixwhore)
			# breakpoint!
			return
		self.RECEIVED.append(bugfixwhore)

		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 3'

		self.__signal('received model.DATA_CHANGED')
		try:
			self.DADDY.widget.setCursor(Qt.BusyCursor)
		except:
			self.DADDY.DADDY.widget.setCursor(Qt.BusyCursor)

		if isinstance(column, basestring):
			column # breakpoint
		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 4'

		# TAKE HACK
		if isinstance(rowdata, list):
			print '#bug 38939: rowdata type 1: list' # breakpoint 2015-03-30
			# wtf, is this SOMETIMES passed as list and sometimes as dict or whaaaat
			if rowdata[0]['entity_type'] == 'Take'\
			   and (column=='status'\
			        or isinstance(column, dict) and column.get('code')=='status'):
				#228b status
				import qshot.programs.dragon.commands as take_commands
				changed = []
				for row in rowdata:
					changed_status = take_commands.set_take_status(row, value, widget=self.view2())
					if not changed_status:
						return

		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 5'

		if MULTI_SAVE:
			self.__debug('call qshot.sql.save.set_multi_value')
			changed_records = qshot.sql.save.set_multi_value(rowdata[0]['entity_type'],
			                                                 [d['id'] for d in rowdata],
			                                                 column['code'],
			                                                 value)
		else:
			self.__debug('call qshot.sql.save.set_value')
			changed_records = qshot.sql.save.set_value(rowdata[0]['entity_type'],
			                                           rowdata[0]['id'],
			                                           column['code'],
			                                           value)
			changed_records = [changed_records]

		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 6'

		self._after_data_changed(column['code'], value, changed_records)

		#try:
		self.DADDY.widget.setCursor(Qt.ArrowCursor)
		#except:
		#	self.DADDY.DADDY.setCursor(Qt.ArrowCursor)

		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 8'


	def _after_data_changed(self, colname, value, changed_records):
		'''Called by _on_data_edited, set_task_value,
		set_task_comment_status, set_task_artist - after an edit has been
		saved to the database'''
		if changed_records:
			self.__debug('update data after database commit: %s.%s = %s' % (changed_records[0], colname, value))
		else:
			self.__debug('No changes saved: %s = %s' % (colname, value))

		#import qshot.gui.pages.entity_page_scratch as entity_page_scratch

		for record in changed_records:
			self.inject_update_records(colname, changed_records)
		self._emit_layoutChanged()


	def __inject(): pass

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())

		for ID, key, value in changed:
			data = entities_by_id[ID['id']]
			data[key] = value
			if key=='path_thumbnail':
				key = 'thumbnail'
			row  = rows_by_id[int(ID['id'])]
			cell = row.get(key)
			if cell:
				cell.inject(value, self.model())


	def INJECT_NEW_PROJECT_LALALA(self, new):
		self.__debug('')
		if not isinstance(new, (list,tuple)):
			raise TypeError('39238: Expected list')
		self._on_data_loaded(new, inject=True,
		                     caller='Grid.INJECT_NEW_PROJECT_LALALA')
		self._emit_layoutChanged()

		rows = self.view().getRows()
		new_rows = []

		for row_index in rows:
			item = row_index.internalPointer()
			#print "   item.get('id')['value']", item.get('id')['value'], item
			if isinstance(item.get('id')['value'], basestring):
				print 'Warning: id is string'
			if int(item.get('id')['value']) == int(new[0]['id']):
				new_rows.append(row_index)
		try:
			self.view2().scrollTo(new_rows[0], QtGui.QAbstractItemView.EnsureVisible)
		except Exception as err:
			print err
		self.view2().selectRows(new_rows)


	def insertRows(self, rows):
		# This really belongs to Controller, but various issues with grid having to
		# have loaded first and so on
		self.__debug('')

		import copy
		rows = copy.deepcopy(rows)

		if not isinstance(rows, (list,tuple)):
			raise TypeError('39238: Expected list')
		self._on_data_loaded(rows, inject=True,
		                     caller='Grid.insertRows')
		self._emit_layoutChanged()

##		new_row_ids = [x['id'] for x in rows]
##		new_row_indexes = []
##		view = self.view2()
##		for modelIndex in view.getIndexes():
##			item = modelIndex.internalPointer()
##			#print "   item.get('id')['value']", item.get('id')['value'], item
##			if isinstance(item.get('id').get('value'), basestring):
##				print 'Warning: id is string'
##			itemId = item.get('id')
##			print item.get('id').get('value')
##			if item.get('id').get('value') in new_row_ids:
##				new_row_indexes.append(modelIndex)
##
##		if new_row_indexes:
##			view.selectRows(new_row_indexes)
##			view.scrollTo(new_row_indexes[0], QtGui.QAbstractItemView.EnsureVisible)


	def inject2(self, changed, load_id=None):
		'''load_progressively inject thumbnail'''
		if changed and changed[0][1] not in ('thumbnail',):
			changed # breakpoint

		grids = [self]
		if hasattr(self.DADDY, 'tab_details') \
		   and hasattr(self.DADDY.tab_details, 'GRID'):
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			grids.append(self.DADDY.tab_details.GRID)

		for grid in grids:
			entities_by_id = dict((int(e['id']),e) for e in grid.ENTITY_LIST2)
			rows_by_id     = dict((int(e['id']['value']),e) for e in grid.data())

			for ID, key, value in changed:
				if not isinstance(ID, (int, long)):
					ID = ID['id']
				if ID not in entities_by_id:
					# this PROBABLY failed because grid has loaded new data, so this call is obsolete
					print 'Grid.inject2: obsolete data'
					return
				row_sourceData = entities_by_id[ID]
				# thumbnail temp hack here
				if key=='thumbnail':
					row_sourceData['_thumbnail'] = value
				else:
					row_sourceData[key] = value
				row  = rows_by_id[int(ID)]
				cell = row.get(key)
				if cell:
					cell.inject(value, self.model())

		if hasattr(self.DADDY, 'tab_details') \
		   and hasattr(self.DADDY.tab_details, 'GRID'):
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			self.DADDY.tab_details._set_filmstrip(None)


	def inject_task(self, saved_tasks, step, key, value):
		hakke_date_hack = [] # hakke_date_hack #w181
		if self.page_type=='Task':
			if key=='artist':
				key = 'usernames'
			self.inject_update_records(key, saved_tasks)
		else:
			updated = []
			saved_tasks = dict((t['id'], t) for t in saved_tasks)
			highlight = len(saved_tasks)>1
			for e in self.CONTROLLER.sourceData():
				# if updating more than one row, color highlight the cells
				for t in e['tasks']:
					if t['id'] in saved_tasks:
						if key=='artist':
							t['usernames'] = saved_tasks[t['id']]['usernames']
						else:
							t[key] = value

						row = self.data().find_one('id', e['id'])
						cell = row['task:'+step]

						# inject the updated task into grid, and highlight if
						# more than one is being updated
						cell.inject(t, self.model(), highlight=highlight)
						del(saved_tasks[t['id']])

			# look for any new tasks
			displayed_tasks = [t['id'] for t in e['tasks']]
			for t in saved_tasks.values():
				#if t['link_type']=='Shot':
				primary_key = t['link_type'].lower()+'_id'
				entity = [e for e in self.ENTITY_LIST2 if e['id'] == t[primary_key]]
				if entity:
					entity[0]['tasks'].append(t)
					row = self.data().find_one('id', entity[0]['id'])
					cell = row['task:'+step]
					cell.inject(t, self.model())

		# hakke hack - also update date column
		if key.startswith('str'):
			#date = 'datetime'+key[-1]
			#hakke_date_hack.append(t[date]
			self.inject_update_records('datetime'+key[-1], saved_tasks)


	def inject_update_records(self, colname, records, update_others=True):
		'''Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored.

		Used by right click solan shot menus
		'''
		# TODO: Move to Controller
		#self.__debug('inject data; %s %s' % (id, value))
		sourceData = self.CONTROLLER.sourceData()
		if self.ENTITY_LIST2 and self.ENTITY_LIST2 is not sourceData:
			fuck_this = self.ENTITY_LIST2, sourceData
			print 'WARNING 8751: Controller data mismatch'

		for record in records:
			if isinstance(sourceData, list):
				entity = [e for e in sourceData if e['id']==record['id']][0]
			else:
				# 2.4 refactor - sourceData is QueryResult
				entity = [e for e in sourceData._raw if e['id']==record['id']][0]

			# find row with matching id. In pivotGrid, this may actually be multiple rows
			rows = self.data().find('id', record['id'])
			for row in rows:
				# Inject the actual cell that was changed
				entity[colname] = record[colname]
				cell = row.get(colname) # cell data
				if cell:
					cell.inject(record[colname], self.model(), highlight=False)

				if update_others:
					# Look for any other cells that may have changed and update those.
					# This may happen if the record has changed in the database since
					# it was loaded in current grid, or with auto calculated fields (eg
					# cut_in/out>cut_length)
					# Note that we're only highlighting the cell that was explictely
					# altered; not those that may be updated automatically.
					for c in self.columns().getColumnNames():
						if c in entity and c in record\
						   and entity[c] != record[c]:
							cell = row.get(c) # cell data
							if cell and cell._columnConfig.datatype in ('thumbnail','filmstrip'):
								continue
							cell.inject(record[c], self.model(), False)
							entity[c] = record[c]

	def _inject_versiondata(self, row, version):
		#import qshot.scratch
		#reload(qshot.scratch)
		#qshot.scratch._inject_versiondata(self, row, version)
		try:
			if version:
				for k, cell in row.items():
					if k.startswith('Version>'):
						k = k.split('>')[1]
						cell.inject(version[k])
		except:
			pass

	def inject_column(self, key, data, load_id=None):
		'''Applies updated data on specific columns, for example task and version
		columns in shotlist.

		Used all the time by
		  * Shot.version_latest
		  * Task.version_latest
		  tasks
		'''
		if key not in ('version_latest','tasks'):
			key # breakpoint
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		#id = entities_by_id.keys()[0]
		#assert entities_by_id[id]
		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())
		#print len(entities_by_id), len(rows_by_id), len(self.ENTITY_LIST2)
		for e in self.ENTITY_LIST2:
			e[key] = data.get(e['id'], [])
			row = rows_by_id[e['id']]
			cell = rows_by_id[e['id']].get(key)

			row_values = [v for v in row.values() if v and not isinstance(v, basestring)]
			if not row.values()[0] or isinstance(row.values()[0], basestring):
				# todo 2.4 - why is row.values()[0] suddenly None on Asset page
				print 'Asset 2.4 fuck'
			if row_values[0]._rowSourceData is not e:
				print 'data mismatch 3930'

			if load_id and load_id != self.LOAD_ID:
				print 'load_id mismatch 3930'

			if CONFIG.VIEW_GROUPING and key=='version_latest' and e['entity_type'] != 'Take':
				# grouping trouble #4934
				version = data.get(e['id'], [])
				cell.inject(version)
				if CONFIG.VERSIONS_IN_SHOTLIST:
					self._inject_versiondata(row, version)
			elif e['entity_type'] == 'Take':
				# THIS IS BROKEN - or is it?
				cell.inject_take_shitbang(data.get(e['id'], []))
			else:
				__current_value = row.get(key)
				value = data.get(e['id'], [])
				row[key] = value

			if key=='tasks':
				# inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				for task in row['tasks']:
					taskcell = row.get('task:'+task['step'])
					if taskcell:
						taskcell.set_data(task)

		self._emit_layoutChanged()
		if data == []:
			data = {}
			print '.CONTROLLER.signal_injectedColumn 2015-02-06'
		self.CONTROLLER.signal_injectedColumn.emit(key, data)


	def __qgrid(): pass

	def _emit_layoutChanged(self):
		self.__debug('')
		self.model().layoutChanged.emit()


	def views(self): return self.CONTROLLER.views
	def view(self): return self.CONTROLLER.VIEW
	def data(self): return self.CONTROLLER.DATA
	def model(self): return self.CONTROLLER.MODEL
	def columns(self): return self.CONTROLLER.COLUMNS

	def view2(self):
		return self.CONTROLLER.views.currentView

	def select_rows_by_id(self, ids, emit_selection_changed=False):
		self.CONTROLLER.viewManager.selectRowsById(ids, emit_selection_changed)


	def __misc(): pass

	def show_info_popup(self, lines, timeout=2000):
		self.__debug('')
		from qshot.qt.gpl.message import PopupMessageWidget

		parent = self.DADDY

		if not hasattr(self, 'popup') or self.popup:
			self.popup = PopupMessageWidget(self.view2())
		self.popup.showMessage('<br>'.join(lines), timeout=timeout)

		left_pos = (self.view2().width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, 1))
		return self.popup