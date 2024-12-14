from __future__ import print_function, absolute_import
from qshot.qsix import basestring, map2

import qshot
from qshot.qt import QtGui, QtCore
from qshot import constants as c
from qshot.lib.qdebug import widgets as qdebug_widgets
import qshot.config as CONFIG
from qshot import loggers
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw1
import qshot.qt.qtwidgets2 as qtw2
import qshot.qt.style as qtstyle
import qshot.qt.widgets.accordion as accordion

import qshot.gui.sidebar.sidebar_filters as sbf
from qshot.gui.sidebar.__init__ import _SideBarGui_base
accordion.AccordionWidget.NoDragDrop = True

_PREFSLOG = loggers.getLogger('qshot.SETTINGS_GET.sidebar')

class SideBarGui(_SideBarGui_base):
	""" Builds the gui widgets of the sidebar and manages the layout,
	accordion widgets, filter boxes, and custom search widget.

	- `buildSidebar`: Constructs the main layout of the sidebar
	- `_addItems2018()`: Adds filter boxes to the accordion widget.
	- `_buildBox2018(...)`: Builds individual filter boxes.

	- `clearGuiFilters`: Clears all filters resets the sidebar state.
	- `refreshClearButtons()`: Updates the visibility of the clear buttons based on active filters.
	- `_setBoxHeightsFromContent(caller=None)`: Adjusts the height of filter boxes based on their content.
	- `_expandBoxesWithFilters()`: Expands accordion sections that have active filters.

	"""

	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBarGui')
	showClearButton = True

	sidebar_filters_changed = QtCore.pyqtSignal()
	signal_from_sidebar = QtCore.Signal(str, dict)

	@property
	def app18(self):
		# task sidebar (and a few others maybe) need this. Deprecate
		return self.DADDY.app18

	def buildSidebar(self): # SideBarGui
		"""Construct the main layout of the sidebar, including the accordion widget and custom search widget."""
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.mainLayout = QtGui.QVBoxLayout(self)

		if CONFIG._old_debug_settings['show_layout_labels']:
			self.mainLayout.insertWidget(0, QtGui.QLabel('SideBar.mainLayout'))

		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,5,0,5) # l t r b
		self.setContentsMargins(0,0,0,0)

		acc = self.accordion_widget = accordion.AccordionWidget(self)
		acc.WIDGETNAME = \
		    '{projectname}_{page_type}/AccordionWidget'.format(**self.config_page) # type: ignore
		acc.setObjectName(acc.WIDGETNAME)

		acc.setFrameShape(QtGui.QFrame.NoFrame)
		acc.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		acc.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.mainLayout.insertWidget(0, acc)

		self._addItems2018()

		self.customSearch = CustomSearchWidget(self)
		self.mainLayout.insertWidget(0, self.customSearch)
		if self.showClearButton:
			with qtw2.HBoxLayout(contentsMargins=(15, 10, 45, 0), # l t r b
			                     parentLayout = self.mainLayout):
				self.clearButton = qtw2.PushButton(
					self,
					objectName = self.objectName()+'/clearFiltersButton',
					text = 'Clear Filters',
					clicked = self.clearGuiFilters,
					styleSheet=qtstyle.STYLESHEET.BUTTON_CSS['blue']
				)
				self.clearButton.hide()

	def _addItems2018(self):
		"""Adds filter boxes to the accordion widget based on the configurations."""
		self.loading = False
		boxes = self._boxConfig

		# ---------------------------------------------------------------------
		# same code:

		# Restore box order from prefs
		# This should be done by main SideBar class, so box order is restored
		# on all pages. Or is it already?
		# Or, wait - _boxConfig2018 is already doing this. We don't really
		# need this method at all
		boxOrder = []
		if not self.sideBarGuiSavedPrefs.get('prefsOverride-2022-10-03-sidebar_boxOrder'):
			boxOrder = self.sideBarGuiSavedPrefs.get(c.sidebar_boxOrder, [])
			if boxOrder and len(boxOrder)>1 and 'dates' in boxOrder and boxOrder[1] != 'dates':
				if 'dates' in boxOrder:
					boxOrder.pop(boxOrder.index('dates'))
				boxOrder.insert(1, 'dates')
				self.sideBarGuiSavedPrefs['prefsOverride-2022-10-03-sidebar_boxOrder'] = True

		if any([x not in boxOrder for x in boxes]):
			# New box has been added since last time prefs were saved.
			# Just restore defaults - anything else is too much hassle
			self._log.info('Restore box order old/new: %i/%i items - old: %s - new: %s'
			               % (len(boxOrder), len(boxes),
			                  sorted(map2(str, boxOrder)), sorted(boxes.keys())))
			boxOrder = list(boxes.keys())

		self.boxes = qshot.odict()
		for code in boxOrder:
			if code not in boxes:
				# Box most likely has been removed from gui since last time prefs were saved
				self._log.warn('Trying to restore order for unknown box: %s' % code)
			else:
				boxConfig = boxes[code]
				if 'boxCode' not in boxConfig:
					boxConfig['boxCode'] = code

				if 'boxTitle' not in boxConfig:
					# editorial branch bug
					qshot.RAISE_HELL("2018-12-05 BUG - 'boxTitle' not in boxConfig")
					boxConfig['boxTitle'] = code.capitalize()
				self._buildBox2018(**boxConfig)

	def _buildBox2018(self, boxCode, boxClass, boxTitle, boxHeight=None,
	                  boxCollapse=False, **kwargs):
		# Preferences for each box are grabbed from saved sidebar settings and passed to box.
		# This is so that we can - hopefully - apply bookmarks to individual boxes
		boxPrefs = self.sideBarGuiSavedPrefs.get('boxes',{}).get(boxCode)
		if not boxPrefs:
			boxPrefs = {}

		if kwargs.get('boxSuper')=='ListFilterBox':
			self._log.debug("Build '%s' box (ListFilterBox - %s)" % (boxCode, boxClass))

			kwargs.pop('objectName', None)
			box = boxClass(self,
			               what = boxCode,
			               boxObjectName = self.objectName()+'/bx/'+boxCode,
			               values = kwargs.pop('values', None),
			               boxHeight = boxHeight,
			               setHeightFromItemCount = kwargs.pop('setHeightFromItemCount', None),
			               maximumHeight = kwargs.pop('maximumHeight', None),
			               appPrefsPassToBox = boxPrefs,
						   **kwargs)

		else:
			self._log.debug("Build '%s' box (Box2 - %s)" % (boxCode, boxClass))
			box = boxClass(parent = self,
			               boxObjectName = self.objectName()+'/bx/'+boxCode,
			               config_page = self.config_page,
			               height = boxHeight,
			               appPrefsPassToBox = boxPrefs,
			               **kwargs)
		if boxCode==c.sb_tasks:
			self._log.critical('made box: %s' % box)

		# Build accordion - with default or saved collapse state. Note that
		# collapse state is overridden by _expandBoxesWithFilters(), which will
		# auto-expand any boxes that have active filters
		acc = self.accordion_widget.addItem(boxCode, boxTitle, box,
		                                    boxCollapse, **kwargs)
		self.boxes[boxCode] = box
		self.accordions[boxCode] = acc

	def clearGuiFilters(self, blockSignals=False):
		"""Clears all filters in the gui and resets the sidebar state."""
		# overridden by task_sidebar - only used by setSelectedSequences
		for code, box in self.boxes.items():
			box.clearSelection(blockSignals=True)
			self.refreshClearButtons()
			self.customSearch.clearCustomSearch(blockSignals=True)
			self.accordion_widget.setEnabled(True)
		qth.setValue(self.SEARCH_FIELD_UGLY_HACK, '', True)

		if self.clearButton.isVisible():
			self.clearButton.hide()
			QtGui.QApplication.processEvents()
		if not blockSignals:
			self.DADDY._emit_filters_changed()

	def refreshClearButtons(self): # used by task_sidebar
		"""Show clear button in accordion header if box has any active filters."""
		anyFilters = self.SEARCH_FIELD_UGLY_HACK.text() != ''
		for code, box in self.boxes.items():
			if getattr(box, '_boxInited', True):
				state = box.hasFilters()
				self.accordions[code].setShowClearButton(state, repaint=True)
				if state:
					anyFilters = True

		if self.showClearButton:
			isVisible = self.clearButton.isVisible()
			self.clearButton.setVisible(anyFilters)
			if isVisible != anyFilters:
				QtGui.QApplication.processEvents()

	def _setBoxHeightsFromContent(self, caller=None): # used by task_sidebar
		"""Auto-set height of boxes based on content. Task SideBar only"""
		for box in self.boxes.values():
			if hasattr(box, 'setHeightFromContent'):
				box.setHeightFromContent()

	def _expandBoxesWithFilters(self):
		"""Expands accordion sections that have active filters"""
		# Override any saved prefs or defaults, so that boxes that have active
		# filters are expanded
		for code, box in self.boxes.items():
			accordion = self.accordions[code]
			if box.hasFilters() and accordion.isCollapsed():
				accordion.setCollapsed(False)


