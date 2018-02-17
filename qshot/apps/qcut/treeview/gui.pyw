import time
import qshot.lib.helpers as h
from _import_modules import *
from _import_modules import _QBrush, _QColor, _QFont, _QModelIndex, _QSize
import menus
from view import *
from model import *
import data
import qshot.qt.window as qt_window

def log(text):
	pass

class TreeController(object):
	def __init__(self, model, view, window, app_id):
		self.MODEL = model
		self.VIEW = view
		self.window = window
		self._app_id = app_id

##	def insertChild(self): # qt unchanged
##		index = self.VIEW.selectionModel().currentIndex()
##		model = self.VIEW.model()
##
##		if model.columnCount(index) == 0:
##			if not model.insertColumn(0, index):
##				return
##
##		if not model.insertRow(0, index):
##			return
##
##		for column in range(model.columnCount(index)):
##			child = model.index(0, column, index)
##			model.setData(child, "[No data]", Qt.EditRole)
##			if model.headerData(column, Qt.Horizontal) is None:
##				model.setHeaderData(column, Qt.Horizontal,
##								    "[No header]", Qt.EditRole)
##
##		self.VIEW.selectionModel().setCurrentIndex(model.index(0, 0, index),
##				                                   QtGui.QItemSelectionModel.ClearAndSelect)
##		#self.window.updateActions()

##	def insertColumn(self): # qt unchanged
##		model = self.VIEW.model()
##		column = self.VIEW.selectionModel().currentIndex().column()
##
##		changed = model.insertColumn(column + 1)
##		if changed:
##			model.setHeaderData(column + 1, Qt.Horizontal,
##						        "[No header]", Qt.EditRole)
##
##		#self.window.updateActions()
##
##		return changed

##	def insertRow(self): # qt unchanged
##		index = self.VIEW.selectionModel().currentIndex()
##		model = self.VIEW.model()
##
##		if not model.insertRow(index.row()+1, index.parent()):
##			return
##
##		self.window.updateActions()
##
##		for column in range(model.columnCount(index.parent())):
##			child = model.index(index.row()+1, column, index.parent())
##			model.setData(child, "[No data]", Qt.EditRole)
##
##
##	def removeColumn(self): # qt unchanged
##		model = self.VIEW.model()
##		column = self.VIEW.selectionModel().currentIndex().column()
##
##		changed = model.removeColumn(column)
##		if changed:
##			self.window.updateActions()
##
##		return changed
##
##	def removeRow(self): # qt unchanged
##		index = self.VIEW.selectionModel().currentIndex()
##		model = self.VIEW.model()
##
##		if (model.removeRow(index.row(), index.parent())):
##			self.window.updateActions()



