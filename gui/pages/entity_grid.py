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
		try:
			columnconfig = columnconfig_module.ColumnConfig(
			                                      projectname=self.projectname,
			                                      gridConfig = self.gridConfig,
			                                      junior=self.gridConfig.get('junior', False))
		except:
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


	def load(self, filters=None, clear=False, force=False, inject=None,
		     maintain_selection=True, clear_subtabs=True, _caller='',
	         select_rows=None, emit_selection_changed=False):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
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
			QtCore.QTimer.singleShot(1000, lambda: setattr(self, '_current_filters', None))

		elif filters == self._current_filters and not force:
			self.__debug('filters havent changed- abort load')
			return

		else:
			self._current_filters = filters

		self._before_load(clear=clear, maintain_selection=maintain_selection,
		                  clear_subtabs=clear_subtabs, new_rows=select_rows)
		self.current_load_id = time.time()

		if filters==-1:
			filters = {}
		if self.page_type=='Shot':
			print ('-'*80) + '# 8787'
			TM = time.time()
			entity_list = self.GET_FUCKSHIT(filters, joinedload=-1)

			# Tasks are USUALLY loaded after main entity data, but if user is
			# sorting or grouping by a task column, we need it right away
			if self.model().modelSortConfig['name'].startswith('task'):
				self.__debug('fetch tasks right away; sorting by '+\
				              self.model().modelSortConfig['name'].split(':')[-1])
				tasks = read._fetch_linked_tasks('Shot', entity_list[:])
				for e in entity_list:
					e['tasks'] =  tasks.get(e['id'])
				tasks

			self._on_data_loaded(entity_list)

			# Load tasks and versions AFTER loading shots (unless sorting or
			# grouping by a task column), to speed up the initial load.
			# This is real dirty and must be refactored
			if entity_list:
				if not self.model().modelSortConfig['name'].startswith('task'):
					tasks = read._fetch_linked_tasks('Shot', entity_list[:])

					# inject tasks
					self.inject_column('tasks', tasks)

				if CONFIG.debug['reload_reader']:
					reload(read) #r

				#step = 'comp'
				#if self.DADDY.projectname == 'rulletrappen':
				#	step = 'anim'
				versions = read._add_master_version_to_shot(entity_list, self.DADDY.step)
				self.inject_column('version_latest', versions)
				#self._on_data_loaded(entity_list)
				print 'SHOT TOTAL QUERY',round(time.time()-TM, 4)

			print ('-'*80) + '# 8788','\n'


		elif self.page_type in ('Sequence','Asset'):
			entity_list2 = self.GET_FUCKSHIT(filters, joinedload=['tasks'])#, 'versions'
			self._on_data_loaded(entity_list2,
			                     emit_selection_changed=emit_selection_changed)

		elif self.page_type == 'Task':
			entity_list2 = self.GET_FUCKSHIT(filters)#, 'versions'
			self._on_data_loaded(entity_list2,
			                     emit_selection_changed=emit_selection_changed)
		else:
			entity_list2 = self.GET_FUCKSHIT(filters)#, 'versions'
			self._on_data_loaded(entity_list2,
			                     emit_selection_changed=emit_selection_changed)


	def GET_FUCKSHIT(self, filters, joinedload=None):
		tm = time.time()
		filters = filters or {}

		if self.page_type=='Shot':
			if CONFIG.debug['reload_reader']:
				reload(read) #r
			#if 'conditions' in filters:
			#	conditions =
			self.__debug(str(filters))
			result = read.find_shots(project = self.projectname,
						             joinedload = joinedload,
						             step = self.STEPSTEPSTEP,
						             **filters)

		elif self.page_type=='Version':
			if CONFIG.debug['reload_reader']:
				reload(read) #r
			self.__debug(str(filters))
			result = read.find_versions(project=self.projectname,
						                **filters)

		elif self.page_type=='Project':
			import qshot.entities.project.find as f
			if CONFIG.debug['reload_reader']:
				reload(f) #r
			self.__debug(str(filters))
			result = f.find(filters)

		else:
			import qshot.sql._find.find_shots as find
			if CONFIG.debug['reload_reader']:
				reload(find) #r

			if self.page_type=='Task':
				import qshot.api.task as api_task
				if CONFIG.debug['reload_reader']:
					reload(api_task) #r

				filters = {
				    'conditions': filters['conditions'],
				    'dates': filters.get('dates'),
				    'text_search': filters.get('text_search')
				}
				self.__debug(str(filters))
				query = api_task.find(caller='Main Grid.load', **filters)
				result = query.extract()

