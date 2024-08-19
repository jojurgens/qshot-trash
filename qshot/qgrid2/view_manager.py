from __future__ import print_function, absolute_import
from qshot.qsix import long, unicode, range2

__all__ = ['ViewManager']

import os, time
import warnings
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore
from qshot import loggers
from . import view as _qgrid_view
from . import methods as _qgrid_methods
from . config import REFACTOR_2024
from . import config as _qgrid_config

if qshot.TYPE_CHECKING:
	from .controller import Controller
	from .model import TreeModel
	from qshot import qgrid

_icons = os.path.dirname(__file__) + '/ui/icons/'

class ViewManager(object):
	_log = loggers.getLogger('qshot.qgrid.ViewManager')
	_log.setLevel(_qgrid_config.LOGLEVELS['qshot.qgrid.ViewManager'])

	def __init__(
		    self, parent,
		    globalGridOptions2018 = None,
		    classes = None, # type: dict|None
		    controller = None, # type: qgrid.Controller|None
		    model = None, # type: qgrid.TreeModel|None
		    sortBy = '',
		    groupBy = '',
		    gridConfig = None,
		    setupLayout = True,
		    initialView = 'gridView',
		    parentName2018 = '',
		    **swallow
		):
		self._log.nag('')
		if REFACTOR_2024.dont_swallow and swallow:
			raise Exception('I swallowed')

		self._parent = parent
		self._globalGridOptions2018 = globalGridOptions2018
		self.classes = classes
		self.controller = controller  # type: qgrid.Controller
		self.gridConfig = gridConfig
		self.currentViewType = ''
		self.GROUPINGCOCK = None
		self.currentView = None  # type: qgrid.TreeView|qgrid.ListView # type: ignore

		self._parentName2018 = parentName2018

		self.setupTreeViews()
		if setupLayout:
			self.setupLayout(parent)
		self._vm_setLayout(initialView)

	def views(self):
		self._log.nag('')
		return self.gridView, self.boxView

	def setupTreeViews(self):
		self._log.debug('')
		args = {
			'parent': self._parent,
			'controller': self.controller,
			c.QGRID_CLASSES: self.classes,
			'model': self.controller.MODEL,
		    'gridConfig': self.gridConfig
		}
		klass = self.classes['View'] # type: _qgrid_view.ListView|_qgrid_view.TreeView
		self.gridView = klass(
			objectName2018=self._parentName2018+'/TrView',
			**args
		) # type: _qgrid_view.TreeView

		self.controller.MODEL.initialLoad = False
		if self.gridView._resizeHelper:
			self.gridView._resizeHelper._updateThumbnailSize()

		self.boxView = _qgrid_view.ListView(
			objectName2018=self._parentName2018+'/LstView', **args
		) # type: qgrid.ListView
		self.boxView.setModel(self.controller.MODEL)

	def parent(self):
		return self._parent

	def updateViews(self, model, groupBy='', sortBy='', sort=True, **swallow):
		if REFACTOR_2024.dont_swallow and swallow:
			raise Exception('I swallowed')
		self._log.debug('')
		model.settingModel = True
		self.gridView.setModel(model)
		self.boxView.setModel(model)
		del(model.settingModel)

	def clear(self, clear_model=False):
		qshot.RAISE_HELL("ViewManager.clear()")
		if clear_model:
			self.controller.clear()
		else:
			# clear each view. This preserves the model data. Not sure why we would
			# want that but hey. Maybe we shouldn't clear the model at all.
			# Test that later
			self.gridView.clear()
			self.boxView.clear()

	def setupLayout(self, parent):
		self._log.nag('')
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

			self.bottomLabel.linkActivated.connect(
			    lambda: self.controller.signal_reload_no_limit_for_fucks_sake.emit())

			self.verticalLayout.addWidget(self.bottomBar)
			self.bottomBar.hide()

		return self.mainLayout

	def setLayout(self, which, secret=''):
		if not secret:
			qshot.RAISE_HELL('ViewManager.setLayout')
		self._log.nag('')
		which = which or 'gridView'

		if which==self.currentViewType:
			if which=='gridView':
				self.currentView = self.gridView
			elif which in ('boxView', 'cardView'):
				self.currentView = self.boxView
			return

		self.currentViewType = which

		if which=='gridView':
			if self.gridView.parent():
				# Stop widget from popping up for a brief moment during
				# gui build, before it has been parented
				self.gridView.setVisible(True)
			self.boxView.setVisible(False)
			self.currentView = self.gridView

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(True)
				self.toolbar.groupingButton.setEnabled(True)
			if hasattr(self, '_treeViewGrouping'):
				self.controller.setGroupingNEW(self._treeViewGrouping)
				del self._treeViewGrouping

		elif which in ('boxView', 'cardView'):
			self.controller.MODEL.groupable = False

			self.gridView.setVisible(False)
			if self.boxView.parent():
				# Stop widget from popping up for a brief moment during
				# gui build, before it has been parented
				self.boxView.setVisible(True)
			self.currentView = self.boxView

			self.boxView.delegate.FISKEFEST = which=='cardView'

			if hasattr(self, 'toolbar'):
				self.toolbar.columnVisButton.setEnabled(False)
				self.toolbar.groupingButton.setEnabled(False)

			# TODO: update view totally, don't crash with persistent model pain?
			grouping = self.controller.gridGrouping()
			if grouping:
				self.controller.MODEL._modelClear()
				self.controller.MODEL.modelGroupBy2 = None
				self.controller.MODEL.setupModelData(caller='ViewManager.setLayout')
				self._treeViewGrouping = grouping
	_vm_setLayout = lambda slf, *x, **xx: slf.setLayout(secret='21erq', *x, **xx)

	def view(self): return self.controller.VIEW
	def data(self): return self.controller.DATA
	def model(self): return self.controller.MODEL
	def columns(self): return self.controller.COLUMNS

	def setThumbSize(self, size):
		self._log.debug('')
		self.boxView.setThumbSize(size)

	def connect(self, signalName, callback):
		self._log.debug('')
		for view in self.views():
			if hasattr(view, signalName):
				getattr(view, signalName).connect(callback)

	if qshot._NAVIGATION_HELPER:
		def __view_commands(self): pass

	def getSelected(self, secret=''):
		if not secret: qshot.RAISE_HELL('ViewManager.getSelected')
		return self.currentView.getSelected()
	_vm_getSelected = lambda slf, *x, **xx: slf.getSelected(secret='skdjkdj', *x, **xx)

	def getIndexes(self, secret=''):
		if not secret: qshot.RAISE_HELL('ViewManager.getIndexes')
		return self.currentView.getIndexes()
	_vm_getIndexes = lambda slf, *x, **xx: slf.getIndexes(secret='d1dd', *x, **xx)

	def getSelectedIndexes(self, secret=''):
		if not secret: qshot.RAISE_HELL('ViewManager.getSelectedIndexes')
		return self.currentView.getSelectedIndexes()
	_vm_getSelectedIndexes = lambda slf, *x, **xx: slf.getSelectedIndexes(secret='d1d1d', *x, **xx)

	def setAcceptDrops(self, *x):
		[v.setAcceptDrops(*x) for v in self.views()]

	def setSelectionMode(self, mode, secret=''):
		if not secret: qshot.RAISE_HELL('ViewManager.setSelectionMode')
		[v.setSelectionMode(mode) for v in self.views()]
	_vm_setSelectionMode = lambda slf, *x, **xx: slf.setSelectionMode(secret='qddeq1d', *x, **xx)

	def selectRows(self, *args, **kwargs):
		"""Select rows by index or row number"""
		self.currentView.selectRows(*args, **kwargs)

	def selectRowsById(self, ids, emitSelectionChanged=False,
					   highlight = None, # not implemented
					   highlightColor = None, # not implemented
					   scrollTo = True,
					   *barf,  **swallow):
		# TODO 2020: Clean this, make a generic function to get indexes in groups; make recursive
		if barf:
			qshot.RAISE_HELL('wrong arguments to selectRowsById')
		if swallow:
			qshot.RAISE_HELL('wrong arguments to selectRowsById')
			emitSelectionChanged = swallow['emit_selection_changed']
		if isinstance(ids, (int, long)):
			ids = [ids]
		model = self.currentView.model()

		indexes = []
		if not all([isinstance(x, QtCore.QModelIndex) for x in ids]):
			allIndexes = _qgrid_methods.getViewIndexes(self.currentView, caller='ViewManager.selectRowsById')
			for index in allIndexes:
				item = index.internalPointer()  # type: qgrid.TreeItem
				if item.isGroupingRow:
					for i in range2(model.rowCount(index)):
						childIndex = index.child(i, 0)
						childItem = childIndex.internalPointer()
						if childItem.isGroupingRow:
							print('selectRowsById: Multi grouping not implemented')
						elif childItem.sourceData['id'] in ids:
							indexes.append(childIndex)
				elif item.sourceData['id'] in ids:
					indexes.append(index)
		else:
			indexes = ids

		_qgrid_methods.selectIndexes(self.currentView, indexes, scrollTo=scrollTo,
		                             blockSignals=not emitSelectionChanged)

	# reloadRefactor
	def scrollToById(self, ids):
		assert qshot.constants.QGRID_UPDATEROWS
		#self._log.debug('%s - Scroll to id %s' % (self.__name__, ids))
		if isinstance(ids, (int, long)):
			ids = [ids]
		scrollToIndex = None
		# todo: try to do this on first AND last row
		# todo: Have a Controller.ensureVisible() method
		#if self.currentViewType!='gridView':
		#
		#	return
		#else:
		# fixme: test if this works with BoxView
		view = self.currentView
		for index in view.getIndexes('PageGrid.scrollToById'): # index = self.view2().getIndexes()[0]
			item = index.internalPointer()  # type: qgrid.TreeItem
			if item.isGroupingRow:
				continue
			id = item.itemRowSourceData['id']
			if id==ids[0]:
				scrollToIndex = index
				break
		if scrollToIndex:
			view.scrollTo(scrollToIndex, QtGui.QAbstractItemView.EnsureVisible)

	def selectRowsByKey(self, key, values, blockSignals=False):
		_qgrid_methods.selectRows(self, key, values, blockSignals)

	def selectAll(self, secret=''):
		if not secret: qshot.RAISE_HELL('ViewManager.selectAll')
		self.currentView.selectAll()
	_vm_selectAll = lambda slf, *x, **xx: slf.selectAll(secret='qddqdq', *x, **xx)

	##def clearSelection(self):
	##	if not focusedOnly or self.currentView.hasFocus():
	##		self.currentView.clearSelection()

	def blockSignals(self, state, secret=''):
		if not secret: qshot.RAISE_HELL('ViewManager.blockSignals')
		self.gridView.blockSignals(state)
		self.boxView.blockSignals(state)
	_vm_blockSignals = lambda slf, *x, **xx: slf.blockSignals(secret='dqd122', *x, **xx)

	def _setDebugToolTip(self):
		tips = []
		for what, view in [('grid', self.gridView),
						   (' box', self.boxView)]:
			model = view.model()
			tips.append('''
			<h3>{what} view:</h3>
			<br><b>{view}</b> {view_id} {view_name}
			<br><b>{model}</b>
			<br>{model_id} / {model_name}
			<br>model grouping: {model_grouping}
			<br>model sorting: {model_grouping}
			<br><b>{grp}</b>
			<br>{grp_id} / {grp_name}
			'''.format(what      = what,
					   view      = str(view).replace('<', '&lt;').replace('>', '&gt;'),
					   view_id   = id(view),
					   view_name = view.objectName(),
					   model      = str(model).replace('<', '&lt;').replace('>', '&gt;'),
					   model_id   = id(model),
					   model_name = model.objectName(),
					   model_grouping = model.modelGroupBy2,
					   model_sorting = model.modelSortConfig,
					   grp        = str(model.store).replace('<', '&lt;').replace('>', '&gt;'),
					   grp_id     = id(model),
					   grp_name   = model.objectName()
					   ).strip())
		def tr(k,v):
			return u'<tr> <td><b>%s</b></td> <td>%s</td> </tr>' % (k,v)
		gridConfigs = ['<table>']
		for k in sorted(self.controller.gridConfig):
			gridConfigs.append(tr(k, unicode(self.gridConfig[k])[:100]))
		gridConfigs.append('</table>')
		tips.append('''
		    <h3>Controller:</h3>
		        <br>grouping: {ctrl_grouping}
		    <h4>GridConfig:</h4>
		        <br>grid config: {gridconfig}
		    '''.format(
				   ctrl_grouping = self.controller.gridGrouping(),
				   gridconfig = '\n'.join(gridConfigs)
			))
		tip = '\n'.join(tips) + '<font color=blue>ViewManager._setDebugToolTip()'
		self.gridView.setToolTip(tip)
		self.boxView.setToolTip(tip)
