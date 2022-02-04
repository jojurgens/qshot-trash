from __future__ import print_function
import pprint

from qshot.qt import QtGui, Qt, QtCore
q = QtGui

import qshot
from qshot import constants as c
from qshot import loggers
import qshot.config as CONFIG
import qshot.qt.projexui.xtreewidget as xtree
#import projexui.widgets.xtreewidget.xtreewidget as xtree

import qshot.qgrid.methods as qgrid_methods
import qshot.gui.sidebar.sidebar_filters as sbf
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2

MAIN_COLUMN = 1
_PREFSLOG = loggers.getLogger('qshot.PREFS.sidebar_box')
class XTreeFilterBox(sidebar_box2.Box2):
	"""
	Copy of ListFilterBox. Cleani out various trash, then we'll make it more standalone
	"""
	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(self, parent,
	             what = '',
	             values = None,
	             dataGetter = None,
	             height = None,
	             boxObjectName = '',
	             setHeightFromItemCount = True,
	             setHeightFromItemCount_heightFactorDamnit = 16,
	             maximumHeight = None,
	             appPrefsPassToBox = None,
	             config_page = None,
	             **kwargs):
		if qshot.DEBUGMODE: self.DICT = self.__dict__

		#TODO: The `what` argument decides which db column to populate list with
		assert parent is not None
		for k in ('what','boxObjectName'):
			assert isinstance(locals()[k], basestring), TypeError(k)

		if not what:
			if 'code' in kwargs:
				what = kwargs.pop('code')
			else:
				raise qshot.exc.ArgumentError('what')

		self.values = values
		self.what = what
		self.dataGetter = dataGetter

		sidebar_box2.Box2.__init__(self,
								   parent = parent, # super
								   config_page = config_page,
								   boxObjectName = boxObjectName,
								   appPrefsPassToBox = appPrefsPassToBox)

		self._log = loggers.getLogger('qshot.SIDEBAR.XTreeFilterBox.%s' % self.__class__.__name__)
		self._log.debug('XTreeFilterBox/%s.__init__' % self.__class__.__name__)

		if setHeightFromItemCount:
			height = len(values) * 17
			if maximumHeight and height>maximumHeight:
				height = maximumHeight
		elif maximumHeight:
			if height is None:
				height = maximumHeight
			else:
				qshot.RAISE_HELL('Only use maximumHeight when setHeightFromItemCount is True')
		if height:
			if height < 70:
				height = 70
			self.listWidget.setMinimumHeight(height)
			self.listWidget.setMaximumHeight(height)

	def populate(self, values=None, dataGetter=None, **kwargs):
		values = values or []
		if not values:
			if dataGetter:
				values = dataGetter(**kwargs)
			elif self.dataGetter:
				values = self.dataGetter(**kwargs)
		self.listWidget._populateXListFilterWidget(values)
	_populateXListFilterBox = lambda slf, *x, **xx: slf.populate(*x, **xx)

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		#self._log.nag2('')
		return sbf.ComboFilterBox__getCondition(self, caller, ignore=ignore,
		                                        returnEmpty=returnEmpty)

	def getGuiValues(self):
		#self._log.nag2('')
		if not self.what:
			raise RuntimeError('self.what not set on '+str(self))
		filter_operator = getattr(self, '_filter_operator', 'is')

		if hasattr(self, 'getSelected_2019'):
			# Refactor so that getGuiValues uses get_selected() instead of
			# selectedText(), since the latter just returns the gui display value,
			# which may be wrong - for example for status
			values = self.getSelected_2019()
		else:
			values = self.selectedText()

		return {self.what: {'code': self.what,
		                    'enabled': True,
		                    'negate': False,
		                    'operator': filter_operator,
		                    'value': values}}

	def set_box_dirty(self, state=None):
		if qshot.DEV2022:
			return # Cant remember what this is for
		self._log.debug('')
		if state is None:
		   self.dirty = len(self.listWidget.selectedItems()) > 0
		else:
		   self.dirty = state

	def hasFilters(self):
		self._log.debug('')
		return len(self.listWidget.selectedItems()) > 0

	def selectedText(self):
		return [x.text(MAIN_COLUMN) for x in self.listWidget.selectedItems()]

	def onSelectionChanged(self, data):
		self.signal_boxChanged_2018.emit()

	def buildBox(self):
		super(XTreeFilterBox, self).buildBox()
		self._log.debug('')
		self.mainLayout.setContentsMargins(5,15,5,5)

		from qshot.qt.widgets.lineEdit import ClearableLineEdit

		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')
		self.mainLayout.addWidget(self.searchLine)

		self.listWidget = XTreeFilterWidget(self, self.what, self.values)
		self.listWidget._selectionChanged.connect(self.onSelectionChanged)

		self.mainLayout.addWidget(self.listWidget)

		self.searchLine.textChanged.connect(lambda x: self.listWidget.filterItems(x))

	def loadListFilterBox(self, values):
		qshot.RAISE_HELL("Hey, you")
		self._log.debug('')
		self.listWidget.load(values)

	def loadBox(self, values):
		qshot.RAISE_HELL("Nice")
		self._log.debug('')
		self.listWidget.load(values)

	def load(self, values):
		qshot.RAISE_HELL('Well, hello there')
		self.loadBox(values)

	def clearSelection(self, blockSignals):
		self._log.debug('')
		self.listWidget.blockSignals(blockSignals)
		self.listWidget.clearSelection()
		self.listWidget.blockSignals(False)
		self.set_box_dirty(False)

	def _getSettingsData(self):
		_PREFSLOG.debug('Get prefs on %s' % self)
		selected = [x.data(MAIN_COLUMN, Qt.UserRole) for x in self.listWidget.selectedItems()]
		settings = {'listWidgetSelection': selected}
		return settings

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		_PREFSLOG.debug('')
		settings = settings or self._appPrefsPassToBox
		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)
		if not settings:
			_PREFSLOG.debug('No settings saved')
			return
		try:
			_PREFSLOG.debug(unicode(settings))
			if settings['listWidgetSelection']:
				self.listWidget.selectByValue(MAIN_COLUMN, settings['listWidgetSelection'],
					                          blockSignals=True)
				self.set_box_dirty(True)
			else:
				self.listWidget.clearSelection(blockSignals=True)
		except Exception as err:
			_PREFSLOG.exception(err)
			if qshot.DEV2022:
				self.app18.raise_exception(err)

		if not blockSignals:
			self.signal_boxfilters_changed.emit()


