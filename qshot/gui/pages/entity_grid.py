import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot.loggers import get_logname, register_logger
import qshot.config as CONFIG
import qshot.reader2 as read
import qshot.qgrid.controller
_LOGNAME = get_logname(__file__)



class Grid(object):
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
	             gridConfig = None
	             ):
		#del(fiskefett) #debug
		self.DADDY = DADDY
		self.gridConfig = gridConfig
		self.auto_load = auto_load
		self.page_type = page_type
		self.projectname = projectname
		self._name = name
		self._parent_widget = parent_widget
		self._classes = classes
		self._app_id = app_id
		self.ENTITY_LIST2 = None
		self.RECEIVED = []
		self._current_filters = -666
		self._selected_rows = None


	def add_view(self):
		self.__debug('')
		columnconfig_module = qshot._get_page_module(self.page_type,
				                                     self.projectname, 'columns')
		if 'jj' in __file__:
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

		self.CONTROLLER.signal_modelDataEdited.connect(self._on_data_edited)
		def modelSorted(*x):
			# not sure what this does
			try:
				self.DADDY.widget.model_sorted.emit(*x)
			except:
				pass
		self.CONTROLLER.signal_modelSorted.connect(modelSorted)


	def load(self, filters=None, clear=False, force=False, inject=None,
		     maintain_selection=True, clear_subtabs=True, _caller='',
	         select_rows=None, emit_selection_changed=False):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		print("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		ffilters = filters

		if self.auto_load and not filters:
			# hack to ensure that this is only touched once, even if the changed
			# signals are fired multiple times
			if self._current_filters == -1:
				return
			self._current_filters = -1

			# We need to reset this after a short while. Otherwise, if load fails
			# for some reason, _current_filters will remain -1 and no more loading
			# will happen
			QtCore.QTimer.singleShot(1000,
			                    lambda: setattr(self, '_current_filters', None))

		elif filters == self._current_filters and not force:
			self.__debug('filters havent changed- abort load')
			return

		else:
			self._current_filters = filters

		self._before_load(clear=clear,
		                  maintain_selection=maintain_selection,
		                  clear_subtabs=clear_subtabs,
		                  new_rows=select_rows)
		self.current_load_id = time.time()

		if filters==-1:
			filters = {}


		if CONFIG.debug['print_query_timing']:
			print ('-'*80) + '# 8787'
			CONFIG.debug['load_time_total'] = time.time()

		if self.page_type=='Shot':
			CONFIG.LOAD_SETTINGS['extract_thumbs'] = 0
			tm = TM = time.time()
			time_load = 0
			time_build = 0
			entity_list = self.GET_FUCKSHIT(filters, joinedload=-1)
			tm, time_load = self._print_timing('fetched %i tasks'
			                        % len(entity_list), tm, time_load=time_load)

			# Tasks are USUALLY loaded after main entity data, but if user is
			# sorting or grouping by a task column, we need it right away
			if self.model().modelSortConfig['name'].startswith('task'):
				self.__debug('fetch tasks right away; sorting by '+\
				              self.model().modelSortConfig['name'].split(':')[-1])
				tasks = read._fetch_linked_tasks('Shot', entity_list[:])
				for e in entity_list:
					e['tasks'] =  tasks.get(e['id'])
				tm, time_load = self._print_timing	('fetched %i tasks'
				                            % len(tasks), tm, time_load=time_load)

			if not entity_list:
				print '386734 No result - clear grid'
				self.DADDY.clear()
				return

			self._on_data_loaded(entity_list)
			skrekk = self._print_timing	('build %i rows'
			                        % len(entity_list), tm, time_build=time_build)
			if len(skrekk)==1:
				skrekk
			tm, time_build = skrekk

			# Load tasks and versions AFTER loading shots (unless sorting or
			# grouping by a task column), to speed up the initial load.
			# This is real dirty and must be refactored
			if entity_list:
				if not self.model().modelSortConfig['name'].startswith('task'):
					tm = time.time()
					tasks = read._fetch_linked_tasks('Shot', entity_list[:])

					tm, time_load = self._print_timing('fetch %i tasks'
					                    % len(tasks), tm, time_load=time_load)

					# inject tasks
					self.inject_column('tasks', tasks)
					QtGui.QApplication.processEvents()
					tm, time_build = self._print_timing	('inject %i tasks'
					                        % len(tasks), tm, time_build=time_build)

				if CONFIG.debug['reload_reader']: reload(read)

				versions = read._add_master_version_to_shot(entity_list, self.DADDY.step)
				tm, time_load = self._print_timing	('fetch %i versions'
				                        % len(versions), tm, time_load=time_load)

				self.inject_column('version_latest', versions)
				tm, time_build = self._print_timing	('inject %i versions'
				                        % len(versions), tm, time_build=time_build)

				print 'SHOT TOTAL', time.time()-TM
				print '      load', time_load
				print '     build', time_build
				print 'thumbnails', CONFIG.LOAD_SETTINGS['extract_thumbs']

			if CONFIG.debug['print_query_timing']:
				print ('-'*80) + '# 8788','\n'

		elif self.page_type == 'Sequence':
			if self.projectname in ('big_buck_bunny', 'elkjop_2010_jul', 'knutsen',
			                        'kutoppen', 'pelle2', 'pelle2_animatic1', 'slipphaminn'):
				# big bug: This query is goddamn slow if the sequences have no tasks! 2014-05-02
				entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
			else:
				entity_list2 = self.GET_FUCKSHIT(filters)

		elif self.page_type == 'Asset':

			entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
			self._on_data_loaded(entity_list2,
			                     emit_selection_changed=emit_selection_changed)

		elif self.page_type == 'Task':
			tm = time.time()
			entity_list2 = self.GET_FUCKSHIT(filters)#, 'versions'
			tm, xx = self._print_timing	('Grid.load: fetched %i tasks' % len(entity_list2), tm)
			self._on_data_loaded(entity_list2,
			                     emit_selection_changed=emit_selection_changed)
			self._print_timing	('Grid.load: loaded %i tasks' % len(entity_list2), tm)
		else:
			entity_list2 = self.GET_FUCKSHIT(filters)#, 'versions'
			self._on_data_loaded(entity_list2,
			                     emit_selection_changed=emit_selection_changed)

	def _print_timing(self, text, tm, bugfix='', time_build=None, time_load=None):
		if bugfix:
			bugfix
		time_passed = round(time.time()-tm,3)
		if time_build is not None:
			time_build += time_passed
		if time_load is not None:
			time_load += time_passed
		if CONFIG.debug['print_query_timing']:
			timed1 = '{0:>5}'.format(round(time.time()-tm,3))
			timed2 = '{0:>5}'.format(round(time.time() - CONFIG.debug['load_time_total'],3))
			print '%s / %s - %s' % (timed1, timed2, text)

		if time_build:
			return time.time(), time_build
		elif time_load:
			return time.time(), time_load
		else:
			return time.time(), 0


	def GET_FUCKSHIT(self, filters, joinedload=None):
		tm = time.time()
		if filters == -666:
			print 'Warning: load filters not set'
			filters = {}
		filters = filters or {}

		if self.page_type=='Shot':
			if CONFIG.debug['reload_reader']: reload(read)

			self.__debug(str(filters))
			result = read.find_shots(project = self.projectname,
						             joinedload = joinedload,
						             step = self.STEPSTEPSTEP,
						             **filters)

		elif self.page_type=='Version':
			if CONFIG.debug['reload_reader']: reload(read)

			self.__debug(str(filters))
			result = read.find_versions(project=self.projectname, **filters)

		elif self.page_type=='Project':
			import qshot.entities.project.find as f
			if CONFIG.debug['reload_reader']: reload(f)
			self.__debug(str(filters))
			result = f.find(filters)

		else:
# TASKS ------------------------------------------------------------
			if self.page_type=='Task':
				# NEW STYLE RAW QUERY:
				import qshot.reader2 as reader2

				if CONFIG.LOAD_SETTINGS['tasks']:
					#or (hasattr(self.DADDY.toolBar, 'new_load')
					#    and self.DADDY.toolBar.new_load.isChecked()):
					result = reader2.find_tasks_new(self, filters)
				else:
					result = reader2.find_tasks_old(self, filters)

			else:
# OTHERS ------------------------------------------------------------
				import qshot.sql._find.find_shots as OLD_FIND_SHOTS
				if CONFIG.debug['reload_reader']: reload(OLD_FIND_SHOTS)

				self.__debug(str(filters))
				if isinstance(filters, int):
					print 'WARNING: filtes in int'
					filters = {}
				queryset = OLD_FIND_SHOTS.QuerySet(self.page_type,
				                                   project = self.projectname,
				                                   joinedload = joinedload,
				                                   **filters)
				tm = time.time()
				db_entities = queryset.query.all()
				print 'DO OLD QUERY', round(time.time()-tm, 3)
##				try:
##					import qshot.sql.helpers as sqh
##					tm = time.time()
##					raw = sqh.execute(sqh.format_query(queryset.query))
##					print 'RAW QUERY  ', round(time.time()-tm, 3)
##				except:
##					pass
##
##				tm = time.time()
				db_entities = queryset.query.all()
##				print 'SQA QUERY  ', round(time.time()-tm, 3)
##				tm = time.time()
				result = [e.extract() for e in db_entities]
##				print 'SQA EXTRACT', round(time.time()-tm, 3)

				# temp hack here, haha
				for i, e in enumerate(result):
					for k, v in e.items():
						if 'path' in k and isinstance(v,basestring) and '\\' in v and not v.startswith('\\'):
							e[k] = v.replace('\\','/')
#limit returned result
##				import qshot.sql.helpers as sqh
##				sqh.print_query(queryset.query)
##
##				MAXIMUM = 500
##
##				count = queryset.query.count()
##				if count > MAXIMUM:
##					queryset.query = queryset.query.limit(MAXIMUM)
##
##				db_entities = queryset.query.all()
##
##				##		message = ('found %i entities in %s seconds' \
##				##			       % (len(db_entities), round(time.time()-tm, 3)))
##				##		__debug(message)
##
##				result = [e.extract() for e in db_entities]
##
##				if count > MAXIMUM:
##					self.show_info_popup(
##						['Found %i matching %ss. Showing first %i' \
##						 % (count,self.page_type.lower(),MAXIMUM)])

		return result

	def reload(self, _caller='', clear=False, filters=None, force_load=None,
	           select_rows=None, busyCursor=True, emit_selection_changed=False):
		self.__debug('')
		if busyCursor:
			self.view2().setCursor(Qt.BusyCursor)
		_caller = ('reload', 'reload called by '+_caller)[_caller!='']
		filters = filters or self._current_filters
		# _current_filters isnt set on Note page

		ids = []
		if not filters or filters==-666 and self.ENTITY_LIST2:
			ids = [e['id'] for e in self.ENTITY_LIST2]
			if force_load:
				ids.extend(force_load)
				ids = list(set(ids))
			filters = {'conditions': {
			    'operator': 'and',
			    'conditions': [['id', 'is', ids]]}}
		elif force_load:
			ids.extend(force_load)
			ids = list(set(ids))

		self.load(filters, _caller=_caller, force=True, clear=clear,
		          clear_subtabs=False, select_rows=select_rows,
		          emit_selection_changed=emit_selection_changed)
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
						          if not x.item.isGroupingRow]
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


	def _on_data_loaded(self, entitylist=None, inject=False, load_id=None,
	                    emit_selection_changed=False):
		self.__critical('%s._on_data_loaded() - %s entities' \
				        % (self.__class__.__name__, len(entitylist)))
		self.view().setEnabled(True)
