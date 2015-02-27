# -*- coding: utf-8 -*-
import sys, time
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
from qshot.gui.pages.filterbox_old import FilterBoxOLD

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
		self._settings = self.get_saved_settings()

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

		self.mainLayout.setSpacing(0)
		self.frame = self
		self.mainLayout.setContentsMargins(5,5,0,5) # l t r b
		self.setContentsMargins(0,0,0,0)

		if not CONFIG.BETA_DELAYED_BUILD:
			self.build_widgets()
			self.apply_sidebar_settings()
			self._setupBoxSignals()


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

	def _setupBoxSignals(self):
		for code, box in self.boxes.items():
			box.signal_box_changed_2015.connect(
					lambda *x: self._emit_filters_changed(*x))
			if code in self.accordions:
				self.accordions[code].clear_selection.connect(
				    lambda b=box: b.clear_selection(False))
			else:
				print 'Missing accordion:',code


	def _setup_custom_search_widgets(self):
		self.custom_search_checkbox = QtGui.QCheckBox('Custom Filter')
		self.custom_search_checkbox.setStyleSheet('color:yellow')
		self.custom_search_checkbox.hide()

		CONFIG._set_tooltip(self.custom_search_checkbox, 'shot_sidebar 02w2js')
		self.custom_search = qtwidgets.LineEdit(self,
		                                        readOnly=True,
		                                        visible=False,
		                                        styleSheet='color:yellow')
		CONFIG._set_tooltip([self.custom_search_checkbox,self.custom_search],
		                    'shot_sidebar 02w2js')

##		def onClicked(*x):
##			self.accordion_widget.setEnabled(True)
##			self.custom_search.hide()
##			self.custom_search_checkbox.hide()
##			qth.setValue(self.custom_search, '', True)
##			QtGui.QApplication.processEvents() # 2015-02-01
##			self._emit_filters_changed()

		self.custom_search_checkbox.clicked.connect(self.clear_custom_search)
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

	def clear_custom_search(self, *x):
		self.accordion_widget.setEnabled(True)
		self.custom_search.hide()
		self.custom_search_checkbox.hide()
		self.custom_search_checkbox.setChecked(False)
		qth.setValue(self.custom_search, '', True)
		QtGui.QApplication.processEvents() # 2015-02-01
		self._emit_filters_changed()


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


	def get_standard_filters(self, called_from=''):
		if not isinstance(called_from, basestring):
			raise TypeError('called_from')
		self.__critical('%s-SideBar.get_filters() - called from %s' \
		             % (self.config_page['page_type'], called_from))

		ID = int(time.time())
		self.LOAD_IDS.append(time.time())
		filters = {'uid': ID, 'custom_search_filter': False}

		if hasattr(self, 'custom_search_checkbox')\
		   and self.custom_search_checkbox.isChecked():
			key, value = self.custom_search.text().split(':')
			filters.update({
			    'custom_search_filter': True,
			    'conditions': {'operator': 'all',
			                     'conditions': [[key, 'is', value.split(',')]]}
			               })
		if hasattr(self, 'SEARCH_FIELD_UGLY_HACK')\
		   and self.SEARCH_FIELD_UGLY_HACK.text():
			filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		if 'seqlist' in self.boxes:
			sequences = self.boxes['seqlist'].content.selected_entities()
			if sequences:
				filters['sequences'] = sequences

		return filters


	def has_filters(self):
		self.__debug('')
		return self.get_filters('has_filters') != {}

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
			if isinstance(box, FilterBoxOLD):
				box.set_height()
		self.__debug('_set_box_height end')

	@qshot.catch_errors
	def set_accordion_clearButton(self):
		for code, box in self.boxes.items():
			state = box.has_filters() # use dirty
			self.accordions[code].setShowClearButton(state, repaint=True)

	@qshot.catch_errors
	def apply_sidebar_settings(self):
		#super(SideBar, self).apply_sidebar_settings()
