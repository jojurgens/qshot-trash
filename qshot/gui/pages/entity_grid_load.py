import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot._config as CONFIG
import qshot.reader2 as read
import qshot.reader_new as read3
from qshot.gui.splashscreen import SPLASH

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
LOAD_LOGGING = False


def listlength(data):
	if isinstance(data, list):
		return len(data)
	else:
		return len(data.raw) # query iter


class GridLoader(object):
	__debug = loggers.register_logger(_LOGNAME+'.LoadGrid').debug
	__info = loggers.register_logger(_LOGNAME+'.LoadGrid').info
	__critical = loggers.register_logger(_LOGNAME+'.LoadGrid').critical
	__signal = loggers.register_logger(_LOGNAME+'.LoadGrid.signals').warn
	__error = loggers.register_logger(_LOGNAME+'.LoadGrid').error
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
	         SECRET_ARGUMENT = '',
	         MEGALOAD = None,
	         limit = None,
	         loadObject=None):
		self._loadlog("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		#print("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		caller += 'Grid.load > '
		if not SECRET_ARGUMENT:
			SECRET_ARGUMENT

		if SPLASH.VISIBLE:
			SPLASH.showMessage('Loading data', True)

##		if parent.auto_load and not filters:
##			# hack to ensure that this is only touched once, even if the changed
##			# signals are fired multiple times
##			#if parent._current _filters == qshot.NO_VALUE:
##			#	return
##			parent._current _filters = qshot.NO_VALUE
##
##			# We need to reset this after a short while. Otherwise, if load fails
##			# for some reason, _current _filters will remain qshot.NO_VALUE and no more loading
##			# will happen
##			QtCore.QTimer.singleShot(1000,
##			                    lambda: setattr(parent, '_current _filters', None))

		if filters == self._current_filters and not force:
			# todo: make sure we're passing `force` when doing reload from gui
			self._loadlog('filters havent changed- abort load')
			return # breakpoint 2015-05-31
		else:
			self._current_filters = filters

		self._beforeLoad(clear=clear,
		                  maintain_selection=maintain_selection,
		                  clear_subtabs=clear_subtabs,
		                  new_rows=select_rows)
		#self.current_load_id = time.time()

		if CONFIG.debug['print_query_timing']:
			print ('-'*80) + '# 8787'
			CONFIG.debug['load_time_total'] = time.time()

		if self.pageType in ('Asset', 'Shot'):
			if filters != qshot.NO_VALUE\
			   and (sorted(filters.keys()) == ['text_search', 'uid'] \
			        and not filters['text_search']\
			   or filters.keys() == ['uid']):
				#parent.CONTROLLER.clear()
				return
			self._loadProgressively(self.pageType, filters,
			                         emit_selection_changed=emit_selection_changed,
			                         caller=caller)
##		elif self.pageType == 'Asset': # removed in 2.4
##			self._loadProgressively(self.pageType, filters,
##			                         emit_selection_changed=emit_selection_changed)

		else:
			tm = time.time()
			if self.pageType == 'Sequence':
				if self.projectname in ('big_buck_bunny', 'elkjop_2010_jul',
				                        'knutsen',  'solan2',
				                        'solan2_animatic3', 'kutoppen', 'pelle2',
				                        'pelle2_animatic1', 'slipphaminn'):
					# big bug: This query is goddamn slow if the sequences have no tasks! 2014-05-02
					entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
				else:
					entity_list2 = self.GET_FUCKSHIT(filters)

##			elif self.pageType == 'Asset':
##				entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])

			else:
				entity_list2 = self.GET_FUCKSHIT(filters, limit=limit)#, 'versions'
			if entity_list2 == 'FUCK OFF':
				return
			if loadObject:
				loadObject.grid_got_thing('gridLoader.load',
				                          gridLoader=self, entity_list2=entity_list2)

			tm, xx, msg = self._printTiming('Grid.load: fetched %i %ss'
			            % (listlength(entity_list2), self.pageType.lower()), tm)
			self._loadlog(msg)

			# Load search results in grid
			self._afterLoad(entity_list2,
			                     caller='Grid.load',
			                     emit_selection_changed=emit_selection_changed)

			tm, xx, msg = self._printTiming('Grid.load: loaded %i %ss'
			            % (listlength(entity_list2), self.pageType.lower()), tm)
			self._loadlog(msg)


	def _loadProgressively(self, entity_type, filters, emit_selection_changed=False,
	                        caller=''):
		self.__debug("LOAD PROGRESSIVE")
		parent = self.parent
##		print '\n','*'*80
##		print '_loadProgressively', entity_type
		INSTALOAD_VERSIONS = False
		INSTALOAD_TASKS = False

		# delay extracting thumbs if more thumbs than given value (?)
		CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0

		tm = TM = time.time()
		time_load = 0
		time_build = 0
		shot = 1
		caller += 'Grid._loadProgressively > '
		try:
			reader_call_balooba = 'loadprog %s %s' % (entity_type,
			                                  ','.join([x['code'] for x in filters['sequences']]))
		except:
			reader_call_balooba = 'loadprog %s ' % entity_type
		entity_list = self.GET_FUCKSHIT(filters,
		                                joinedload=qshot.NO_VALUE_WHY,
		                                caller=caller,
										reader_call_balooba=reader_call_balooba)

		tm, time_load, message = self._printTiming(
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
			self._loadProgressively__versions(entity_list, False)
			tm = time.time()

		#-----------------------------------------------------------------------

		if self._instaLoadTasks():
			self.__debug('fetch tasks right away; sorting by '+\
		                  self.parent.model().modelSortConfig['name'].split(':')[-1])
			tasks = read._fetch_linked_tasks(entity_type, entity_list[:])
			for e in entity_list:
				e['tasks'] =  tasks.get(e['id'])
				if LOAD_LOGGING:
					tm, time_load, message = self._printTiming(
					    'fetched %i tasks' % len(tasks), tm, time_load=time_load)
		else:
			for e in entity_list:
				if 'tasks' not in e:
					e['tasks'] =  'deferred_load'

		#-----------------------------------------------------------------------
		# main data loaded - fill grid

		self._afterLoad(entity_list, caller='Grid._loadProgressively',
		                     emit_selection_changed=emit_selection_changed)

		tm, time_build, message = self._printTiming('build %i rows'
		                    % self.length(entity_list), tm, time_build=time_build)
		self._loadlog(message)

		#-----------------------------------------------------------------------
		# load versions/tasks

		# Do it AFTER loading shots (unless sorting or grouping by a task column),
		# to speed up the initial load. This is real dirty and must be refactored
		if entity_list: # redundant
			if entity_type=='Shot' and not INSTALOAD_VERSIONS:
				self._loadProgressively__versions(entity_list, True)
				tm = time.time()

			#if not INSTALOAD_TASKS:

			if not self._instaLoadTasks():
				tm = time.time()
				tasks = read._fetch_linked_tasks(entity_type, entity_list[:],
				                                 caller='Grid._loadProgressively')

				tm, time_load, msg = self._printTiming('fetch %i tasks'
				                                         % len(tasks), tm, time_load=time_load)

				# inject tasks
				parent.inject_column('tasks', tasks)

				tm, time_build, message = self._printTiming(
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
				return any([c.startswith('task') for c in grouping['columns']])
		return False

	def _loadProgressively__versions(self, entity_list, inject):
		parent = self.parent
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
##			tm, time_load, message = self._printTiming(
##		        'fetch %i versions'  % len(versions), tm, time_load=time_load)
##			parent.__info(message)

		if self.projectname=='knutsen'\
		   and all([x is None for x in versions.values()]):
			versions # bug 387

		if inject:
			thumbnails = []
			for shot_id, v in versions.items():
				if v and v['_thumbnail']:
					thumbnails.append([shot_id, 'thumbnail', v['_thumbnail']])
			parent.inject2(thumbnails)
##			# processEvents doesnt seem to make any difference on thumbnails showing up
##			tm = time.time()
##			QtGui.QApplication.processEvents()
##			print 'thumbnails processEvents', round(time.time()-tm, 3)
			parent.inject_column('version_latest', versions)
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
##			tm, time_build, message = self._printTiming(
##		        'inject %i versions'  % len(versions), tm, time_build=time_build)
##			self.__info(message)
##		return time_load


	def GET_FUCKSHIT(self, filters, limit=CONFIG.TASK_TOTAL,
	                 caller='', reader_call_balooba='', loadObject=None):
		"""margle!-banana-2003-@(!"""
		self._loadlog('')
		parent = self.parent
		import qshot.reader2

		if self.pageType=='Take':
			# totally lame, but load_takes() needs `self`, fix later
			import qshot.scratch as scratch
			if CONFIG.debug['reload_take_find']:
				reload(scratch)#
			scratch.load_takes(self, self.projectname, filters,
			                   step = parent.__dict__.get('STEPSTEPSTEP'),
			                   load_id = self.LOAD_ID)
			return 'FUCK OFF'

		return qshot.reader2.GET_FUCKSHIT(self.pageType,
		                                  self.projectname,
		                                  filters,
		                                  joinedload,
		                                  step = parent.__dict__.get('STEPSTEPSTEP'),
		                                  #LOAD_ID = self.LOAD_ID,
		                                  limit = limit,
		                                  caller=caller,
		                                  reader_call_balooba=reader_call_balooba,
		                                  loadObject=None)


	"""Dont make new load_id when just reloading""" # ???
	def reload(self, caller='',
	           clear = False,
	           filters = None,
	           force_load = None, # decrepating
	           include_ids = None,
	           select_rows = None,
	           busyCursor = True,
	           emit_selection_changed = False,
	           SECRET_ARGUMENT = '',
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
		parent = self.parent
		if not SECRET_ARGUMENT:
			SECRET_ARGUMENT
		if busyCursor:
			parent.view2().setCursor(Qt.BusyCursor)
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
		          SECRET_ARGUMENT = SECRET_ARGUMENT,
		          emit_selection_changed=emit_selection_changed, limit=limit)
		if busyCursor:
			parent.view2().setCursor(Qt.ArrowCursor)


	def _beforeLoad(self, clear=True, maintain_selection=False,
	                 new_rows=None, clear_subtabs=True):
		self.__debug('')
		parent = self.parent
		if hasattr(self.DADDY, 'disable_toolbar'):
			self.DADDY.disable_toolbar()

		if new_rows:
			parent._selected_rows = new_rows
		elif maintain_selection:
			parent._selected_rows = [x.treeItemx.get('id')['value']\
			                       for x in parent.view().getSelected()\
			                       if not x.treeItemx.isGroupingRow]
		else:
			parent._selected_rows = []

		if clear:
			# clear grids. If loading incrementallly in the future, this may not
			# be desired
			self.DADDY.clear()
			parent.view2().setCursor(Qt.ArrowCursor)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			self.DADDY.clear_subtabs()


	def _afterLoad(self, entitylist=None, inject=False, LOAD_ID=None,
	               emit_selection_changed=False, caller='?'):
		message =  ('%s._afterLoad() - %s entities; called from %s' \
		            % (self.__class__.__name__, listlength(entitylist), caller))
		self._loadlog2(message)
		parent = self.parent

		parent.view().setEnabled(True)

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
				id_grid = id(self.entityList)
				id_page = id(self.DADDY.ENTITY_LIST2)
				id_cont = id(parent.CONTROLLER.DATA.sourceData)

				parent.CONTROLLER.clear()

				del(self.entityList[:])
				id_grid2 = id(self.entityList)
				id_page2 = id(self.DADDY.ENTITY_LIST2)
				id_cont2 = id(parent.CONTROLLER.DATA.sourceData)
				if not (x is id_grid for x in [id_page,id_cont,id_grid2,id_page2,id_cont2]):
					print 'data mismatch after clear'
			else:
				parent.CONTROLLER.clear()
			return

		tm = time.time()
		if inject and self.entityList: # huh wtf, extend?
			self.entityList.extend(entitylist)
		else:
			self.parent.ENTITY_LIST2 = entitylist
		tm, xx, message = self._printTiming('Grid._afterLoad - update entity_list', tm)
		self._loadlog(message)

		# ======================================================================
		# UPDATE VIEW data

		self._loadlog('Grid._afterLoad > CONTROLLER.updateView')
		self.__debug2014__ID_DATA___afterLoad = id(entitylist)
		parent.CONTROLLER.updateView(entitylist,
		                           emit_layout_changed = True,
		                           inject = inject)
		self._loadlog('Grid._afterLoad > CONTROLLER.updateView DONE')

##		if self.entityList is not parent.CONTROLLER.sourceData():
##			print 'WARNING 9856: Controller data mismatch'

##		tm, xx = parent._print_timing('2 - Grid._afterLoad - called controller.updateView', tm)

		# ======================================================================

##		# this doesnt work on Page, UserPage
##		if hasattr(self.DADDY, 'widget'):
##			self.DADDY.widget.signal_data_loaded.emit(self.entityList)
####		#tm, xx = parent._print_timing('3 - Grid._afterLoad - called controller.updateView', tm)


		if parent._selected_rows and not inject:
			parent.select_rows_by_id(parent._selected_rows,
			                       emit_selection_changed=emit_selection_changed)
			tm,xx,message = self._printTiming('4 - Grid._afterLoad - select_rows_by_id', tm)
			self._loadlog(message)

		parent.view2().setCursor(Qt.ArrowCursor)

		#if PROCESS_EVENTS:
		self.__debug('Grid._afterLoad > processEvents start')
		tm = time.time()
		#print 'PROCESS EVENTS <start>',
		QtGui.QApplication.processEvents()
		#print '<end>'
		self.__debug('Grid._afterLoad > processEvents done')
		if CONFIG.FANCY_PRINT:
			print 'data_loaded processEvents', round(time.time()-tm, 3)

		tm,xx,message = self._printTiming('5 - Grid._afterLoad - LOADED %s %s'\
		                                    %(self.length(entitylist), self.pageType.lower()), tm)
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
		#self.__info('%s / %s - %s' % (timed1, timed2, text))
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


	def length(self, entity_list=None):
		entity_list = entity_list or self.ENTITY_LIST2
		if isinstance(entity_list, list):
			return len(entity_list)
		else:
			return len(entity_list._raw) # query iter


##	def iter(self, entity_list=None):
##		entity_list = entity_list or self.ENTITY_LIST2
##		if isinstance(entity_list, list):
##			return iter(entity_list)
##		else:
##			return iter(entity_list._raw) # query iter