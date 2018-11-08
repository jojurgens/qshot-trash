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

class SideBarGui(stateful.StatefulScrollArea):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.SideBarGui(default)')
	_log = loggers2.getLogger('SIDEBAR.SideBarGui')

	sidebar_filters_changed = QtCore.pyqtSignal()

	def __init__(self, parent, daddy=None, settings=qshot.NULL,
	             boxConfig=None, objectName2018='', config_page=None, app=None):
		assert isinstance(daddy, SideBar)
		assert isinstance(boxConfig, (qshot.odict, dict))
		assert isinstance(objectName2018, basestring)
		super(SideBarGui, self).__init__(parent, objectName2018, config_page)

		if settings is qshot.NULL:
			qshot.RAISE_HELL('app prefs not passed to sidebar gui')

		# Dirty hack: We're accessing some methods on the parent SideBar class.
		# Should of course use signals, but that's boring
		self.DADDY = daddy
		self.sideBarGuiSavedPrefs = settings

		self.config_page = config_page
		self._boxConfig = boxConfig
		self.boxes = {}
		self.accordions = daddy.accordions #  oh dear lord
		self.SEARCH_FIELD_UGLY_HACK = daddy.SEARCH_FIELD_UGLY_HACK # ibid

	@property
	def app18(self):
		# task sidebar (and a few others maybe) need this. Deprecate
		return self.DADDY.app18

	def buildSidebar(self): # SideBarGui
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)

		self.mainLayout = QtGui.QVBoxLayout(self)

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.insertWidget(0, QtGui.QLabel('SideBar.mainLayout'))

		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,5,0,5) # l t r b
		self.setContentsMargins(0,0,0,0)

		acc = self.accordion_widget = accordion.AccordionWidget(self)
		acc.WIDGETNAME = \
		    '{projectname}_{page_type}/AccordionWidget'.format(**self.config_page)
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

		self.customSearch = CustomSearchWidget(self)
		self.mainLayout.insertWidget(0, self.customSearch)

	def _addItems2018(self):
		#self._log.nag('')
		self.loading = False
		boxes = self._boxConfig

		# ---------------------------------------------------------------------
		# same code:

		# Restore box order from prefs
		# This should be done by main SideBar class, so box order is restored
		# on all pages. Or is it already?
		# Or, wait - _boxConfig2018 is already doing this. We don't really
		# need this method at all
		boxOrder = self.sideBarGuiSavedPrefs.get(c.sidebar_boxOrder, [])
		if any([x not in boxOrder for x in boxes]):
			# New box has been added since last time prefs were saved.
			# Just restore defaults - anything else is too much hassle
			self._log.info('Restore box order old/new: %i/%i items - old: %s - new: %s'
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
		boxPrefs = self.sideBarGuiSavedPrefs.get('boxes',{}).get(boxCode)
		if not boxPrefs:
			boxPrefs = {}
		##if qshot.DEV:
		##	boxTitle = str(boxClass).split("'")[1]\
		##		                    .replace('qshot.gui.','')\
		##		                    .replace('qshot.entities.','')
		if kwargs.get('boxSuper')=='ListFilterBox':
			self._log.info("Build '%s' box (ListFilterBox - %s)" % (boxCode, boxClass))
			box = boxClass(self,
			               what = boxCode,
			               boxObjectName = self.objectName()+'/bx/'+boxCode,
			               values = kwargs.get('values'),
			               height = boxHeight,
			               show_count = kwargs.get('show_count'),
			               setHeightFromItemCount = kwargs.get('setHeightFromItemCount'),
			               maximumHeight = kwargs.get('maximumHeight'),
			               appPrefsPassToBox = boxPrefs,
			               sb_secretArgument = 129129)

		else:
			self._log.info("Build '%s' box (Box2 - %s)" % (boxCode, boxClass))
			box = boxClass(parent = self,
			               boxObjectName = self.objectName()+'/bx/'+boxCode,
			               config_page = self.config_page,
			               height = boxHeight,
			               appPrefsPassToBox = boxPrefs,
			               sb_secretArgument = 129129,
			               **kwargs)
		if boxCode=='taskfilters':
			self._log.critical('made box: %s' % box)

		# Build accordion - with default or saved collapse state. Note that
		# collapse state is overridden by setDefaultCollapseState(), which will
		# auto-expand any boxes that have active filters
		acc = self.accordion_widget.addItem(boxCode, boxTitle, box,
		                                    boxCollapse, **kwargs)
		self.boxes[boxCode] = box
		self.accordions[boxCode] = acc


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

	def _setBoxHeightsFromContent(self, caller=None): # used by task_sidebar
		"""Auto-set height of boxes based on content. Task SideBar only"""
		#self._log.nag2('_setBoxHeightsFromContent start - called from %s'%caller)
		for box in self.boxes.values():
			if hasattr(box, '_setHeightFromContent'):
				box._setHeightFromContent()
		#self._log.nag2('_setBoxHeightsFromContent end')

	def setDefaultCollapseState(self):
		# Override any saved prefs or defaults, so that boxes that have active
		# filters are expanded
		for code, box in self.boxes.items():
			accordion = self.accordions[code]
			if box.hasFilters() and accordion.isCollapsed():
				accordion.setCollapsed(False)



class SideBar(object):
	_guiClass = SideBarGui
	page_type = None
	_log = loggers2.getLogger('SIDEBAR.SideBar')

	def __init__(self, parent, objectName2018='', config_page=None,
	             SEARCH_FIELD_UGLY_HACK = None, APPX=None, secretArgument=None):
		self.DICT = self.__dict__
		if secretArgument!=92232372309:
			qshot.RAISE_HELL('secretArgument')


		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		self.SEARCH_FIELD_UGLY_HACK = SEARCH_FIELD_UGLY_HACK
		import qshot.qt.widgets.lineEdit2 as mod
		isinstance(SEARCH_FIELD_UGLY_HACK, mod.FunkyLineEdit)

		if not objectName2018:
			objectName2018 = parent.page.objectName() + '/SideBar'
		self.setObjectName(objectName2018)
		self._WIDGETNAMEX = objectName2018

		self.app18 = qshot.core.connect_to_app2(self, APPX, 'SideBar')
		self._log.debug("SideBar <%s> name='%s'" % (self.__class__.__name__, objectName2018))
		#super(SideBar, self).__init__(parent, objectName2018, config_page)

		self._projectname = config_page['projectname']
		self.config_page = config_page
		self.parentWidget = parent
		self.accordions = {}

		self.sideBarPrefs \
		    = self.app18.preferences2018.get(objectName2018, {})
		self._REFACTOR_MOVED_BOXCONFIG = self._boxConfig2018()

		self.buildSidebar(parent, objectName2018)

	def __getattr__(self, key): # moving stuff around, so keep this for a while
		if key not in ('getPreferences',
		               'getPreferences_grid',
		               'appPrefs_sidebarGetState',
		               'currentState', 'fill_seqlist',
		               'thisFuckingPrefsSavingRefactor'):
			key # breakpoint 2018-10-30
		return getattr(self.sideBarWidget, key)

	@property
	def boxes(self): # method rename hack
		return self.gui.boxes

	def setObjectName(self, name): # method rename hack
		self._objectName = name

	def objectName(self): # method rename hack
		return self._objectName

	def buildSidebar(self, parent, objectName2018): # SideBar
		self._log.debug('')
		self.gui = self._guiClass(parent = parent,
		                          daddy = self,
		                          settings = self.sideBarPrefs,
		                          boxConfig = self._REFACTOR_MOVED_BOXCONFIG,
		                          objectName2018 = objectName2018,
		                          config_page = self.config_page)
		self.gui.buildSidebar()
		self.sideBarWidget = self.gui
		self.sidebar_filters_changed = self.gui.sidebar_filters_changed

		# Eh... so should prefs be applied by each individual box when built, or by SideBar?
		self.applySidebarSettings()
		self._setupBoxSignals()
		self._afterSideBarBuild()

	def _afterSideBarBuild(self):
		self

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

		if 'seqlist' in self.gui.boxes:
			sequences = self.gui.boxes['seqlist'].content.selectedEntities()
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
		# This method has very little to do usually. Box order and collapse state
		# are applioed by the sidebar's build method, and the settings for
		# individual boxs is applied by the box class. Eventually we'll probably
		# use something similar to this to apply different saved
		# config/bookmarks, so keep it for now
		self._log.debug('')
		# Apply prefs to boxes - but aren't boxes already doing that.
		# Oh man. Let's try to STOP THIS MADNESS
		##for box in self.gui.boxes.values():
		##	if hasattr(box, 'appPrefs_boxApplyState'):# and box._boxInited:
		##		box.appPrefs_boxApplyState()
		##		if hasattr(box, '_HACKFUCK_appPrefs_boxApplyState_called'):
		##			self._log.warn('_HACKFUCK_appPrefs_boxApplyState_called')
		##		elif( not hasattr(box, '_HACKFUCK_appPrefs_boxApplyState_dontCallThisFuckYou')
		##		      and not hasattr(box, '_HACKFUCK_appPrefs_boxApplyState_getsCalledByShowEvent')):
		##			self._log.warn("appPrefs_boxApplyState called? (%s)" % box)
		##	elif hasattr(box, 'applyBoxSettings'):
		##		box.applyBoxSettings()

		if self.sideBarPrefs.get('text_search'):
			# Set the text in the search lineEdit
			self.SEARCH_FIELD_UGLY_HACK.setText(self.sideBarPrefs['text_search'],
			                                    blockSignals = True)
		self.gui.refreshClearButtons()
		if hasattr(self.gui, 'setDefaultCollapseState'):
			self.gui.setDefaultCollapseState()

	def appPrefs_sidebarGetState(self, saveBoxes=None, caller=''): # SideBar
		"""Save filterBox order and collapse state"""
		self._log.info('')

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

		if saveBoxes is False:
			# Only getting box order and collapse state when this is called from Task SideBar
			self.sideBarPrefs.update(save)
			return save

		save[c.sidebar_boxes] = {}
		for name, box in self.gui.boxes.items():
			objectName = box.objectName()
			if hasattr(box, 'getBoxSettings'):
				state = box.getBoxSettings(updateBoxPrefs=True) # print(name, box.getBoxSettings())
				##if not state:
				##	# Call again for debug purposes
				##	box.getBoxSettings()
			elif hasattr(box, 'saveBoxSettings'):
				state = box.saveBoxSettings(caller='appPrefs_sidebarGetState')
				# Call again for debug purposes
				if not state:
					box.saveBoxSettings(caller='appPrefs_sidebarGetState')
			else:
				state = None
			save[c.sidebar_boxes][name] = state
		if len(self.gui.boxes) != len(save[c.sidebar_boxes]):
			self._log.warning('Not all boxes saved')

		save['prefs_saved'] = dt.datetime.now()
		save['-hello/SideBar.appPrefs_sidebarGetState'] = self.objectName()

		# Probably insert updated dict into existing saved prefs dict,
		# since that's also set on a lot of child boxes and other widget
		self.sideBarPrefs.clear()
		self.sideBarPrefs.update(save)
		#import pprint
		#print('%s #934uydd' % '#'*100)
		#pprint.pprint(save)
		#print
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
			                             secretArgument=92232372309,
			                             APPX=self.app18)
			gui = self.sidebar.gui
			self.sidebar.sidebar_filters_changed.connect(
			    lambda *x: self.onChanged_filters())
			self.mainLayout.addWidget(self.sidebar.gui)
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
