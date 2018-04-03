# -*- coding: utf-8 -*-

# 2.5: _after_build() - @qshot.catch_errors # Georg bizarro bug - self.accordions empty

import sys, time
import pprint
import warnings

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.accordion as accordion
import qshot.qt.qtwidgets as qtwidgets
import qshot.qt.widgets.stateful as stateful
accordion.AccordionWidget.NoDragDrop = True
import qshot
import qshot.config as CONFIG
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar_filters as sbf
import qshot.qgrid2.methods as qgrid_methods

import qshot.loggers as loggers

class RowConfig(object):
	_all = []
	def __init__(self, widgetType, code, label, operator, values,
	             active = True,
	             negate = None,
	             viewWidth = None,
	             anyNoneClauses = True,
	             checkableCombo = False):
		self.widgetType, self.code, self.label, self.operator, self.values, self.active = \
		    widgetType, code, label, operator, values, active
		self.negate, self.anyNoneClauses, self.viewWidth, self.checkableCombo = \
		    negate, anyNoneClauses, viewWidth, checkableCombo

		# Add 'none 'and 'all' to combos. entries - if the combo values are given
		# as a old style list) - MOVE THIS TO COMBO OR SOMETHING
		if widgetType == 'combo':
			self.width = 135
			if anyNoneClauses:
				self.values = ['- None','- Any'] + self.values
		self._all.append(self)

		tip = self.__dict__.copy()
		tip['values'] = pprint.pformat(tip['values'])[:200]
		self._tip = pprint.pformat(tip)

	def __getitem__(self, k):
		return self.__dict__[k]

	def __repr__(self):
		return '<RowConfig %s>' % self.code


class SideBarGui(object): # this ain't no implementish
	"""
	Gui building related methods - failed attempt to make the main SideBar class
	cleaner. This kind'a makes everything even more convoluted, so we should
	either merge the SideBar and SideBarGui classes back together - or we should
	make this a full blown widget, while the SideBar class is just the manager.
	It's pretty confusing as it is now - typical half finished refactor mess.

	See Note sidebar for example of building none-standard sidebar using a Qt
	Designer ui file
	 """
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.SideBar(default)')

	def __init__(self, daddy, settings=None):
		self.DADDY = daddy
		self.SAVED_SETTINGS_2017 = settings
		assert isinstance(daddy, SideBar)
		self.config_page = daddy.config_page
		self.appx = qshot.core.connect_to_app2(self, daddy.appx, 'SideBarGui')
		self.boxes = daddy.boxes
		self.accordions = daddy.accordions
		self.SEARCH_FIELD_UGLY_HACK = daddy.SEARCH_FIELD_UGLY_HACK

	def build(self):
		DADDY = self.DADDY

		self.mainLayout = QtGui.QVBoxLayout(DADDY)

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.insertWidget(0, QtGui.QLabel('SideBar.mainLayout'))

		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,5,0,5) # l t r b
		DADDY.setContentsMargins(0,0,0,0)

		acc = self.accordion_widget = accordion.AccordionWidget(DADDY)
		acc.WIDGETNAME = \
		    '{projectname}_{page_type}/AccordionWidget'.format(**DADDY.config_page)
		acc.setObjectName(acc.WIDGETNAME)

		acc.setFrameShape(QtGui.QFrame.NoFrame)
		acc.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		acc.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.mainLayout.insertWidget(0, acc)

		if hasattr(self, '_addItems2017'):
			# Eh... So Note Sidebar has this, and all others have _addItems, but
			# maybe SOME have it on SideBar class. This is some refactor that
			# was never finished, I guess
			self._addItems2017()
		elif hasattr(self, '_addItems'):
			self._addItems() # oh dear
		else:
			warnings.warn('Call outdated _addItems method on %s' % self.DADDY)
			self.DADDY._addItems() # Project Asset

		self.customSearch = CustomSearchWidget(DADDY)
		self.mainLayout.insertWidget(0, self.customSearch)

		self.refreshClearButtons()


	def clearGuiFilters(self): # overridden by task_sidebar
		self._debug('')
		for code, box in self.boxes.items():
			box.clearSelection(blockSignals=True)
			#self.accordions[code].setShowClearButton(False, repaint=True)
			self.refreshClearButtons()
			self.customSearch.setActive(False, True)
