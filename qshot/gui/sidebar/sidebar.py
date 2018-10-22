import datetime as dt
from warnings import warn

import qshot
from qshot.qt import QtGui, QtCore
from qshot import constants as c
import qshot.config as CONFIG
import qshot.loggers as loggers
import qshot.loggers2 as loggers2
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtwidgets
import qshot.qt.widgets.accordion as accordion
import qshot.qt.widgets.stateful as stateful
import sidebar_filters as sbf

accordion.AccordionWidget.NoDragDrop = True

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
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.SideBarGui(default)')
	_log = loggers2.getLogger('SIDEBAR.SideBarGui')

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

	def buildSidebar(self):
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

		self._addItems2018()
##		if self.config_page['page_type'] in ('Task','TaskSidebarDemo', 'Shot', 'Asset',
##		                                     'Movie', 'Version', 'Render', 'Candidate',
##		                                     'Assetfile'):
##			self._addItems2018()
##		elif hasattr(self, '_addItems2017'):
##			# Eh... So Note and Take Sidebar has this, and all others have _addItems, but
##			# maybe SOME have it on SideBar class. This is some refactor that
##			# was never finished, I guess
##			self._addItems2017()
##		elif hasattr(self, '_addItems'):
##			self._addItems() # oh dear
##		else:
##			self._log.warn('Call outdated _addItems method on %s' % self.DADDY)
##			self.DADDY._addItems() # Project Asset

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
		# Or, wait - _boxConfig2018 is already doing this. We don't really
		# need this method at all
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
##			self._log.debugBox = _DebugBox(self.DADDY)
##			self._log.debugBox.setMaximumWidth(210)
##			self.mainLayout.addWidget(self._log.debugBox)

	def _buildBox2018(self, boxCode, boxClass, boxTitle, boxHeight=None,
	                  boxCollapse=False, **kwargs):
		# Prefrences for each box are grabbed from saved sidebar settings and passed to box.
		# This is so that we can - hopefully - apply bookmarks to individual boxes
		DADDY, pageConfig = self.DADDY, self.config_page
		boxPrefs = self.appPrefs_sidebarSavedSettings.get('boxes',{}).get(boxCode)
		if not boxPrefs:
			boxPrefs = {}
		##if qshot.DEV:
		##	boxTitle = str(boxClass).split("'")[1]\
		##		                    .replace('qshot.gui.','')\
		##		                    .replace('qshot.entities.','')
		if kwargs.get('boxSuper')=='ListFilterBox':
			self._log.info("Build '%s' box (ListFilterBox - %s)" % (boxCode, boxClass))
			box = boxClass(self.DADDY, what=boxCode,
			               objectName = kwargs['objectName'],
			               values = kwargs.get('values'),
			               height = boxHeight,
			               show_count = kwargs.get('show_count'),
			               setHeightFromItemCount = kwargs.get('setHeightFromItemCount'),
			               maximumHeight = kwargs.get('maximumHeight'),
			               appPrefsPassToBox = boxPrefs)

		else:
			self._log.info("Build '%s' box (Box2 - %s)" % (boxCode, boxClass))
			box = boxClass(self.DADDY,
			               name = self.DADDY.objectName()+'/'+boxCode,
			               objectName2018 = self.DADDY.objectName()+'/'+boxCode,
			               config_page = self.config_page,
			               height = boxHeight,
			               appPrefsPassToBox = boxPrefs,
			               **kwargs)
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
		self._log.debug('')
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
		#self._log.nag2('')
		for code, box in self.boxes.items():
			if getattr(box, '_boxInited', True):
				state = box.hasFilters()
				self.accordions[code].setShowClearButton(state, repaint=True)

	def setBoxDefaults(self, bx18):
		boxCollapse = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxCollapsed, [])
		if self.config_page['page_type']=='Shot':
			# Shot sidebar had less defaults, so keep it as is for  a while
			for code, conf in bx18.items():
				conf['boxCode'] = code
				conf['boxCollapse'] = code in boxCollapse
		else:
			for code, conf in bx18.items():
				conf['boxCode'] = code
				conf['boxCollapse'] = code in boxCollapse
				if conf.get('boxSuper') == 'ListFilterBox':
					conf.setdefault('boxTitle', code.capitalize())
					conf.setdefault('objectName', self.DADDY.objectName()+'/box/'+code)
					conf.setdefault('setHeightFromItemCount', True)
					conf.setdefault('setHeightFromItemCount', True)

	def _setBoxHeightsFromContent(self, caller=None): # used by task_sidebar
		"""Auto-set height of boxes based on content. Task SideBar only"""
		#self._log.nag2('_setBoxHeightsFromContent start - called from %s'%caller)
		for box in self.boxes.values():
			if hasattr(box, '_setHeightFromContent'):
				box._setHeightFromContent()
		#self._log.nag2('_setBoxHeightsFromContent end')

	def setDefaultCollapseState(self):
		# Only supported on Version sidebar - might want it other places as well
		for code, box in self.boxes.items():
			accordion = self.accordions[code]
			if box.hasFilters() and accordion.isCollapsed():
				accordion.setCollapsed(False)