##			elif self.page_type=='Asset':
##				reload(find); print 'reload find (asset)';
##				result = read.find_assets(project=self.projectname,
##				                          joinedload = joinedload,
##				                          **filters)
			else:
##				read.find_entities(self.page_type,
##				                   project = self.projectname,
##				                   joinedload = joinedload,
##				                   **filters)
				self.__debug(str(filters))
				#re load(find)
				#	filters = {}
				if isinstance(filters, int):
					print 'WARNING: filtes in int'
					filters = {}
				queryset = find.QuerySet(self.page_type,
					                     project = self.projectname,
				                         joinedload = joinedload,
					                     **filters)
##				if entity_type == 'Asset':
##					import qshot.sql.model as m
##					queryset.query = queryset.query.add_column(m.func.count(m.Note.id))

				db_entities = queryset.query.all()


				result = [e.extract() for e in db_entities]

				# temp hack here, haha
				for i, e in enumerate(result):
					for k, v in e.items():
						if 'path' in k and isinstance(v,basestring) and '\\' in v and not v.startswith('\\'):
							e[k] = v.replace('\\','/')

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
			QtGui.QApplication.processEvents()
		self.view2().setCursor(Qt.ArrowCursor)

		if clear_subtabs and hasattr(self.DADDY, 'clear_subtabs'):
			self.DADDY.clear_subtabs()


	def _on_data_loaded(self, entitylist=None, inject=False, load_id=None,
	                    emit_selection_changed=False):
		self.__critical('%s._on_data_loaded() - %s entities' \
				        % (self.__class__.__name__, len(entitylist)))
		self.view().setEnabled(True)
		tm = time.time()
##
		if hasattr(self.DADDY, 'current_load_id') and load_id:
			if load_id != self.DADDY.current_load_id:
				print 'LOAD IS SO OLD'
				return

		if not entitylist:
			self.CONTROLLER.clear()
			#self.enable_toolbar()
			return

		# todo: Copying shold happen deeper down, but do it here to be on teh safe side
		#entitylist_copy = [e.copy() for e in entitylist]
		if inject and self.ENTITY_LIST2:
			self.ENTITY_LIST2.extend(entitylist)
		else:
			self.ENTITY_LIST2 = entitylist

		# todo: store groupBy, sortBy somewhere
		if CONFIG.debug['print_load_time']:
			tm = time.time()
			print 'H28A %s - %s._on_data_loaded() > call updateView()' \
				  % (_now().strftime('%S:%f'), self.__class__.__name__)

		# ======================================================================
		# UPDATE VIEW data - s
		self.CONTROLLER.updateView(entitylist,
				                   emit_layout_changed = False,
				                   inject = inject)