class XTreeFilterWidget(xtree.XTreeWidget):
	#signal_selectionChanged = QtCore.Signal(str)
	_log = loggers.getLogger('qshot.SIDEBAR.XTreeFilterWidget')

	def __init__(self, parent, what, values):
		super(XTreeFilterWidget, self).__init__(parent)
		self._log.debug('')
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
##		self.scrollBarWidgets
		#self.setFilteredColumns([0])
		self.header().hide()


		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverItems)
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))

##		self.setMovement(QtGui.QListWidget.Static);
##		self.setResizeMode(QtGui.QListWidget.Adjust)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setFocusPolicy(Qt.NoFocus)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False

		self._populateXListFilterWidget(values)

	def populate(self, values):
		self.clear()
		if not values:
			return

		for entry in values:
			if entry in (None, ''):
				name = 'unknown'
				iconpath = None
			elif isinstance(entry, basestring):
				name = entry
				iconpath = None
			elif isinstance(entry,dict):
				name = entry['name']
				iconpath = entry.get('icon')
			else:
				name, iconpath = entry

			# Not totaly sure about this - XTreeWidget displays first column but
			# filters on second? We're supposed to be able to call self.setFilteredColumns([0]),
			# but does that work?
			item = xtree.XTreeWidgetItem(self, [entry, entry])
			# This has the same effect
			#item.setData(0, Qt.DisplayRole, entry)
			#item.setData(1, Qt.EditRole, entry)
			#item.setData(0, Qt.UserRole, {'fuckBall': entry})
			# second columns is used for filtering??
			#item.setData(1, Qt.DisplayRole, entry)
	_populateXListFilterWidget = lambda slf, *x: slf.populate(*x)
	"""
	gitlog with icons. fix later

		for entry in values:
			if entry in (None, ''):
				name = 'unknown'
				iconpath = None
			elif isinstance(entry, basestring):
				name = entry
				iconpath = None
			elif isinstance(entry,dict):
				name = entry['name']
				iconpath = entry.get('icon')
			else:
				name, iconpath = entry

			# Not totaly sure about this - XTreeWidget displays first column but
			# filters on second? We're supposed to be able to call self.setFilteredColumns([0]),
			# but does that work?
			item = xtree.XTreeWidgetItem(self, [name])
			item.setData(1, Qt.UserRole, entry)
			if iconpath:
				item.setIcon(0, iconpath.QIcon)
			# This has the same effect
			#item.setData(0, Qt.DisplayRole, entry)
			#item.setData(1, Qt.EditRole, entry)
			#item.setData(0, Qt.UserRole, {'fuckBall': entry})
			# second columns is used for filtering??
			#item.setData(1, Qt.DisplayRole, entry)
	_populateXListFilterWidget = lambda slf, *x: slf.populate(*x)
	"""

	def load(self, values):
		self.loadListFilterWidget(values)

	def selectedShitBang(self):
		qshot.RAISE_HELL("Deprecayed")
		self._log.nag('')
		return [x.DADADATA for x in self.selectedItems()]

	def clearSelection(self, blockSignals=False):
		blocked = self.signalsBlocked()
		if blockSignals:
			self.blockSignals(True)
		super(XTreeFilterWidget, self).clearSelection()
		self.blockSignals(blocked)

	def selectionChanged(self, selected, deselected):
		"""
		This slot is called when the selection is changed. The previous selection
		(which may be empty), is specified by ``deselected``, and the new selection by
		``selected``.
		"""
		self._log.nag('')
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers == QtCore.Qt.ShiftModifier:
			# qt4/5 - Shift selection caused crashing in PySide at some point.
			self.model().layoutChanged.emit()
			selectedData = sorted([x.data(MAIN_COLUMN, Qt.UserRole) for x in self.selectedItems()])
			self._selectionChanged.emit(selectedData)
			return
		else:
			if self.signalsBlocked():
				return
			if self.BLOCK_YOU_FUCKER:
				return

			self.blockSignals(True)
			self.BLOCK_YOU_FUCKER = True

			selectedIndexes = self.selectedIndexes()
			selectedText = sorted([x.text(MAIN_COLUMN) for x in self.selectedItems()])
			selectedData = sorted([x.data(MAIN_COLUMN, Qt.UserRole) for x in self.selectedItems()])

			if len(selectedText)==1 and selectedText!=self.previous_selection:
				self.clearSelection()
				self.selectionModel().select(selectedIndexes[0],
											 QtGui.QItemSelectionModel.Select)

		# qt4/5 - Emitting layoutChanged caused crashing in PySide at some point.
		self.model().layoutChanged.emit()

		self.blockSignals(False)
		self.BLOCK_YOU_FUCKER = False
		self.previous_selection = selectedText
		self._selectionChanged.emit(selectedData)

	def selectByValue(self, column, values,
					  blockSignals=True, emitSignals=False, clearSelection=False):
		qshot.RAISE_HELL("Not implemented, man")
		if clearSelection:
			self.clearSelection(blockSignals=True)
		indexes = []
		model = self.model()
		for rownum in range(model.rowCount()):
			index = model.index(rownum, MAIN_COLUMN)
			if index.data() in values:
				indexes.append(index)
		self._log.debug(u'%i indexes - values=%s' % (len(indexes), unicode(values)))

		qgrid_methods.selectIndexes(self, indexes, blockSignals=True)
		if emitSignals:
			self._emitSelectionChanged()

##class XTreeFilterDelegate(xtree.XTreeWidgetDelegate):
##	"""Some overrides that will probably be merged into original ``xtree.XTreeWidgetDelegate``"""
##	pass


