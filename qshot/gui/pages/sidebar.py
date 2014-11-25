# -*- coding: utf-8 -*-
import sys
import qshot
from qshot.qt import QtGui, QtCore, Qt, PYSIDE, PYSIDE_QSETTINGS
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.accordion as accordion
import qshot.qt.qtwidgets as qtwidgets
import qshot.qt.widgets.stateful as stateful
accordion.AccordionWidget.NoDragDrop = True
import qshot
import qshot.qgrid.methods
import qshot.config as CONFIG
import qshot.gui.taskfilters as taskfilters
import qshot.entities.task.page.task_sidebar_scratch as task_sidebar_scratch

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
NAG = qshot.loggers.annoying_logging['Version.column']

# page
class SideBar(stateful.StatefulScrollArea):
	page_type = None
	sidebar_filters_changed = QtCore.pyqtSignal()

	__debug = qshot.loggers.register_logger(_LOGNAME+'.SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'.SideBar').debug \
	    if NAG else lambda *x: x

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		self.__debug('')
		self.DICT = self.__dict__
		self.LOAD_IDS = []
		_WIDGETNAMEX = _WIDGETNAMEX or config_page['name'] + '/SideBar'
		if CONFIG.BETA_DELAYED_BUILD:
			self.CALLBACK_WHEN_BUILT = None
			self.BUILT = False

		super(SideBar, self).__init__(parent, _WIDGETNAMEX, config_page)
		self._projectname = config_page['projectname']
		self.boxes = {}
		self.accordions = {}
		self._debug_printing = False

		self._BUILDING = True
		self.build()
		self._BUILDING = False


	def leaveEvent(self, event):
		self.__debug2('')
		self._set_box_height()


	def build(self):
		self.__debug('')
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)

		self.mainLayout = QtGui.QVBoxLayout(self)

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.insertWidget(0, QtGui.QLabel('SideBar.mainLayout'))

		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(0)
		self.frame = self
		self.mainLayout.setContentsMargins(5,5,0,5) # l t r b

		if not CONFIG.BETA_DELAYED_BUILD:
			self.build_widgets()


	def build_widgets(self):
		self.__debug('')
		acc = self.accordion_widget = accordion.AccordionWidget(self)
		acc.WIDGETNAME = \
		    '{projectname}_{page_type}/AccordionWidget'.format(**self.config_page)

		acc.setFrameShape(QtGui.QFrame.NoFrame)
		acc.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		acc.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

		self.mainLayout.insertWidget(0, self.accordion_widget)

		self.add_items()
		self._after_build()

		if CONFIG.BETA_DELAYED_BUILD:
			self.BUILT = True
			if self.CALLBACK_WHEN_BUILT:
				self.CALLBACK_WHEN_BUILT()


	def _setup_custom_search_widgets(self):
		self.custom_search_checkbox = QtGui.QCheckBox('Custom Search')
		self.custom_search_checkbox.setStyleSheet('color:yellow')
		self.custom_search_checkbox.hide()

		CONFIG._set_tooltip(self.custom_search_checkbox, 'shot_sidebar 02w2js')
		self.custom_search = qtwidgets.LineEdit(self,
		                                        readOnly=True,
		                                        visible=False,
		                                        styleSheet='color:yellow')
		CONFIG._set_tooltip([self.custom_search_checkbox,self.custom_search],
		                    'shot_sidebar 02w2js')

		def onClicked(*x):
			self.accordion_widget.setEnabled(True)
			self.custom_search.hide()
			self.custom_search_checkbox.hide()
			self._emit_filters_changed()

		self.custom_search_checkbox.clicked.connect(onClicked)
##		self.solan_quickLinks = SolanQuickLinks(self)
##		self.solan_quickLinks.setContentsMargins(10,7,10,15) # ltrb
##		self.solan_quickLinks.linkActivated.connect(self.magickLINKSclickeddd)
##		self.solan_quickLinks.dateChanged.connect(lambda x: self._emit_filters_changed())
##
##		self.mainLayout.insertWidget(0, self.solan_quickLinks)
		self.mainLayout.insertWidget(0, self.custom_search_checkbox)
		self.mainLayout.insertWidget(1, self.custom_search)
		#self.mainLayout.insertWidget(2, Separator())