##		if self.customSearch.checkBox.isChecked():
##			qth.setValue(self.customSearch.checkBox, False, True)

		qth.setValue(self.SEARCH_FIELD_UGLY_HACK, '', True)


	def refreshClearButtons(self): # used by task_sidebar
		"""Show clear button in accordion header if box has any active filters."""
		#self._debug3('')
		for code, box in self.boxes.items():
			state = box.hasFilters()
			self.accordions[code].setShowClearButton(state, repaint=True)


	def _setBoxHeightsFromContent(self, caller=None): # used by task_sidebar
		"""Auto-set height of boxes based on content. Task SideBar only"""
		#self._debug3('_setBoxHeightsFromContent start - called from %s'%caller)
		for box in self.boxes.values():
			if hasattr(box, '_setHeightFromContent'):
				box._setHeightFromContent()
		#self._debug3('_setBoxHeightsFromContent end')



# page
class SideBar(stateful.StatefulScrollArea):
	_guiClass = SideBarGui
	page_type = None
	sidebar_filters_changed = QtCore.pyqtSignal()

	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.SideBar(default)')

	def __init__(self, parent, _WIDGETNAMEX='', config_page=None,
	             SEARCH_FIELD_UGLY_HACK = None,
	             APPX=None):
		self.DICT = self.__dict__
		self.LOAD_IDS = []
		self.SEARCH_FIELD_UGLY_HACK = SEARCH_FIELD_UGLY_HACK
		assert SEARCH_FIELD_UGLY_HACK is not None

		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()

		_WIDGETNAMEX = _WIDGETNAMEX or config_page['name'] + '/SideBar'
		self.appx = self.appx = qshot.core.connect_to_app2(self, APPX, 'SideBar')
		self._info("SideBar <%s> name='%s'" % (self.__class__.__name__, _WIDGETNAMEX))

		super(SideBar, self).__init__(parent, _WIDGETNAMEX, config_page)

		self._projectname = config_page['projectname']
		self.config_page = config_page
		self.boxes = {}
		self.accordions = {}
		self._debug_printing = False
		self.SAVED_SETTINGS_2017 = self.sidebarSettings()

		self._BUILDING = True
		self.build()
		self._BUILDING = False


	def build(self):
		self._debug('')
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)

		self.gui = self._guiClass(self, self.SAVED_SETTINGS_2017)
		self.gui.build()

		self.applySidebarSettings()
		self._setupBoxSignals()
		self._afterBuild()

	def _afterBuild(self):
		pass

	@property
	def _addItems(self):
		raise DeprecationWarning('SideBar._addItems')
##	def _addItems(self):
##		#warnings.warn('Deprecated method: Sidebar._addItems(). Use SideBar.gui._addItems()')
##		# Eh... so some sidebars have silly new
##		return self.gui._addItems()

	def __load_and_filters(self): pass


	def get_standard_filters(self, caller=''): # used by task_sidebar
		assert isinstance(caller, basestring), TypeError('caller')

		filters = {'custom_search_filter': False}

		customSearch = getattr(self.gui, 'customSearch', None)
		if not customSearch:
			return filters
		if customSearch.checkBox.isChecked():
			if customSearch.text().startswith('qshot://'):
				filters.update({
				    'url': True,
					'custom_search_filter': True,
				    'text_search': customSearch.text()})
				return filters
			else:
				key, value = customSearch.text().split(':')
				filters.update({
					'custom_search_filter': True,
					'conditions': {'operator': 'all',
					                 'conditions': [[key, 'is', value.split(',')]]}
					           })
				return filters

		if self.SEARCH_FIELD_UGLY_HACK.text():
			filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		if 'seqlist' in self.boxes:
			sequences = self.boxes['seqlist'].content.selectedEntities()
			if sequences:
				filters['seqlist-hack-2018'] = True
				filters['sequences'] = sequences

		return filters


	def getSidebarFilters(self, caller): # overridden by task_sidebar
		#self._debug3('')
		self._info('%s-SideBar.get_filters() - called from %s' \
		           % (self.config_page['page_type'], caller))
		return sbf.getSidebarFilters(self, caller)


	def hasFilters(self): # SideBar - # overridden by task_sidebar
		#self._debug3('')
		return self.getSidebarFilters('hasFilters') != {}


	def hasDefaultFilters(self): # overridden by task_sidebar
		"""
		Usually equivalent to ``hasFilters()``, but in cases where a sidebar has
		a default set of filters (active projects on the Task page, for example),
		this method will return False when only the default filters are enabled,
		whereas ``hasFilters()`` will still return True.``

		This must be implemented on a child class. Always returns ``None`` by default."""
		return None

	def __settings(self): pass

	@qshot.catch_errors
	def applySidebarSettings(self): # not used by task_sidebar
		self._debug('')
		#super(SideBar, self).applySidebarSettings()