class SideBar(object):
	"""
	.. list-table:: Sidebar gui Methods
   :header-rows: 1
   :widths: auto

   * - Method
     - Description
   * - ``buildSidebar()``
     - Creates an instance of ``SideBarGui`` and sets up signals.
   * - ``get_standard_filters()``
     - Collects standard filters from the gui components.
   * - ``getSidebarFilters()``
     - Constructs the full set of filters based on gui inputs.
   * - ``hasFilters()``
     - Checks if any filters are active.
   * - ``hasDefaultFilters()``
     - Checks if only default filters are active (needs implementation in child classes).
   * - ``_setCustomSearch(state)``
     - Handles changes in the custom search widget.
   * - ``applySidebarSettings()``
     - Applies saved preferences to the sidebar and its components.
   * - ``setBoxDefaults(bx18)``
     - Sets default configurations for filter boxes.
   * - ``appPrefs_sidebarGetState(saveBoxes=None)``
     - Gathers the current state of the sidebar for saving preferences.
   * - ``_emit_filters_changed(*x)``
     - Emits a signal when filters have changed.
   * - ``_setupBoxSignals()``
     - Connects signals from filter boxes to the sidebar.
	 """
	_guiClass = SideBarGui
	page_type = None
	_searchTextTip = ''
	_defaultCollapseState = None
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar')

	def __init__(self, parent, app=None, objectName2018='', config_page=None,
	             SEARCH_FIELD_UGLY_HACK = None, secretArgument=None):

		"""
		Notes:
		Usually inited by EntityPage_Gui._buildSideBar
		SEARCH_FIELD_UGLY_HACK is passed by caller

		Calls self.app18.preferences2018 to set self.sideBarPrefs

		Calls self.buildSidebar, which instances self._guiClass -
		usually this is SideBarGui class in same module

		buildSidebar *usually* calls applySidebarSettings(), _setupBoxSignals(),
		_afterSideBarBuild(). Task Sidebar applis prefs in diferent way

		"""
		assert not isinstance(app, basestring)
		assert isinstance(objectName2018, basestring)
		self.DICT = self.__dict__
		if secretArgument!=92232372309:
			qshot.RAISE_HELL('secretArgument')

		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# EntityPage_Gui._buildSideBar()
		self.SEARCH_FIELD_UGLY_HACK = SEARCH_FIELD_UGLY_HACK
		self.SEARCH_FIELD_UGLY_HACK.setToolTip(self._searchTextTip)
		self.SEARCH_FIELD_UGLY_HACK.setMinimumHeight(25)


		if not objectName2018:
			qshot.RAISE_HELL('objectname')
			objectName2018 = parent.page.objectName() + '/SideBar'
		self.setObjectName(objectName2018)
		self._WIDGETNAMEX = objectName2018

		# Damnit, do we really need to have the app connected everywhere. I'm starting
		# to hate this idea. Let's see how it goes...
		if app:
			self.app18 = qshot.core.connect_to_app2(self, app, 'SideBar')
		else:
			self.app18 = None
		self._log.debug("SideBar <%s> name='%s'" % (self.__class__.__name__, objectName2018))
		#super(SideBar, self).__init__(parent, objectName2018, config_page)

		self.projectname = config_page['projectname']
		self.config_page = config_page
		self.parentWidget = parent
		self.accordions = {}

		if self.app18:
			self.sideBarPrefs \
			    = self.app18.preferences2018.get(objectName2018, {})
		else:
			self.sideBarPrefs = {}
		self._REFACTOR_MOVED_BOXCONFIG = self._boxConfig2018()
		self.setBoxDefaults(self._REFACTOR_MOVED_BOXCONFIG)

		self.buildSidebar(parent, objectName2018)

	def __getattr__(self, key): # moving stuff around, so keep this for a while
		#if key not in ('getPreferences',
		#               'getPreferences_grid',
		#               'appPrefs_sidebarGetState',
		#               'statefulWidgetState',
		#               'mainPageGetPreferences',
		#               'thisFuckingPrefsSavingRefactor',
		#			   'getPreferences2020'
		#               'currentState',
		#			   'customSearch',
		#			   'signal_from_sidebar',):
		#	qshot.RAISE_HELL('Sidebar > sideBarWidget not vetted attr: ' + key)
		if 'sideBarWidget' not in self.__dict__:
			raise KeyError(key)
		return getattr(self.sideBarWidget, key)

	@property
	def boxes(self): # method rename hack
		return self.gui.boxes

	def setObjectName(self, name): # method rename hack
		self._objectName = name

	def parent(self):
		return self.parentWidget

	def objectName(self): # method rename hack
		return self._objectName

	def buildSidebar(self, parent, objectName2018): # SideBar
		"""Creates an instance of ``SideBarGui`` and sets up signals."""
		self._log.debug('Start buidling sidebar')
		self.gui = self._guiClass(parent = parent,
		                          daddy = self,
		                          settings = self.sideBarPrefs,
		                          boxConfig = self._REFACTOR_MOVED_BOXCONFIG,
		                          objectName2018 = objectName2018,
		                          config_page = self.config_page)
		self.gui.buildSidebar()
		self.sideBarWidget = self.gui
		self.sidebar_filters_changed = self.gui.sidebar_filters_changed
		if hasattr(self.gui, 'customSearch'):
			self.gui.customSearch.setCustomSearchState.connect(self._setCustomSearch)

		# Eh... so should prefs be applied by each individual box when built, or by SideBar?
		self.applySidebarSettings()
		self._setupBoxSignals()
		self._afterSideBarBuild()
		self._log.debug('Finished building sidebar')

	def _afterSideBarBuild(self):
		pass

	def get_standard_filters(self, caller=''): # used by task_sidebar
		"""Collects standard filters - primarily custom_search_filter."""
		assert isinstance(caller, basestring), TypeError('caller')

		# FIXME issues/76 2019-02-28: custom_search_filter stuff is done by
		# both SideBar.get_standard_filters() and sidebar_filters.getSidebarFilters().
		# Should only happen in one place
		filters = {'custom_search_filter': False}
		##customSearch = getattr(self.gui, 'customSearch', None)
		##if not customSearch:
		##	qshot.RAISE_HELL('not customSearch')
		##	return filters
		##if customSearch.checkBox.isChecked():
		##	#qshot.RAISE_HELL('custom_search_filter')
		##	if customSearch.text().startswith('qshot://'):
		##		filters.update({
		##		    'url': True,
		##			'custom_search_filter': True,
		##		    c.sidebar_textSearch: customSearch.text()})
		##		return filters
		##	else:
		##		key, value = customSearch.text().split(':')
		##		filters.update({
		##			'conditions': {'operator': 'all',
		##		                   'conditions': [[key, 'is', value.split(',')]]}
		##			           })
		##		return filters

		if self.SEARCH_FIELD_UGLY_HACK.text():
			filters[c.sidebar_textSearch] = self.SEARCH_FIELD_UGLY_HACK.text()

		if 'seqlist' in self.gui.boxes:
			sequences = self.gui.boxes['seqlist'].content.selectedEntities()
			if sequences:
				filters['seqlist-hack-2018'] = True
				filters['sequences'] = sequences
		return filters

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		""" Gathers conditions from all filter boxes and constructs a combined
		condition dict that includes all active conditions. - If a custom search
		is active, it overrides other filters with the custom conditions."""
		msg = '%s-SideBar.get_filters() - called from %s' \
		    % (self.config_page['page_type'], caller)
		self._log.debug(msg)
		return sbf.getSidebarFilters(self, caller)

	def hasFilters(self): # SideBar - # overridden by task_sidebar
		"""Checks if any filters are active"""
		#self._log.nag2('')
		return self.getSidebarFilters('hasFilters') != {}

	def hasDefaultFilters(self): # overridden by task_sidebar
		"""
		Usually equivalent to ``hasFilters()``, but in cases where a sidebar has
		a default set of filters (active projects on the Task page, for example),
		this method will return False when only the default filters are enabled,
		whereas ``hasFilters()`` will still return True.``

		This must be implemented on a child class. Always returns ``None`` by default."""
		return None

	def _setCustomSearch(self, state):
		"""Handles changes in the custom search widget"""
		self.accordion_widget.setEnabled(not state)
		self._emit_filters_changed()

	def __settings(self): pass

	@qshot.catch_errors
	def applySidebarSettings(self): # not used by task_sidebar
		"""Applies saved preferences to the sidebar and its components"""
		# This method has very little to do usually. Box order and collapse state
		# are applied by the sidebar's build method, and the settings for
		# individual boxs is applied by the box class. Eventually we'll probably
		# use something similar to this to apply different saved
		# config/bookmarks, so keep it for now
		_PREFSLOG.nag('')

		if self.sideBarPrefs.get('text_search'):
			# Set the text in the search lineEdit
			self.SEARCH_FIELD_UGLY_HACK.setText(self.sideBarPrefs['text_search'],
			                                    blockSignals = True)
		self.gui.refreshClearButtons()
		if hasattr(self.gui, '_expandBoxesWithFilters'):
			self.gui._expandBoxesWithFilters()

		collapseSavedState = self.sideBarPrefs.get(c.sidebar_boxCollapsed, {})
		for code, conf in self._REFACTOR_MOVED_BOXCONFIG.items():
			if code in collapseSavedState:
				conf['boxCollapse'] = collapseSavedState.get(code)
				self.accordions[code].setCollapsed(conf['boxCollapse'])
		self.gui._expandBoxesWithFilters()

	def setBoxDefaults(self, bx18):
		"""Sets default configurations for filter boxes"""
		for code, conf in bx18.items():
			conf['boxCode'] = code

		collapseDefaults = self._defaultCollapseState or {}
		for code, conf in bx18.items():
			if 'boxCollapse' not in conf:
				conf['boxCollapse'] = collapseDefaults.get(code)

			if conf.get('boxSuper') == 'ListFilterBox':
				conf.setdefault('boxTitle', code.capitalize())
				conf.setdefault('objectName', self.objectName()+'/box/'+code)
				conf.setdefault('setHeightFromItemCount', True)
				conf.setdefault('setHeightFromItemCount', True)

	def appPrefs_sidebarGetState(self, saveBoxes=None, caller=''): # SideBar
		"""Save filterBox order and collapse state"""
		_PREFSLOG.nag('Save settings on %s' % self.objectName())

		box_order = []
		for i in range(self.gui.accordion_widget.widget().layout().count()-1):
			itemAt = self.gui.accordion_widget.itemAt(i)
			if isinstance(itemAt, accordion.AccordionItem):
				box_order.append(self.gui.accordion_widget.itemAt(i)._code)

		save = {
		    c.sidebar_boxCollapsed: {code: accItem.isCollapsed()
		                             for code, accItem in self.accordions.items()},
		    c.sidebar_boxOrder: box_order,
		    c.sidebar_textSearch: self.SEARCH_FIELD_UGLY_HACK.text(),
		}

		if saveBoxes is False:
			# Only getting box order and collapse state when this is called from Task SideBar
			self.sideBarPrefs.update(save)
			return save

		save[c.sidebar_boxes] = {}
		for name, box in self.gui.boxes.items():
			if hasattr(box, 'getBoxSettings'):
				state = box.getBoxSettings(updateBoxPrefs=True)
			elif hasattr(box, 'saveBoxSettings'):
				state = box.saveBoxSettings(caller='appPrefs_sidebarGetState')
			else:
				state = None
			if not state:
				_PREFSLOG.warn('Failed to get state on %s box (%s)' % (name, box))

			save[c.sidebar_boxes][name] = state
		if len(self.gui.boxes) != len(save[c.sidebar_boxes]):
			_PREFSLOG.warning('Not all boxes saved')

		save['-hello/SideBar.appPrefs_sidebarGetState'] = self.objectName()

		# Probably insert updated dict into existing saved prefs dict,
		# since that's also set on a lot of child boxes and other widget
		self.sideBarPrefs.clear()
		self.sideBarPrefs.update(save)
		return save

	def _appPrefs_save(self):
		qshot.RAISE_HELL('hey there') # 2022-05
		_PREFSLOG.debug('')
		# Silly> This saves ALL preferences - not just this one box. Deal w later
		self.app18.preferences2018.save_preferences()
		# set self.sideBarPrefs again. Not sure we need this
		self.sideBarPrefs \
		    = self.app18.preferences2018.get(self.objectName(), {}) # type: dict
	saveSettings = _appPrefs_save

	def __signals(self): pass

	def _emit_filters_changed(self, *x): # used by task_sidebar
		self._log.debug('Sidebar._emit_filters_changed()')
		self.sidebar_filters_changed.emit()
		self.gui.refreshClearButtons()

	def _setupBoxSignals(self):
		"""Connects signals from filter boxes to the sidebar"""
		self._log.debug('')
		for code, box in self.gui.boxes.items():
			box.signal_box_changed_2015.connect(
			    lambda *x: self._emit_filters_changed(*x))

			if hasattr(box, 'signal_boxChanged_2018'):
				box.signal_boxChanged_2018.connect(
				    lambda *x: self._emit_filters_changed())

			if code in self.accordions:
				self.accordions[code].clear_selection.connect(
				    lambda b=box: b.clearSelection(blockSignals=False))
			else:
				print('Missing accordion: %s' % code)

			if hasattr(box, 'signal_command_from_box'):
				box.signal_command_from_box.connect(
					lambda *x: self.gui.signal_from_sidebar.emit(*x))

		self.SEARCH_FIELD_UGLY_HACK.funkyTextEditDone.connect(
	                            lambda x: self._onSidebarTextSearch())

	def _onSidebarTextSearch(self):
		self._log.debug('')
		filters = self.getSidebarFilters('_onSidebarTextSearch')
		filters.pop('uid', None)
		if filters == {'custom_search_filter': False, c.sidebar_textSearch: u''}:
			self.clear()
			return
		else:
			self._emit_filters_changed()


