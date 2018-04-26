import pprint
from warnings import warn

import qshot
from qshot import constants as c
import qshot.config as CONFIG
from qshot.qt import QtGui, Qt, QtCore
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar_filters as sbf
import qshot.qgrid2.methods as qgrid_methods
import qshot.loggers as loggers


##class Box(QtGui.QFrame):
##	signal_box_changed_2015 = QtCore.pyqtSignal()
##	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.Box(default)')
##
##
##	def __init__(self, parent, entity_type='', projectname='', what='',
##	             config_page=None, objectName2018='', **kwargs):
##		super(Box, self).__init__(parent)
##		self._debug("INIT Box <%s> '%s'" % (self.__class__.__name__, what))
####		if kwargs:
####			qshot.RAISE_HELL('fokk you, kwargs')
##		if not objectName:
##			qshot.RAISE_HELL('objectName')
##		assert parent is not None
##
##		self.DICT = self.__dict__
##		QtGui.setObjectName2018(self, objectName2018)
##		self.settingsId = 'widgets///'+objectName
##		self._built = False
##
##		if projectname in ('Shot','Asset'):
##			raise Exception('Suck my duck, Mr Bojangles')
##
##		# who needs projectname etc?
##		self._projectname = projectname
##		self._entity_type = entity_type
##		self._kwargs = kwargs
##		self._what = what
##		self.config_page = config_page
##		self.buildBox()
##
##		CONFIG._set_frame(self, '9392 - sidebar.Box')
##
##	@property
##	def _WIDGETNAMEX(self):
##		return self.NAME
##
##	def buildBox(self):
##		self._debug('')
##		self.mainLayout = QtGui.QVBoxLayout(self)
##		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b
##
##	def onChanged(self, *x):
##		self._debug('')
##		self.signal_box_changed_2015.emit()
##
##	def qsettings(self, values=False):
##		return QtCore.QSettings(*qshot.__id__)
##
####	def __saveBoxSettings(self, caller=''): # sidebar.Box
####		return
####		if isinstance(values, basestring):
####			values
####		if values:
####			self.qsettings().setValue(self.settingsId, values)
####		else:
####			print '2015-05-29',self,'no settings to save'

from sidebar_box2 import Box2
BOX_BASE = Box2
class Box_TaskFilters(Box2):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.Box_TaskFilters')

	def __init__(self, *args, **kwargs):
		super(Box_TaskFilters, self).__init__(*args, **kwargs)
		self.setToolTip('%s (Box2) - %s' % (self, __file__))

	def buildBox(self):
		super(Box_TaskFilters, self).buildBox()
		self._debug('')
		self.content = \
		    taskfilters.TaskFilters(self,
		                            entity_type = self.config_page['page_type'],
		                            steps = None,
		                            projectname = self.config_page['projectname'],
		                            objectName = self.objectName()+'/taskfilters',
		                            appPrefsPassToBox = self._appPrefsPassToBox)
		self.mainLayout.addWidget(self.content)
		self.content.taskfilters_changed.connect(lambda: self.signal_boxChanged_2018.emit())

	def hasFilters(self): # Box_TaskFilters
		#self._debug3('')
		return self.content.hasFilters()

	def setValues(self, step, user, status):
		#self._debug3('')
		self.content.setValues(step, user, status)

	def clearSelection(self, blockSignals=False):
		self._debug2('')
		self.content.clear_selection(blockSignals)

	def appPrefs_boxGetState(self, caller=''):  # TaskFilters
		return self.content.appPrefs_boxGetState()

	def appPrefs_boxApplyState(self): # Box_TaskFilters
		return self.content.appPrefs_boxApplyState(self._appPrefsPassToBox)

	def getCondition(self, caller=''):
		#self._debug3('')
		filters = self.content.getCondition()
		return filters

	def getGuiValues(self): # eh? w
		qshot.RAISE_HELL('TaskBox getGuiValues')


