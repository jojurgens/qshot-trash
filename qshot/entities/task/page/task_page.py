import os, sys, time
_total_time = time.time()
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback
import qshot.entities.task.page.task_menu as task_menu
import qshot.config as CONFIG
import qshot.gui.pages._stuff as _stuff

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

class Page(entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Task'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': task_menu.ViewContextMenu,
	        'GridContextMenuX_module': task_menu
	    },
	    'config': {
	        'auto_load': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        'gridConfig': {
	            'defaultGrouping': 'link',
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__log = _loggers.register_logger(_LOGNAME+'.Page')



	def __init__(self, parent, APPX, app_id, config_page, gridConfig, subTab, initialView, parentPage):
		 #       project = None, # redundant, should be taken from App, or that changes? PageApp something
		 #       projectname = '', # redundant, should be taken from App, or that changes? PageApp something
		 #       app_id = None,
		 #       beta = None,
		 #       config_page = None,
		 #       config_global = None,
		 #       pageObjectName = '',
		 #       parentPage = None, # PARENT GRID HACK
		 #       select_initial_entity = None,
		 #       is_subtab = False,
		 #       gridConfig = None,
		 #       objectName = '',
	     #       initialView = 'deprecated',
		 #       **swallow):
		"""Refactoring the EntityPage constructor. Only here for now, since this is where I need it"""
		assert gridConfig=='gridConfig'
		assert initialView=='card'
		assert config_page=='config_page'
		assert parentPage=='parentPage'
		gridConfig = None
		config_page = None
		parentPage = None

		tm = time.time()
		self.__log.debug('-----------------------------------------')
		self.__log.info('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__
##		if swallow:
##			print 'Swallowed args to page:',swallow

		#if initialView:
		#	raise qshot.ArgumentError('initialView must be passed in gridConfig dict')

		# We register each page as widgets in the app, even though they're not
		# actually QWidgets. Doesnt matter (for now)
		self.app = self.appx = qshot.core.connect_to_app2(self, APPX, 'Page')
		isinstance(APPX, qshot.application.QshotApp)

		self._app_id = app_id # deprecating

##		if app_id and app_id != self.appx.__id__:
##			raise qshot.ArgumentError('app_id')

		# Don't think this matters - self.appx.global_config will have changed after restart
		##if config_global and config_global is not self.appx.global_config:
		##	warnings.warn(qshot.ArgumentError('config_global'))

		#app_id = self.appx.__id__
		config_global = self.appx.global_config

		# WingIDE auto completion:
		isinstance(self.appx, qshot.core.Application) # WingIDE
		#import qshot.application
		#isinstance(self.appx, qshot.application.QshotApp) # WingIDE
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-

		# Store references to windows that are children of this page
		self._pageWindows = {}

		if not subTab:
			self.project = CONFIG.default_projects['NO_PROJECT']
			self.projectname = CONFIG.default_projects['NO_PROJECT'].code
		else:
			self.project = self.app.project
			self.projectname = self.app.project.code

		self._NAME = 'MainTaskPage'

		#self._setObjectName()
		#self._setPageId(projectname)

		self.appx.registry.pages_complete[self._NAME] = self
##		self._app_id = app_id or config_global['app_id']
		self._parentPage = parentPage
		#self.sidebar = None

		# self._internal['built'] will be set to True when page contents
		# are built, upon selecting the page

		self._internal = {'built': False,
				          'is_loading': False,
				          'initialLoadDone': False}

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_global = self.app.global_config
		self.config_page = entity_page.PageConfig(owner = self,
		                                          config_page_passed = config_page,
		                                          initialView = initialView,
		                                          is_subtab = subTab,
		                                          gridConfig = gridConfig,
		                                          config_global = config_global,
		                                          config_overrides = self._config_overrides)
		self.loadManager  = self._loadManagerClass(self)

		# ----------------------------------------------------------------------

		self.widget = _stuff.EntityPage_mainWidget(parent, self)
		self.widget.setContentsMargins(1,1,0,1) # ltrb
		self.widget.daddy = self

		self._internal['built'] = False
		_loggers.timing('Built', 'Init page %s' % self.page_type, tm)



	def _setObjectName(self):
		# trashy merge mess SHIT
		if objectName:
			raise Exception('pageObjectName - not objectName')
		if pageObjectName:
			self._NAME = pageObjectName # breakpoint? 2016-02-02
			if self._NAME in self._PAGES_BY_NAMES:
				raise Exception('pageObjectName %s already registered')
		elif project:
			self._NAME = '%s-%s' % (projectname, self.page_type)
			if self._NAME in self._PAGES_BY_NAMES:
				print 'widget name %s already registered' # breakpoint 2016-02-02
			else:
				self._PAGES_BY_NAMES[self._NAME] = self
		else:
			self._NAME = 'x-%s' % (self.page_type)

	# 2.5
	def _onDataLoaded(self, sourceData):
		super(Page, self)._onDataLoaded(sourceData)
		# TODO: DONT RECEIVE SOURCEDATA?
		if CONFIG.TASK_TOTAL:
			sourceData = self.CONTROLLER.sourceData()
			bottomBar = self.CONTROLLER.viewManager.bottomBar
			bottomLabel = self.CONTROLLER.viewManager.bottomLabel
			if sourceData.count == sourceData.total_count:
				bottomBar.hide()
			elif sourceData.limit:
				bottomLabel.setText(('Showing %i of %i items - '
				                     '<a href="bah" style="color:lightBlue"> Load All</a>') \
				                    % (sourceData.count,sourceData.total_count))
				bottomBar.show()
			else:
				bottomBar.hide()

		if sourceData:
			if any([x['link_type']=='stupid_tasknote_hack' for x in sourceData]):
				self.CONTROLLER.VIEW.showColumn('code')
			else:
				self.CONTROLLER.VIEW.hideColumn('code')


	# 3.0 only
	def onControllerLoaded(self, sourceData):
		# Show 'Load All' link on on Take page. Really stupid to do this here
		if CONFIG.TASK_TOTAL:# and self.config_page['page_type']=='Task':
			# why in heaven's name is this done here
			sourceData == self.CONTROLLER.sourceData()
			sourceData = self.ENTITY_LIST2
			bottomBar = self.CONTROLLER.viewManager.bottomBar
			bottomLabel = self.CONTROLLER.viewManager.bottomLabel
			if hasattr(sourceData, 'total_count'):
				if sourceData.length() == sourceData.total_count:
					bottomBar.hide()
				else:#if sourceData.limit:
					bottomLabel.setText(('Showing %i of %i items - '
						                 '<a href="bah" style="color:lightBlue"> Load All</a> #920') \
						                % (sourceData.length(),sourceData.total_count))
					bottomBar.show()
			else:
				bottomBar.hide()


	def _after_self_selected(self, previous_page, **kwargs):
		if hasattr(self, 'ENTITY_LIST2'):
			# always reload when going to Task page
			self.reloadGridFromPage('_after_page_selected')
		super(Page, self)._after_page_selected(previous_page, **kwargs)


	def _after_grid_selection_changed(self, view, rows):
		super(Page, self)._after_grid_selection_changed(view, rows)
		if rows:
			self.__log.debug('emit signal_go_to_project')
			self.widget.signal_go_to_project.emit(
			    rows[0]['sourcedata']['project'], False)
		shots_selected = any([row.sourcedata['link_type']=='Shot' for row in rows])
		self.toolBar.playback_menu_button.setEnabled(shots_selected)
		self.toolBar.play_selected_button.setEnabled(shots_selected)



def launch(parent=None, splashscreen=None):
	"""Launch standalone task page"""
	from _qshot_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen()

	from qshot.entities.task.page.task_page import Page
	import qshot.gui.main_config as main_config
	import qshot.config

	# First initialize the application
	appi = qshot.application.QshotApp(parent, name='qshot')

	# Initialize the gui
	#gui = main.QshotWindow(parent=None)
	config_global = main_config.GuiConfig(None, appi)

	gui = Page(None, appi,
               project = qshot.config.default_projects['NO_PROJECT'],
                projectname = qshot.config.default_projects['NO_PROJECT']['code'],
                config_global = config_global
                )
	gui.widget.show()

	# Build the gui
	gui.build()
	appi.window = gui.widget
	appi.gui.apply_dark_scheme()

	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	#gui.show()
	return appi, gui

if __name__=='__main__':
	launch()
	print 'total time', time.time()-_total_time
	sys.exit(QtGui.QApplication.instance().exec_())