##		self.mainLayout.insertWidget(3, QtGui.QLabel(''))


	def _after_build(self):
		self.__debug2('')
		self._setup_custom_search_widgets()

		for code, box in self.boxes.items():
			if hasattr(box, 'apply_settings_on_this'):
				box.apply_settings_on_this()
				if box.dirty:
					self.accordions[code].setShowClearButton(True, repaint=True)

		for code, box in self.boxes.items():
			if hasattr(box, 'has_filters'):
				state = box.has_filters()
				if state:
					self.accordions[code].setShowClearButton(state, repaint=True)


	def has_filters(self):
		self.__debug('')
		return self.get_filters('SideBar.has_filters') != {}

	def clear(self):
		for code, box in self.boxes.items():
			box.clear_selection(blockSignals=True)
			self.accordions[code].setShowClearButton(False, repaint=True)

		if hasattr(self, 'custom_search_checkbox')\
		   and self.custom_search_checkbox.isChecked():
			qth.setValue(self.custom_search_checkbox, False, True)

		if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
			qth.setValue(self.SEARCH_FIELD_UGLY_HACK, '', True)


	def _emit_filters_changed(self, *x):
		self.__debug('')
		self.sidebar_filters_changed.emit()


	def _set_box_height(self, caller=None):
		self.__debug2('_set_box_height start - called from %s'%caller)
		for box in self.boxes.values():
			self.__debug(str(box))
			if isinstance(box, FilterBox2):
				box.set_height()
		self.__debug('_set_box_height end')


<<<<<<< HEAD
	def save_settings(self):
		self.__debug('')
		def d0o_it(collapse_state, box_order):
			qsettings = QtCore.QSettings(*qshot.__id__)
			qsettings.setValue('widgets///'+self._WIDGETNAMEX,
		                       {'collapse': collapse_state,
		                        'box_order': box_order})

		collapse = {}
		for code, accordion in self.accordions.items():
			collapse[code] = accordion.isCollapsed()

		box_order = []
		for i in range(self.accordion_widget.widget().layout().count()-1):
			itemAt = self.accordion_widget.itemAt(i)
			if hasattr(itemAt, '_code'):
				box_order.append(self.accordion_widget.itemAt(i)._code)
=======
	if CONFIG.SAVE_SIDEBAR_SETTINGS:
		def save_settings(self):
			"""Save filterBox order and collapse state"""
			self.__debug('')
			def d0o_it(collapse_state, box_order):
				qsettings = QtCore.QSettings(*qshot.__id__)
				qsettings.setValue('widgets///'+self._WIDGETNAMEX,
					               {'collapse': collapse_state,
				                    'box_order': box_order})

			collapse = {}
			for code, accordion in self.accordions.items():
				collapse[code] = accordion.isCollapsed()

			box_order = []
			for i in range(self.accordion_widget.widget().layout().count()-1):
				itemAt = self.accordion_widget.itemAt(i)
				if hasattr(itemAt, '_code'):
					box_order.append(self.accordion_widget.itemAt(i)._code)
				else:
					print 'ERROR accordion save'

			if 'qshot-dev' in __file__:
				d0o_it(collapse, box_order)
>>>>>>> 2_3_3
			else:
				print 'ERROR accordion save'

		if 'qshot-dev' in __file__:
			d0o_it(collapse, box_order)
		else:
			try:
				d0o_it(collapse, box_order)
			except Exception as err:
				print 'Failed to save sidebar settings:', repr(err)

	def get_saved_settings(self):
		self.__debug('')
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self._WIDGETNAMEX, {})


