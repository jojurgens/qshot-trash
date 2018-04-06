import pprint
from warnings import warn

import qshot
from qshot import constants as c
import qshot.config as CONFIG
from qshot.qt import QtGui, Qt, QtCore
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtwidgets
import qshot.qt.widgets.accordion as accordion
import qshot.qt.widgets.stateful as stateful
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar_filters as sbf
import qshot.qgrid2.methods as qgrid_methods
import qshot.loggers as loggers
accordion.AccordionWidget.NoDragDrop = True

class RowConfig(object): # not sure if this is in use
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
		# as an old style list)
		# Fixme: move this to combo or something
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


class SideBarGui(object):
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
		self.appPrefs_sidebarSavedSettings = settings
		assert isinstance(daddy, SideBar)
		self.config_page = daddy.config_page
		self.boxes = {}
		self.accordions = daddy.accordions
		self.SEARCH_FIELD_UGLY_HACK = daddy.SEARCH_FIELD_UGLY_HACK

	@property
	def app18(self):
		# task sidebar (and a few others maybe) need this. Deprecate
		return self.DADDY.app18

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

		if self.config_page['page_type'] in ('Task','TaskSidebarDemo', 'Shot',
		                                     'Movie', 'Version'):
			self._addItems2018()
		elif hasattr(self, '_addItems2017'):
			# Eh... So Note Sidebar has this, and all others have _addItems, but
			# maybe SOME have it on SideBar class. This is some refactor that
			# was never finished, I guess
			self._addItems2017()
		elif hasattr(self, '_addItems'):
			self._addItems() # oh dear
		else:
			warn('Call outdated _addItems method on %s' % self.DADDY)
			self.DADDY._addItems() # Project Asset

		self.customSearch = CustomSearchWidget(DADDY)
		self.mainLayout.insertWidget(0, self.customSearch)

		self.refreshClearButtons()

	def _addItems2018(self):
		#self._log.nag('')
		self.loading = False


		boxes = self._boxConfig2018()

		# ---------------------------------------------------------------------
		# same code:

		# Restore box order from prefs
		# This should be done by main SideBar class, so box order is restored
		# on all pages. Or is it already?

		boxOrder = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxOrder, [])
		if any([x not in boxOrder for x in boxes]):
			# New box has been added since last time prefs were saved.
			# Just restore defaults - anything else is too much hassle
			print('Restore box order old/new: %i/%i items - old: %s - new: %s'
			      % (len(boxOrder), len(boxes.keys()),
			         sorted(map(str, boxOrder)), sorted(boxes.keys())))
			boxOrder = boxes.keys()

		self.boxes = qshot.odict()
		for code in boxOrder:
			if code not in boxes:
				# Box most likely has been removed from gui since last time prefs were saved
				pass
			else:
				boxConfig = boxes[code]
				self._buildBox2018(**boxConfig)
##		# ---------------------------------------------------------------------
##
####		for code in appPrefs.get(boxCollapse, boxes.keys()):
####			code, title, height, boxCollapse  = boxes[code]
####			self._addBox(code, title, height, boxCollapse)
##
##		self._addShowWhatCheckBoxes()
##		self._addClearFilterButton()
##		self.accordions[c.t_dates].setCollapsed(True)
##
##		for acc in self.accordions.values():
##			acc.setMinimumWidth(210)
##			acc.setMaximumWidth(210)
##
##		if SHOW_DEBUG_BOX:
##			self._debugBox = _DebugBox(self.DADDY)
##			self._debugBox.setMaximumWidth(210)
##			self.mainLayout.addWidget(self._debugBox)

	def _buildBox2018(self, boxCode, boxClass, boxTitle, boxHeight=None,
	                  boxCollapse=False, **kwargs):
		DADDY, pageConfig = self.DADDY, self.config_page

		if kwargs.get('boxSuper')=='FilterBox':
			box = boxClass(self.DADDY, what=boxCode,
			               objectName = kwargs['objectName'],
			               values = kwargs.get('values'),
			               height = boxHeight,
			               show_count = kwargs.get('show_count'),
			               setHeightFromItemCount = kwargs.get('setHeightFromItemCount'),
			               maximumHeight = kwargs.get('maximumHeight'))

		else:
			box = boxClass(self.DADDY,
			               name = boxCode,
			               config_page = self.config_page,
			               height = boxHeight, **kwargs)
		acc = self.accordion_widget.addItem(boxCode, boxTitle, box,
		                                    boxCollapse, **kwargs)

		self.boxes[boxCode] = box
		self.accordions[boxCode] = acc