##        if 'quickfilters' in self.boxes:
##            quickf = self.boxes['quickfilters']
##            #status = quickf.get_saved_settings().get('status')
##            #if status:
##            """Set QuickFilters box, AND Task box if any relevant status buttons
##            were previously checked. Note that this should NOT fire a filters changed
##            event that will then call grid.load, as that is done no matter what by
##            EntityPage."""
##            quickf.applySettings()

		for box in self.boxes.values():
			if hasattr(box, 'applyBoxSettings'):
				box.applyBoxSettings()
		self.gui.refreshClearButtons()


	def saveSidebarSettings_2019(self): # SideBar
		"""Save filterBox order and collapse state"""
		self._debug('')
		# save accordion collapse state
		collapse_state = {}
		for code, accordion in self.accordions.items():
			collapse_state[code] = accordion.isCollapsed()

		# save accordionItem order
		box_order = []
		for i in range(self.gui.accordion_widget.widget().layout().count()-1):
			itemAt = self.gui.accordion_widget.itemAt(i)
			if hasattr(itemAt, '_code'):
				box_order.append(self.gui.accordion_widget.itemAt(i)._code)
			else:
				warnings.warn('accordion save error')

		save =  {'collapse': collapse_state,
		         'box_order': box_order,
		         'text_search': self.SEARCH_FIELD_UGLY_HACK.text()}

		for box in self.boxes.values():
			if hasattr(box, 'saveBoxSettings2019'):
				box.saveBoxSettings2019('saveSidebarSettings_2019')
			else:
				box.saveBoxSettings('saveSidebarSettings_2019')
		return save
##			#except Exception as err:
##			#	print 'sidebar.saveSettings() ERROR: ' + repr(err)

##		qsettings = QtCore.QSettings(*qshot.__id__)
##		qsettings.setValue('widgets///'+self._WIDGETNAMEX, save)


	def sidebarSettings(self): # used by task_sidebar
		self._debug('')
		prefs = self.appx.preferences2018.get(self.objectName(), {})
		return prefs
##		assert self._WIDGETNAMEX == self.objectName()
##
##		qsettings = QtCore.QSettings(*qshot.__id__)
##		return qsettings.value('widgets///'+self.objectName(), {})


	def __signals(self): pass

	def _emit_filters_changed(self, *x): # used by task_sidebar
		self._debug('')
		self.sidebar_filters_changed.emit()
		self.gui.refreshClearButtons()


	def leaveEvent(self, event): # used by task_sidebar
		#self._debug3('')
		self.gui._setBoxHeightsFromContent()


	def _setupBoxSignals(self):
		self._debug('')
		for code, box in self.boxes.items():
			box.signal_box_changed_2015.connect(
			    lambda *x: self._emit_filters_changed(*x))
			if code in self.accordions:
				# shame._obfuscate_ShotSidebar__accordionClearSelection(self, box, code)
				self.accordions[code].clear_selection.connect(
				    lambda b=box: b.clearSelection(blockSignals=False))
			else:
				print 'Missing accordion:',code

		self.SEARCH_FIELD_UGLY_HACK.textEditDone.connect(
	                            lambda x: self._onSidebarTextSearch())


	def _onSidebarTextSearch(self):
		filters = self.getSidebarFilters('_build_sidebar')
		filters.pop('uid', None)
		if filters == {'custom_search_filter': False, 'text_search': u''}:
			self.clear()
			return
		else:
			self._emit_filters_changed()