#class TreeGui(qt_window.MainWindow):
class TreeGui(qtlib_window.q_MainWindow):
	'''Window containing a TreeView.'''
	# used for window title; override in sub classes
	name = 'TreeViewWindow'

	# used when saving gui settings; override in sub classes
	_app_id = ('qScripts','qCut 2.0b qtreegui')

	windowIcon = r'S:\pipeline\qScripts\qScripts_jj\qscripts\packages\gui\resources\icons\columns.gif'

	def __init__(self,
	             parent = None,
	             data = None,
	             groupBy = '',
	             addRemoveRows = True,
		         class_model = TreeModel,
	             class_view = TreeView,
	             class_displaydata = data.DisplayData,
	             app=None, **kwargs):
		log('TreeGui.__init__')
		#self.fps = fps
		self.settings = None#QtCore.QSettings("MySoft", "Star Runner")
		#self.settings.setValue("mainwindow/size", win.size())


		#qtlib_window.q_MainWindow.__init__
		#try:
		super(TreeGui, self).__init__(parent=parent, showWindow=False, **kwargs)
		#except:
		#	qtlib_window.q_MainWindow.__init__(self, parent=parent, showWindow=False, **kwargs)

		self.class_view = class_view
		self.class_model = class_model
		self.class_displaydata = class_displaydata
		self._groupBy = groupBy
		self.kwargs = kwargs
		self.appOld = app

		# Set size of window, using size when window was closed last time, if that has been aved.
		# Do this before loading data; faster with really long lists
		self.setWindowSize()

		self.initData(data, groupBy)

		# Add grouping and columns visibility menus
		#self._initDisplayMenu()
		#self.buildQtMenu()
		self.setupToolbar()

		if not addRemoveRows and hasattr(self, 'actionsMenu'):
			self.actionsMenu.hide()

		self.initSlots_after()
		#self.setColumnWidths()
		self.setWindowTitle(data and len(data) or 0)
		self.setWindowIcon()

		self.applyPrefs(kwargs)
		self.window.show()

	def applyPrefs(self, kwargs):
		try:

			self.preferencesRead()
			self.COLUMNS.applyPrefs(self.prefs)

			# yeah yeah, move this where it belongs

			# This is done so that if we add new columns, the old ones will have their
			# preference setting applied, whereas the new ones hget their default
			# value.
			if 'columnWidths' in kwargs:
				prefs = self.prefs['columnWidths']
				widths = dict([(k,w) \
					    for k, w in kwargs['columnWidths'].items() if k not in prefs])
				if widths:
					self.VIEW.setColumnWidths(widths, resizeTheRest=False)

			# Stupid hack: couldn't show columns that are initially hidden, unless
			# they're *all* shown first. Deal with later
			self.VIEW._columnHideHack(self.prefs['columnsHidden'])
		except Exception as err:
			print 'error 373',err


	def initData(self, data, groupBy=None,  **kwargs):
		kwargs = kwargs or self.kwargs

		if groupBy:
			self._groupBy = groupBy
		elif not hasattr(self, '_groupBy'):
			self._groupBy = None

		self.VIEW = self.addView(data=data, groupBy=self._groupBy, **kwargs)
		self.VIEW.DADDY_HACK = self
		#self._proxyModel = self.VIEW.model()
		#self.MODEL = self.VIEW.MODEL
		self.controller = TreeController(self.MODEL, self.VIEW, self, self._app_id)


	def setWindowTitle(self, rowCount=0):
		self.window.setWindowTitle('%s (%s rows)' % (self.name, rowCount))

	def setWindowIcon(self, icon=None):
		icon = icon or self.windowIcon
		if not isinstance(icon, QtGui.QIcon):
			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(self.windowIcon))
		self.window.setWindowIcon(icon)

	def setWindowSize(self):
		# Read from prefs, if it's been stored previously
		# otherwise, use default (800x600)
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup("MainWindow")
		size = settings.value("size", _QSize(800, 600))
		pos = settings.value("pos", QtCore.QPoint(200, 200))

		try:
			# This works in Maya
			self.window.resize(size.toSize())
			self.window.move(pos.toPoint())
		except:
			# This works in standalone Python (on WinXP anyway)
			self.window.resize(size)
			self.window.move(pos)
		1


	def addView(self, data, groupBy, dataFormat='', **kwargs):
		self.VIEW = self.class_view(parent=self.gui.centralwidget,
		                            data=data,
				                    class_model = self.class_model,
				                    class_displaydata = self.class_displaydata,
				                    app = self.appOld,
				                    groupBy=groupBy,
		                            #fps = self.fps,
		                            **kwargs)
		self.gui.gridLayout.addWidget(self.VIEW)

		self.MODEL = self.VIEW.MODEL
		self.COLUMNS = self.MODEL.COLUMNS
		self.DATA = self.MODEL.DATA

		return self.VIEW

	def updateView(self, data, groupBy=None, sortBy=None, sort=True, **kwargs):
		'''Update the view/model with new data.'''
		# Todo: Whats the differene between doing this and just creating a new view
		# AND maybe we should just update the model as well; only replace the Data
		# instance
		self._data = data
		# Call equivalent method on TreeView to do actual work.
		self.VIEW.updateView(data, **kwargs)

		# dont forget, until we decrepate this stupidity
		self.MODEL = self.VIEW.MODEL
		self.COLUMNS = self.MODEL.COLUMNS
		self.DATA = self.MODEL.DATA
##		self.updateActions()

	def initSlots(self):
		'''Swallow call to initSlots from q_MainWindow. View must have been added
		by constructor before we can do this.'''
		pass

##	# define a slot with the same signature
##	@QtCore.pyqtSlot(int, _QModelIndex)
##	def onTreeViewRowClicked(self, index):
##		pass

	def initSlots_after(self):
		if not qshot._PYSIDE:
			self.gui.exitAction.triggered.connect(QtGui.qApp.quit)

		#self.VIEW.selectionModel().selectionChanged.connect(self.updateActions)
		#self.MODEL.layoutChanged.connect(self.layoutChanged)

##		if hasattr(self, 'menuView'):
##			self.menuView.aboutToShow.connect(self.updateActions)
##			self.insertRowAction.triggered.connect(self.controller.insertRow)
##			self.insertColumnAction.triggered.connect(self.controller.insertColumn)
##			self.removeRowAction.triggered.connect(self.controller.removeRow)
##			self.removeColumnAction.triggered.connect(self.controller.removeColumn)
##			self.insertChildAction.triggered.connect(self.controller.insertChild)

		if hasattr(self, 'action_Restore_Defaults'): # qCut: move from ui
			self.action_Restore_Defaults.triggered.connect(self.preferencesRestore)

##		QtCore.QObject.connect(self.VIEW, QtCore.SIGNAL("rowCountChanged(int)"),
##				               self.setWindowTitle)
##		#QtCore.QObject.connect(self.VIEW, QtCore.SIGNAL("rowClicked(QModelIndex)"),
##			#                      self.onRowClicked)
##		QtCore.QObject.connect(self.VIEW, QtCore.SIGNAL("rowClicked(QModelIndex)"),
##				               self.onRowClickedSLOT)

		#self.VIEW.rowClicked.connect(self.onRowClicked)

##		self.updateActions()

	def closeEvent(self, event):
		if 'maya' in sys.executable:
			event.ignore()
			self.window.hide()
			self.preferencesWrite()
		else:
			super(TreeGui, self).closeEvent(event)