class FilterBox(BOX_BASE):
	"""A QFrame with custom content. The box class itself has only a few some standard methods for """
	# used by Version step, Project page boxes
	#sig_filterbox_clear_selection = QtCore.pyqtSignal()
	signal_boxfilters_changed = QtCore.pyqtSignal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.FilterBox')

	def __init__(self, parent,
	             what = '',
	             values = None,
	             height = None,
	             show_count = False,
	             objectName = '',
	             setHeightFromItemCount = True,
	             maximumHeight = None,
	             appPrefsPassToBox = None,
	             **swallow):
		self.DICT = self.__dict__
		assert parent is not None
		for k in ('what','objectName'):
			assert isinstance(locals()[k], basestring), TypeError(k)
		if swallow:
			warn('Unknown arguments to FilterBox: %s' % swallow.keys())

		if not what:
			if 'code' in swallow:
				what = swallow.pop('code')
			else:
				raise qshot.ArgumentError('what')

		self.values = values
		self.dirty = False
		self.what = what
		self.show_count = show_count

		super(FilterBox, self).__init__(parent=parent, name='',
		                                config_page=None,
		                                objectName2018=objectName,
		                                appPrefsPassToBox=appPrefsPassToBox)
		self._debug('FilterBox.__init__')

		if setHeightFromItemCount:
			height = len(values)*16
			if maximumHeight and height>maximumHeight:
				height = maximumHeight
			#self.listWidget.setMinimumHeight(len(values)*16)
			#self.listWidget.setMaximumHeight(len(values)*16)
		if height:
			if height < 70:
				height = 70
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		# Sheeet - is signal_selectionChanged connected twice?
		## self.listWidget.signal_selectionChanged.connect(self.set_box_dirty)

	# same as Box2
	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		#self._debug3('')
		return sbf.Box_FilterRows__getCondition(self, caller, ignore=ignore,
		                                        returnEmpty=returnEmpty)

	def __join_path(self):
		return None

	def getGuiValues(self):
		#self._debug3('')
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
		self._debug('')
		if state is None:
			self.dirty = len(self.listWidget.selectedItems())>0
		else:
			self.dirty = state

	def hasFilters(self):
		self._debug('')
		return len(self.listWidget.selectedItems())>0

	def selectedText(self):
		#self._debug3('')
		return [x.text() for x in self.listWidget.selectedItems()]

	def buildBox(self):
		super(FilterBox, self).buildBox()
		self._debug('')
		self.listWidget = ListWidget(self, self.what, self.values, show_count=self.show_count)
		self.listWidget.signal_selectionChanged.connect(
		                            lambda: self.signal_boxChanged_2018.emit())

		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.setContentsMargins(5,15,5,5)

	def load(self, values):
		self._debug('')
		self.listWidget.load(values)

	def clearSelection(self, blockSignals):
		self._debug('')
		self.listWidget.blockSignals(blockSignals)
		self.listWidget.clearSelection()
		self.listWidget.blockSignals(False)
		self.set_box_dirty(False)

##	def closeEvent(self, event):
##		self._debug('')
##		super(FilterBox, self).closeEvent(event)

##	def showEvent(self, event):
##		self._debug('')
##		self._built = True
##		super(FilterBox, self).showEvent(event)
####		# PySide keeps doing this silly thing:
####		# TypeError: 'PySide.QtGui.QWidget.showEvent' called with wrong argument types:
####		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QResizeEvent)
####		# 	Supported signatures:
####		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QShowEvent)
####		# Probably doesnt matter
####		try:
####			super(FilterBox, self).showEvent(event)
####		except TypeError as err:
####			print repr(err)
##
##	def hideEvent(self, event):
##		self._debug('')
##		if self._built:
##			self.saveBoxSettings()
##		super(FilterBox, self).hideEvent(event)

##	def destroy(self):
##		self._debug('')
##		super(FilterBox, self).destroy()

##	def thisFuckingPrefsSavingRefactor(self):
##		slected = [x.data(0) for x in self.listWidget.selectedItems()]
##		return {'selected': slected}

	#@qshot.swallow


	def appPrefs_boxGetState(self, caller=''): # Box2
		selected = [x.data(0) for x in self.listWidget.selectedItems()]
		return {
		    'listWidgetSelection': selected
		}

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		settings = settings or self._appPrefsPassToBox
		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)
		if not settings:
			return

		# no man, this is for seqlist! nice mess, eh?
		##if settings['listWidgetSelection']:
		##	self.content.selectEntListShit(settings['listWidgetSelection'])
		##elif self.content.selectedEntities():
		##	self.content.clearSelection()

		if settings['listWidgetSelection']:
			self.listWidget.selectByValue(0, settings['listWidgetSelection'],
			                              blockSignals=True)
			self.set_box_dirty(True)
		else:
			self.listWidget.clearSelection(blockSignals=True)

		if not blockSignals:
			self.signal_boxfilters_changed.emit()


	def boxSettings(self):
		qshot.RAISE_HELL('boxSettings')

	#@qshot.swallow
	def applyBoxSettings(self): # FilterBox
		self._debug('')
		qsettings = self.boxSettings()
		slected = qsettings.get('selected')
		if slected:
			self.listWidget.selectByValue(0, slected, blockSignals=True)
			self.set_box_dirty(True)