class Box(QtGui.QFrame):
	signal_box_changed_2015 = QtCore.pyqtSignal()

	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.Box(default)')


	def __init__(self, parent, entity_type='', projectname='', what='',
	             config_page=None, objectName='', **kwargs):
		assert parent is not None
		super(Box, self).__init__(parent)
		self._debug("INIT Box <%s> '%s'" % (self.__class__.__name__, what))
		if 'objectname' in kwargs:
			raise ArithmeticError('Argument should be objectName, not objectname')
		if not objectName:
			objectName # breakpoint 2015-02-27

		if '_WIDGETNAMEX' in kwargs:
			kwargs # breakpoint 2015-02-27
			if kwargs['_WIDGETNAMEX'] != objectName:
				print "kwargs['_WIDGETNAMEX'] != objectName", kwargs['_WIDGETNAMEX'], objectName
				objectName # breakpoint

		self.DICT = self.__dict__
		self.setObjectName(objectName)
		self.settingsId = 'widgets///'+objectName
		self._built = False

		if projectname in ('Shot','Asset'):
			raise Exception('Suck my duck, Mr Bojangles')

		# who needs projectname etc?
		self._projectname = projectname
		self._entity_type = entity_type
		self._kwargs = kwargs
		self._what = what
		self.config_page = config_page
		self.build()

		CONFIG._set_frame(self, '9392 - sidebar.Box')

	@property
	def _WIDGETNAMEX(self):
		return self.NAME

	def build(self):
		self._debug('')
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.setContentsMargins(5,10,5,10) # l t r b

	def onChanged(self, *x):
		self._debug('')
		self.signal_box_changed_2015.emit()

	def qsettings(self, values=False):
		return QtCore.QSettings(*qshot.__id__)

	def Xsettings(self): # new qt naming
		return self.qsettings().value(self.settingsId, {})

##	def __saveBoxSettings(self, caller=''): # sidebar.Box
##		return
##		if isinstance(values, basestring):
##			values
##		if values:
##			self.qsettings().setValue(self.settingsId, values)
##		else:
##			print '2015-05-29',self,'no settings to save'



class Box_TaskFilters(Box):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.Box_TaskFilters')

	def __init__(self, *args, **kwargs):
		super(Box_TaskFilters, self).__init__(*args, **kwargs)

	def build(self):
		super(Box_TaskFilters, self).build()
		self._debug('')
		self.content = \
		    taskfilters.TaskFilters(self,
		                            entity_type = self._entity_type,
		                            steps = None,
		                            projectname = self._projectname,
		                            objectName = self.objectName()+'/taskfilters')
		self.mainLayout.addWidget(self.content)
		self.content.taskfilters_changed.connect(
		    lambda *x: self.signal_box_changed_2015.emit(*x))

	def hasFilters(self): # Box_TaskFilters
		#self._debug3('')
		return self.content.hasFilters()

	def setValues(self, step, user, status):
		#self._debug3('')
		self.content.setValues(step, user, status)

	def clearSelection(self, blockSignals=False):
		self._debug2('')
		self.content.clear_selection(blockSignals)

	def saveBoxSettings(self, caller=''): # Box_TaskFilters
		self._debug2('')
		self.content.saveSettings()

	def applyBoxSettings(self): # Box_TaskFilters
		print 'NOT IMPLEMENTED TaskBox applySetting'

	def getCondition(self):
		#self._debug3('')
		filters = self.content.getCondition()
		return filters