##		tm = time.time()

		if hasattr(self.DADDY, 'current_load_id') and load_id:
			if load_id != self.DADDY.current_load_id:
				print 'LOAD IS SO OLD'
				return

		if not entitylist:
			self.CONTROLLER.clear()
			return

		tm = time.time()
		if inject and self.ENTITY_LIST2:
			self.ENTITY_LIST2.extend(entitylist)
		else:
			self.ENTITY_LIST2 = entitylist
##		tm, xx = self._print_timing	('1 - Grid._on_data_loaded - update entity_list', tm)

		# ======================================================================
		# UPDATE VIEW data
		self.CONTROLLER.updateView(entitylist,
				                   emit_layout_changed = False,
				                   inject = inject)

		if self.ENTITY_LIST2 is not self.CONTROLLER.sourceData():
			print 'WARNING 9856: Controller data mismatch'

##		tm, xx = self._print_timing	('2 - Grid._on_data_loaded - called controller.updateView', tm)

		# ======================================================================

		# this doesnt work on Page, UserPage
		if hasattr(self.DADDY, 'widget'):
			self.DADDY.widget.signal_data_loaded.emit(self.ENTITY_LIST2)
##		#tm, xx = self._print_timing	('3 - Grid._on_data_loaded - called controller.updateView', tm)


		if self._selected_rows:
			self.select_rows_by_id(self._selected_rows,
			                       emit_selection_changed=emit_selection_changed)
			tm, xx = self._print_timing	('4 - Grid._on_data_loaded - select_rows_by_id', tm)

		self.view2().setCursor(Qt.ArrowCursor)

