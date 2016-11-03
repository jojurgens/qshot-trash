import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.reader2 as read
import qshot.qgrid.controller
from qshot.gui.splashscreen import SPLASH
import entity_grid_inject
import entity_grid_load
import qshot.api.requests as requests
import qshot.application

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False


class Grid(entity_grid_inject.GridInject,
           entity_grid_load.GridLoader):
	__logname = 'qgui.entity_pages.Grid'
	__debug = register_logger(_LOGNAME+'.Grid').debug
	__info = register_logger(_LOGNAME+'.Grid').info
	__critical = register_logger(_LOGNAME+'.Grid').critical
	__signal = register_logger(_LOGNAME+'.Grid.signals').warn
	__error = register_logger(_LOGNAME+'.Grid').error

	def __init__(self,
		         DADDY = None,
	             page_type = '',
	             projectname = '',
	             name = '',
	             auto_load = False,
	             app_id = None,
	             parent_widget = None,
	             classes = None,
	             gridConfig = None,
	             MEGA = None
	             ):
		#del(fiskefett) #debug
		assert MEGA is not None
		self.APP = qshot._get_app_from_parent(DADDY)
		isinstance(self.APP, qshot.application.QshotApp)

		self.DADDY = DADDY
		self.gridConfig = gridConfig
		if auto_load:
			print 'auto load argument is deprecated' # breakpoint 2015-09-02
		#self.auto_load = auto_load
		self.page_type = page_type
		self.projectname = projectname
		self._name = name
		self._parent_widget = parent_widget
		self._classes = classes
		self._app_id = app_id
		self.ENTITY_LIST2 = []
		self.RECEIVED = []
		self._current_filters = qshot.NO_VALUE
		self._selected_rows = None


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
			app_id = self._app_id,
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
			    lambda *x: self.reload(limit=0))

	def __load(): pass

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
	         LOAD_ID = None,
	         limit = CONFIG.TASK_TOTAL):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		#print("#45454 %s.load() - caller: %s" % (self.__class__.__name__, caller))
		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loading data', True)
		self.LOAD_ID = LOAD_ID or time.time() # eh...

		if filters in (None, qshot.NO_VALUE):
			filters = {}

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
			self.__debug('filters havent changed- abort load')
			print ('filters havent changed- abort load')
			return
		else:
			self._current_filters = filters

		# why the hell did this suddenly happen 2016-01-13
		if isinstance(filters, dict):
			filters.pop('uid', None)
		if filters  and filters == {'custom_search_filter': False, 'text_search': u''}:
			self.DADDY.clear()
			return

		self._before_load(clear=clear,
		                  maintain_selection=maintain_selection,
		                  clear_subtabs=clear_subtabs,
		                  new_rows=select_rows)
		self.current_load_id = time.time()

		if CONFIG.debug['print_query_timing']:
			print ('-'*80) + '# 8787'
			CONFIG.debug['load_time_total'] = time.time()

		if self.page_type == 'Shot':
			if not filters\
			   or (sorted(filters.keys()) == ['text_search', 'uid'] and not filters['text_search'])\
			   or filters.keys() == ['uid']:
				#self.CONTROLLER.clear()
				return
			self._loadProgressively(self.page_type, filters,
			                         emit_selection_changed=emit_selection_changed)
		elif self.page_type == 'Asset':
			self._loadProgressively(self.page_type, filters,
			                         emit_selection_changed=emit_selection_changed)

		else:
			tm = time.time()
			if self.page_type == 'Sequence':
				seq_has_tasks = self.APP.dbconfig.get_projects_with('sequence_has_tasks', True)
				if self.projectname in seq_has_tasks: # dbconfig
					# bug 8986: Sequence task query is very slow if the sequences have no tasks! 2014-05-02
					entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
				else:
					entity_list2 = self.GET_FUCKSHIT(filters)

