import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot._config as CONFIG
import qshot.reader2 as read
import qshot.qgrid.controller
import qshot.gui.pages.entity_grid_load
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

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
		self._selected_rows = None

		self.LOADER = qshot.gui.pages.entity_grid_load.GridLoader()
		self.LOADER.parent = self
		self.LOADER.pageType = self.page_type
		self.LOADER.projectname = self.projectname
		self.LOADER._current_filters = qshot.NO_VALUE
		self.LOADER.DADDY = DADDY

	@property
	def sourceData(self):
		id_grid = id(self.ENTITY_LIST2)
		id_page = id(self.DADDY.ENTITY_LIST2)
		id_cont = id(self.CONTROLLER.DATA.sourceData)
		if not id_grid == id_page and id_page is id_cont:
			print 'sourcedata mismatch'
		return self.ENTITY_LIST2

	def _on_data_loaded(self, *args, **kwargs):
		print 'DONT CALL GRID._on_data_loaded'
		self.LOADER._afterLoad(*args, **kwargs) # temp rerouting

	def add_view(self):
		self.__debug('')
		columnconfig_module = qshot._get_page_module(self.page_type,
		                                             self.projectname, 'columns')
		columnconfig = columnconfig_module.ColumnConfig(
		                                    projectname=self.projectname,
		                                    gridConfig = self.gridConfig,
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

##		if CONFIG.TASK_TOTAL:
##			self.CONTROLLER.signal_reload_no_limit_for_fucks_sake.connect(
##			    lambda *x: self.reload())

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

	@qshot.catch_errors2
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
		"""Updates task cells after saving"""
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

##	@qshot.catch_errors2
	def inject_column(self, key, injectData, load_id=None):
		import entity_grid__inject
		reload(entity_grid__inject)
		entity_grid__inject.inject_column(self, key, injectData, load_id)
		"""
		'''Applies updated injectData on specific columns, for example task and version
		columns in shotlist.

		Used all the time by
		  * Shot.version_latest
		  * Task.version_latest
		  tasks
		'''
		if key not in ('version_latest','tasks'):
			key # breakpoint
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
##		id = entities_by_id.keys()[0]
##		assert entities_by_id[id]
		rows_by_id = {}
		sourceData = self.data()
		SO_FAR = []
		for i, e in enumerate(sourceData):
			rows_by_id[e['id']['value']] = e
		__lengths = {'ENTITY_LIST2': len(self.ENTITY_LIST2),
		             'rows_by_id': len(rows_by_id),
		             'entities_by_id': len(entities_by_id),
		             'injectData': len(injectData)}

##= dict((int(e['id']['value']),e) for e in self.data())
##		print len(entities_by_id), len(rows_by_id), len(self.ENTITY_LIST2)
		for e in self.ENTITY_LIST2:
			# inject into sourcedata
			e[key] = injectData.get(e['id'], [])
			# get corresponding qgrid sourcedata row
			row = rows_by_id[e['id']]

			# get cell in qgrid row (may not exist yet, if lazy loading rows)
			cell = rows_by_id[e['id']].get(key)

			# Not sure why this is here
			if 0:
				row_values = [v for v in row.values() if v and not isinstance(v, basestring)]
				if not row.values()[0] or isinstance(row.values()[0], basestring):
					# todo 2.4 - why is row.values()[0] suddenly None on Asset page
					print 'Asset 2.4 fuck'
				if row_values[0]._rowSourceData is not e:
					print 'injectData mismatch 3930'

				if load_id and load_id != self.LOAD_ID:
					print 'load_id mismatch 3930'

			if CONFIG.VIEW_GROUPING and key=='version_latest' \
			   and e['entity_type'] != 'Take':
				# grouping trouble #4934
				version = injectData.get(e['id'], [])
				cell.inject(version)
				if CONFIG.VERSIONS_IN_SHOTLIST:
					self._inject_versiondata(row, version)
			elif e['entity_type'] == 'Take':
				# THIS IS BROKEN - or is it?
				cell.inject_take_shitbang(injectData.get(e['id'], []))
			else:
				__current_value = row.get(key)
				value = injectData.get(e['id'], [])
				row[key] = value

			if key=='tasks':
				# With tasks is shot/seq/asset lists, the injectData is added to
				# LALALAL
				# Inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				for task in row['tasks']:
					row['inject_column>task'] = 1203023
					taskcell = row.get('task:'+task['step'])
					if taskcell:
						import qshot.lib.helpers as h
						print h.address(taskcell), task['code']
						row['inject_column>task>setCellData'] = 1203023
						taskcell.__dict__['inject_column>task>setCellData'] = 1203023
						taskcell.setCellData(task)

		self._emit_layoutChanged()
		if injectData == []:
			injectData = {} # breakpoint 2015-07-20
			print '.CONTROLLER.signal_injectedColumn 2015-02-06'
		self.CONTROLLER.signal_injectedColumn.emit(key, injectData)
	"""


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