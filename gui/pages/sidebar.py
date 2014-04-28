# -*- coding: utf-8 -*-
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True
import qshot
import qshot.qgrid.methods
import qshot.config as CONFIG
import qshot.gui.taskfilters as taskfilters
import qshot.qt.widgets.stateful as stateful
import qshot.loggers

# page
class SideBar(stateful.StatefulScrollArea):
	page_type = None
	sidebar_filters_changed = QtCore.pyqtSignal()
	__debug = lambda *x: x
	def __init__(self, parent, _WIDGETNAMEX='', config_page=None):
		self.__debug('')
		self.DICT = self.__dict__
		_WIDGETNAMEX = _WIDGETNAMEX or config_page['name'] + '/SideBar'

		super(SideBar, self).__init__(parent, _WIDGETNAMEX, config_page)
		self._projectname = config_page['projectname']
		self.boxes = {}
		self.accordions = {}

		self.build()

	def build(self):
		self.__debug('')
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)
		#self.gui = SidebarUi(parent)

		self.mainLayout = QtGui.QVBoxLayout(self)
		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.insertWidget(0, QtGui.QLabel('SideBar.mainLayout'))

		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(0)
		self.frame = self
		self.mainLayout.setContentsMargins(5,5,0,5) # l t r b

		acc = self.accordion_widget = accordion.AccordionWidget(self)
		acc.WIDGETNAME = \
		    '{projectname}_{page_type}/AccordionWidget'.format(**self.config_page)

		acc.setFrameShape(QtGui.QFrame.NoFrame)
		acc.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		acc.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

		self.mainLayout.insertWidget(0, self.accordion_widget)

		if CONFIG.SIDEBAR_DARK and QtGui.QApplication.instance().dark:
			import qshot.qgrid._dependencies.darkscheme as scheme
			palette = self.palette()
			sidebar_color = QtGui.QColor(*scheme.SIDEBAR)
			box_color = QtGui.QColor(*scheme.SIDEBAR_BOX_CONTENT)

			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, sidebar_color)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, sidebar_color)
			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, box_color)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, box_color)
			self.frame.setPalette(palette)

		self.add_items()

	def has_filters(self):
		self.__debug2('')
		fltr = self.get_filters()
		return fltr is not {}

##	def _emit_signal(self, signal, *args):
##		self.__signal('Sidebar emit %s(%s)' % (signal, args))
##		signal.emit()

	def _emit_filters_changed(self):
		self.sidebar_filters_changed.emit()



##class SidebarUi(QtGui.QScrollArea):
##	def __init__(self, parent):
##		super(SidebarUi, self).__init__(parent)
##		self.setupUi(self)
##		self.setFixedWidth(190)
##		#self.initSlots()
##
##	def setupUi(self, parent):
##		super(SidebarUi, self).setupUi(parent)
##
##		self.field_qube_status_blocked.setIcon(qicons.balls.yellow.getQIcon())
##		self.field_qube_status_pending.setIcon(qicons.balls.grey.getQIcon())
##		self.field_qube_status_failed.setIcon(qicons.balls.red.getQIcon())
##		self.field_qube_status_killed.setIcon(qicons.balls.red.getQIcon())
##		self.field_qube_status_running.setIcon(qicons.balls.green.getQIcon())
##		self.field_qube_status_complete.setIcon(qicons.balls.blue.getQIcon())