##			elif self.page_type == 'Asset':
##				entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])

			else:
				entity_list2 = self.GET_FUCKSHIT(filters, limit=limit)#, 'versions'
			if entity_list2 == 'FUCK OFF':
				return

			tm, xx = self._print_timing('Grid.load: fetched %i %ss'
			                            % (len(entity_list2), self.page_type.lower()), tm)

			# Load search results in grid
			self._afterLoad(entity_list2,
			                     caller='Grid.load',
		                         emit_selection_changed=emit_selection_changed)
			self._print_timing('Grid.load: loaded %i %ss'
			                       % (len(entity_list2), self.page_type.lower()), tm)


	def _loadProgressively(self, entity_type, filters, emit_selection_changed=False):
		self.__debug("LOAD PROGRESSIVE")
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0
		tm = TM = time.time()
		time_load = 0
		time_build = 0
		shot = 1
		try:
			seqs = ','.join([x['code'] for x in filters.get('sequences',[])])
			caller = 'loadprog %s %s' % (entity_type, seqs)
		except:
			caller = 'loadprog %s ' % entity_type

		entity_list = self.GET_FUCKSHIT(filters, joinedload=qshot.NO_VALUE_WHY,
		                                caller=caller)
		entity_dict = dict((e['code'],e) for e in entity_list) # debug
		if LOAD_LOGGING:
			tm, time_load, message = self._print_timing2(
			    'fetched %i {0}s'.format(entity_type.lower())
			    % len(entity_list), tm, time_load=time_load)
			self.__info(message)

		# Tasks are USUALLY loaded after main entity data, but if user is
		# sorting or grouping by a task column, we need it right away
		def instaLoadTasks():
			import qshot.configg.step_status_config as cnf
			if self.projectname in cnf.NO_TASKS:
				return None
			grouping, sorting = self.CONTROLLER.grouping(), "self.CONTROLLER.sorting()"
			if grouping and any([c.startswith('task') for c in grouping['columns']]):
				return True
			return False

		if instaLoadTasks() is True: # end 2.3 > 2.4
			msg = ('fetch tasks right away; sorting by '+\
			       self.model().modelSortConfig['name'].split(':')[-1])
			self.__debug(msg)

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

		if not entity_list:
			print '386734 No result - clear grid'
			self.DADDY.clear()
			return

		self._afterLoad(entity_list, caller='Grid._loadProgressively',
		                     emit_selection_changed=emit_selection_changed)

		if LOAD_LOGGING:
			tm, time_build, message = self._print_timing2(
			    'build %i rows' % len(entity_list), tm, time_build=time_build)
			self.__info(message)