##		print 'QtGui.QApplication.processEvents()'
		QtGui.QApplication.processEvents()
##		tm, xx = self._print_timing	('PROCESS EVENTS', tm)

		self._print_timing	('5 - Grid._on_data_loaded - LOADED %s %s'\
		                       %(len(entitylist), self.page_type.lower()), tm)


	def select_rows_by_id(self, ids, emit_selection_changed=False):
		self.__debug('maintain selection: %s'%ids)

		indexes = []
		view = self.view2()
		for index in view.getRows(indexes=True):
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			id = item.get('id')['value']
			if id in ids:
				indexes.append(index)
		view.selectRows(indexes, blockSignals=not emit_selection_changed)

	def __save(): pass

	def _on_data_edited(self, column, rowdata, value, bugfixwhore, MULTI_SAVE=False):
		if self.page_type=='Asset' and column.code=='code':
			message = ('Are you absolutely sure that you want to rename this asset?\n'
			           'If any work has been done on it, or it exists in any of\n'
			           'Georg or Hege\'s schedules, this may cause a lot of problems.\n\n'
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
		#print '_on_data_edited', column['code'], value

		import qshot.sql.save
##		if isinstance(column, list):
##			column = column[0]
##		if isinstance(value, dict) and 'VALUE' in value:
##			value = value['VALUE']
##		#self.widget.model_data_changed.emit() # first or last?

		if bugfixwhore and bugfixwhore in self.RECEIVED:
			# are we still using bugfixwhore?
			self.__signal('already received, abort')
			self.RECEIVED.append(bugfixwhore)
			return
		self.RECEIVED.append(bugfixwhore)

		self.__signal('received model.DATA_CHANGED')
		try:
			self.DADDY.widget.setCursor(Qt.BusyCursor)
		except:
			self.DADDY.DADDY.widget.setCursor(Qt.BusyCursor)

		if MULTI_SAVE:
			reload(qshot.sql.save)
			changed_records = qshot.sql.save.set_multi_value(rowdata[0]['entity_type'],
			                                                 [d['id'] for d in rowdata],
			                                                 column['code'],
			                                                 value)
		else:
			changed_records = qshot.sql.save.set_value(rowdata['entity_type'],
				                                       rowdata['id'],
				                                       column['code'],
				                                       value)
			changed_records = [changed_records]
		if CONFIG.INJECT:
			self._after_data_changed(column['code'], value, changed_records)
		else:
			self.reload('_on_data_edited')

		try:
			self.DADDY.widget.setCursor(Qt.ArrowCursor)
		except:
			self.DADDY.DADDY.setCursor(Qt.ArrowCursor)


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


	def inject2(self, changed):
		self
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())

		for ID, key, value in changed:
			if not isinstance(ID, (int, long)):
				ID = ID['id']
			row_sourceData = entities_by_id[ID]
			# thumbnail temp hack here
			if key=='thumbnail':
				row_sourceData['_thumbnail'] = value
			else:
				row_sourceData[key] = value