class CustomSearchWidget(QtGui.QWidget):
	"""Widget for entering custom search queries. It includes a checkbox
	and a line edit."""
	_log = loggers.getLogger('qshot.gui.SIDEBAR.CustomSearchWidget')
	setCustomSearchState = QtCore.Signal(bool)

	def __init__(self, parent):
		super(CustomSearchWidget, self).__init__(parent)
		self._log.debug('')
		self.hide()
		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)
		self.checkBox = QtGui.QCheckBox('Custom Filter')
		self.checkBox.setStyleSheet('color:yellow')

		CONFIG._set_tooltip(self.checkBox, 'shot_sidebar 02w2js')
		self.lineEdit = qtw1.LineEdit(self,
		                              readOnly=True,
		                              visible=False,
		                              styleSheet='color:yellow')
		CONFIG._set_tooltip([self.checkBox,self.lineEdit],
		                    'shot_sidebar 02w2js')

		self.checkBox.clicked.connect(self.clearCustomSearch)
		layout.addWidget(self.checkBox)
		layout.addWidget(self.lineEdit)

	def setActive(self, state, text, label='Custom Filter', blockSignals=False):
		pageType = self.parent().config_page['page_type']
		import qshot.config.gui as config_gui
		if config_gui.menu_selection(pageType):
			self._log.debug('')
			qth.setValue(self.checkBox, state, True)
			qth.setValue(self.lineEdit, text, True)
			if not blockSignals:
				self.setCustomSearchState.emit(True)
			self.show()

	def isChecked(self):
		#self._log.nag2('')
		return self.checkBox.isChecked()

	def clearCustomSearch(self, blockSignals=False):
		"""Disable custom_search checkBox and re-enable accordion"""
		self._log.debug('')
		qth.setValue(self.checkBox, False, False)
		qth.setValue(self.lineEdit, '', False)
		self.hide()
		if not blockSignals:
			QtGui.QApplication.processEvents()
			self.setCustomSearchState.emit(False)

	def text(self):
		#self._log.nag2('')
		return self.lineEdit.text().strip()