class FilterBox(Box):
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
	             setHeightFromItemCount = False,
	             **swallow):
		self.DICT = self.__dict__
		assert parent is not None
		for k in ('what','objectName'):
			assert isinstance(locals()[k], basestring), TypeError(k)
		if swallow:
			warnings.warn('Unknown arguments to FilterBox: %s' % swallow.keys())

		if not what:
			if 'code' in swallow:
				what = swallow.pop('code')
			else:
				raise qshot.ArgumentError('what')

		self.values = values
		self.dirty = False
		self.what = what
		self.show_count = show_count

		super(FilterBox, self).__init__(parent, objectName=objectName)
		self._debug('FilterBox.__init__')

		if setHeightFromItemCount:
			self.listWidget.setMinimumHeight(len(values)*16)
			self.listWidget.setMaximumHeight(len(values)*16)
		elif height:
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

	def build(self):
		super(FilterBox, self).build()
		self._debug('')
		self.listWidget = ListWidget(self, self.what, self.values, show_count=self.show_count)
		self.listWidget.signal_selectionChanged.connect(
		                            lambda: self.signal_box_changed_2015.emit())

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

	def closeEvent(self, event):
		self._debug('')
		super(FilterBox, self).closeEvent(event)

	def showEvent(self, event):
		self._debug('')
		self._built = True
		super(FilterBox, self).showEvent(event)
##		# PySide keeps doing this silly thing:
##		# TypeError: 'PySide.QtGui.QWidget.showEvent' called with wrong argument types:
##		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QResizeEvent)
##		# 	Supported signatures:
##		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QShowEvent)
##		# Probably doesnt matter
##		try:
##			super(FilterBox, self).showEvent(event)
##		except TypeError as err:
##			print repr(err)

	def hideEvent(self, event):
		self._debug('')
		if self._built:
			self.saveBoxSettings()
		super(FilterBox, self).hideEvent(event)

	def destroy(self):
		self._debug('')
		super(FilterBox, self).destroy()

##	def thisFuckingPrefsSavingRefactor(self):
##		slected = [x.data(0) for x in self.listWidget.selectedItems()]
##		return {'selected': slected}

	@qshot.swallow
	def saveBoxSettings(self, caller=None, settings=None): # FilterBox
		self._debug('')
		if caller and not isinstance(caller, basestring):
			raise TypeError('caller')
		import time
		tm = time.time()
		settings = settings or {}
		slected = [x.data(0) for x in self.listWidget.selectedItems()]
		if 'selected' not in settings:
			settings['selected'] = slected
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self.objectName(), settings)

	def boxSettings(self):
		self._debug('')
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self.objectName(), {})

	@qshot.swallow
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


TEXT_OFFSET_LEFT = 5
TEXT_BORDER_RIGHT = (3, 11)
X_OFFSET_RIGHT = 11 # originally 14
X_COLOR = (181, 209, 244)
COPY_PASTE_TAGS = False
ROUNDED_RECT = 5
PAINT_UGLY_BORDER = False
SIZEHINT = 14

