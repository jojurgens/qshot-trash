import qshot
import qshot.config as CONFIG
from qshot.qt import QtGui, QtCore, Qt
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

class FilterBox2_base(QtGui.QFrame):
	# This was SUPPOSED to be the start of a FilterBox refactor, but we're
	# making an entirely new one instead. This one will be deprecated.
	signal_boxfilters2_changed = QtCore.pyqtSignal(str)
	signal_box_is_dirty = QtCore.pyqtSignal(bool)


	def __init__(self, parent, what, values=None, height=None, show_count=False):
		assert isinstance(what, basestring)
		self.DATA = self.__dict__
		self.values = values
		self.dirty = False
		self.what = what
		self.show_count = show_count
		#self.content = self
		#self.checkboxes = {}
		#self.all_shit = []
		super(FilterBox2_base, self).__init__(parent)
		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)


	def build(self):
		#super(FilterBox, self).build()
		#self.grid = FAEN_I_HELVETE(self.values)
		self.listWidget = ListWidget(self, self.what, self.values, show_count=self.show_count)
		self.listWidget.signal_selection_changed.connect(
		    lambda: self.signal_boxfilters_changed.emit())

		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5,15,5,5)


	def load(self, gui_values):
		pass

	def clear_selection(self, blockSignals=False):
		pass

	def set_box_dirty(self, x=None, y=None, selection=None):
		pass