##		if code=='tasks':
##			acc.setContentsMargins(0,0,0,0)
##			acc.layout().setContentsMargins(5,0,0,0)
##		else:
##			acc.setContentsMargins(0,0,0,0)
##			acc.layout().setContentsMargins(0,0,0,0)


	def clearGuiFilters(self): # overridden by task_sidebar - only used by jump_to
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
	             SEARCH_FIELD_UGLY_HACK = None, APPX=None, sideBarSavedPrefs=None):
		self.DICT = self.__dict__
		self.SEARCH_FIELD_UGLY_HACK = SEARCH_FIELD_UGLY_HACK
		assert SEARCH_FIELD_UGLY_HACK is not None

		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		if _WIDGETNAMEX:
			qshot.RAISE_HELL('_WIDGETNAMEX')
		_WIDGETNAMEX = _WIDGETNAMEX or config_page['name'] + '/SideBar'
		self.app18 = qshot.core.connect_to_app2(self, APPX, 'SideBar')
		self._info("SideBar <%s> name='%s'" % (self.__class__.__name__, _WIDGETNAMEX))

		super(SideBar, self).__init__(parent, _WIDGETNAMEX, config_page)

		self._projectname = config_page['projectname']
		self.config_page = config_page
		#self.boxes = {}
		self.accordions = {}
		self._debug_printing = False
		self.sideBarSavedPrefs = sideBarSavedPrefs or self.app18.preferences2018.get(self.objectName(), {})

		self._BUILDING = True
		self.build()
		self._BUILDING = False


	def build(self):
		self._debug('')
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)

		self.gui = self._guiClass(self, self.sideBarSavedPrefs)
		self.gui.build()
		self.boxes = self.gui.boxes

		self.applySidebarSettings()
		self._setupBoxSignals()
		self._afterBuild()

	def _afterBuild(self):
		pass

	@property
	def _addItems(self):
		raise DeprecationWarning('SideBar._addItems')
##	def _addItems(self):
##		#warn('Deprecated method: Sidebar._addItems(). Use SideBar.gui._addItems()')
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
				    c.sidebar_textSearch: customSearch.text()})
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
			filters[c.sidebar_textSearch] = self.SEARCH_FIELD_UGLY_HACK.text()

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


	def appPrefs_sidebarGetState(self, saveBoxes=True, caller=''): # SideBar
		"""Save filterBox order and collapse state"""
		self._debug('')

		box_order = []
		for i in range(self.gui.accordion_widget.widget().layout().count()-1):
			itemAt = self.gui.accordion_widget.itemAt(i)
			box_order.append(self.gui.accordion_widget.itemAt(i)._code)

		save = {
		    c.sidebar_boxCollapsed: sorted([code for code, accordion in self.accordions.items()
		                                    if accordion.isCollapsed()]),
		    c.sidebar_boxOrder: box_order,
		    c.sidebar_textSearch: self.SEARCH_FIELD_UGLY_HACK.text(),
		    c.sidebar_boxes: {}
		}

		if saveBoxes:
			for name, box in self.boxes.items():
				objectName = box.objectName()
				if hasattr(box, 'saveBoxSettings2019'):
					state = box.saveBoxSettings2019(caller='appPrefs_sidebarGetState')
				elif hasattr(box, 'saveBoxSettings'):
					state = box.saveBoxSettings(caller='appPrefs_sidebarGetState')
				elif hasattr(box, 'boxState'):
					# we need a better word than state - that's taken by Qt already
					state = box.boxState(caller='appPrefs_sidebarGetState')
				else:
					state = None
				save[c.sidebar_boxes][name] = state
		if len(self.boxes) != len(save[c.sidebar_boxes]):
			warn('Not all boxes saved')
		self.sideBarSavedPrefs = save
		return save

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
		if filters == {'custom_search_filter': False, c.sidebar_textSearch: u''}:
			self.clear()
			return
		else:
			self._emit_filters_changed()