class Box(QtGui.QFrame):
	changed = QtCore.pyqtSignal()
	signal_box_changed_NEW_SIGNAL = QtCore.pyqtSignal()

	def __init__(self, parent, entity_type, projectname, what='', config_page=None, **kwargs):
		super(Box, self).__init__(parent)
		self.DICT = self.__dict__
		if projectname in ('Shot','Asset'):
			raise Exception('Suck my duck, Mr Bojangles')
		self._projectname = projectname
		self._entity_type = entity_type
		self._kwargs = kwargs
		self._what = what
		self.config_page = config_page
		self.build()

		CONFIG._set_frame(self, '9392 - sidebar.Box')

	def build(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b


class Box_TaskFilters(Box):
	def build(self):
		super(Box_TaskFilters, self).build()
		self.content = taskfilters.TaskFilters(self, self._entity_type, None,
		                                       self._projectname)
		self.mainLayout.addWidget(self.content)

	def has_filters(self):
		return self.content.has_filters()

	def set_values(self, step, user, status):
		self.content.set_values(step, user, status)

	def clear_selection(self, blockSignals=False):
		self.content.clear_selection(blockSignals)


class EntityListWidget(QtGui.QListWidget):
	entitylist_selection_changed = QtCore.pyqtSignal(list)

	def __init__(self, parent, projectname='', height=None, config_page=None):
		super(EntityListWidget, self).__init__(parent)
		self.DICT = self.__dict__
		self.config_page = config_page
		CONFIG._set_tooltip(self, '0653 - EntityListWidget')

		if height:
			self.setMinimumSize(QtCore.QSize(0, height))
			self.setMaximumSize(QtCore.QSize(6666, height))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		self.setMouseTracking(True)

	def fill(self, items):
		pass

	def get_previously_selected(self):
		# Remember EntityList selection hack @38k39x
		if PYSIDE and not PYSIDE_QSETTINGS:
			return
		cnf = self.config_page
		qsettings = QtCore.QSettings(*qshot.__id__)
		previously_selected = qsettings.value('entitylist_selections', {})
		key = (cnf['project']['id'], cnf['page_type'])
		previously_selected = previously_selected.get(key)
		if previously_selected is not None:
			# @29393: Avoid auto selecting first sequence unless this is the FIRST time ever
			# that this page is shown
			self._shit_has_been_selected_hack = True
		return previously_selected


	def selectedNames(self):
		return map(unicode, self.selectedItems())

	def selected_entities(self):
		return [x.DATA for x in self.selectedItems()]

##	def selectionChanged(self, *x):
##		mouse_state = QtGui.QApplication.instance().mouseButtons()
##
##		if mouse_state==Qt.NoButton:
##			prinxt 'Qt.NoButton', Qt.NoButton
##		if mouse_state==Qt.LeftButton:
##			prinxt 'Qt.LeftButton', Qt.LeftButton
##		if mouse_state==Qt.RightButton:
##			prinxt 'Qt.RightButton', Qt.RightButton
##
##		super(EntityListWidget, self).selectionChanged(*x)
##		self.entitylist_selection_changed.emit(self.selectedNames())

	def clear_selection(self, blockSignals=False):
		self.blockSignals(blockSignals)
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selection_changed.emit([])

	def mouseMoveEvent(self, event):
		item_under_mouse = self.itemAt(event.pos())
		if item_under_mouse:
			self.setStatusTip(item_under_mouse.text())
			self.setToolTip(item_under_mouse.text())
		super(EntityListWidget, self).mouseMoveEvent(event)

	def mouseReleaseEvent(self, event):
		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
		of ``selectionChanged`` to avoid firing while the user is drag selecting
		multiple rows.'''
		super(EntityListWidget, self).mouseReleaseEvent(event)
		self.entitylist_selection_changed.emit(self.selectedNames())

	def wheelEvent(self, event):
		'''Cancel scrolling when user reaches end of list, to avoid scrolling parent page'''
		# this sucks
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		if value >= maximum and event.delta()==-120:
			return

		super(EntityListWidget, self).wheelEvent(event)




class PlainTextEdit(QtGui.QPlainTextEdit):
	'''LineEdit with key events'''
	# todo: fix unicode - scandinavian chars etc
	plainTextEdit_changed = QtCore.pyqtSignal(unicode)
	def __init__(self, parent=None):
		super(PlainTextEdit, self).__init__(parent)
		self.setTabChangesFocus(True)
		CONFIG._set_tooltip(self, '7862 - PlainTextEdit')


	def event(self, event):
		# The Tab and Shift+Tab keys are only passed to the widget if they are
		# not used by the focus-change mechanisms.
		if event.type() == QtCore.QEvent.KeyPress:
			if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Backtab, Qt.Key_Tab):
				self.plainTextEdit_changed.emit(self.toPlainText())
				return super(PlainTextEdit, self).event(event)
			elif event.key() == Qt.Key_Escape:
				self.setPlainText('')
				self.plainTextEdit_changed.emit('')
				return True
			else:
				return super(PlainTextEdit, self).event(event)
		else:
			return super(PlainTextEdit, self).event(event)



class FilterBox(Box):
	# used by Version step, Project page boxes
	#sig_filterbox_clear_selection = QtCore.pyqtSignal()
	signal_boxfilters_changed = QtCore.pyqtSignal()
	__debug = qshot.loggers.register_logger(_LOGNAME+'.FilterBox').debug

	def __init__(self, parent, what, name, values=None, height=None, show_count=False):
		self.__debug('')
		#self._column = column
		assert isinstance(what, basestring)
		self.DATA = self.__dict__
		self.values = values
		self.dirty = False
		self.what = what
		self.show_count = show_count
		self._WIDGETNAMEX = name
		self._built = False
		#self.content = self
		#self.checkboxes = {}
		#self.all_shit = []
		super(FilterBox, self).__init__(parent, '', '')
		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		try:
			self.listWidget.signal_selection_changed.connect(self.set_box_dirty)
		except:
			print 'LALALALALALALALAL'

	def set_box_dirty(self, state=None):
		self.__debug('')
		if state is None:
			self.dirty = len(self.listWidget.selectedItems())>0
		else:
			self.dirty = state

	def has_filters(self):
		self.__debug('')
		return len(self.listWidget.selectedItems())>0

	def build(self):
		self.__debug('1')
		super(FilterBox, self).build()
		self.__debug('2')
		#self.grid = FAEN_I_HELVETE(self.values)
		self.listWidget = ListWidget(self, self.what, self.values, show_count=self.show_count)
		self.listWidget.signal_selection_changed.connect(
		    lambda: self.signal_boxfilters_changed.emit())

		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5,15,5,5)

	def load(self, values):
		self.__debug('')
		self.listWidget.load(values)

	def closeEvent(self, event):
		self.__debug('')
		super(FilterBox, self).closeEvent(event)

	def showEvent(self, event):
		self.__debug('')
		super(FilterBox, self).showEvent(event)
		self._built = True

	def hideEvent(self, event):
		self.__debug('')
		if self._built:
			self.save_settings_on_this()
		super(FilterBox, self).hideEvent(event)


	def destroy(self):
		self.__debug('')
		super(FilterBox, self).destroy()

	def save_settings_on_this(self):
		self.__debug('')
		import time
		tm = time.time()
		slected = [x.data(0) for x in self.listWidget.selectedItems()]
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._WIDGETNAMEX,
					               {'selected': slected})
		print 'save_settings_on_this', round(time.time()-tm, 3), self._WIDGETNAMEX


	def get_saved_settings(self):
		self.__debug('')
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self._WIDGETNAMEX, {})

	def apply_settings_on_this(self):
		self.__debug('')
		qsettings = self.get_saved_settings()
		slected = qsettings.get('selected')
		if slected:
			self.listWidget.selectByValue(0, slected, blockSignals=True)
			self.set_box_dirty(True)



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



	def load(self, gui_values):
		"""If any rows are currently selected, make sure that theyre still shown
		after applying filters, even if no matches"""
		self.__debug('')
		current_selection = self.get_selected()
		if len(current_selection)>2:
			self.get_selected_text()

		if CONFIG.debug['reload_task_sidebar_queries']:
			reload(task_sidebar_scratch)#r

		self.querybuilder = task_sidebar_scratch.BuildBoxQuery(self.what,
		                                          parent_sidebar = self.parent(),
		                                          parent_box = self,
		                                          _debug_printing = self._debug_printing)
		self.records = self.querybuilder.FIND(gui_values)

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



class ListWidget(QtGui.QListWidget):
	"""This class is just total shit"""
	signal_selection_changed = QtCore.pyqtSignal(str)

	def __init__(self, parent, what, values, show_count=False):
		super(ListWidget, self).__init__(parent)
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self.scrollBarWidgets
		self.setMovement(QtGui.QListWidget.Static);
		self.setResizeMode(QtGui.QListWidget.Adjust);
		self.setFrameShape(QtGui.QFrame.NoFrame)

		#self.setMouseTracking(True)
		#self.setAlternatingRowColors(True)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setFocusPolicy(Qt.NoFocus)
		#self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		#self.itemClicked.connect(self.listItemClickedX)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False

##		import qshot.qt.darkscheme#_dependencies.window2 as qtwindow
##		colorScheme = qshot.qt.darkscheme.DarkScheme()
##		colorScheme.applyViewScheme(self)

		self.load(values)

	def load(self, values):
		self.clear()
		self.values = values
		if not values:
			return
		for name, iconpath in values:
			item = QtGui.QListWidgetItem(self)
			item.setText(name)
			if iconpath:
				icon = QtGui.QIcon()
				icon.addPixmap(QtGui.QPixmap(iconpath))
				item.setIcon(icon)
			#self.list

	def selectionChanged(self, selected, deselected):
		"""
		void QAbstractItemView::selectionChanged ( const QItemSelection & selected,
		                                           const QItemSelection & deselected ) [virtual protected slot]

		This slot is called when the selection is changed. The previous selection
		(which may be empty), is specified by deselected, and the new selection by
		selected.
		"""
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers == QtCore.Qt.ShiftModifier:
			if QtCore.PYSIDE:
				print 'PYSIDE WARNING: Shift selection disabled' # may cause crash
			else:
				self.model().layoutChanged.emit()
				self.signal_selection_changed.emit(self.what)
			return
		else:
			if self.BLOCK_YOU_FUCKER:
				return
			self.blockSignals(True)
			self.BLOCK_YOU_FUCKER = True
			shitBang = self.selectedIndexes()
			current_selection = sorted([x.text() for x in self.selectedItems()])

			if len(current_selection)==1 and current_selection!=self.previous_selection:
				self.clearSelection()
				self.selectionModel().select(shitBang[0], QtGui.QItemSelectionModel.Select)
		if QtCore.PYSIDE:
			print 'PySide - Skip self.model().layoutChanged.emit()'
			self.model()
		else:
			self.model().layoutChanged.emit()
		self.blockSignals(False)
		self.BLOCK_YOU_FUCKER = False

##		prinxt self.previous_selection
##		prinxt current_selection
##		if current_selection == self.previous_selection:
##			prinxt 'Selection not changed'
##			return
##		selected_indexes   = selected.indexes()
##		deselected_indexes = deselected.indexes()
		#prinxt 'selectionChanged', len(selected_indexes), len(deselected_indexes)

		self.previous_selection = sorted([x.text() for x in self.selectedItems()])
##
##		if deselected_indexes >= selected_indexes and selected_indexes:
##			self.clearSelection()
##			self.setSelection(selected_indexes[0])
##
##		#if len(deselected
		self.signal_selection_changed.emit(self.what)

	def selectByValue(self, column, values, blockSignals=True):
		indexes = []
		model = self.model()
		for rownum in range(model.rowCount()):
			index = model.index(rownum, 0)
			if index.data() in values:
				#prinxt rownum, index, index.data()
				indexes.append(index)

		qshot.qgrid.methods.selectRows(self, indexes, blockSignals)




def _demo(sidebar_class, config_page, launch=True, **kwargs):
	from qshot.qt.window import MainWindow
	import qshot
	import pprint

	SEQS = [
	    {'title': u'Reodors house', 'code': u'q002.0', 'id': 2347L, 'old_name': u'q002.0'},
	    {'title': u'Lu jogs So watches ', 'code': u'q009.0', 'id': 2352L, 'old_name': u'q009.0'},
	    {'title': u'LU learns about breath', 'code': u'q011.0', 'id': 2335L, 'old_name': u'q010.5'},
	    {'title': u'Re preparing backpack', 'code': u'q012.0', 'id': 2336L, 'old_name': u'q011.0'},
	    {'title': u'Slidre before race', 'code': u'q013.0', 'id': 2332L, 'old_name': u'q012.0'},
	    {'title': u'Plo only one rule', 'code': u'q016.0', 'id': 2319L, 'old_name': u'q019.0'},
	    {'title': u'Melvin interview Solan', 'code': u'q017.0', 'id': 2356L, 'old_name': None},
	    {'title': u'Plosen explanation', 'code': u'q018.0', 'id': 2357L, 'old_name': None},
	    {'title': u'Flaaklypa crowd cheer 1', 'code': u'q019.0', 'id': 2358L, 'old_name': None},
	    {'title': u'Slidre crowd cheer', 'code': u'q020.0', 'id': 2353L, 'old_name': u'q020.0'},
	    {'title': None, 'code': u'q020.0', 'id': 2372L, 'old_name': u'q021.0'},
	    {'title': u'Plo illustrates route', 'code': u'q021.0', 'id': 2320L, 'old_name': u'q027.0'},
	    {'title': u'Em is revealed', 'code': u'q022.0', 'id': 2321L, 'old_name': u'q028.0'},
	    {'title': u'Plo talks about Em', 'code': u'q023.0', 'id': 2322L, 'old_name': u'q029.0'},
	    {'title': u'Em passes Flaaklypa team', 'code': u'q024.0', 'id': 2323L, 'old_name': u'q030.0'},
	    {'title': u'Flaaklypa watches Em', 'code': u'q025.0', 'id': 2324L, 'old_name': u'q031.0'},
	    {'title': u'Plo reports whats happening', 'code': u'q029.0', 'id': 2363L, 'old_name': u'q035.0'},
	    {'title': None, 'code': u'q032.0', 'id': 2364L, 'old_name': u'q039.0'},
	    {'title': u'Tree in Road', 'code': u'q033.0', 'id': 2365L, 'old_name': u'q040.0'},
	    {'title': u'So falls in gorge', 'code': u'q036.0', 'id': 2328L, 'old_name': u'q042.0'},
	    {'title': u'Flaaklypa watch Re building', 'code': u'q039.0', 'id': 2325L, 'old_name': u'q046.0'},
	    {'title': u'Plo sausage commercial', 'code': u'q040.0', 'id': 2326L, 'old_name': u'q047.0'},
	    {'title': u'Mel is awakened', 'code': u'q041.0', 'id': 2327L, 'old_name': u'q048.0'},
	    {'title': u'Crowds react to crossing', 'code': u'q043.0', 'id': 2350L, 'old_name': u'q052.0'},
	    {'title': u'bridge down, So thrown out', 'code': u'q044.0', 'id': 2351L, 'old_name': u'q053.0'},
	    {'title': u'Re So Lu cross Bridge', 'code': u'q045.0', 'id': 2354L, 'old_name': u'q056.0'},
	    {'title': u'Plo sees what Flaa team does', 'code': u'q051.0', 'id': 2355L, 'old_name': u'q062.0'},
	    {'title': u'Plo ends first day coverage', 'code': u'q063.0', 'id': 2329L, 'old_name': u'q081.0'},
	    {'title': None, 'code': u'q064.0', 'id': 2373L, 'old_name': u'q084.0'},
	    {'title': u'Slidre crowd is annoyed', 'code': u'q072.0', 'id': 2366L, 'old_name': u'q092.0'},
	    {'title': u'Plo second day first report', 'code': u'q073.0', 'id': 2367L, 'old_name': u'q093.0'},
	    {'title': u'Mel sleeps by robot', 'code': u'q074.0', 'id': 2368L, 'old_name': u'q094.0'},
	    {'title': u'Plo watches Mel', 'code': u'q075.0', 'id': 2369L, 'old_name': u'q095.0'},
	    {'title': u'Mel interview So', 'code': u'q076.0', 'id': 2370L, 'old_name': u'q096.5'},
	    {'title': u'Abandoned', 'code': u'q082.0', 'id': 2348L, 'old_name': u'q082.0'},
	    {'title': u'Abandoned', 'code': u'q083.0', 'id': 2349L, 'old_name': u'q083.0'},
	    {'title': u'Plo Old man report', 'code': u'q111.0', 'id': 2333L, 'old_name': u'q111.0'},
	    {'title': u'Fixing house', 'code': u'q128.0', 'id': 2371L, 'old_name': u'q163.0'},
	    {'title': u'test', 'code': u'q666.6', 'id': 2360L, 'old_name': None}]


	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(260, 900)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                        config_page=config_page)
			self.sidebar.SEARCH_FIELD_UGLY_HACK = QtGui.QLineEdit()
			self.sidebar.sidebar_filters_changed.connect(self.on_changed_filters)
			widget.setLayout(self.sidebar.mainLayout)
			self.sidebar.mainLayout.insertWidget(0, self.sidebar.SEARCH_FIELD_UGLY_HACK)

			if config_page['page_type'] == 'Shot':
				self.sidebar.boxes['seqlist'].content.fill(SEQS)

		def sequence_selected(self, selected):
			print 'sequence_selected', map(str, selected)

		def on_changed_filters(self, *x):
			print '-'*80
			filters = self.sidebar.get_filters()
			print pprint.pformat(filters)


	if not launch:
		return Demo
	Demo.launch(dark=True)