##		if len(skrekk)==1:
##			skrekk ## tm, time_build = skrekk

		# Load tasks and versions AFTER loading shots (unless sorting or
		# grouping by a task column), to speed up the initial load.
		# This is real dirty and must be refactored
		if entity_list:
			if entity_type=='Shot':
				# add versions
				versions = read.add_master_version_to_shot(entity_list, self.DADDY.step)

				if LOAD_LOGGING:
					tm, time_load, message = self._print_timing2(
					    'fetch %i versions'  % len(versions), tm, time_load=time_load)
					self.__info(message)

				if self.projectname=='knutsen'\
				  and all([x is None for x in versions.values()]):
					versions # bug 387

				self.inject_column('version_latest', versions)

				thumbnails = []
				for shot_id, v in versions.items():
					if v and v['_thumbnail']:
						thumbnails.append([shot_id, 'thumbnail', v['_thumbnail']])

				self.inject2(thumbnails)
				QtGui.QApplication.processEvents()
				if LOAD_LOGGING:
					tm, time_build, message = self._print_timing2(
					    'inject %i versions'  % len(versions), tm, time_build=time_build)
					self.__info(message)

			if instaLoadTasks() not in (None, True):
				tm = time.time()
				tasks = read._fetch_linked_tasks(entity_type, entity_list[:])

				tm, time_load = self._print_timing('fetch %i tasks'
			                        % len(tasks), tm, time_load=time_load)

				# inject tasks
				self.inject_column('tasks', tasks)
				if LOAD_LOGGING:
					tm, time_build, message = self._print_timing2(
					    'inject %i tasks' % len(tasks), tm, time_build=time_build)
					self.__info(message)

				QtGui.QApplication.processEvents()

				if LOAD_LOGGING:
					tm, time_build, message = self._print_timing2(
					    'processEvents', tm, time_build=time_build)
					self.__info(message)

			if CONFIG.debug['reload_reader']:
				reload(read)#

			if LOAD_LOGGING:
				print '      load', time_load
				print '     build', time_build
				print 'thumbnails', CONFIG.LOAD_SETTINGS['extract_thumbs']
				print entity_type+' TOTAL', time.time()-TM

		if CONFIG.debug['print_query_timing']:
			print ('-'*80) + '# 8788','\n'

		if entity_type=='Shot' and self.projectname != 'knutsen': # 2.5
			def inject_assets_callback(data):
				self.inject_column('assets', data)
				locations = {}
				puppets = dict((x,{}) for x in ('So','SoSu','Lu','LuSu','Re',
				                                'Vi','ViSu','Wid','Plo','Em'))
				for id, shotassets in data.items():
					sets = [x for x in shotassets if x['type'].lower()=='set']
					shortnames = [x['shortname'] for x in shotassets if x['shortname']]
					if sets:
						locations[id] = sets[0]['code']
					#else:
					#	location['id'] =
					#dict((x['id'], x['code']) for x in data if x['type']=='set')
					if self.projectname=='solan3':
						for sn in ('So','SoSu','Lu','LuSu','Re','Vi','ViSu','Wid','Plo','Em'):
							puppets[sn][id] = sn if sn in shortnames else ''
							#puppets[sn][id] = sn in shortnames

				if self.projectname=='solan3':
					for sn, values in puppets.items():
						self.inject_column(sn, values)

				self.inject_column('set', locations)

				self.CONTROLLER.signal_delayedLoad.emit('assets', data)
			assets = read.shot_fetch_assets(entity_list, inject_assets_callback)

		if entity_type=='Asset' and self.projectname in ('solan2', 'solan3', 'hakkebakke', 'odd'): # 2.5
			def inject_shot_count_callback(data):
				for col, values in data.items():
					if col in self.CONTROLLER.COLUMNS.getColumnNames():
						self.inject_column(col, values)
				self.CONTROLLER.signal_delayedLoad.emit('shot_count', data)
			assets = read.asset_fetch_shotcount(entity_list, inject_shot_count_callback)

		"""
		SELECT id, CODE, TYPE
		FROM Asset, x_Shot_Asset
		WHERE x_Shot_Asset.Shot_id IN (21995, 22080) AND Asset.id = x_Shot_Asset.Asset_id"""



	def GET_FUCKSHIT(self, filters, joinedload=None, limit=CONFIG.TASK_TOTAL, caller=''):
		import qshot.reader2
		projectname = self.projectname
		if projectname == 'Qvisten':
			projectname = 'Qvisten Assets'
		#if projectname == 'Qvisten':
		#	projectname = 'All'
		if self.page_type=='Take':
			import qshot.scratch as scratch
			if CONFIG.debug['reload_take_find']:
				reload(scratch)#
			scratch.load_takes(self, projectname, filters,
		                       step = self.__dict__.get('STEPSTEPSTEP'),
		                       load_id = self.LOAD_ID)
			return 'FUCK OFF'

		return qshot.reader2.GET_FUCKSHIT(self.page_type,
		                                  projectname,
		                                  filters,
		                                  joinedload,
		                                  step = self.__dict__.get('STEPSTEPSTEP'),
		                                  LOAD_ID = self.LOAD_ID,
		                                  limit = limit,
		                                  caller = caller)


	"""Dont make new load_id when just reloading""" # ???
	def reload(self, caller='',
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
		self.__debug('')
		if busyCursor:
			self.view2().setCursor(Qt.BusyCursor)
		caller = ('reload', 'reload called by '+caller)[caller!='']

		filters = filters or self._current_filters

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

		self.load(filters, caller=caller, force=True, clear=clear,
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
						          for x in self.view2().getSelected()\
						          if not x.treeItemx.isGroupingRow]
		else:
			self._selected_rows = []

		if clear:
			# clear grids. If loading incrementallly in the future, this may not
			# be desired
			self.DADDY.clear()
			if CONFIG.process_events:
				self.__error('EntityPage.clear > processEvents start')
				QtGui.QApplication.processEvents() #
				self.__error('EntityPage.clear > processEvents done')
			self.view2().setCursor(Qt.ArrowCursor)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			self.DADDY.clear_subtabs()


	def _afterLoad(self, entitylist=None, inject=False, LOAD_ID=None,
	                    emit_selection_changed=False, caller='?'):
		self.__critical('%s._afterLoad() - %s entities; called from %s' \
				        % (self.__class__.__name__, len(entitylist), caller))
		self.view2().setEnabled(True)

		# debugarooni
		if 'NoteWidget' in str(self.DADDY): # you dirty monkey # check 2.4
			if not entitylist:
				self.CONTROLLER.clear()
		else:
			try:
				if self.ENTITY_LIST2 is not self.DADDY.ENTITY_LIST2:
					print 'grid.ENTITY_LIST2 not same as page.ENTITY_LIST2'
				if self.ENTITY_LIST2 is not self.DADDY.ENTITY_LIST2:
					print 'grid.ENTITY_LIST2 not same as page.ENTITY_LIST2'
			except Exception as err:
				print 'The debug has a bug'
				print repr(err)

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
					# and OF COURSE this had a bug that brought down the house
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
					# 2016 this so goddamn buggy. poor coding from 2014
					# self.DADDY.ENTITY_LIST2 is property method
					self.ENTITY_LIST2 = self.CONTROLLER.DATA.sourceData
				return


		tm = time.time()
		if inject and self.ENTITY_LIST2:
			self.ENTITY_LIST2.extend(entitylist)
		else:
			self.ENTITY_LIST2 = entitylist
		tm, xx, message = self._print_timing2('1 - Grid._afterLoad - update entity_list', tm)
		self.__info(message)

		# ======================================================================
		# UPDATE VIEW data

		self.__debug('Grid._afterLoad > CONTROLLER.updateView')
		self.CONTROLLER.updateView(entitylist,
				                   emit_layout_changed = True,
				                   inject = inject)
		self.__debug('Grid._afterLoad > CONTROLLER.updateView DONE')

##		if self.ENTITY_LIST2 is not self.CONTROLLER.sourceData():
##			print 'WARNING 9856: Controller data mismatch'

##		tm, xx = self._print_timing('2 - Grid._afterLoad - called controller.updateView', tm)

		# ======================================================================

##		# this doesnt work on Page, UserPage
##		if hasattr(self.DADDY, 'widget'):
##			self.DADDY.widget.signal_data_loaded.emit(self.ENTITY_LIST2)
####		#tm, xx = self._print_timing('3 - Grid._afterLoad - called controller.updateView', tm)


		if self._selected_rows:
			self.__debug('Grid._afterLoad > CONTROLLER.updateView DONE')
			self.select_rows_by_id(self._selected_rows,
			                       emit_selection_changed=emit_selection_changed)
			tm,xx,message = self._print_timing2('4 - Grid._afterLoad - select_rows_by_id', tm)

		self.view2().setCursor(Qt.ArrowCursor)

		self.__debug('Grid._afterLoad > processEvents start')
		QtGui.QApplication.processEvents()
		self.__debug('Grid._afterLoad > processEvents done')

		tm,xx,message = self._print_timing2('5 - Grid._afterLoad - LOADED %s %s'\
		                                    %(len(entitylist), self.page_type.lower()), tm)
		self.__info(message)

		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loaded data', True)
		#self.CONTROLLER.signal_dataLoaded.emit(entitylist)



	def _print_timing(self, text, tm, bugfix='', time_build=None, time_load=None):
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
		if CONFIG.debug['print_query_timing']:
			print '%s / %s - %s' % (timed1, timed2, text)

		if time_build:
			return time.time(), time_build
		elif time_load:
			return time.time(), time_load
		else:
			return time.time(), 0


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
		message = '%s / %s - %s' % (timed1, timed2, text)
		if CONFIG.debug['print_query_timing']:
			print message

		if time_build:
			return time.time(), time_build, message
		elif time_load:
			return time.time(), time_load, message
		else:
			return time.time(), 0, message


	def __save(): pass

	def _on_data_edited(self, column, rowdata, value, bugfixwhore=None,
	                    MULTI_SAVE=False, highlight=False):
		def _stupid_hack():
			# Stupid hack for handling cases where the same signal is emitted twice
			# Not sure if this is still needed
			if bugfixwhore is not None:
				bugfixwhore
			if bugfixwhore and bugfixwhore in self.RECEIVED:
				# are we still using bugfixwhore?
				self.__signal('already received, abort')
				self.RECEIVED.append(bugfixwhore)
				# breakpoint!
				return
			self.RECEIVED.append(bugfixwhore)
		_stupid_hack()
		# ----------------------------------------------------------------------
		column_code = column['code']

		# ASSET VALIDATE HACK
		if self.page_type=='Asset' and column_code == 'code':
			if value == rowdata[column_code]:
				# This method is called when user leaves the asset name column,
				# even without changing it. Avoid showing annoying rename warning
				# when user hasn't actually done anything
				return
##			else:
##				raise RuntimeError('nothing has changed: %s=%s' % (column['code'], value))

			if not self.APP.validate(self.page_type, column_code, rowdata, value):
				# Just reload whole grid, so updated value is removed.
				# Of course this should be done in a better way
				self.reload()
				return

		self.APP.setBusyCursor(2000)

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

		if not MULTI_SAVE:
			rowdata = [rowdata]
		self.__debug('call requests.set_value)')
		changed_records = self.APP.set_value(rowdata[0]['entity_type'],
	                                         [d['id'] for d in rowdata],
	                                         column['code'],
	                                         value)

		if CONFIG.INJECT:
			self._after_data_changed(column['code'], value, changed_records,
			                         highlight=highlight)
		else:
			self.reload('_on_data_edited')

		self.APP.setArrowCursor()



	def _after_data_changed(self, colname, value, changed_records, highlight=False):
		'''Called by _on_data_edited, set_task_value,
		set_task_comment_status, set_task_artist - after an edit has been
		saved to the database'''
		if changed_records:
			self.__debug('update data after database commit: %s.%s = %s' % (changed_records[0], colname, value))
		else:
			self.__debug('No changes saved: %s = %s' % (colname, value))

		#import qshot.gui.pages.entity_page_scratch as entity_page_scratch

		for record in changed_records:
			self.inject_update_records(colname, changed_records, highlight=highlight)
		self._emit_layoutChanged()

	def __qgrid(): pass

	def _emit_layoutChanged(self):
		self.__debug('')
		self.model().layoutChanged.emit()

	def views(self): return self.CONTROLLER.views
	def view(self):
		#print 'DEPRECATED: Grid.view()'
		return self.CONTROLLER.VIEW
	def data(self): return self.CONTROLLER.DATA
	def model(self): return self.CONTROLLER.MODEL
	def columns(self): return self.CONTROLLER.COLUMNS

	def view2(self):
		return self.CONTROLLER.views.currentView

	def select_rows_by_id(self, ids, emit_selection_changed=False):
		self.CONTROLLER.viewManager.selectRowsById(ids, emit_selection_changed)


	def __misc(): pass

	def show_info_popup(self, lines, timeout=2000, closable=False):
		self.__debug('')
		from qshot.qt.gpl.message import PopupMessageWidget
		import qshot.ui.icons_gui.gui_qrc

		parent = self.DADDY
		if isinstance(lines, basestring):
			lines = [lines]

		if not hasattr(self, 'popup') or self.popup is None:
			self.popup = PopupMessageWidget(self.view2())

		if closable:
			timeout = None
			message = lines[0] + (' <img src=":/icons/transparent.png"> '
			                      '<a href="Undo">Undo</a> <img src=":/icons/transparent.png"> '
			                      '<a href="X"><img src=":/icons/close.png"></a>')
			if len(lines)>1:
				message += '<br>' + '<br>'.join(lines)
		else:
			message = '<br>'.join(lines)
		self.popup.showMessage(message, timeout=timeout)

		left_pos = (self.view2().width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, 1))
		return self.popup

	def _debug_info(self):
		errlog = {'ERRLOG:current_filters': self._current_filters,
		          'ERRLOG:entitylist': [x.get('ID') for x in self.ENTITY_LIST2],
		          'ERRLOG:selected': [x.treeItemx.get('id')['value']\
		                              for x in self.view2().getSelected()\
		                              if not x.treeItemx.isGroupingRow],
		          'ERRLOG:daddy': self.DADDY._debug_info(detailed=False),
		          'ERRLOG:view': self.view2()}
		return errlog