class SideBar(stateful.StatefulScrollArea):
	_guiClass = SideBarGui
	page_type = None
	sidebar_filters_changed = QtCore.pyqtSignal()

	_log = loggers2.getLogger('SIDEBAR.SideBar')

	def __init__(self, parent, objectName2018='', config_page=None,
	             SEARCH_FIELD_UGLY_HACK = None, APPX=None):
		self.DICT = self.__dict__

		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		self.SEARCH_FIELD_UGLY_HACK = SEARCH_FIELD_UGLY_HACK
		assert SEARCH_FIELD_UGLY_HACK is not None
		assert objectName2018

		if not objectName2018:
			objectName2018 = parent.page.objectName() + '/SideBar'
		self.app18 = qshot.core.connect_to_app2(self, APPX, 'SideBar')
		self._log.debug("SideBar <%s> name='%s'" % (self.__class__.__name__, objectName2018))

		super(SideBar, self).__init__(parent, objectName2018, config_page)

		self._projectname = config_page['projectname']
		self.config_page = config_page
		self.accordions = {}
		self.sideBarSavedPrefs = self.app18.preferences2018.get(self.objectName(), {})

		self._BUILDING = True
		self.buildSidebar()
		self._BUILDING = False

	@property
	def boxes(self): # method rename hack
		return self.gui.boxes

	def buildSidebar(self):
		self._log.debug('')
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)

		self.gui = self._guiClass(self, self.sideBarSavedPrefs)
		self.gui.buildSidebar()

		self.applySidebarSettings()
		self._setupBoxSignals()
		self._afterSideBarBuild()

	def _afterSideBarBuild(self):
		self

	@property
	def _addItems(self):
		raise DeprecationWarning('SideBar._addItems')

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


	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		self._log.debug('%s-SideBar.get_filters() - called from %s' \
		           % (self.config_page['page_type'], caller))
		return sbf.getSidebarFilters(self, caller)


	def hasFilters(self): # SideBar - # overridden by task_sidebar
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

	def __settings(self): pass

	@qshot.catch_errors
	def applySidebarSettings(self): # not used by task_sidebar
		self._log.debug('')
		for box in self.boxes.values():
			if hasattr(box, 'appPrefs_boxApplyState'):# and box._boxInited:
				box.appPrefs_boxApplyState
				if hasattr(box, '_HACKFUCK_appPrefs_boxApplyState_called'):
					self._log.warn('_HACKFUCK_appPrefs_boxApplyState_called')
				elif( not hasattr(box, '_HACKFUCK_appPrefs_boxApplyState_dontCallThisFuckYou')
				      and not hasattr(box, '_HACKFUCK_appPrefs_boxApplyState_getsCalledByShowEvent')):
					self._log.warn("appPrefs_boxApplyState called? (%s)" % box)
			elif hasattr(box, 'applyBoxSettings'):
				box.applyBoxSettings()
		self.gui.refreshClearButtons()


	def appPrefs_sidebarGetState(self, saveBoxes=True, caller=''): # SideBar
		"""Save filterBox order and collapse state"""
		self._log.debug('')

		box_order = []
		for i in range(self.gui.accordion_widget.widget().layout().count()-1):
			itemAt = self.gui.accordion_widget.itemAt(i)
			if isinstance(itemAt, accordion.AccordionItem):
				box_order.append(self.gui.accordion_widget.itemAt(i)._code)

		save = {
		    c.sidebar_boxCollapsed: sorted([code for code, accItem in self.accordions.items()
		                                    if accItem.isCollapsed()]),
		    c.sidebar_boxOrder: box_order,
		    c.sidebar_textSearch: self.SEARCH_FIELD_UGLY_HACK.text(),
		}

		if saveBoxes:
			save[c.sidebar_boxes] = {}
			for name, box in self.boxes.items():
				objectName = box.objectName()
				if hasattr(box, 'appPrefs_boxGetState'):
					state = box.appPrefs_boxGetState()
				elif hasattr(box, 'saveBoxSettings'):
					state = box.saveBoxSettings(caller='appPrefs_sidebarGetState')
				else:
					state = None
				save[c.sidebar_boxes][name] = state
			if len(self.boxes) != len(save[c.sidebar_boxes]):
				warn('Not all boxes saved')

		save['prefs_saved'] = dt.datetime.now()
		self.sideBarSavedPrefs = save
		return save

	def __signals(self): pass

	def _emit_filters_changed(self, *x): # used by task_sidebar
		self._log.debug('Sidebar._emit_filters_changed()')
		self.sidebar_filters_changed.emit()
		self.gui.refreshClearButtons()

	def leaveEvent(self, event): # used by task_sidebar
		#self._log.nag2('')
		self.gui._setBoxHeightsFromContent()

	def _setupBoxSignals(self):
		self._log.debug('')
		for code, box in self.boxes.items():
			box.signal_box_changed_2015.connect(
			    lambda *x: self._emit_filters_changed(*x))

			if hasattr(box, 'signal_boxChanged_2018'):
				box.signal_boxChanged_2018.connect(
				    lambda *x: self._emit_filters_changed())

			if code in self.accordions:
				self.accordions[code].clear_selection.connect(
				    lambda b=box: b.clearSelection(blockSignals=False))
			else:
				print 'Missing accordion:', code

		self.SEARCH_FIELD_UGLY_HACK.funkyTextEditDone.connect(
	                            lambda x: self._onSidebarTextSearch())

	def _onSidebarTextSearch(self):
		self._log.debug('')
		filters = self.getSidebarFilters('_build_sidebar')
		filters.pop('uid', None)
		if filters == {'custom_search_filter': False, c.sidebar_textSearch: u''}:
			self.clear()
			return
		else:
			self._emit_filters_changed()


