from __future__ import print_function
import pprint

from qshot.qt import QtGui, Qt, QtCore
q = QtGui

import qshot
from qshot import constants as c
from qshot import loggers
import qshot.config as CONFIG
import qshot.qt.projexui
import projexui.widgets.xtreewidget.xtreewidget as xtree

import qshot.qgrid.methods as qgrid_methods
##import qshot.qt.qthelpers as qth
##import qshot.qt.qtwidgets2 as qtw
##import qshot.qt.widgets.lineEdit as qtline
##import qshot.lib.debug
##import qshot.gui.sidebar.sidebar_comborow as comborow
##import qshot.gui.sidebar.sidebar_widgets as sbwidgets
import qshot.gui.sidebar.sidebar_filters as sbf
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2

_PREFSLOG = loggers.getLogger('qshot.PREFS.sidebar_box')



class XTreeFilterBox(sidebar_box2.Box2):
	"""
	A QFrame with a listwidget. The box class itself has only a few some
	standard methods. Subclasof Box2"""
	# used by Version step, Project page boxes
	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(self, parent,
	             what = '',
	             values = None,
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
##		self.dirty = False
		self.what = what
##		self.unknownArgs = kwargs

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
		return len(self.listWidget.selectedItems())>0

	def selectedText(self):
		return [x.text(0) for x in self.listWidget.selectedItems()]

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

		self.listWidget = XListFilterWidget(self, self.what, self.values)
		self.listWidget._selectionChanged.connect(self.onSelectionChanged)

		self.mainLayout.addWidget(self.listWidget)

		self.searchLine.textChanged.connect(lambda x: self.listWidget.filterItems(x))

	def loadListFilterBox(self, values):
		self._log.debug('')
		self.listWidget.load(values)

	def loadBox(self, values):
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
		selected = [x.data(0, Qt.UserRole) for x in self.listWidget.selectedItems()]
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
				self.listWidget.selectByValue(0, settings['listWidgetSelection'],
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


class XListFilterWidget(xtree.XTreeWidget):
	"""This class is just total shit"""
	#signal_selectionChanged = QtCore.Signal(str)
	_log = loggers.getLogger('qshot.SIDEBAR.XListFilterWidget')

	def __init__(self, parent, what, values):
		super(XListFilterWidget, self).__init__(parent)
		self._log.debug('')
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self.scrollBarWidgets
		self.header().hide()
##		self.setMovement(QtGui.QListWidget.Static);
##		self.setResizeMode(QtGui.QListWidget.Adjust)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setFocusPolicy(Qt.NoFocus)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False

		self.populate(values)

	def populate(self, values):
		self._log.debug('loadListFilterWidget %i values' % len(values))
		self.clear()
		self.values = values
		if not values:
			return

##		typItem = QtGui.QTreeWidgetItem(self, ['basj'])
##		self.showr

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


			item = QtGui.QTreeWidgetItem(self, [name])
			item.setData(0, Qt.UserRole, entry)

##			item = QtGui.QListWidgetItem(self)
##			item.setText(name)
##			if isinstance(entry,dict):
##				item.DADADATA = entry

##			if iconpath:
##				icon = QtGui.QIcon()
##				icon.addPixmap(QtGui.QPixmap(iconpath))
##				item.setIcon(icon)

	def load(self, values):
		self.loadListFilterWidget(values)

	def selectedShitBang(self):
		self._log.nag('')
		return [x.DADADATA for x in self.selectedItems()]

	def clearSelection(self, blockSignals=False):
		blocked = self.signalsBlocked()
		if blockSignals:
			self.blockSignals(True)
		super(XListFilterWidget, self).clearSelection()
		self.blockSignals(blocked)

	def selectionChanged(self, selected, deselected):
		"""
		void QAbstractItemView::selectionChanged ( const QItemSelection & selected,
		                                           const QItemSelection & deselected ) [virtual protected slot]

		This slot is called when the selection is changed. The previous selection
		(which may be empty), is specified by deselected, and the new selection by
		selected.
		"""
		self._log.nag('')
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers == QtCore.Qt.ShiftModifier:
			# qt4/5 - Shift selection caused crashing in PySide at some point.
			self.model().layoutChanged.emit()
			self._emitSelectionChanged.emit()
			return
		else:
			if self.signalsBlocked():
				return
			if self.BLOCK_YOU_FUCKER:
				return

			self.blockSignals(True)
			self.BLOCK_YOU_FUCKER = True

			selectedIndexes = self.selectedIndexes()
			selectedText = sorted([x.text(0) for x in self.selectedItems()])
			selectedData = sorted([x.data(0, Qt.UserRole) for x in self.selectedItems()])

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
		if clearSelection:
			self.clearSelection(blockSignals=True)
		indexes = []
		model = self.model()
		for rownum in range(model.rowCount()):
			index = model.index(rownum, 0)
			if index.data() in values:
				indexes.append(index)
		self._log.debug(u'%i indexes - values=%s' % (len(indexes), unicode(values)))

		qgrid_methods.selectIndexes(self, indexes, blockSignals=True)
		if emitSignals:
			self._emitSelectionChanged()