##class XMultiTagDelegate(QtGui.QItemDelegate):
##	highlightColor = QtGui.QColor(150, 150, 150)
##	tagColor       = QtGui.QColor(75, 75, 75)
##	borderColor    = QtGui.QColor(80, 80, 80)
##	showSelectionBorder = False
##
##	def drawDisplay( self, painter, option, rect, text ):
##		"""
##		Handles the display drawing for this delegate.
##
##		:param      painter | <QPainter>
##		            option  | <QStyleOption>
##		            rect    | <QRect>
##		            text    | <str>
##		"""
##		painter.setBrush(Qt.NoBrush)
##
##		if (option.state & QtGui.QStyle.State_MouseOver):
##			borderRight = TEXT_BORDER_RIGHT[1]
##		else:
##			borderRight = TEXT_BORDER_RIGHT[0]
##
##		painter.drawText(rect.left() + TEXT_OFFSET_LEFT,
##		                 rect.top(),
##		                 rect.width() - borderRight,
##		                 rect.height(),
##		                 option.displayAlignment,
##		                 text)
##
##	def paint( self, painter, option, index ):
##		"""
##		Overloads the paint method from Qt to perform some additional painting
##		on items.
##
##		:param      painter | <QPainter>
##		            option  | <QStyleOption>
##		            index   | <QModelIndex>
##		"""
##		if not self.parent()._showSelectionBorder:
##			option.state &= ~QtGui.QStyle.State_HasFocus # fuck you, qt
##		# draw the background
##		edit = self.parent()
##		item = edit.item(index.row())
##		if 1:#( not isinstance(item, XMultiTagCreateItem) ):
##			if ( item.isSelected() ):
##				painter.setBrush(self.highlightColor)
##			else:
##				painter.setBrush(self.tagColor)
##
##			if ROUNDED_RECT:
##				painter.drawRoundedRect(option.rect, 5,5) # jj
##			else:
##				painter.drawRect(option.rect)
##
##		painter.setBrush(Qt.NoBrush)
##		painter.setPen(item.foreground().color())
##
##		super(XMultiTagDelegate, self).paint(painter, option, index)
##
##		# draw the border
##		item = self.parent().item(index.row())
##		if 1:#( not isinstance(item, XMultiTagCreateItem) ):
##
##			painter.setPen(self.borderColor)
##			painter.setBrush(Qt.NoBrush)
##			if ROUNDED_RECT:
##				painter.drawRoundedRect(option.rect, ROUNDED_RECT, ROUNDED_RECT) # jj
##			else:
##				painter.drawRect(option.rect) # jj
##
##			if (option.state & QtGui.QStyle.State_MouseOver):
##				xRect = QtCore.QRect(option.rect.right() - X_OFFSET_RIGHT,
##				                     option.rect.top() + 1, 16, 16)
##
##				if option.rect.right() > self.parent().width()-8:
##					xRect = QtCore.QRect(self.parent().width()-6 - X_OFFSET_RIGHT,
##					                     option.rect.top() + 1, 16, 16)
##
##				paintRect = QtCore.QRect(xRect.x()+4, xRect.y(),
##				                         option.rect.width()-3, option.rect.height()-1)
##
##				color = [self.tagColor, self.highlightColor][item.isSelected()]
##				painter.fillRect(paintRect, color)#QtGui.QColor('blue'))
##
##				painter.setPen(QtGui.QColor(*X_COLOR))
##				painter.drawText(xRect, Qt.AlignCenter, 'x')
##
##	def sizeHint(self, option, index):
##		width = self.imageWidth + 2*self.horizontalSpacing
##		height = QtGui.QImage(index.data()).height() + 2*self.verticalSpacing
##		return QtCore.QSize(width, height)


class TagFilterBox(FilterBox):
##	_useTagEditor = False
##	_useTagDelegate = False
##	_ohDamnit = False

	def build(self):
		#super(TagFilterBox, self).build()
		self._debug('')

##		if self._useTagEditor:
##			self.mainLayout = QtGui.QVBoxLayout(self)
##			self.mainLayout.setContentsMargins(5,10,5,10) # l t r b
##			import qshot.gui.widgets.tagEditor.tagEditor3 as taged
##			self.listWidget = taged.TagEditor3(self, words=self.values)
##			self.load(self.values)
##		else:
##			super(TagFilterBox, self).build()
##			import qshot.gui.widgets.tagEditor.projex_multitagedit as projex
##			self.listWidget._showSelectionBorder = True
##			if self._useTagDelegate:
##				_tagColor = QtGui.QColor(75, 75, 75)
##				_borderColor = QtGui.QColor(20, 20, 20)
##				_highlightColor = QtGui.QColor(150, 150, 150)
##				def tagColor(): return _tagColor
##				def borderColor(): return _borderColor
##				def highlightColor(): return _highlightColor
##				self.listWidget.tagColor = tagColor
##				self.listWidget.borderColor = borderColor
##				self.listWidget.highlightColor = highlightColor
##				self.listWidget.setItemDelegate(projex.XMultiTagDelegate(self.listWidget))
##			elif self._ohDamnit:
##				self.listWidget.setItemDelegate(XMultiTagDelegate(self.listWidget))
##
		super(TagFilterBox, self).build()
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


class CustomSearchWidget(QtGui.QWidget):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.CustomSearchWidget')

	def __init__(self, parent):
		super(CustomSearchWidget, self).__init__(parent)
		self._debug('')
		self.hide()
		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)
		self.checkBox = QtGui.QCheckBox('Custom Filter')
		self.checkBox.setStyleSheet('color:yellow')

		CONFIG._set_tooltip(self.checkBox, 'shot_sidebar 02w2js')
		self.lineEdit = qtwidgets.LineEdit(self,
		                                   readOnly=True,
		                                   visible=False,
		                                   styleSheet='color:yellow')
		CONFIG._set_tooltip([self.checkBox,self.lineEdit],
		                    'shot_sidebar 02w2js')