class Box(QtGui.QFrame):
	changed = QtCore.pyqtSignal()

	def __init__(self, parent, entity_type, projectname, **kwargs):
		super(Box, self).__init__(parent)
		if projectname in ('Shot','Asset'):
			raise Exception('Suck my duck, Mr Bojangles')
		self._projectname = projectname
		self._entity_type = entity_type
		self._kwargs = kwargs
		self.build()

		CONFIG._set_frame(self, '9392 - sidebar.Box')


	def build(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b


##		buttonLayout = QtGui.QHBoxLayout()
##		buttonLayout.setSpacing(0)
##		buttonLayout.setMargin(0)
##		self.mainLayout.addLayout(buttonLayout)
##
##		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
##		buttonLayout.addItem(spacerItem)
##
##		self.menuButton = QtGui.QPushButton(self)
##		self.menuButton.setMaximumSize(QtCore.QSize(15, 15))
##		self.menuButton.setFlat(True)
##		self.menuButton.setText(u'▼')
##		buttonLayout.addWidget(self.menuButton)
##
##
##		self.clearButton = QtGui.QPushButton(self)
##		self.clearButton.setMaximumSize(QtCore.QSize(15, 15))
##		self.clearButton.setFlat(True)
##		self.clearButton.setText('x')
##		buttonLayout.addWidget(self.clearButton)



class Box_TaskFilters(Box):
	def build(self):
		super(Box_TaskFilters, self).build()

		self.content = taskfilters.TaskFilters(self, self._entity_type, None,
		                                       self._projectname)
		self.mainLayout.addWidget(self.content)


class EntityListWidget(QtGui.QListWidget):
	entitylist_selection_changed = QtCore.pyqtSignal(list)

	def __init__(self, parent, projectname='', height=None):
		super(EntityListWidget, self).__init__(parent)
		CONFIG._set_tooltip(self, '0653 - EntityListWidget')

		if height:
			self.setMinimumSize(QtCore.QSize(0, height))
			self.setMaximumSize(QtCore.QSize(6666, height))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		self.setMouseTracking(True)
		#self.setAlternatingRowColors(True)

	def fill(self, items):
		pass

##	def select_items(self, names):
##		pass

	def selectedNames(self):
		return map(unicode, self.selectedItems())

##	def selectionChanged(self, *x):
##		mouse_state = QtGui.QApplication.instance().mouseButtons()
##
##		if mouse_state==Qt.NoButton:
##			print 'Qt.NoButton', Qt.NoButton
##		if mouse_state==Qt.LeftButton:
##			print 'Qt.LeftButton', Qt.LeftButton
##		if mouse_state==Qt.RightButton:
##			print 'Qt.RightButton', Qt.RightButton
##
##		super(EntityListWidget, self).selectionChanged(*x)
##		self.entitylist_selection_changed.emit(self.selectedNames())

	def mouseReleaseEvent(self, event):
		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
		of ``selectionChanged`` to avoid firing while the user is drag selecting multiple rows.'''
		super(EntityListWidget, self).mouseReleaseEvent(event)
		self.entitylist_selection_changed.emit(self.selectedNames())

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

	def wheelEvent(self, event):
		'''Cancel scrolling when user reaches end of list, to avoid scrtolling parent page'''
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
	sig_filterbox_clear_selection = QtCore.pyqtSignal()
	sig_filterbox_filters_changed = QtCore.pyqtSignal()

	def __init__(self, parent, values, height=None):
		#self._column = column
		self.DATA = self.__dict__
		self.values = values
		#self.content = self
		#self.checkboxes = {}
		#self.all_shit = []
		super(FilterBox, self).__init__(parent, '', '')
		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

	def build(self):
		super(FilterBox, self).build()
		_fromUtf8 = str
		#self.grid = FAEN_I_HELVETE(self.values)
		self.listWidget = ListWidget(self, self.values)
		self.listWidget.signal_selection_changed.connect(
		    lambda: self.sig_filterbox_filters_changed.emit())

		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5,15,5,5)


class ListWidget(QtGui.QListWidget):
	"""This class is just total shit"""
	signal_selection_changed = QtCore.pyqtSignal()

	def __init__(self, parent, values):
		super(ListWidget, self).__init__(parent)
		self.scrollBarWidgets
		self.setMovement(QtGui.QListWidget.Static);
		self.setResizeMode(QtGui.QListWidget.Adjust);
		self.setFrameShape(QtGui.QFrame.NoFrame)

		#self.setMouseTracking(True)
		#self.setAlternatingRowColors(True)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		#self.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		#self.itemClicked.connect(self.listItemClickedX)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False

		import qshot.qt.darkscheme#_dependencies.window2 as qtwindow
		colorScheme = qshot.qt.darkscheme.DarkScheme()
		colorScheme.applyViewScheme(self)


##		self.itemClicked.connect(self.fuckYOU)
##		self.clicked.connect(self.fuckYOU)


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
				self.signal_selection_changed.emit()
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

##		print self.previous_selection
##		print current_selection
##		if current_selection == self.previous_selection:
##			print 'Selection not changed'
##			return
##		selected_indexes   = selected.indexes()
##		deselected_indexes = deselected.indexes()
		#print 'selectionChanged', len(selected_indexes), len(deselected_indexes)

		self.previous_selection = sorted([x.text() for x in self.selectedItems()])
##
##		if deselected_indexes >= selected_indexes and selected_indexes:
##			self.clearSelection()
##			self.setSelection(selected_indexes[0])
##
##		#if len(deselected
		self.signal_selection_changed.emit()

	def selectByValue(self, column, values):
		indexes = []
		model = self.model()
		for rownum in range(model.rowCount()):
			index = model.index(rownum, 0)
			if index.data() in values:
				#print rownum, index, index.data()
				indexes.append(index)

		qshot.qgrid.methods.selectRows(self, indexes)




def _demo(sidebar_class, **kwargs):
	from qshot.qgrid._dependencies.window3 import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(250, 900)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                        config_page={'projectname':
			                                     'test', 'name':'kkdkdk',
			                                     'page_type':'dkdkdkd'})
			widget.setLayout(self.sidebar.mainLayout)

		def sequence_selected(self, selected):
			print map(str, selected)


	Demo.launch(dark=True)