##		# RULLETRAPPEN HACK - MOVE THIS WHERE IT BELONGS
##		if self.page_type=='Version':
##			import qshot.qgrid.delegates_scratch as delegates_scratch
##			if 'jj' in __file__:
##				reload(delegates_scratch)
##				for row in self.CONTROLLER.DATA:
##					tooltip = delegates_scratch.version_tooltip(row.id._rowSourceData)
##					for code, cell in row.items():
##						if code=='thumbnail':
##							continue
##						cell.tooltip = tooltip

		# ======================================================================

		if CONFIG.debug['print_load_time']:
			print 'H28A %s - updateView done: %s sec' \
				  % (_now().strftime('%S:%f'), round(time.time()-tm,4))
			print 'H28A' + (' '*13) + 'total: %s sec' \
				  % round(time.time()-CONFIG.debug['load_time_total'], 5)

		self.CONTROLLER.MODEL.DATA_EDITED.connect(self._on_data_edited)
		if hasattr(self.DADDY, 'widget') and hasattr(self.DADDY.widget, 'model_sorted'):
			self.CONTROLLER.MODEL.DATA_SORTED.connect(lambda *x: self.DADDY.widget.model_sorted.emit(*x))

		# this doesnt work on Page, UserPage
		#self.DADDY.widget.signal_set_window_title.emit(self.DADDY.get_info())
		if hasattr(self.DADDY, 'widget'):
			self.DADDY.widget.signal_data_loaded.emit(self.ENTITY_LIST2)

		if self._selected_rows:
			self.select_rows_by_id(self._selected_rows,
			                       emit_selection_changed=emit_selection_changed)

		if hasattr(self.DADDY, 'enable_toolbar'):
			self.DADDY.enable_toolbar()
		self.view2().setCursor(Qt.ArrowCursor)

		QtGui.QApplication.processEvents()

		print 'LOAD %s %ss in %s seconds' % (len(entitylist), self.page_type.lower(),
				                             round(time.time()-tm, 4))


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


	def _on_data_edited(self, column, rowdata, value, bugfixwhore):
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


		import qshot.sql.save
##		if isinstance(column, list):
##			column = column[0]
##		if isinstance(value, dict) and 'VALUE' in value:
##			value = value['VALUE']
##		#self.widget.model_data_changed.emit() # first or last?

		if bugfixwhore in self.RECEIVED:
			self.__signal('already received, abort')
			self.RECEIVED.append(bugfixwhore)
			return
		self.RECEIVED.append(bugfixwhore)

		self.__signal('received model.DATA_CHANGED')
		self.DADDY.widget.setCursor(Qt.BusyCursor)

		print 'reload(qshot.sql.save)'
		reload(qshot.sql.save) #!

		changed_records = qshot.sql.save.set_value(rowdata['entity_type'],
	                                               rowdata['id'],
	                                               column['code'],
	                                               value)

		if CONFIG.INJECT:
			self._after_data_changed(column['code'], value, [changed_records])
		else:
			self.reload('_on_data_edited')
##		else:
##			try:
##				changed_records = qshot.write.set_value(self.page_type, rowdata['id'], column['code'], value)
##				self._after_data_changed(changed_records)
##			except Exception as err:
##				self.__error('_on_data_edited: %s' % err)
##				self.widget.database_error.emit([err])
##				self.load('database error')

		self.DADDY.widget.setCursor(Qt.ArrowCursor)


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
			data = entities_by_id[ID]
			data[key] = value
##			if key=='path_thumbnail':
##				key = 'thumbnail'
			row  = rows_by_id[int(ID)]
			cell = row.get(key)
			if cell:
				cell.inject(value, self.model())

	def inject_task(self, entities, step, key, value):
		import qshot.gui.pages.entity_page_scratch as entity_page_scratch
		#if 'jj' in __file__:
		#	reload(entity_page_scratch)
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

##		row = [row for row in self.view().getRows()\
##		       if row.internalPointer().get('id')==new['id']]
##
##		view, model = self.view(), self.model()
##		index = self.model()
##		rows = self.view().getRows()


	def _after_data_changed(self, colname, value, changed_records):
		'''Called by _on_data_edited, set_task_value,
		set_task_comment_status, set_task_artist - after an edit has been
		saved to the database'''
		self.__debug('update data after database commit: %s.%s = %s' % (changed_records[0], colname, value))
		import qshot.gui.pages.entity_page_scratch as entity_page_scratch

		if 'jj' in __file__:
			reload(entity_page_scratch)
		entity_page_scratch._after_data_changed(self, colname, value, changed_records)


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