##			if key=='path_thumbnail':
##				key = 'thumbnail'
			row  = rows_by_id[int(ID)]
			cell = row.get(key)
			if cell:
				cell.inject(value, self.model())


	def inject_task(self, entities, step, key, value):
		import qshot.gui.pages.entity_page_scratch as entity_page_scratch
		entity_page_scratch.inject_task(self, entities, step, key, value)


	def inject_column(self, key, data):
		'''Applies updated data on specific columns, for example task and version
		columns in shotlist.'''
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())

		for e in self.ENTITY_LIST2:
			e[key] = data.get(e['id'], [])
			row = rows_by_id[e['id']]
			row[key] = data.get(e['id'], [])

			FITTA = []
			if key=='tasks':
				# inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				for task in row['tasks']:
					taskcell = row.get('task:'+task['step'])
					if taskcell:
						taskcell.set_data(task)
						FITTA.append(taskcell)

		self._emit_layoutChanged()


	def INJECT_NEW_PROJECT_LALALA(self, new):
		if not isinstance(new, (list,tuple)):
			raise TypeError('39238: Expected list')
		self._on_data_loaded(new, inject=True)
		self._emit_layoutChanged()

		rows = self.view().getRows()
		new_rows = []

		for row_index in rows:
			item = row_index.internalPointer()
			print "   item.get('id')['value']", item.get('id')['value'], item
			if isinstance(item.get('id')['value'], basestring):
				print 'Warning: id is string'
			if int(item.get('id')['value']) == int(new[0]['id']):
				#prinxt 'YEAH', item, item.get('id')['value']
				new_rows.append(row_index)
		self.view2().scrollTo(new_rows[0])
		self.view2().selectRows(new_rows)


	def _after_data_changed(self, colname, value, changed_records):
		'''Called by _on_data_edited, set_task_value,
		set_task_comment_status, set_task_artist - after an edit has been
		saved to the database'''
		self.__debug('update data after database commit: %s.%s = %s' % (changed_records[0], colname, value))
		import qshot.gui.pages.entity_page_scratch as entity_page_scratch

		for record in changed_records:
			entity_page_scratch.inject_update_records(self, colname, changed_records)
		self._emit_layoutChanged()

	def __misc(): pass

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