class CustomSearchWidget(QtGui.QWidget):
	#_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.CustomSearchWidget')
	_log = loggers2.getLogger('SIDEBAR.CustomSearchWidget')

	def __init__(self, parent):
		super(CustomSearchWidget, self).__init__(parent)
		self._log.debug('')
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
		self._log.debug('')
		qth.setValue(self.checkBox, state, blockSignals)
		self.show()

	def isChecked(self):
		#self._log.nag2('')
		return self.checkBox.isChecked()

	def clearCustomSearch(self, *x):
		"""Disable custom_search checkBox and re-enabole accordion"""
		self._log.debug('')
		self.parent().accordion_widget.setEnabled(True)
		self.checkBox.setChecked(False)
		qth.setValue(self.lineEdit, '', True)
		QtGui.QApplication.processEvents() # 2015-02-01
		self.parent()._emit_filters_changed()
		self.hide()

	def text(self):
		#self._log.nag2('')
		return self.lineEdit.text().strip()


def _demo(sidebar_class, config_page, launch=True, **kwargs):
	import pprint
	import qshot
	from qshot.qt import QtGui
	from qshot.qt.widgets.lineEdit import ClearableLineEdit
	import qshot.lib.debug

	qapp = QtGui.QApplication([])

	class DemoWindow(QtGui.QMainWindow):
		def __init__(self, parent):
			super(DemoWindow, self).__init__(parent)
			self.resize(300, 900)

		def setupUi(self):
			widget = QtGui.QWidget()
			self.mainLayout = QtGui.QVBoxLayout(self)
			widget.setLayout(self.mainLayout)

			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                             objectName2018 = 'SideBarDemo',
			                             SEARCH_FIELD_UGLY_HACK = ClearableLineEdit(self),
			                             config_page=config_page,
			                             APPX=self.app18)
			gui = self.sidebar.gui
			self.sidebar.sidebar_filters_changed.connect(
			    lambda *x: self.onChanged_filters())
			self.mainLayout.addWidget(self.sidebar)
			self.mainLayout.insertWidget(0, self.sidebar.SEARCH_FIELD_UGLY_HACK)

			lay = QtGui.QHBoxLayout()
			import qshot.lib.debug
			button = qshot.lib.debug.build_reload_button(self)
			button2 = qshot.lib.debug.build_wing_button(self)
			lay.addWidget(button)
			lay.addWidget(button2)
			self.sidebar.gui.mainLayout.insertLayout(0, lay)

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

	import qshot.core
	from qshot.core import Application
	import qshot.gui.main_config

	sideBarDemoApp = Application(id_2018=[qshot.__id2__,
	                                      'SideBarDemo-'+config_page['page_type']])

	window = DemoWindow(None)
	window.bootstrap(sideBarDemoApp)
	window.setupUi()
	debugRow = qshot.lib.debug.build_debugbar(window, sideBarDemoApp)
	window.mainLayout.insertWidget(0, debugRow)
	sideBarDemoApp.gui.apply_dark_scheme()
	window.show()
	qapp.exec_()