class FilterBox2(FilterBox2_base):
	#__debug = lambda *x: x

	__debug = qshot.loggers.register_logger(_LOGNAME+'.FilterBox2').debug

	_columns = [{
		        'code': 'id',
		        'name': 'id',
		        'datatype': 'int',
		        'hidden': True
		    },{
		        'code': 'icon',
		        'datatype': 'icon',
		        'width': 20
		    },{
		        'code': 'code',
		        'width': 180,
		        'hidden': True
		    },{
		        'code': 'name',
		        'width': 120
		    },{
		        'code': 'weight',
		        'datatype': 'int',
		        'width': 22,
		        'hidden': True
		    },{
		        'code': 'count',
		        'datatype': 'int',
		        'width': 22
		    }]
	#sig_filterbox_clear_selection = QtCore.pyqtSignal()

	def __init__(self, parent, what, lazy=False, height=None, _debug_printing=False):
		#self._column = column
		assert isinstance(parent, QtGui.QWidget)
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self._debug_printing = _debug_printing

		super(FilterBox2, self).__init__(parent, what)

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		if not lazy:
			self.build()

	def build(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # ltrb

		from qshot.qgrid.controller import Controller
		self.grid = Controller(self,
		                       name = 'asdfasf',
		                       app_id = ['asdas', 'asd'],
		                       columnConfig = self._columns,
		                       showGridLines = False,
		                       prettyBlue = True,
		                       #minimumRowHeight = 18,
		                       #maximumRowHeight = 18,
		                       alternatingRowColors = False)

		self.grid.VIEW.header().hide()

		if CONFIG.EMIT_DATA:
			self.grid.signal_afterSelectionChanged_DATA.connect(
				lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_DATA.connect(self.set_box_dirty)
		elif CONFIG.EMIT_INDEXES:
			self.grid.signal_afterSelectionChanged_INDEXES.connect(
			    lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_INDEXES.connect(self.set_box_dirty)
		elif CONFIG.EMIT_VIEW:
			self.grid.signal_afterSelectionChanged_VIEW.connect(
			    lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_VIEW.connect(self.set_box_dirty)

		self.mainLayout.addWidget(self.grid.VIEW)
		self.mainLayout.setContentsMargins(5,15,5,5)

		CONFIG._set_tooltip(self, '1736a - sidebar.FilterBox2')
		CONFIG._set_tooltip(self.grid.VIEW, '1736b - sidebar.FilterBox2.grid')



	def load(self, all_filters):
		"""If any rows are currently selected, make sure that theyre still shown
		after applying filters, even if no matches"""
		self.__debug('')
		current_selection = self.get_selected()
		if len(current_selection)>2:
			self.get_selected_text()

		if CONFIG.debug['reload_task_sidebar_queries']:
			reload(task_sidebar_scratch)

		self.querybuilder = task_sidebar_scratch.BuildBoxQuery(self.what,
		                                          parent_sidebar = self.parent(),
		                                          parent_box = self,
		                                          _debug_printing = self._debug_printing)
		self.records = self.querybuilder.FIND(all_filters)

		records_by_id = dict((x['id'], x) for x in self.records)
		self.previous_selection_by_id = dict((x.sourcedata['id'], x.sourcedata) \
		                                     for x in current_selection)

		for x in self.previous_selection_by_id:
			if x not in records_by_id:
				x = self.previous_selection_by_id[x]
				if self.what=='status2':
					x['code'] = x['code'].split('-')[1]
				x['count'] = 0
				self.records.append(x)

		self._load_data_in_grid()
##		q = self.querybuilder.query_new
##		if CONFIG.debug['show_request_as_tooltip']:
##			self.setToolTip(u'%s\n%s' % (q.time,q.print_(print_=False)))


	def _load_data_in_grid(self):
		self.__debug('')
		#self.set_height()
		self.grid.updateView(self.records)
		if self.previous_selection_by_id:
			self.select_rows(self.previous_selection_by_id) # infinite task loop here?


	def get_selected(self): # move to daddy
		self.__debug('')
		return self.grid.VIEW.getSelected()


	def get_selected_text(self): # move to daddy
		"""Return list of ``code`` value for each selected item. If code is 'none', returns ''"""
		self.__debug('')
		text = []
		#if not hasattr(
		for row in self.grid.VIEW.getSelected(): # len(self.grid.VIEW.getSelected())
			data = row.sourcedata
			#assert all([x.isalpha() for x in data['id']])# temp sort by code hack
			if data['code'] == 'none':
				text.append('')
			else:
				text.append(data['code'])

		return text


	def clear_selection(self, blockSignals=False):
		self.__debug('')
		self.grid.VIEW.clearSelection(blockSignals=blockSignals)
		self.set_box_dirty(None, None, [])


	def select_rows(self, ids):
		self.__debug('maintain selection: %s' % ids)

		indexes = []
		view = self.grid.VIEW
		indexes = view.getIndexes()
##		if all([isinstance(id, (int,long)) for id in ids]):
##			codes = [x.internalPointer().get('id')['value'] for x in indexes]
##		else:
##			codes = [x.internalPointer().get('id')['value'] for x in indexes]
		select_indexes = []

		key = 'id'
		if all([isinstance(id, basestring) for id in ids]):
			key = 'code'

		for index in indexes:
			item = index.internalPointer()
			id = item.get(key)['value']
			if isinstance(id, basestring) and 'SORTHACK' in id:
				id = id.split('-')[-1]
			if id in ids:
				select_indexes.append(index)

		view.selectRows(select_indexes, blockSignals=CONFIG.INFINITE_TASK_LOAD_FIX)


	def set_box_dirty(self, x=None, y=None, selection=None):
		self.__debug('')
		if selection is not None:
			self.dirty = len(selection)>0
		else:
			self.dirty = len(self.grid.VIEW.selectedIndexes())>0
		self.__debug('%s dirty = %s' % (self.__class__.__name__, self.dirty))
		self.signal_box_is_dirty.emit(self.dirty)


	def set_height(self):
		self.__debug('')
		row_height = 20
		box_chrome = 25
		if self.what=='status2':
			box_chrome = 45
		grid_height = (len(self.records)*row_height)
		if grid_height < 20:
			grid_height = 20
		if grid_height > 220:
			grid_height = 220

		self.hide()
		self.setMinimumHeight(grid_height+box_chrome)
		self.setMaximumHeight(grid_height+box_chrome)
		self.show()