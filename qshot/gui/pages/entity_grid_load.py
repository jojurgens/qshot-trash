import time, warnings
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot.loggers import get_logname, register_logger
import qshot.loggers as loggers
import qshot.config as CONFIG
import qshot.reader2 as read
import qshot.qgrid.controller
from qshot.gui.splashscreen import SPLASH
import entity_grid_inject

_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False
PRINT_TIMING_OH_YEAH = LOAD_LOGGING

class GridLoader(object):
	_log = loggers.register_logger(_LOGNAME+'.GridLoader')
	__debug = _log.debug
	__info = _log.info
	__critical = _log.critical
	__signal = _log.debug
	__error = _log.error
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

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
	         LOAD_ID = None,
	         limit = CONFIG.TASK_TOTAL,
	         loadObject=None,
	         **swallow):
		self._loadlog("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		#print("#45454 %s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'Grid.load >'
		if load_secret:
			load_secret # 3.0 only
		if loadObject:
			loadObject # 3.0 only
		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loading data', True)
		self.LOAD_ID = LOAD_ID or time.time() # eh...

		if filters in (None, qshot.NO_VALUE, qshot.NULL):
			filters = {}
			if self.DADDY.isSubTab() and self.DADDY.page_type=='Take':
				# Grid reload BUG: `_current_filters` may not be set on page if it's a subtab.
				# It is also set on GridLoader. This caused Take subtab to load ALL takes ever created!
				warnings.warn('Take subtab filter hack')
				filters = self._current_filters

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
			self._loadlog('filters havent changed- abort load')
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

		self._beforeLoad(clear=clear,
		                  maintain_selection=maintain_selection,
		                  clear_subtabs=clear_subtabs,
		                  select_rows=select_rows)

		if CONFIG.debug['print_query_timing']:
			print ('-'*80) + '# 8787'
			CONFIG.debug['load_time_total'] = time.time()

		if filters in (None, qshot.NO_VALUE, qshot.NULL):
			warnings.warn('load: filters=qshot.NO_VALUE')
			raise qshot.FilterError('load: filters=qshot.NO_VALUE')
			return

		if self.pageType in ('Asset', 'Shot'): # , 'Sequence'
			if not filters\
			   or (sorted(filters.keys()) == ['text_search', 'uid'] and not filters['text_search'])\
			   or filters.keys() == ['uid']:
				self.CONTROLLER.clear()
				return

			self._loadProgressively(self.pageType, filters,
			                         emit_selection_changed=emit_selection_changed)

		else:
			tm = time.time()
			if self.pageType == 'Sequence':
				seq_has_tasks = self.APP.dbconfig.get_projects_with('sequence_has_tasks', True)
				seq_has_tasks.append('solan3') # fuck you
				seq_has_tasks.append('olsenbanden_2017') # fuck you
				seq_has_tasks.append('kutoppen') # fuck you
				seq_has_tasks.append('sabeltann') # fuck you
				if self.projectname in seq_has_tasks: # dbconfig
					# bug 8986: Sequence task query is very slow if the sequences have no tasks! 2014-05-02
					entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
				else:
					entity_list2 = self.GET_FUCKSHIT(filters)

##			elif self.pageType == 'Asset':
##				entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])

			else:
				entity_list2 = self.GET_FUCKSHIT(filters, limit=limit)#, 'versions'

			if entity_list2 == 'FUCK OFF': # take hack
				warnings.warn("breakpoint 2015-07-06 - entity_list2 == 'FUCK OFF'")
				return

			tm, xx = self._print_timing('Grid.load: fetched %i %ss'
			                            % (len(entity_list2), self.pageType.lower()), tm)

			# Load search results in grid
			self._afterLoad(entity_list2,
			                caller='Grid.load',
			                emit_selection_changed=emit_selection_changed)
			self._print_timing('Grid.load: loaded %i %ss'
			                       % (len(entity_list2), self.pageType.lower()), tm)


	def _loadProgressively(self, entity_type, filters, emit_selection_changed=False):
		self.__debug("LOAD PROGRESSIVE")
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0
		tiime = {'assets':0}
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

		# 3.0
		"""
		#-----------------------------------------------------------------------

		# INSTA-LOAD VERSIONS
		# InstaLoad versions number of entities are less than whatever (default 100).
		# If it's more, we'll load the main entity data into the
		# grid first
		if self._instaLoadVersions(entity_type, entity_list):
			self._loadProgressively__versions(entity_list, inject=False, TITS=TITS)
			TITS.tm = time.time()

		#-----------------------------------------------------------------------
		"""

		if self._instaLoadTasks() is True: # end 2.3 > 2.4
			# Tasks are USUALLY loaded after main entity data, but if user is
			# sorting or grouping by a task column, we need it right away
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
			self.__debug('No result - clear grid')
			self.DADDY.clear()
			return

		tm_afterLoad = time.time()
		self._afterLoad(entity_list, caller='Grid._loadProgressively',
		                     emit_selection_changed=emit_selection_changed)

		if LOAD_LOGGING:
			tm, time_build, message = self._print_timing2(
			    'build %i rows' % len(entity_list), tm, time_build=time_build)
			self.__info(message)
			tm_afterLoad = time.time()-tm_afterLoad

		# Load tasks and versions AFTER loading shots (unless sorting or
		# grouping by a task column), to speed up the initial load.
		# This is real dirty and must be refactored
		if 1:#entity_list:
			if entity_type=='Shot': # and not self._instaLoadVersions
				# add versions
				time_load, time_build = self._loadProgressively__versions2(
				    entity_list, tm, time_load, time_build)

			if self._instaLoadTasks() not in (None, True):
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

				self.CONTROLLER.refreshGrouping()
				QtGui.QApplication.processEvents()

				if LOAD_LOGGING:
					tm, time_build, message = self._print_timing2(
					    'processEvents', tm, time_build=time_build)
					self.__info(message)

			if CONFIG.debug['reload_reader']:
				reload(read)#

		if CONFIG.debug['print_query_timing']:
			print ('-'*80) + '# 8788','\n'

		tm_shots_assets = time.time()
		if entity_type=='Shot' and self.projectname != 'knutsen': # 2.5
			assets = read.shot_fetch_assets(entity_list, self.inject_assets_callback)

		if entity_type=='Asset' \
		   and self.projectname in ('elias','solan','solan1','solan2','solan3',
		                            'knutsen','odd','sabeltann','hakkebakke','sabeltann'): # dbconfig
			assets = read.asset_fetch_shotcount(self.projectname, entity_list,
			                                self.inject_shot_count_callback)

		if LOAD_LOGGING:
			print '-'*80
			print 'loadProgressive   instaTasks', self._instaLoadTasks()
			print 'loadProgressive instaVersion', self._instaLoadVersions(entity_list)
			print 'loadProgressive         load', time_load
			print 'loadProgressive        build', time_build
			print 'loadProgressive    afterLoad', tm_afterLoad
			print 'loadProgressive assets/sots', time.time() - tm_shots_assets
			print 'loadProgressive   thumbnails', CONFIG.LOAD_SETTINGS['extract_thumbs']
			print 'loadProgressive '+entity_type+' TOTAL', time.time()-TM

	def _instaLoadTasks(self):
		"""
		Get tasks right away if sorting or grouping by tasks
		Tasks are USUALLY loaded after main entity data, but if user is
		sorting or grouping by a task column, we need it right away"""
		#grouping, sorting = self.parent.CONTROLLER.grouping(), "parent.CONTROLLER.sorting()"
		import qshot.configg.step_status_config as cnf
		if self.projectname in cnf.NO_TASKS:
			return None

		# grouping 2017
		grouping = self.DADDY.CONTROLLER.savedSettings.grouping()
		if grouping and any([x['column'].startswith('task') for x in grouping]):
			return True
		return False

	def  _instaLoadVersions(self, entity_list):
		FANCY_FASTLOAD_VERSIONS = 50
		if (self.pageType=='Shot' and FANCY_FASTLOAD_VERSIONS \
		    and len(entity_list) <= FANCY_FASTLOAD_VERSIONS):
			return True
		return False

	def _loadProgressively__versions2(self, entity_list, tm, time_load, time_build):
		selected_step_only = self.APP.global_config.playback.get(c.show_selected_step_only, False)
		versions = read.add_master_version_to_shot(entity_list, self.DADDY.step,
		                                           show_selected_step_only=selected_step_only)

		if LOAD_LOGGING:
			tm, time_load, message = self._print_timing2(
		        'fetch %i versions'  % len(versions), tm, time_load=time_load)
			self.__info(message)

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
		return time_load, time_build


	def inject_assets_callback(self, data):
		self._loadlog('')
		self.inject_column('assets', data)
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
					#puppets[sn][id] = sn in shortnames

		if self.projectname.startswith('solan'):
			for sn, values in puppets.items():
				self.inject_column(sn, values)
			self.inject_column('set', locations)
		else:
			self.inject_column('location', locations)

		self.CONTROLLER.refreshGrouping()
		self.CONTROLLER.signal_delayedLoad.emit('assets', data)

	def inject_shot_count_callback(self, data):
		for col, values in data.items():
			if col in self.CONTROLLER.COLUMNS.getColumnNames():
				self.inject_column(col, values)
		# eh...
		self.CONTROLLER.refreshGrouping()
		self.CONTROLLER.signal_delayedLoad.emit('shot_count', data)

	def GET_FUCKSHIT(self, filters, joinedload=None, limit=CONFIG.TASK_TOTAL, caller=''):
		import qshot.reader2
		projectname = self.projectname
		if projectname == 'Qvisten':
			projectname = 'Qvisten Assets'
		if self.pageType=='Take':
			import qshot.reader_compat as reader_compat
			reader_compat.load_takes(self, projectname, filters,
			                         step = self.__dict__.get('STEPSTEPSTEP'),
			                         load_id = self.LOAD_ID)
			return 'FUCK OFF'

		return qshot.reader2.GET_FUCKSHIT(self.pageType,
		                                  projectname,
		                                  filters,
		                                  joinedload,
		                                  step = self.__dict__.get('STEPSTEPSTEP'),
		                                  LOAD_ID = self.LOAD_ID,
		                                  limit = limit,
		                                  caller = caller)


	# Dont make new load_id when just reloading - ??? huh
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


	def _beforeLoad(self, clear=True, maintain_selection=False,
	                 select_rows=None, clear_subtabs=True):
		self.__debug('')
		if hasattr(self.DADDY, 'disable_toolbar'):
			self.DADDY.disable_toolbar()

		if select_rows:
			self._selected_rows = select_rows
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
		self._log.important('%s._afterLoad() - %s entities; called from %s' \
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
		                                    %(len(entitylist), self.pageType.lower()), tm)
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

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}