class ListWidget(QtGui.QListWidget):
	"""This class is just total shit"""
	signal_selectionChanged = QtCore.pyqtSignal(str)
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.ListWidget')

	def __init__(self, parent, what, values, show_count=False):
		super(ListWidget, self).__init__(parent)
		self._debug('')
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self.scrollBarWidgets
		self.setMovement(QtGui.QListWidget.Static);
		self.setResizeMode(QtGui.QListWidget.Adjust)
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setFocusPolicy(Qt.NoFocus)
		self.previous_selection = []
		self.BLOCK_YOU_FUCKER = False

		self.load(values)

	def load(self, values):
		self._debug('load %i values' % len(values))
		self.clear()
		self.values = values
		if not values:
			return
		for entry in values:
			if isinstance(entry,basestring):
				name = entry
				iconpath = None
			elif isinstance(entry,dict):
				name = entry['name']
				iconpath = entry.get('icon')
			else:
				name, iconpath = entry

			item = QtGui.QListWidgetItem(self)
			item.setText(name)
			if isinstance(entry,dict):
				item.DADADATA = entry
			if iconpath:
				icon = QtGui.QIcon()
				icon.addPixmap(QtGui.QPixmap(iconpath))
				item.setIcon(icon)

	def selectedShitBang(self):
		self._debug2('')
		return [x.DADADATA for x in self.selectedItems()]

	def selectionChanged(self, selected, deselected):
		"""
		void QAbstractItemView::selectionChanged ( const QItemSelection & selected,
		                                           const QItemSelection & deselected ) [virtual protected slot]

		This slot is called when the selection is changed. The previous selection
		(which may be empty), is specified by deselected, and the new selection by
		selected.
		"""
		self._debug2('')
		modifiers = QtGui.QApplication.keyboardModifiers()
		if modifiers == QtCore.Qt.ShiftModifier:
			# qt4/5
			#if QtCore.PYSIDE:
			#	print 'PYSIDE WARNING: Shift selection disabled' # may cause crash
			#else:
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

		# qt4/5
		#if QtCore.PYSIDE:
		#	print 'PySide - Skip self.model().layoutChanged.emit()'
		#	self.model()
		#else:
		self.model().layoutChanged.emit()

		self.blockSignals(False)
		self.BLOCK_YOU_FUCKER = False
		self.previous_selection = sorted([x.text() for x in self.selectedItems()])
		self.signal_selectionChanged.emit(self.what)

	def selectByValue(self, column, values, blockSignals=True, emitSignals=False):
		self._debug('')
		indexes = []
		model = self.model()
		for rownum in range(model.rowCount()):
			index = model.index(rownum, 0)
			if index.data() in values:
				#prinxt rownum, index, index.data()
				indexes.append(index)

		qgrid_methods.selectRows(self, indexes, blockSignals=True)
		if emitSignals:
			self.signal_selectionChanged.emit(self.what)


##TEXT_OFFSET_LEFT = 5
##TEXT_BORDER_RIGHT = (3, 11)
##X_OFFSET_RIGHT = 11 # originally 14
##X_COLOR = (181, 209, 244)
##COPY_PASTE_TAGS = False
##ROUNDED_RECT = 5
##PAINT_UGLY_BORDER = False
##SIZEHINT = 14

class TagFilterBox(FilterBox):
	# Deleted failed attempt at using XMultiTagDelegate in TagFilterBox, 2018-04-05
	def buildBox(self):
		self._debug('')
		super(TagFilterBox, self).buildBox()
		self.listWidget.setStyleSheet("QListWidget::item{"
	                                  "     background-color: rgb(77,77,77); "
		                              "     border: 1px solid rgb(55,55,55);}"
		                              "QListWidget::item:selected{"
	                                  "     background-color: rgb(57, 81, 114); "
		                              "     border: 1px solid rgb(55,55,55);}")
		self.listWidget.setViewMode(QtGui.QListWidget.IconMode)
		self.listWidget.setSpacing(4)

		from qshot.qt.qtwidgets import FlatHoverButt2
		import qshot.icons2 as qicons
		iconLay = QtGui.QHBoxLayout()
		iconLay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))
		b1 = FlatHoverButt2(self, maximumWidth=16, maximumHeight=16,
		                    icon=qicons.gui.listWidget_1.QIcon,
		                    parentLayout=iconLay)
		b2 = FlatHoverButt2(self, maximumWidth=16, maximumHeight=16,
		                    icon=qicons.gui.listWidget_2.QIcon,
		                    parentLayout=iconLay)
		b2 = FlatHoverButt2(self, maximumWidth=16, maximumHeight=16,
		                    icon=qicons.gui.listWidget_3.QIcon,
		                    parentLayout=iconLay)
		self.mainLayout.addLayout(iconLay)

	def load(self, values):
		if self._useTagEditor:
			for tag in values:
				self.listWidget.addTag(tag)
		else:
			super(TagFilterBox, self).load(values)

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		tags = self.listWidget.selectedItems()
		tags = [x.text() for x in tags]
		if tags:
			return {
	            'operator': 'all',
	            '_hello': '302ui202',
	            'conditions': ['tagstr','is',tags]
	        }
		return {}

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		pass

	def appPrefs_boxGetState(self, caller=''):
		pass