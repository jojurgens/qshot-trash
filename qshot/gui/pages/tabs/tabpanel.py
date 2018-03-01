# JUST DESTROY THIS SHIT IN A FIRNG BLAZE OF REFACTOR VIOLENCE
import time
#from tabwidget import *
from tabwidget import EntityTab
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.stateful
from qshot.lib.debug import typecheck

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

"""
How to name these things...

SideBar (left)
Pane (bottom, right)
TabWidget - the QTabWidget in each pane
Panel - each tab in the TabWidget
"""


class PagePanel(EntityTab):
	"""
	:param parent: The widget's Qt parent
	:param APPX: Application
	:param objectName2019: The widget's name. This is being refactored for the thousandth time.
	:param page_type: ie 'Shot', 'Asset', 'Task'
	:param trf_parentPageConfig: Config for the page that the current panel belongs to.
	:param trf_initialView: Which grid layout to display initially on pages that have a main grid. Default is boxView, alternatives are gridView and cardView
	:param trf_defaultGrouping: Default grouping of grid - overridden by user prefs after first usage.
	:param trf_sortBy: Default sorting of grid - overridden by user prefs after first usage.
	:param toolbar_module: Toolbar class. Not sure if this is in use. sadasdasdasdasdasd
	:param trf_gridConfig: The giga config for the grid, on pages that have a main grid.asdasd
	"""
	after_grid_selection_changed = QtCore.pyqtSignal
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc

	_log = loggers.register_logger(_LOGNAME+'.EntityTab')

	def __init__(self, parent, app,
	             trf_pageType,
	             trf_parentPage,
	             trf_objectName = '',
	             trf_initialView = 'boxView',
	             trf_defaultGrouping = None,
	             trf_sortBy = '',
	             toolbarModule=None,
	             trf_tabConfig=None,
	             trf_gridConfig=None,
	             lazy = False):
		from qshot.gui.pages.entity_page import EntityPage
		typecheck(parent, QtGui.QWidget, True)
		typecheck(app, qshot.core.Application, True)
		typecheck(trf_parentPage, EntityPage, True)
		typecheck(trf_pageType, basestring, True)
		typecheck(trf_tabConfig, dict, False)
		typecheck(trf_gridConfig, dict, False)
		typecheck(trf_tabConfig, dict, False)

		tm = time.time()

		if not trf_objectName:
			trf_objectName = trf_parentPage.objectName()+'/'+self._objectNameSuffix
		self.app2018 = qshot.core.connect_to_app2(self, app, trf_objectName)
		qshot.qt.widgets.stateful.StatefulSplitter.__init__(self, parent, trf_objectName) # call super
		self.setObjectName(trf_objectName)

		#self._log.debug('')
		self._built = False
		self._trf_pageType = trf_pageType

		self.HACKSHIT_EntityTabWidget_Page = trf_parentPage
		self.HACKSHIT_EntityTabWidget = parent
		self.trf_parentPageConfig = trf_parentPage.config_page
		self.trf_pageType = trf_parentPage.config_page.page_type

		trf_gridConfig = trf_gridConfig or {}
		trf_gridConfig.setdefault('trf_sortBy', trf_sortBy)
		trf_gridConfig.setdefault('trf_defaultGrouping', trf_defaultGrouping)
		trf_gridConfig.setdefault('columnOverrides', {'widthOverride': {'thumbnail': 30}})

		config_page = {
		    'has_sidebar': False,
		    'has_subtabs': False,
		        'has_notes': False,
		        'main_area_tabs': False,
		        'gridConfig': trf_gridConfig
		}

		self.trf_args = dict(
		    project        = self.trf_parentPageConfig['project'],
		    projectname    = self.trf_parentPageConfig['projectname'],
		    config_global  = self.trf_parentPageConfig['config_global'],
		    initialView    = trf_initialView,
		    objectName2018 = trf_objectName + '/subtab_page',
		    config_page    = config_page,
		    is_subtab      = True
		)
		if not lazy:
			self.build() # bug737 lazy showEvent build not working
			#loggers.timing('Build EntityTab', self.objectName(), tm)
		self.setFrameStyle(QtGui.QFrame.NoFrame)

	# The following methods are needed for backwards compatibility,
	# until we get rid of all those old attributes in all subclasses
	@property
	def args(self):
		return self.trf_args

	@property
	def _page_type(self):
		return self._trf_pageType

	@property
	def appx(self):
		return self.app2018

	@property
	def _widget_namex(self):
		return self.objectName()

	@property
	def _WIDGETNAMEX(self):
		return self.objectName()

	@property
	def parent_page_config(self):
		return self.trf_parentPageConfig