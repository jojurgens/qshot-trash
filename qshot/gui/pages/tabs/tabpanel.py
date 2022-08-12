from __future__ import absolute_import
from qshot.qsix import basestring
import time

import qshot
from qshot import constants as c
from qshot import loggers
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.stateful2 as stateful2
from qshot.lib.qdebug import typecheck

from ..entity_page import EntityPage
from . import circlejerk


"""
How to name these things...

SideBar (left)
Pane (bottom, right)
TabWidget - the QTabWidget in each pane
Panel - each tab in the TabWidget
"""


class PagePanel(stateful2.StatefulSplitter):
	"""
	:param parent: The widget's Qt parent
	:param app: Application
	:param trf_objectName: The widget's name. This is being refactored for the thousandth time.
	:param trf_pageType: ie 'Shot', 'Asset', 'Task'
	:param trf_parentPage: The page that the current panel belongs to.
	:param trf_initialView: Which grid layout to display initially on pages that have a main grid. Default is boxView, alternatives are gridView and cardView
	:param trf_defaultGrouping: Default grouping of grid - overridden by user prefs after first usage.
	:param trf_sortBy: Default sorting of grid - overridden by user prefs after first usage.
	:param trf_gridConfig: The giga config for the grid, on pages that have a main grid.asdasd
	"""
	_tabRefactor = True
	after_grid_selection_changed = QtCore.pyqtSignal
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc - (emits subtab, subpage, view, entities)
	"""Emits PagePanel and data from ``PagePanel.content.widget.signal_afterGridSelectionChanged``"""

	_log = loggers.getLogger(__name__+'.PagePanel')

	def __init__(self, parent, app,
	             trf_pageType,
	             trf_parentPage,
	             trf_objectName = '',
	             trf_initialView = 'boxView',
	             trf_defaultGrouping = None,
	             trf_sortBy = '',
	             trf_tabConfig=None,
	             trf_gridConfig=None,
	             lazy = False,
	             **swallow):
		typecheck(parent, QtGui.QWidget, True)
		typecheck(app, qshot.core.Application, True)
		typecheck(trf_parentPage, EntityPage, True)
		typecheck(trf_pageType, basestring, True)
		typecheck(trf_tabConfig, dict, False)
		typecheck(trf_gridConfig, dict, False)
		typecheck(trf_tabConfig, dict, False)
		if swallow:
			self._log.warn('PagePanel %s received unknown arguments: %s' % (self.__class__.__name__, swallow))

		tm = time.time()

		if not trf_objectName:
			trf_objectName = trf_parentPage.objectName()+'/'+self._objectNameSuffix
		self.app18 = qshot.core.connect_to_app2(self, app, trf_objectName)
		stateful2.StatefulSplitter.__init__(self, parent, self.app18, trf_objectName) # call super
		self.setObjectName(trf_objectName)

		#self._log.debug('')
		self._built = False
		self._trf_pageType = trf_pageType
		self._trf_tabConfig = trf_tabConfig

		self.HACKSHIT_EntityTabWidget_Page = trf_parentPage
		self.HACKSHIT_EntityTabWidget = parent
		self.trf_parentPageConfig = trf_parentPage.config_page

		gridConfig = self._gridConfig(trf_gridConfig, trf_sortBy, trf_defaultGrouping)
		config_page = self._pageConfig(gridConfig)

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
			self.buildPanel() # bug737 lazy showEvent build not working
			#loggers.timing('Build PagePanel', self.objectName(), tm)
		self.setFrameStyle(QtGui.QFrame.NoFrame)

	def _pageConfig(self, gridConfig):
		config_page = {
			'has_sidebar': False,
			'has_subtabs': False,
				c.HAS_NOTES: False,
				'main_area_tabs': False,
				'gridConfig': gridConfig
		}
		return config_page

	def _gridConfig(self, trf_gridConfig, trf_sortBy, trf_defaultGrouping):
		trf_gridConfig = trf_gridConfig or {}
		trf_gridConfig.setdefault('defaultSortColumn', trf_sortBy)
		trf_gridConfig.setdefault('defaultGrouping', trf_defaultGrouping)
		trf_gridConfig.setdefault('columnOverrides', {'widthOverride': {'thumbnail': 30}})
		return trf_gridConfig

	def _pageArgs(self):
		args = dict(parent      = self,
				APPX        = self.app18,
				project     = self.trf_parentPageConfig['project'],
				app_id      = self.trf_parentPageConfig.get('app_id'),
				gridConfig  = self.trf_args['config_page'].get('gridConfig'),
				subTab      = True,
				parentPage  = self.HACKSHIT_EntityTabWidget_Page,
				objectName2018 = self.objectName() + '/subtab_page')
		return args

	# The following methods are needed for backwards compatibility,
	# until we get rid of all those old attributes in all subclasses
	@property
	def args(self):
		qshot.RAISE_HELL('PagePanel.args')
		return self.trf_args

	@property
	def _page_type(self):
		qshot.RAISE_HELL('PagePanel._page_type')
		return self._trf_pageType

	@property
	def appx(self):
		qshot.RAISE_HELL('PagePanel.appx')
		return self.app18

	@property
	def _widget_namex(self):
		qshot.RAISE_HELL('PagePanel._widget_namex')
		return self.objectName()

	@property
	def _WIDGETNAMEX(self):
		qshot.RAISE_HELL('PagePanel._WIDGETNAMEX')
		return self.objectName()

	@property
	def parent_page_config(self):
		qshot.RAISE_HELL('PagePanel.parent_page_config')
		return self.trf_parentPageConfig

	def showEvent(self, event):
		super(PagePanel, self).showEvent(event)
		if not self._built:#and self.height()>0:
			try:
				if hasattr(self.content, 'toolBar'):
					tb = self.content.GUI.toolBar.view_buttons_controller.on_first_show()
			except:# AttributeError:
				pass
		self._built = True

	def buildPanel(self):
		self._log.debug('')
		tm = time.time()
		if self._trf_pageType == 'PublishEvent':
			# goddamn hack - just import explicitely when using custom module locations
			import qload.gui.publishevents_panel as page_module
			qshot.RAISE_HELL('publishevents_panel')
		elif self._trf_pageType == 'QubeFramesTab':
			# goddamn hack - just import explicitely when using custom module locations
			import qshot.entities.render.page.qube_frames_panel as page_module
		else:
			from qshot.gui.pages import get_page_module
			page_module = get_page_module(self._trf_pageType,
										  self.trf_parentPageConfig['projectname'],
										  'page')

		args = self._pageArgs()

		if self._trf_pageType=='Zabbix':
			self.content = page_module.ZabbixTab(self, self.app18, **args)
		else:
			self.content = page_module.Page(**args)
		isinstance(self.content, EntityPage)

		self.content.HACKSHIT_EntityTabWidget_Page = self.HACKSHIT_EntityTabWidget_Page
		self.content.HACKSHIT_EntityTabWidget = self.HACKSHIT_EntityTabWidget
		self.content.HACKSHIT_EntityTab = self
		self.content.buildPage(subtabNameHack=True)

		tmm = time.time()-tm
		msg = 'BUILT TAB %s: %.02f sec' % (self.objectName(), tmm)
		if tmm > 1: self._log.warn(msg)
		elif tmm > 0.5: self._log.important(msg)
		elif tmm > 0.1: self._log.info(msg)
		else: self._log.debug(msg)

	def build(self):
		qshot.RAISE_HELL('PagePanel.buildPanel')
		return self.buildPanel()

	def loadPanel(self, parentPageData, secretArg=''):
		if secretArg!='strutsetryne':qshot.RAISE_HELL('strutsetryne')
		# VERSION TAB REFACTOR THIS, MAN!
		# todo: Version.link_type/link_id
		data = parentPageData

		if data[0]['entity_type']=='Shot': # LinkedVersionsTab
			shot_ids = [x['id'] for x in data]
			filters = {'conditions': {
				'conditions': [['shot_id', 'is', shot_ids]],
				'operator': 'and'}}
			if '/SubTabs-bottom/%s' % circlejerk.TABNAMES.version in self.objectName():
				# oh dear, this is SCREAMING for a refactor > extract get_filters method
				steps = self.content.GUI.toolBar.stepCombo.getCheckedData()
				if steps:
					steps = [x['code'] for x in steps]
				elif self.content.GUI.toolBar.stepCombo.text():
					# hack @982392 - checkBoxes are broken
					steps = [self.content.GUI.toolBar.stepCombo.text()]
				if steps:
					filters['conditions']['conditions'].append(['step', 'is', steps])
			self.setGrouping('shotname', shot_ids)

			if self.content.GUI.toolBar.skipPurged.isChecked():
				filters['conditions']['conditions'].append(
			        ['status', 'is_not', ['purge', 'purged']])

		elif data[0]['entity_type']=='Movie':
			shot_ids = list(set([d['shot_id'] for d in data]))
			filters = {'conditions': {
			    'conditions': [['shot_id', 'is', shot_ids]],
			    'operator': 'and'}}
			self.setGrouping('shotname', shot_ids)

		else:
			filters = {'conditions': {
				'conditions': [['take_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}

		self.content.loadManager.gigaLoad(filters, clear=False,
		                                  caller='EntityTabWidget')
		self.content.SUBTAB_PARENT_ENTITIES_HACK = data

	def load(self, parentPageData):
		return self.loadPanel(parentPageData, secretArg='strutsetryne')

	@qshot.catch_errors
	def setGrouping(self, colName, parentEntityIds):
		"""Only use grouping when showing data for more than one parent entity"""
		self._log.debug('')
		grid = self.content.pageGrid
		groupColumns = grid.gridGrouping()
		if groupColumns:
			if isinstance(groupColumns, basestring):
				currentGroupBy = groupColumns
			else:
				currentGroupBy = groupColumns[0]['column']
		else:
			currentGroupBy = None

		if not currentGroupBy and len(parentEntityIds)>1:
			grid.setGroupingNEW(colName)
		elif len(parentEntityIds)==1 and currentGroupBy==colName:
			grid.setGroupingNEW("turnOffMotherFucker")

	def clear(self):
		self._log.debug('clear %s'%self.objectName())
		if self._built and hasattr(self.content, '_clearPage'):
			self.content._clearPage()

	def mainShitWidget(self):
		qshot.RAISE_HELL('mainShitWidget')
		if hasattr(self, 'content'):
			try:
				x = self.content.pageGrid.view3()
			except:
				x = self.content
			x.IS_SUBTAB_HACKBANG = True
			return x
		else:
			return self

	def parentSelectedEntities(self):
		return self.HACKSHIT_EntityTabWidget_Page.selectedEntities()

	def _debug_info(self):
		return {
			'parentPage': self.parent_page_config.page_type,
			'parentPageInfo': self.HACKSHIT_EntityTabWidget_Page._debug_info()
		}