##		if 'quickfilters' in self.boxes:
##			quickf = self.boxes['quickfilters']
##			#status = quickf.get_saved_settings().get('status')
##			#if status:
##			"""Set QuickFilters box, AND Task box if any relevant status buttons
##			were previously checked. Note that this should NOT fire a filters changed
##			event that will then call grid.load, as that is done no matter what by
##			EntityPage."""
##			quickf.apply_settings()

		for box in self.boxes.values():
			if hasattr(box, 'applySettings'):
				box.applySettings()
			elif hasattr(box, 'apply_settings'):
				box.apply_settings()

		self.set_accordion_clearButton()


	@qshot.catch_errors
	def save_settings(self):
		"""Save filterBox order and collapse state"""
		self.__debug('')
		# save accordion collapse state
		collapse_state = {}
		for code, accordion in self.accordions.items():
			collapse_state[code] = accordion.isCollapsed()

		# save accordionItem order
		box_order = []
		for i in range(self.accordion_widget.widget().layout().count()-1):
			itemAt = self.accordion_widget.itemAt(i)
			if hasattr(itemAt, '_code'):
				box_order.append(self.accordion_widget.itemAt(i)._code)
			else:
				print 'ERROR accordion save'

		save =  {'collapse': collapse_state,
	             'box_order': box_order}
		if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
			save['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._WIDGETNAMEX, save)


	def get_saved_settings(self):
		#if not CONFIG.SAVE_SIDEBAR_SETTINGS:
		#	return {}
		self.__debug('')
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self._WIDGETNAMEX, {})


class Box(QtGui.QFrame):
	#changed = QtCore.pyqtSignal()
	signal_box_changed_NEW_SIGNAL = QtCore.pyqtSignal()
	signal_box_changed_2015 = QtCore.pyqtSignal()

	def __init__(self, parent=None, entity_type='', projectname='', what='',
	             config_page=None, objectName='', **kwargs):
		super(Box, self).__init__(parent)
		if 'objectname' in kwargs:
			raise ArithmeticError('Argument should be objectName, not objectname')
##		if not objectName:
##			assert parent.objectName() != ''
##			objectName = parent.objectName() + '/' + self.__class__.__name__
		if '_WIDGETNAMEX' in kwargs:
			kwargs # breakpoint 2015-02-27
			if kwargs['_WIDGETNAMEX'] != objectName:
				objectName # breakpoint


		self.DICT = self.__dict__
		self._WIDGETNAMEX = self.NAME = objectName
		self.setObjectName(objectName)
		self.settingsId = 'widgets///'+objectName
		#self.settings = self.getSettings()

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

	def onChanged(self, *x):
		self.signal_box_changed_2015.emit()

	def qsettings(self, values=False):
		return QtCore.QSettings(*qshot.__id__)

	def Xsettings(self): # new qt naming
		return self.qsettings().value(self.settingsId, {})

	def saveSettings(self, values):
		if values:
			self.qsettings().setValue(self.settingsId, values)

##	def onChanged_LIST(self):
##		self.signal_box_changed_2015_LIST.emit()


class Box_TaskFilters(Box):
	def __init__(self, *args, **kwargs):
		super(Box_TaskFilters, self).__init__(*args, **kwargs)

	def build(self):
		super(Box_TaskFilters, self).build()
		self.content = \
		    taskfilters.TaskFilters(self,
		                            entity_type = self._entity_type,
		                            steps = None,
		                            projectname = self._projectname,
		                            objectName = self.objectName()+'/taskfilters')
		self.mainLayout.addWidget(self.content)
		self.content.taskfilters_changed.connect(
		    lambda *x: self.signal_box_changed_2015.emit(*x))

	def has_filters(self):
		return self.content.has_filters()

	def set_values(self, step, user, status):
		self.content.set_values(step, user, status)

	def clear_selection(self, blockSignals=False):
		self.content.clear_selection(blockSignals)

	def save_settings(self):
		self.content.saveSettings()


