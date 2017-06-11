import os, time
import warnings
from qshot.qt import QtGui, QtCore
from qshot.qt.QtCore import QSettings, QObject
from qshot.qt.QtGui import QMessageBox, QVBoxLayout, QListView
import qshot.loggers
import qshot.config as qsconfig
import config as qgrid_config
import view as qgrid_view

_icons = os.path.dirname(__file__) + '/ui/icons/'
SYNC_SELECTION = False
class ViewManager(object):

	__logname = 'qgrid.ViewManager'
	__info    = qshot.loggers.register_logger(__logname).info
	__debug   = qshot.loggers.register_logger(__logname).debug

	def __init__(self,
	             parent,
	             classes=None,
	             controller = None,
	             model = None,
	             sortBy = '',
	             groupBy = '',
	             gridConfig = None,
	             setupLayout = True,
	             initialView = 'gridView',
	             objectName = '',
	             MEGA = None,
	             **kwargs):
		self.__debug('')
		#assert parent is not None # oh but why
		if kwargs:
			self.__debug('ViewManager kwargs:' + unicode(kwargs))
		self._parent = parent
		self.classes = classes
		self.controller = controller
		self.APP = MEGA

		self.gridConfig = gridConfig

##		self.controller.MODEL = model
		self.which = ''
		self.GROUPINGCOCK = None
		self.currentView = None
		self._objectName = objectName

		self.setupTreeViews(**kwargs)

		if setupLayout:
			self.setupLayout(parent)
		self.setLayout(initialView)

	def views(self):
		self.__debug('')
		return self.gridView, self.boxView

	def setupTreeViews(self, **kwargs):
		self.__debug('')
		args = {
			'parent': self._parent,
			'controller': self.controller,
			'viewManager': self,
			'classes': self.classes,
			'model': self.controller.MODEL,
		    'gridConfig': self.gridConfig,
		    'objectName': self._objectName,
		    'MEGA': self.APP
			}
		self.gridView = self.classes['View'](**args)

		self.controller.MODEL.initialLoad = False
		self.gridView._updateThumbnailSize()

		self.boxView = qgrid_view.ListView(parent = self._parent,
		                                   controller = self.controller,
		                                   classes = self.classes,
		                                   gridConfig = self.gridConfig,
		                                   objectName = self._objectName)
		self.boxView.setModel(self.controller.MODEL)


	def parent(self):
		return self._parent

	def updateViews(self, model, groupBy='', sortBy='', sort=True, **kwargs):
		self.__debug('')

		model.settingModel = True
		self.gridView.setModel(model)
		self.boxView.setModel(model)
		del(model.settingModel)

		columns = self.columns()
		colnames = columns.getColumnNames()
		#initial_sort = self.sett
##		for sortKey in ('code', 'name', 'Name'):
##			if sortKey in colnames:
##				colnum = columns.get(sortKey)['num']
##				self.__debug('do initial model sort by %s/%i' % (sortKey,colnum))

# removed for qt5
##		self.gridView.rowCountChanged.emit(len(self.controller.DATA))
##		(QtCore.SIGNAL("rowCountChanged(int)"),
##		                   len(self.controller.DATA)) # deprecate?
	def clear(self, clear_model=False):
		self.__debug('')
		#print DeprecationWarning('ViewManager.clear()')
		if clear_model:
			self.controller.clear()
		else:
			# clear each view. This preserves the model data. Not sure why we would
			# want that but hey. Maybe we shouldn't clear the model at all.
			# Test that later
			self.gridView.clear()
			self.boxView.clear()


	def setupLayout(self, parent):
		self.__debug('')
		self.mainLayout = QtGui.QVBoxLayout()
		self.mainLayout.setContentsMargins(0, 0, 0, 0) # left top right bottom
		self.mainLayout.setSpacing(6)

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setContentsMargins(0, 0, 0, 0)
		self.verticalLayout.setSpacing(0)
		self.verticalLayout.addWidget(self.gridView)
		self.verticalLayout.addWidget(self.boxView)
		self.mainLayout.addLayout(self.verticalLayout)

		# bottom limit warning label
		self.bottomBar = QtGui.QWidget(self._parent)
		self.bottomBar.setMaximumHeight(25)

		l = QtGui.QHBoxLayout(self.bottomBar)
		l.setMargin(0)

		l.addItem(QtGui.QSpacerItem(1, 2, QtGui.QSizePolicy.Expanding,
		                            QtGui.QSizePolicy.Minimum))

		# bottom bar for grids - not in use, except on Task page (I think)
		self.bottomLabel = QtGui.QLabel('')
		if self.bottomLabel:
			self.bottomLabel.setOpenExternalLinks(False)
			self.bottomLabel.setStyleSheet('color: rgb(180,180,180);')
			l.addWidget(self.bottomLabel)
			self.bottomBar.setContentsMargins(0, 5, 20, 0)

			def SATAN_I_HELVETE(*x):
				self.controller.signal_reload_no_limit_for_fucks_sake.emit()
			self.bottomLabel.linkActivated.connect(SATAN_I_HELVETE)

			self.verticalLayout.addWidget(self.bottomBar)
			self.bottomBar.hide()

		return self.mainLayout


	def setLayout(self, which):
		self.__debug('')
		which = which or 'gridView'

		if which==self.which:
			if which=='gridView':#and self.currentView!=self.gridView:
				# bug: this isnt always set - at least not in shot details.set_values
				# Or maybe it wasn't a bug anyway, just me being stupid.
				# 2016-08-10 - i have NO idea what this means
				self.currentView = self.gridView
			elif which in ('boxView', 'cardView'):
				self.currentView = self.boxView
			return

		self.which = which
		self.currentViewType = which

		if which=='gridView':
			self.controller.MODEL.groupable = True
			self.gridView.show()
			self.boxView.hide()
			self.currentView = self.gridView

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(True)
				self.toolbar.groupingButton.setEnabled(True)

			if self.controller.grouping():
				self.controller.setGroupingNEW(self.controller.grouping(),
				                               'ViewManager.setLayout')

		elif which in ('boxView', 'cardView'):
			self.controller.MODEL.groupable = False

			self.gridView.hide()
			self.boxView.show()
			self.currentView = self.boxView

			self.boxView.delegate.FISKEFEST = which=='cardView'

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(False)
				self.toolbar.groupingButton.setEnabled(False)

			# TODO: update view totally, don't crash with persistsne model pain?
			if self.controller.grouping():
				self.controller.MODEL.clear(emitLayoutChanged=False)
				self.controller.MODEL.modelGroupBy = ''
				self.controller.MODEL.setupModelData()
		#self.switchViews.emit(which)