class Box(QtGui.QFrame):
	signal_box_changed_2015 = QtCore.pyqtSignal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.Box(default)')


	def __init__(self, parent, entity_type='', projectname='', what='',
	             config_page=None, objectName='', **kwargs):
		super(Box, self).__init__(parent)
		self._debug("INIT Box <%s> '%s'" % (self.__class__.__name__, what))
##		if kwargs:
##			qshot.RAISE_HELL('fokk you, kwargs')
		if not objectName:
			qshot.RAISE_HELL('objectName')
		assert parent is not None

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

	def boxState(self, caller=''): # Box_TaskFilters
		self._debug2('')
		return self.content.boxState()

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
	             maximumHeight = None,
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

		super(FilterBox, self).__init__(parent, objectName=objectName)
		self._debug('FilterBox.__init__')

		if setHeightFromItemCount:
			height = len(values)*16
			if maximumHeight and height>maximumHeight:
				height = maximumHeight
			#self.listWidget.setMinimumHeight(len(values)*16)
			#self.listWidget.setMaximumHeight(len(values)*16)
		if height:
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
	def build(self):
		#super(TagFilterBox, self).build()
		self._debug('')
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


def _demo(sidebar_class, config_page, launch=True, **kwargs):
	import pprint
	import qshot
	from qshot.qt import QtGui
	from qshot.qt.widgets.lineEdit import ClearableLineEdit
	import qshot.qt.qtwidgets2 as qtw2
	from qshot.lib.debug import build_reload_button, build_wing_button
	import qshot.icons2 as qicons

	qapp = QtGui.QApplication([])

	class DemoWindow(QtGui.QMainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(DemoWindow, self).__init__(parent)
			self.resize(270, 900)

		def setupUi(self):
			widget = QtGui.QWidget()
			self.mainLayout = QtGui.QVBoxLayout(self)
			widget.setLayout(self.mainLayout)

			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                             SEARCH_FIELD_UGLY_HACK = ClearableLineEdit(self),
			                             config_page=config_page,
			                             APPX=self.app18)
			gui = self.sidebar.gui
			self.sidebar.sidebar_filters_changed.connect(
			    lambda *x: self.onChanged_filters())
			self.mainLayout.addWidget(self.sidebar)
			self.mainLayout.insertWidget(0, self.sidebar.SEARCH_FIELD_UGLY_HACK)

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

			self.app18 = qshot.core.connect_to_app2(self, APPX, 'PublishedWindow')
			APPX.window = self


	class _DebugWidget(QtGui.QFrame):
		def __init__(self, parent, app):
			super(_DebugWidget, self).__init__(parent)
			self.app = app
			with qtw2.HBoxLayout(margins=0) as self.buttonLayout:
				self.setLayout(self.buttonLayout)
				self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
						                                       QtGui.QSizePolicy.Fixed))
				#self.setMaximumWidth(190)

				#qtw2.PushButton(self, flat = True,
				#                    fixedSize = (18, 18),
				#                    icon = qicons.actions.duplicate_window.getQIcon(),
				#                    clicked = self._startNew)

				qtw2.PushButton(self, fixedSize=(20,29), flat = True,
						            icon = qicons.actions.save_grey,
						            clicked = self.app.preferences2018.save)
				#qtw2.PushButton(self, fixedSize=(20,29), flat = True,
				#                    icon = qicons.actions.undo_grey_16,
				#                    clicked = self._grid.restoreDefaults)
				build_reload_button(self, self.buttonLayout)
				build_wing_button(self, self.buttonLayout)

	import qshot.core
	from qshot.core import Application
	import qshot.gui.main_config

	sideBarDemoApp = Application(id_2018=[qshot.__id2__,
	                                      'SideBarDemo-'+config_page['page_type']])

	window = DemoWindow(None)
	window.bootstrap(sideBarDemoApp)
	window.setupUi()
	debugRow = _DebugWidget(window, sideBarDemoApp)
	window.mainLayout.insertWidget(0, debugRow)
	sideBarDemoApp.gui.apply_dark_scheme()
	window.show()
	qapp.exec_()