class __EntityListWidget(QtGui.QListWidget):
	entitylist_selectionChanged = QtCore.pyqtSignal(list)
	__debug = qshot.loggers.register_logger(_LOGNAME+'.EntityListWidget').debug

	def __init__(self, parent, projectname='', height=None, config_page=None, **swallow):
		self.__debug('')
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
		self.__debug('')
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
		self.__debug('')
		return map(unicode, self.selectedItems())

	def selected_entities(self):
		self.__debug('')
		return [x.DATA for x in self.selectedItems()]

	def selectionChanged(self, *x):
		mouse_state = QtGui.QApplication.instance().mouseButtons()
		if mouse_state==Qt.LeftButton:
			# user is probably drag selecting, so shouldnt update nowm but deal w that later
			print 'Qt.LeftButton', Qt.LeftButton

		#self.setCurrentRow(self.selectedIndexes()[0].row())
		super(EntityListWidget, self).selectionChanged(*x)
		self.entitylist_selectionChanged.emit(self.selectedNames())

	def clear_selection(self, blockSignals=False):
		self.__debug('')
		self.blockSignals(blockSignals)
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selectionChanged.emit([])

	def mouseMoveEvent(self, event):
		item_under_mouse = self.itemAt(event.pos())
		if item_under_mouse:
			self.setStatusTip(item_under_mouse.text())
			self.setToolTip(item_under_mouse.text())
		super(EntityListWidget, self).mouseMoveEvent(event)

##	def mouseReleaseEvent(self, event):
##		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
##		of ``selectionChanged`` to avoid firing while the user is drag selecting
##		multiple rows.'''
##		self.__debug('emit entitylist_selectionChanged')
##		super(EntityListWidget, self).mouseReleaseEvent(event)
##		self.entitylist_selectionChanged.emit(self.selectedNames())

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

	def __init__(self, parent=None, what='', name='', values=None, height=None,
	             show_count=False, **swallow):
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
			self.listWidget.signal_selectionChanged.connect(self.set_box_dirty)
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
		self.listWidget.signal_selectionChanged.connect(
		    lambda: self.signal_box_changed_2015.emit())

		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5,15,5,5)

	def load(self, values):
		self.__debug('')
		self.listWidget.load(values)

	def clear_selection(self, blockSignals):
		self.listWidget.blockSignals(blockSignals)
		self.listWidget.clearSelection()
		self.listWidget.blockSignals(False)
		self.set_box_dirty(False)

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
			self.save_settings()
		super(FilterBox, self).hideEvent(event)


	def destroy(self):
		self.__debug('')
		super(FilterBox, self).destroy()

	def save_settings(self, settings=None):
		self.__debug('')
		import time
		tm = time.time()
		settings = settings or {}
		slected = [x.data(0) for x in self.listWidget.selectedItems()]
		if 'selected' not in settings:
			settings['selected'] = slected
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._WIDGETNAMEX, settings)
		#print 'save_settings_on_this', round(time.time()-tm, 3), self._WIDGETNAMEX

	def get_saved_settings(self):
		self.__debug('')
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self._WIDGETNAMEX, {})

	def apply_settings(self):
		self.__debug('')
		qsettings = self.get_saved_settings()
		slected = qsettings.get('selected')
		if slected:
			self.listWidget.selectByValue(0, slected, blockSignals=True)
			self.set_box_dirty(True)