##	def onSwitchView(self, which):
##		if which=='treeView':
##			self.toolbar.groupingButton.setEnabled(True)
##		else:
##			self.toolbar.groupingButton.setEnabled(False)

	def view(self): return self.controller.VIEW
	def data(self): return self.controller.DATA
	def model(self): return self.controller.MODEL
	def columns(self): return self.controller.COLUMNS

	def setThumbSize(self, size):
		self.__debug('')
		self.boxView.setThumbSize(size)

	def connect(self, signalName, callback):
		self.__debug('')
		for view in self.views():
			if hasattr(view, signalName):
				getattr(view, signalName).connect(callback)


	def __view_commands():pass

	def getSelected(self):
		return self.currentView.getSelected()

	def getIndexes(self):
		return self.currentView.getIndexes()

	def getSelectedIndexes(self):
		return self.currentView.getSelectedIndexes()

	def setAcceptDrops(self, *x):
		[v.setAcceptDrops(*x) for v in self.views()]

	def setSelectionMode(self, mode):
		[v.setSelectionMode(mode) for v in self.views()]

	def selectRows(self, *args, **kwargs):
		"""Select rows by index or row number"""
		self.currentView.selectRows(*args, **kwargs)


	def selectRowsById(self, ids, emit_selection_changed=False,
	                   highlight=0, highlightColor=None):
		self.selectRowsByKey('id', ids, emit_selection_changed,
		                     highlight, highlightColor)

	def selectRowsByKey(self, key, values, blockSignals=False,
	                   highlight=0, highlightColor=None):
		"""Select rows by index or row number"""
		self.__debug('selectRowsByKey %s, %s' % (key, values[:10]))
		view = self.currentView
		if not values:
			view.clearSelection(blockSignals=blockSignals)
			return
		if not isinstance(values, (list, tuple)):
			raise TypeError('values must be list')
		if any([x is None for x in values]):
			# We can't reselect rows if id isnt set on all rows
			raise qshot.ArgumentError('some values are None')

		indexes = []
		for index in view.getRows(indexes=True):
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			rowValueNew = item.rowObject.getRowDataX(index=None, item=item, colConfigX=key)
			rowValue = item.getRowCellValue(key)
			assert rowValue == rowValueNew[3]['value']
			warnings.warn('sldlskdklsjklskjd')
			if rowValue in values:
				indexes.append(index)
##				items.append(item)

##		# OFF FOR NOW
##		if highlight:
##			for it in items:
##				for cell in it.itemData:
##					cell.highlightCell(self.model(), color=highlightColor,
##					                   duration=highlight, blockSignals=True)

		view.clearSelection(blockSignals=True)
		view.selectRows(indexes, blockSignals=blockSignals)


	def selectAll(self):
		self.currentView.selectAll()

	def clearSelection(self):
		if not focusedOnly or self.currentView.hasFocus():
			self.currentView.clearSelection()

	def blockSignals(self, state):
		self.gridView.blockSignals(state)
		self.boxView.blockSignals(state)