def _demo(sidebar_class, config_page, launch=True, exec_=True, parent=None, embed=None, **kwargs):
	import pprint
	import qshot
	import qshot.icons2 as qicons
	from qshot.qt import QtGui, set_windows_app_id
	from qshot.qt.widgets.lineEdit import ClearableLineEdit
	from qshot.qt.style import applyQshotStyle
	from qshot import loggers
	import qshot.entities.task.page.task_sidebar_debug as tsb_debug

	loggers.QSHOT_LOGGER.setLevel(loggers.NAG2)
	for logname in  ('qshot', 'qshot.gui.SIDEBAR'):
		loggers.getLogger(logname).setLevel(loggers.NAG2)
	qslogger = loggers.getLogger('qshot')
	if not qslogger.handlers:
		loggers.addSocketHandler(qslogger)

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	if not embed:
		applyQshotStyle()

	class DemoWindow(QtGui.QMainWindow):
		def __init__(self, parent):
			super(DemoWindow, self).__init__(parent)
			self.resize(300, 900)
			set_windows_app_id('SideBarDemoWindow')
			self.setWindowTitle('SideBarDemoWindow')
			self.setWindowIcon(qicons.qvisten.qvistenBlue.QIcon)

		def setupUi(self):
			widget = QtGui.QWidget()
			self.mainLayout = QtGui.QVBoxLayout(self)
			widget.setLayout(self.mainLayout)

			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                             objectName2018 = 'SideBarDemo',
			                             SEARCH_FIELD_UGLY_HACK = ClearableLineEdit(self),
			                             config_page=config_page,
			                             secretArgument=92232372309)
			gui = self.sidebar.sideBarWidget
			self.sidebar.sidebar_filters_changed.connect(
			    lambda *x: self.onChanged_filters())
			self.mainLayout.addWidget(self.sidebar.sideBarWidget)
			self.mainLayout.insertWidget(0, QtGui.QLineEdit())