##        def onClicked(*x):
##            self.gui.accordion_widget.setEnabled(True)
##            self.lineEdit.hide()
##            self.checkBox.hide()
##            qth.setValue(self.lineEdit, '', True)
##            QtGui.QApplication.pro2cessEvents() # 2015-02-01
##            self._emit_filters_changed()

		self.checkBox.clicked.connect(self.clearCustomSearch)
		layout.addWidget(self.checkBox)
		layout.addWidget(self.lineEdit)

	def setActive(self, state, blockSignals=True):
		self._debug('')
		qth.setValue(self.checkBox, state, blockSignals)
		self.show()

	def isChecked(self):
		#self._debug3('')
		return self.checkBox.isChecked()

	def clearCustomSearch(self, *x):
		"""Disable custom_search checkBox and re-enabole accordion"""
		self._debug('')
		self.parent().accordion_widget.setEnabled(True)
		self.checkBox.setChecked(False)
		qth.setValue(self.lineEdit, '', True)
		QtGui.QApplication.processEvents() # 2015-02-01
		self.parent()._emit_filters_changed()
		self.hide()

	def text(self):
		#self._debug3('')
		return self.lineEdit.text().strip()



_SEQS = [
    {'status': u'rej', 'code': u'q001.0', 'id': 1680L, 'title': u'Intro tunnel - K L appear'},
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

def _demo(sidebar_class, config_page, launch=True, **kwargs):
	from qshot.qt import QtGui
	from qshot.qt.widgets.lineEdit import ClearableLineEdit
	from qshot.qt.window import MainWindow
	import qshot
	import pprint

	qapp = QtGui.QApplication([])

	class DemoWindow(QtGui.QMainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(DemoWindow, self).__init__(parent)
			self.resize(270, 900)

		def setupUi(self):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                             SEARCH_FIELD_UGLY_HACK = ClearableLineEdit(self),
			                             config_page=config_page,
			                             APPX=self.appx)
			gui = self.sidebar.gui
			self.sidebar.sidebar_filters_changed.connect(
			    lambda *x: self.onChanged_filters())
			widget.setLayout(gui.mainLayout)
			gui.mainLayout.insertWidget(0, self.sidebar.SEARCH_FIELD_UGLY_HACK)

			import qshot.gui.misc
			button = qshot.lib.debug.build_reload_button(self)
			gui.mainLayout.insertWidget(0, button)

			# load demo seqs
			#if config_page['page_type'] == 'Shot':
			#	self.sidebar.boxes['seqlist'].content.load(SEQS)

		def sequence_selected(self, selected):
			print 'sequence_selected', map(str, selected)

		def onChanged_filters(self, *x):
			print '-'*80
			filters = self.sidebar.getSidebarFilters('DemoWindow.onChanged_filters')
			print pprint.pformat(filters)


		def bootstrap(self, APPX):
			self._app_id_refactor = APPX.__id__ # damnit

			import qshot.gui.main_config as main_config
			self.config_global = main_config.GuiConfig(self, APPX) # bootstrap

			self.appx = qshot.core.connect_to_app2(self, APPX, 'PublishedWindow')
			APPX.window = self


	#if not launch:
	#	return Demo
	#Demo.launch(dark=True)
	import qshot.core
	from qshot.core import Application
	import qshot.gui.main_config

	class AppDemo(Application):
		__id__ = ['qshot','sidebarDemo']
		__name__ = 'SidebarDemo'

	APPX = AppDemo()
	gui = DemoWindow(None)
	gui.bootstrap(APPX)
	# still need to pass app when building window. Cleanup later
	#gui.config_global = qshot.gui.main_config.GuiConfig(gui, APPX)
	#qshot.core.connect_to_app2(gui, APPX, 'SidebarDemo')
	gui.setupUi()
	APPX.gui.apply_dark_scheme()
	gui.show()
	qapp.exec_()