##		if 1: # child window
##			if not hasattr(self, '_RESTORED_DEFAULTS'):
##				# If_RESTORED_DEFAULTS, that means the user just restored
##				# defaults. Dont save prefs if thats the case, so as not to
##				# write the current setting over again.
##				self.preferencesWrite()
##			event.accept()
##		else:
##			event.ignore()

##	def layoutChanged(self):
##		self.updateActions()

##	@QtCore.pyqtSlot(int, _QModelIndex)
##	def onRowClicked(self, index):
##		print 'window.onRowClicked', index

##	def _initDisplayMenu(self):
##		if not hasattr(self, 'actionPlaceholder1'): # qCut
##			return
##		self.actionPlaceholder1.setVisible(False)
##		self.actionPlaceholder2.setVisible(False)
##		return menus.MenuDisplay(view = self.VIEW,
##		                   columns = self.COLUMNS,
##				           parentLayout = self.window,
##		                   parentMenu = self.menuView,
##		                   columnMenu = self.menuColumns,
##		                   groupingMenu = self.menuGrouping,
##		                   )
##
	def _initDisplayMenuHACK(self, view, columns, parentLayout, parentMenu):
		return menus.MenuDisplay(view = view,
		                   columns = columns,
				           parentLayout = parentLayout,
		                   parentMenu = parentMenu)


	def setupToolbar(self):
		self.toolBarTop = menus.ToolbarTop(self.window, self)

##	def getStatusBarText(self):
##		rowIndex = self.VIEW.selectionModel().currentIndex()
##		row = rowIndex.row()
##		if not rowIndex.isValid():
##			return ''
##		rowData = rowIndex.internalPointer().itemData
##		column = self.VIEW.selectionModel().currentIndex().column()
##		if self.VIEW.selectionModel().currentIndex().parent().isValid():
##			key = self.COLUMNS.getColumnNames()[column]
##			data = rowData[column]
##			return ("Position: (%d,%d) - %s: %s" % (row, column, key, data))
##		else:
##			return ("Position: (%d,%d) in top level" % (row, column))


##	def updateActions(self): # orig from qt docs
##		self.VIEW.rowClicked.connect(self.onRowClicked)
##
##		hasSelection = not self.VIEW.selectionModel().selection().isEmpty()
##		hasCurrent = self.VIEW.selectionModel().currentIndex().isValid()
##		if hasattr(self, 'actionsMenu'):
##			self.removeRowAction.setEnabled(hasSelection)
##			self.removeColumnAction.setEnabled(hasSelection)
##
##			self.insertRowAction.setEnabled(hasCurrent)
##			self.insertColumnAction.setEnabled(hasCurrent)
##
##			if hasCurrent:
##				self.VIEW.closePersistentEditor(self.VIEW.selectionModel().currentIndex())
##
##		self.window.statusBar().showMessage(self.getStatusBarText())

	def preferencesWrite(self): # move to qtlib_window
		self.settings = QtCore.QSettings(*self._app_id)
		self.settings.beginGroup("MainWindow")
		self.settings.setValue("size", self.window.size())
		self.settings.setValue("pos", self.window.pos())
		self.settings.setValue('columnWidths', self.VIEW.getColumnWidths())
		self.settings.setValue('columnsHidden', self.VIEW.COLUMNS.getHidden())
		self.settings.setValue('columnsVisible',
		                       self.VIEW.COLUMNS.getColumnNames(hidden=False))
		self.settings.endGroup()

	def preferencesRead(self): # move to qtlib_window
		columnWidths = self.VIEW.getColumnWidths()
		self.prefs = {}

		self.settings = QtCore.QSettings(*self._app_id)
		self.settings.beginGroup("MainWindow")
##		size = self.settings.value("size", _QSize(400, 400))
##		pos = self.settings.value("pos", QtCore.QPoint(200, 200))

		try:
			for k in ('columnsHidden', 'columnsVisible'):
				self.prefs[k] = self.settings.value(k, [])
				self.prefs[k] = [v for v in self.prefs[k]]
		except Exception as err:
			print 'error 989', err
			self.prefs['columnWidths'] = {}
			return
		#def qvariant_to_dict(data
		# todo: handle default widths somewhere around here
		columnWidths = self.settings.value('columnWidths', {})
		#columnWidths = columnWidths.toMap() # from QVariant to python dict
		try:
			for k, v in columnWidths.items():
				columnWidths[str(k)] = v#.toInt()[0]
				del(columnWidths[k])
		except Exception as err:
			print 'error 234', err
			return
		self.VIEW.setColumnWidths(columnWidths)
		self.prefs['columnWidths'] = columnWidths

		self.settings.endGroup()

	def preferencesRestore(self): # move to qtlib_window
		self.settings = QtCore.QSettings(*self._app_id)
		self.settings.remove("MainWindow")
		self._RESTORED_DEFAULTS = True
		QtGui.QMessageBox.information(self.window,
		                    'Restored defaults',
		                    'Restart to see changes',
		                    QtGui.QMessageBox.Ok)