##			self.mainLayout.insertWidget(1, self.sidebar.SEARCH_FIELD_UGLY_HACK)

			if 1:#not config_page['page_type']=='Task' and tsb_debug.SHOW_DEBUG_WIDGET:
				lay = QtGui.QHBoxLayout()
				button = qdebug_widgets.makeReloadButton(self)
				button2 = qdebug_widgets.makeWingButton(self)
				lay.addWidget(button)
				lay.addWidget(button2)
				self.sidebar.sideBarWidget.mainLayout.insertLayout(0, lay)

		def sequence_selected(self, selected):
			print('sequence_selected: %s' % map2(str, selected))

		def onChanged_filters(self, *x):
			print('-'*80)
			filters = self.sidebar.getSidebarFilters('DemoWindow.onChanged_filters')
			print(pprint.pformat(filters))

		def bootstrap(self, APPX):
			self._app_id_refactor = APPX.__id__ # damnit

			import qshot.gui.main_config as main_config
			self.config_global = main_config.GuiConfig(self, APPX) # bootstrap

			self.app18 = qshot.core.connect_to_app2(self, APPX, 'PublishedWindow')
			APPX.window = self

	import qshot.core
	import qshot.gui.main_config

	#sideBarDemoApp = Application(id_2018=[qshot.__id2__,
	#                                      'SideBarDemo-'+config_page['page_type']])

	window = DemoWindow(parent)
	#window.bootstrap(sideBarDemoApp)
	window.setupUi()
	window.resize(300, 900)
	#debugRow = qdebug_widgets.build_debugbar(window, None)
	#window.mainLayout.insertWidget(0, debugRow)
	if not embed:
		window.show()
	if exec_:
		qapp.exec_()
	else:
		return window