class ListWidget(QtGui.QListWidget):
	"""This class is just total shit"""
	signal_selectionChanged = QtCore.pyqtSignal(str)

	def __init__(self, parent, what, values, show_count=False):
		super(ListWidget, self).__init__(parent)
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self.scrollBarWidgets
		self.setMovement(QtGui.QListWidget.Static);
		self.setResizeMode(QtGui.QListWidget.Adjust);
		#self.setFrameShape(QtGui.QFrame.NoFrame)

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
		for entry in values:
			if isinstance(entry,basestring):
				name = entry
				iconpath = None
			else:
				name, iconpath = entry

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
				self.signal_selectionChanged.emit(self.what)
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
		self.signal_selectionChanged.emit(self.what)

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
	    {'status': u'wish', 'code': u'q001.0', 'id': 1680L, 'title': u'Intro tunnel - K L appear'},
	    {'status': u'wish', 'code': u'q002.0', 'id': 2045L, 'title': u'Grevling i taket'},
	    {'status': u'wish', 'code': u'q002.5', 'id': 1677L, 'title': u'Go to bed'},
	    {'status': u'fin', 'code': u'q003.0', 'id': 1682L, 'title': u'Trainyard action, A leaves on train'},
	    {'status': u'wish', 'code': u'q004.0', 'id': 1689L, 'title': u'A on train - hit by light'},
	    {'status': u'wish', 'code': u'q005.0', 'id': 1672L, 'title': u'Wake up and fight'},
	    {'status': u'fin', 'code': u'q006.0', 'id': 1673L, 'title': u'Into tunell w flash lights'},
	    {'status': u'fin', 'code': u'q008.0', 'id': 1852L, 'title': u'Amanda awakes'},
	    {'status': u'fin', 'code': u'q008.4', 'id': 1853L, 'title': u'Rocking chair'},
	    {'status': u'wish', 'code': u'q008.7', 'id': 1854L, 'title': u'KL decide to help A'},
	    {'status': u'ip', 'code': u'q009.0', 'id': 2318L, 'title': u'Intro of Bergen'},
	    {'status': u'fin', 'code': u'q010.0', 'id': 1679L, 'title': u'R falls down stairs'},
	    {'status': u'ip', 'code': u'q011.0', 'id': 2001L, 'title': u'Ras enters lab with RoPzFe'},
	    {'status': u'wish', 'code': u'q012.0', 'id': 1683L, 'title': u'KL packing draisine'},
	    {'status': u'ip', 'code': u'q014.0', 'id': 2361L, 'title': u'God Morgen Norge'},
	    {'status': u'fin', 'code': u'q015.0', 'id': 1851L, 'title': u'KL brag about saving'},
	    {'status': u'fin', 'code': u'q015.5', 'id': 1671L, 'title': u'On draisine in tunell'},
	    {'status': u'wish', 'code': u'q016.0', 'id': 1674L, 'title': u'Train chase 1'},
	    {'status': u'rev', 'code': u'q016.5', 'id': 1675L, 'title': u'Train chase 2, railroad shift'},
	    {'status': u'ip', 'code': u'q017.0', 'id': 2374L, 'title': u'K forgot breaks'},
	    {'status': u'ip', 'code': u'q017.5', 'id': 2375L, 'title': u'INT train PizzRor see draisine'},
	    {'status': u'paused', 'code': u'q018.0', 'id': 2376L, 'title': u'train crash PizzRor follow tracks'},
	    {'status': u'rev', 'code': u'q019.0', 'id': 2092L, 'title': u'Draisine has no breaks'},
	    {'status': u'ip', 'code': u'q020.0', 'id': 2519L, 'title': u'Draisine lands enters whale'},
	    {'status': u'paused', 'code': u'q021.0', 'id': 2422L, 'title': u'Whale intestine after entry'},
	    {'status': u'paused', 'code': u'q022.0', 'id': 2423L, 'title': u' Roret Pizz on hill top'},
	    {'status': u'ip', 'code': u'q023.0', 'id': 2424L, 'title': u'Whale intesine shark'},
	    {'status': u'paused', 'code': u'q023.5', 'id': 2520L, 'title': u'Shark spits follow skeleton'},
	    {'status': u'ip', 'code': u'q025.0', 'id': 2490L, 'title': u'Ghost skjellet follow to exit'},
	    {'status': u'paused', 'code': u'q026.0', 'id': 2491L, 'title': u'Pizz Ror run out of whale'},
	    {'status': u'ip', 'code': u'q027.0', 'id': 2492L, 'title': u'Knutsen calls grevling behind bars'},
	    {'status': u'hld', 'code': u'q028.0', 'id': 2392L, 'title': u'Pizzatrynet and Roret enters castle'},
	    {'status': u'rev', 'code': u'q029.0', 'id': 1685L, 'title': u'G bites off nose'},
	    {'status': u'ip', 'code': u'q029.5', 'id': 1686L, 'title': u'G thrown down toilet'},
	    {'status': u'ip', 'code': u'q030.0', 'id': 2425L, 'title': u'Graater naar jeg vil part1'},
	    {'status': u'ip', 'code': u'q031.0', 'id': 2426L, 'title': u'Amanda looks for exit'},
	    {'status': u'rev', 'code': u'q032.0', 'id': 2427L, 'title': u'Graater naar jeg vil part2'},
	    {'status': u'ip', 'code': u'q033.0', 'id': 2521L, 'title': u'Amanda outside Tivoli'},
	    {'status': u'paused', 'code': u'q034.0', 'id': 2522L, 'title': u'KandL look for Amanda'},
	    {'status': u'paused', 'code': u'q035.0', 'id': 2493L, 'title': u'Ext whale pre-kick'},
	    {'status': u'paused', 'code': u'q036.0', 'id': 2494L, 'title': u'Knutsen kicks uvula'},
	    {'status': u'paused', 'code': u'q037.0', 'id': 2495L, 'title': u'Lud flies out of whale'},
	    {'status': u'ip', 'code': u'q038.0', 'id': 2496L, 'title': u'K and L land'},
	    {'status': u'ip', 'code': u'q039.0', 'id': 2097L, 'title': u'K&L and A discover Bergen'},
	    {'status': u'ip', 'code': u'q040.0', 'id': 2099L, 'title': u'KL fight on hill'},
	    {'status': u'ip', 'code': u'q041.0', 'id': 2428L, 'title': u'Rats find sack'},
	    {'status': u'ip', 'code': u'q042.0', 'id': 2429L, 'title': u'Rat colony capture'},
	    {'status': u'paused', 'code': u'q044.0', 'id': 2104L, 'title': u'K hurts his toes'},
	    {'status': u'rev', 'code': u'q046.0', 'id': 2337L, 'title': u'rat colony - crowning of grevling'},
	    {'status': u'ip', 'code': u'q047.0', 'id': 2294L, 'title': u'harpoon G rats A onto castle'},
	    {'status': u'paused', 'code': u'q049.0', 'id': 2295L, 'title': u'Rat prison EXT INT'},
	    {'status': u'rev', 'code': u'q052.0', 'id': 2081L, 'title': u'A sneaks into lab'},
	    {'status': u'rev', 'code': u'q052.3', 'id': 2082L, 'title': u'R serum on 1 rat'},
	    {'status': u'rev', 'code': u'q052.7', 'id': 2083L, 'title': u'R calls in rat army'},
	    {'status': u'rev', 'code': u'q053.0', 'id': 2055L, 'title': u'A saves Felle'},
	    {'status': u'ip', 'code': u'q054.0', 'id': 2378L, 'title': u'L cant enter castle no cash'},
	    {'status': u'paused', 'code': u'q055.0', 'id': 2379L, 'title': u'Pizza sees L telescope'},
	    {'status': u'ip', 'code': u'q056.0', 'id': 2377L, 'title': u'L fights Felle - L KO'},
	    {'status': u'ip', 'code': u'q058.0', 'id': 2391L, 'title': u'Savnevise 1'},
	    {'status': u'ip', 'code': u'q058.5', 'id': 2557L, 'title': u'Savnevise 2'},
	    {'status': u'ip', 'code': u'q059.0', 'id': 1684L, 'title': u'Urine Sample'},
	    {'status': u'ip', 'code': u'q060.0', 'id': 2338L, 'title': u'Dum og deilig'},
	    {'status': u'wtg', 'code': u'q061.0', 'id': 2339L, 'title': u'Eg vil te Bergen 1'},
	    {'status': u'wtg', 'code': u'q062.0', 'id': 2340L, 'title': u'Eg vil te Bergen 2'},
	    {'status': u'ip', 'code': u'q065.0', 'id': 2359L, 'title': u'Pizza on tower'},
	    {'status': u'rev', 'code': u'q067.0', 'id': 2096L, 'title': u'R is informed of mob arriving'},
	    {'status': u'ip', 'code': u'q068.0', 'id': 2113L, 'title': u'KL buy ticket into castle'},
	    {'status': u'rev', 'code': u'q071.0', 'id': 2091L, 'title': u'K L on torture target'},
	    {'status': u'ip', 'code': u'q072.0', 'id': 2110L, 'title': u'Statue used as ram'},
	    {'status': u'paused', 'code': u'q073.0', 'id': 2111L, 'title': u'R puts drill to A'},
	    {'status': u'ip', 'code': u'q075.0', 'id': 2115L, 'title': u'Bergensers over bridge'},
	    {'status': u'paused', 'code': u'q076.0', 'id': 2114L, 'title': u'KL hanging countdown'},
	    {'status': u'paused', 'code': u'q077.0', 'id': 2100L, 'title': u'Bergensers in stairs'},
	    {'status': u'hld', 'code': u'q085.0', 'id': 2101L, 'title': u'R sprays teh Bergensers'},
	    {'status': u'paused', 'code': u'q086.0', 'id': 2116L, 'title': u'Explot- Grevl emerges'},
	    {'status': u'ip', 'code': u'q087.0', 'id': 2117L, 'title': u'Grev steals serum'},
	    {'status': u'ip', 'code': u'q089.0', 'id': 2523L, 'title': u'L throws serum Rasp is KOd'},
	    {'status': u'ip', 'code': u'q091.0', 'id': 2524L, 'title': u'Amanda cures Bergensers'},
	    {'status': u'fin', 'code': u'q093.0', 'id': 2109L, 'title': u'rat prison liberation'},
	    {'status': u'ip', 'code': u'q095.0', 'id': 2105L, 'title': u'R kicks grevling runs off'},
	    {'status': u'paused', 'code': u'q097.0', 'id': 2525L, 'title': u'down stairs into space ship'},
	    {'status': u'rev', 'code': u'q098.0', 'id': 2334L, 'title': u'spaceship fight Ras turns to poop'},
	    {'status': u'paused', 'code': u'q099.0', 'id': 2380L, 'title': u'KL alone in space'},
	    {'status': u'hld', 'code': u'q100.0', 'id': 2526L, 'title': u'Felle turns off machine'},
	    {'status': u'ip', 'code': u'q102.0', 'id': 2527L, 'title': u'Bergensers bridge see Sun'},
	    {'status': u'paused', 'code': u'q104.0', 'id': 2528L, 'title': u'Int Lab shaking'},
	    {'status': u'rev', 'code': u'q106.0', 'id': 2529L, 'title': u'Rocket landed Big reunion'},
	    {'status': u'paused', 'code': u'q110.0', 'id': 2106L, 'title': u'Kanskje kommer KL part1'},
	    {'status': u'paused', 'code': u'q111.0', 'id': 2107L, 'title': u'Kanskje kommer KL grevling part2'},
	    {'status': u'ip', 'code': u'q112.0', 'id': 2108L, 'title': u'Kanskje kommer end shot part3'},
	    {'status': u'fin', 'code': u'q666.0', 'id': 2516L, 'title': u'Cycles Rats'},
	    {'status': u'fin', 'code': u'q667.0', 'id': 2517L, 'title': u'Cycles Bergensere'},
	    {'status': u'fin', 'code': u'q668.0', 'id': 2564L, 'title': u'Plakat Tunellhjem'}]


	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(270, 900)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                        config_page=config_page)
			self.sidebar.SEARCH_FIELD_UGLY_HACK = QtGui.QLineEdit()
			self.sidebar.sidebar_filters_changed.connect(self.onChanged_filters)
			widget.setLayout(self.sidebar.mainLayout)
			self.sidebar.mainLayout.insertWidget(0, self.sidebar.SEARCH_FIELD_UGLY_HACK)

			if config_page['page_type'] == 'Shot':
				self.sidebar.boxes['seqlist'].content.load(SEQS)

		def sequence_selected(self, selected):
			print 'sequence_selected', map(str, selected)

		def onChanged_filters(self, *x):
			print '-'*80
			filters = self.sidebar.get_filters()
			print pprint.pformat(filters)


	if not launch:
		return Demo
	Demo.launch(dark=True)