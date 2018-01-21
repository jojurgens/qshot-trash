__all__ = [ 'LoadManager' , 'LazyWidget' , 'EntityPage_Gui' ]

import sys, os, time
ttm = time.time

import qshot.loggers as _loggers
import qshot.loggers as loggers
_LOGNAME = _loggers.get_logname(__file__)

from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal


import qshot
import qshot.config_tasks as config_tasks
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
from qshot.qt.color import Color2
import qshot.qgrid.controller
import qshot.gui.menus
import qshot.gui.toolbar3 as toolbar
import qshot.qt.widgets.stateful
from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.configg.gui as GUI_CONFIG
import qshot.config.projects as config_projects
import qshot.icons2 as qicons
import qshot.gui.pages.entity_grid as entity_grid
import qshot.gui.pages.entity_page_SCRATCH as SCRATCH
LABELS = False
SPACE = 0



class LoadManager(object):
	__log    = loggers.register_logger(_LOGNAME+'.LoadManager')
	def __init__(self, page):
		self.page = page

	def delayedLoadPanels(self, rows): # 3i93jd QuickScrub
		if isinstance(rows[0], list):
			rows = rows[0]
		self.page._after_grid_selection_changed_DATA(None, rows,
	                                       thisSuckerIsCalledByDetailsTab=True)

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}


class LazyWidget(QtGui.QWidget):
	__log = loggers.register_logger(_LOGNAME+'.LazyWidget')

	def __init__(self, parent, build_method):
		super(LazyWidget, self).__init__(parent)
		self.__log.debug('')
		self._built = False
		self._build_method = build_method
		self._JUNIOR_SOLAN_HACK = False

	def build(self):
		if not self._built:
			self.__log.debug('BUILD LAZY WIDGET')
			self.child_widget = self._build_method(self._JUNIOR_SOLAN_HACK)
			self._built = True
			layout = QtGui.QVBoxLayout(self)
			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)
			layout.addWidget(self.child_widget)
		return self.child_widget



class EntityPage_Gui(object):
	__log = _loggers.register_logger(_LOGNAME+'.EntityPage_Gui')

	if CONFIG.devoptions.TAB_NAVIGATION:
		def _setCustomTabOrder(self):
			if hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK') \
			   and self.page_type == 'Shot':
				self.widget.setTabOrder(self.sidebar.SEARCH_FIELD_UGLY_HACK,
				                        self.sidebar.boxes['seqlist'].content)
				self.widget.setTabOrder(self.sidebar.boxes['seqlist'].content,
				                        self.GRID.view())
				subTabWhat = self.sub_tabs.mainShitWidget()
				if subTabWhat:
					kuk = self.GRID.view()
					fitte = self.sub_tabs.mainShitWidget()
					self.widget.setTabOrder(self.GRID.view(),
					                        self.sub_tabs.mainShitWidget())

		def focused(self):
			mainShit = self.sub_tabs.mainShitWidget()
			if mainShit and mainShit.hasFocus():
				return mainShit
			elif hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK')\
			     and self.sidebar.SEARCH_FIELD_UGLY_HACK.hasFocus():
				return self.sidebar.SEARCH_FIELD_UGLY_HACK
			elif self.GRID.view().hasFocus():
				return self.GRID.view()
			else:
				mainShit = self.sub_tabs.mainShitWidget()
				if mainShit and mainShit.hasFocus():
					return self.sub_tabs.mainShitWidget()

	def _get_module(self, projectname, what):
		if self.page_type=='Shot' and what=='details':
			import qshot.gui.pages.details
			return qshot.gui.pages.details
		if what in self.config_page['classes2']:
			return self.config_page['classes2'][what]
		elif what.capitalize() in self.config_page['classes2']:
			print 'WARNING: Capitalized class name'
			return self.config_page['classes2'][what.capitalize()]
		import qshot
		return qshot._get_page_module(self.page_type, projectname, what)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __BUILD():pass

	def _build_pagelayout(self):
		"""Build a whole lot of subtabs and right sidebar stuff. This will all be
		cleaned up and moved to the relevant entity classes and so on - as soon as
		Qshot 4 is out the door"""
		self.__log.debug('')
		import qshot.gui.pages.page_layout as page_layout
		self.page_layout = page_layout.PageLayout(self.widget,
		                                          self.config_page, page=self)

		if self.hasMainTabs() and self.isMainTab():
			self.page_layout.shitTab.currentChanged.connect(lambda *x: self._on_switch_tabs(*x))

		self.toolBar, self.sub_tabs, self.sidebar, self.details, self.sidebar_right\
		    = None, None, None, None, None

		config = self.config_page
		has_activity = False
		if self.page_type in ('Shot','Sequence','Task'):
			has_activity = True

		pg = self.page_layout

		if config['has_subtabs']:# and CONFIG.debug['build_subtabs']:
			self.sub_tabs = self._build_subtabs()
		else:
			pg._splitter_center__bottom_frame.hide()

		if config['has_sidebar']: # TODO: maybe not need this - enough to look for module?
			self.sidebar = self._build_sidebar()
			if self.sidebar:
				pg._sidebar_layout.addWidget(self.sidebar)
			else:
				print 'WARNING: %s has not sidebar' % self.page_type
		if not self.sidebar:
			pg.sidebar_widget.hide()
			pg.kakkakak.setContentsMargins(5, 0, 0, 0)

		if not hasattr(self, 'HACKSHIT_EntityTab')\
		   and (config['has_details'] \
		        or config.get('has_notes') \
		        or config.get('has_movie')\
		        or config.get('page_type')=='Candidate'\
		        or has_activity):
			layout, TAB = self._hacky_sidebar_right_tabs(pg)
			self.sidebar_right_tabwidget = TAB
		else:
			pg._widget_right.hide()
			return

		if config['has_details']:
			#raise Exception('Oops this is called after all, I guess')
			self.details = self._build_sidebar_details_form()
			TAB.addTab(self.details,
			           qicons.gui.form.getQIcon(),
			           self.config_page['page_type'] + ' Details')

		self.infoPanel = buildFunkyMoviePanel(self, TAB)
		if config.get('has_notes'):
			# notebranch
			notewidget = buildNotePanel(self)
			if GUI_CONFIG.note_space:
				notewidget.setContentsMargins(5,0,5,5) # ltrb
			else:
				notewidget.setContentsMargins(5,5,5,5) # ltrb

			layout.insertWidget(0, notewidget.headerWidget)
			notewidget.setContentsMargins(0,0,10,0)
			notewidget.headerWidget.setContentsMargins(10,0,35,0)

			TAB.addTab(notewidget, qicons.qshot.Note.getQIcon(), 'Notes')
			notewidget.headerWidget.tearoffButton.clicked.connect(TAB.tearOff)


		if config['page_type']=='Candidate':
			import qshot.entities.candidate.form.candidate_form as form
			self.form = form.Form(self.widget, self.APP)
			self.form.widget.formSaved.connect(lambda x: self.GRID._on_data_edited(**x))
			TAB.addTab(self.form.widget,
		               qicons.shotgun.User.getQIcon(),
		               'Details')


##		if self.projectname in ('solan2','hakkebakke')\
##		   and self.page_type=='Shot'\
##		   and 'qshot-dev' in __file__:
##			SCRATCH.addDragonframeTab(self, TAB)

		# ACTIVITY TAB
		if has_activity and self.infoPanel is None:
			SCRATCH.addActivityTab(self, TAB)
			prefs = self.config_global._saved_settings

		if self.page_type == 'Cut':# 2.37 CutPage
			import qshot.entities.cut.page.cut_widgets as cut_widgets
			self.cutInfoPanel = cut_widgets.CutInfo(self.widget, self.config_page)
			TAB.addTab(self.cutInfoPanel, qicons.qshot.editorial.getQIcon(), 'Cut')
			TAB.setTabPosition(QtGui.QTabWidget.North)
			TAB.setContentsMargins(0,10,0,0)

		if self.sidebar_right:
			pg._layout_left.insertWidget(2, self.sidebar_right)


	@qshot.catch_errors
	def build(self, subtabNameHack=None):
		tm = ttm()
		self.__log.important('Build %sPage' % self.page_type)
		self.main_layoutX = QtGui.QHBoxLayout(self.widget)
		self.main_layoutX.setContentsMargins(0, 0, 10, 0) # ltrb
		self.main_layoutX.setSpacing(0)

		# add qgrid views
		self._add_view(subtabNameHack)

		self._build_pagelayout()
		self.page_layout_widget = self.page_layout
		self.main_layoutX.addWidget(self.page_layout_widget)

		self.view2().show()

		if self.config_page['has_toolbar']:
			self.toolBar = self._set_toolbar()

		self._init_slots_after_build()
		self._after_build() # this must be last
		self.page_layout.insert_grid(self.CONTROLLER)

		self._built = True
		self.__log.info('parent views to layout')

		# we're iserting the toolbar into the grid's mainLayout, so do that last
		# todo: maybe we should do the toolbar WITH the grid? No, I think it needs stuff from page
		if not self.toolBar:
			if self.config_page['has_toolbar']:
				self.toolBar = self._set_toolbar()
				#self.page_layout.grid_mainLayout.insertWidget(0, self.toolBar)
				#self.page_layout._splitter_center__top_layout.addWidget(QtGui.QPushButton('deprecate _splitter_center__top_layout'))
			else:
				self.page_layout._splitter_center__top_frame.hide()

		if self.toolBar: # cocketi cock
			self.page_layout.grid_mainLayout.insertWidget(0, self.toolBar)

		# this too must be done after, which is silly and should be changed
		if self.hasMainTabs():
			self._build_details_tab()

		self._hide_stuff()
		self.__log.important('Build %sPage done - %s sec' % (self.page_type, ttm()-tm))
##		print 'BUILT PAGE', self.page_type, round(ttm()-tm, 3)


	def _hide_stuff(self):
		if not self.sidebar:
			self.page_layout.sidebar_widget.hide()
		if not self.sub_tabs:
			self.page_layout._splitter_center__bottom_frame.hide()


	def _build_subtabs(self):
		self.__log.debug('')

		if hasattr(self, 'HACKSHIT_EntityTab'):
			# this page already is IN a subtab
			return

		def on_subtabs_tearoff(parent_widget):
			parent_widget.hide()

		def on_subtabs_restore(parent_widget, parent_layout, widget):
			parent_layout.addWidget(widget)
			parent_widget.show()

		tm = ttm()
		parent_layout = self.page_layout._splitter_center__bottom_layout
		parent_widget = self.page_layout._splitter_center__bottom_frame
		if self.config_page['has_subtabs']:# in ('Project', 'Asset', 'Shot'):
			# dont load tsubtabs in page that already is in a subtab

			import qshot.gui.pages.entity_tabs as entity_tabs
			SUBTAB_ARGS = {'projectname': self.projectname,
			               'app_id':      self._app_id,
			               'page_type':   self.page_type,
			               'config_page': self.config_page,
			               'config_global': self.config_global}
			sub_tabs = entity_tabs.EntityTabWidget(self.widget, SUBTAB_ARGS,
			                                       HACK_SHIT_daddy_Page=self,
			                                       MEGA = self.APP)
			self.page_layout._splitter_center__bottom_layout.setMargin(0)
			parent_layout.addWidget(sub_tabs)
			sub_tabs.debugLabelHack = QtGui.QLabel('fuckshit')
			parent_layout.addWidget(sub_tabs.debugLabelHack)
			sub_tabs.debugLabelHack.hide()

			sub_tabs.signal_window_torn_off.connect(
			    lambda: on_subtabs_tearoff(parent_widget))

			sub_tabs.signal_restore_panel.connect(
			    lambda: on_subtabs_restore(parent_widget, parent_layout, sub_tabs))

			sub_tabs.signal_subTabSelectionChanged.connect(self._onSubTabSelectionChanged)

			if CONFIG.devoptions.TAB_NAVIGATION:
				sub_tabs.currentChanged.connect(self._setCustomTabOrder)

			loggers.time_build(tm, 'EntityTabWidget done')
			return sub_tabs


	def _build_sidebar(self):
		'''Todo: Make this page and project dependent'''
		self.__log.debug('')
		module = self._get_module(self.projectname, 'sidebar')
		if not module:
			return None
		tm = ttm()
		sidebar = module.SideBar(self.widget, config_page=self.config_page)
		sidebar.SEARCH_FIELD_UGLY_HACK = self.page_layout.search_lineedit_UGLY

		saved_text = sidebar.get_saved_settings().get('text_search')
		if saved_text:
			qth.setValue(sidebar.SEARCH_FIELD_UGLY_HACK,
			             saved_text, True)
			sidebar.SEARCH_FIELD_UGLY_HACK.updateClearButton(saved_text)
##		print 'BUILD SIDEBAR', round(ttm()-tm, 3)

		if CONFIG.IS_MAYA:
			sidebar.hide()

		self.__goddamnSearchFieldHack(sidebar)

		return sidebar

	def __goddamnSearchFieldHack(self, sidebar):
		# oh my GOD HOW HACKY. At least pass the search field to the sidebar
		if self.page_type=='Task':
			def doodah(text):
				sidebar.on_searchfield_textChanged(text)
			sidebar.SEARCH_FIELD_UGLY_HACK.textChanged.connect(doodah)

		# sidebar.sidebar_filters_changed initiates reload of main grid
		if CONFIG.devoptions.TEXT_SEARCH_DELAY:
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditedDelayed.connect(
		        lambda *x: sidebar.sidebar_filters_changed(*x))
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditedUndelayed.connect(
		        lambda *x: sidebar._emit_filters_changed(*x))

			if self.page_type=='Task':
				sidebar.SEARCH_FIELD_UGLY_HACK.textEditedDelayed.connect(
			        lambda *x: sidebar.FILTERS_CHANGED(*x))
				sidebar.SEARCH_FIELD_UGLY_HACK.textEditedUndelayed.connect(
			        lambda *x: sidebar.FILTERS_CHANGED(*x))
		else:
			def thatThingWasDone_diddleDiddle():
				# this is bound to be buggy
				filters = sidebar.get_filters()
				filters.pop('uid', None)
				if filters == {'custom_search_filter': False, 'text_search': u''}:
					self.clear()
					return
				else:
					sidebar._emit_filters_changed()
			sidebar.SEARCH_FIELD_UGLY_HACK.textEditDone.connect(
		        lambda text: thatThingWasDone_diddleDiddle())


	def _build_sidebar_details_form(self):
		'''Todo: Make this page and project dependent'''
		tm = ttm()
		self.__log.debug('')
		module = self._get_module(self.projectname, 'details_form')
		if not module:
			return None
		details = module.DetailsForm(self.widget, self.projectname)
		print '_build_details_tab', round(ttm()-tm, 2)
		return details


	def _build_details_tab(self):
		# THIS is where the Shot Details tab is created. This is just OH MY GOD chaotic
		self.__log.debug('')

		def lazy_build(_JUNIOR_SOLAN_HACK=False):
			tm = ttm()
			module = self._get_module(self.projectname, 'details')
			tab_details = module.DetailsTab(self.widget, self.page_type,
			                                self.projectname, self,
			                                junior = _JUNIOR_SOLAN_HACK,
			                                MEGA = self.APP)

			if hasattr(tab_details.gui, 'gridCombo'):
				import qshot.qgrid.gridCombo
				qshot.qgrid.gridCombo.connectComboToGrid(self.GRID.CONTROLLER,
				                                         tab_details.gui.gridCombo)

			loggers.time_build(tm, 'details_tab')

			import qshot.qt.delayedSignalProxy as proxy
			# 3i93jd QuickScrub
			self._delayedSubPanelLoad = \
			    proxy.SignalProxy(tab_details.signal_detailsPageLoaded,
			                      delay = 0.3,
			                      slot = lambda *x: self._loadManager.delayedLoadPanels(*x))

			# @654587
			# stupid fix for bug where entity isn't selected on initial load if entity
			# is selected in main grid
			slect = self.get_selected_entities(quiet=True)
			if slect:
				tab_details.set_entity(slect[0], force=True)
			return tab_details

		self.tab_details = LazyWidget(self.widget, lazy_build)
		if self.isMainTab():
			try:
				self.page_layout.insert_details_tab(self.page_type, self.tab_details)
			except Exception as err:
				print err

		if 'maya' in sys.executable.lower():
			self.tab_details.hide()
		return self.tab_details


	def _set_toolbar(self):#, width=None, height=None):
		self.__log.debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 #is_subtab = self.is_subtab,
			                                 view_controller = self.CONTROLLER,
			                                 toolbarParentPage = self, # 2016-01-23 # e38378973,
			                                 MEGA = self.APP
			                                 ) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget,
			                      config_page = self.config_page,
			                      view_controller=self.CONTROLLER,\
			                      MEGA = self.APP)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.set_view_state(self.CONTROLLER.viewManager.currentViewType,
			                                    blockSignals=True)

		# PARENT GRID HACK
		# if this has a parent grid, reroute requests for refresh to the parent
		if self._parentPage:
			toolbar.signal_reload_grid.connect(lambda: \
			                                   self._parentPage.GRID.reload(caller='button'))
		else:
			toolbar.signal_reload_grid.connect(lambda: \
			                                   self.reloadGrid(caller='button'))

		toolbar.signal_open_dir.connect(lambda *x: self.cmd_open_dir(*x))
		toolbar.signal_create.connect(  lambda *x: self.cmd_create(*x))
		toolbar.signal_command.connect( lambda *x: self._command_delegator(*x))
		toolbar.signal_command2.connect( lambda x: self._command_delegator2(x))
		if qshot.USERNAME=='jo':
			try:
				toolbar.setToolTip('<pre>page: %s\ngrid: %s\nview: %s</pre>'
				                   % (str(self).split(' ')[-1][:-1],
				                      str(self.GRID).split(' ')[-1][:-1],
				                      str(self.CONTROLLER.VIEW).split(' ')[-1][:-1]))
			except:
				pass
		return toolbar


	def _add_view(self, subtabNameHack=None):
		self.__log.debug('')
		module = self._get_module(self.projectname, 'grid')
		if not module:
			import qshot.gui.pages.entity_grid as module
		#if page_module

		gridConfig = self.config_page['gridConfig']
		if 'enableDragXXX' not in gridConfig and self.config_page['has_notes']:
			print 'WARNING: Forcing dragEnabled on page with Notes'
			gridConfig['enableDragXXX'] = True
		gridConfig['subtabNameHack'] = subtabNameHack

		args = dict(DADDY          = self,
		            MEGA           = self.APP,
		            page_type      = self.config_page['page_type'],
		            projectname    = self.config_page['projectname'],
		            name           = self.config_page['name'],
		            app_id         = self.config_page['app_id'],
		            parent_widget  = self.widget,
		            classes        = self.config_page['classes2'],
		            gridConfig     = gridConfig
		            )
		self.GRID = module.Grid(**args)
		self.GRID.add_view()
		self.CONTROLLER = self.GRID.CONTROLLER
		self.CONTROLLER.signal_dataLoaded.connect(self._onDataLoaded)


	def _after_build(self): # signal?
		self.__log.debug('')
		#self._after_build__apply_settings()
		#self._init_slots()
		if CONFIG.devoptions.TAB_NAVIGATION:
			try:
				self._setCustomTabOrder()
			except:
				pass
	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __TOOLBARS():pass


	def disable_toolbar(self, busycursor=True):
		'''Disable the toolbar. Run a QTimer that re-enables it after 5 seconds,
		just in case something goes south and the method that is supposeed to
		re-enable it is never called'''
		self.__log.debug('')
		if busycursor:
			self.widget.setCursor(Qt.BusyCursor)

		QtCore.QTimer.singleShot(5000, self.enable_toolbar)

	def enable_toolbar(self):
		self.widget.setCursor(Qt.ArrowCursor)


	def __PANELS(self): pass

	def _ensureNotepanelVisible(self):
		if (self.sidebar_right_tabwidget\
		   and 'qshot.entities.note' not in str(self.sidebar_right_tabwidget.currentWidget()))\
		   or (not self.note_widget \
			   or self.note_widget.width() < 50):
			# Ensure that panel is showing
			splitter = self.note_widget.parent().parent().parent().parent().parent()
			sizes = splitter.sizes()
			splitter.setSizes([sizes[0]-300, 300])
			self.sidebar_right_tabwidget.setCurrentWidget(self.note_widget)
			self.noteApp.set_context(self.selectedEntities()[0])
			#self.note_widget._on_hotkey_pressed(hotkey)
			#QtGui.QApplication.processEvents()

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------
	def __QUERY_GUI(): pass

	def hasMainTabs(self):
		return GUI_CONFIG.hasMainTabs(self.config_page)
##		return self.page_type=='Shot'\
##			   and not self.config_page['is_subtab']\
##		       and self.projectname in ('solan2','solan3','hakkebakke', 'odd',
##		                                'hakkebakke_purgatory', 'knerten4')

	def isMainTab(self):
		return not hasattr(self, 'PARENT_DETAILS_PAGE')

	def currentMainTab(self, errors='ignore'):
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.currentMainTab()
		if not self.hasMainTabs():
			if errors=='ignore':
				return self
			else:
				print('This page has no mainTabs')
			if errors=='strict':
				raise qshot.UserError('This page has no mainTabs')
		else:
			curr = self.page_layout.shitTab.currentIndex()
			if curr==0:
				return self
			else:
				return self.tab_details

	def detailsTabActive(self):
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			return self.PARENT_DETAILS_PAGE.DADDY.detailsTabActive()
		if hasattr(self, 'tab_details'):
			return self.currentMainTab(errors='ignore') is self.tab_details
		return False

	def detailsTab(self):
		if hasattr(self, '_parentPage'):
			return self
		if self.hasMainTabs():
			return self.tab_details

	def __CONTROLLER():pass

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def views(self): return self.CONTROLLER.views
	def view(self): return self.CONTROLLER.VIEW
	def data(self):
		data = self.CONTROLLER.DATA
		isinstance(data, qshot.qgrid.data.DisplayData)
		return data

	def model(self): return self.CONTROLLER.MODEL
	def columns(self): return self.CONTROLLER.COLUMNS

	def view2(self):
		return self.CONTROLLER.views.currentView


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------


	def __SETTINGS():pass

	def _view_Qsettings(self, etype='', projectname=''):
		self.__log.debug('')
		etype = etype or self.page_type
		projectname = projectname or getattr(self, 'projectname', '')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup('views')
		settings.beginGroup('%s/%s' % (etype, projectname))
		return settings

	def get_setting(self, what):
		self.__log.debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)

		if what=='seqname':
			self.__error('storing seqname disabled')
			return ''
			return QtCore.toString(settings.value(self.projectname+'/seqname', default))
		elif what=='step':
			default_steps = config_tasks.get_steps('Shot', self.projectname)
			step = settings.value(self.projectname+'/step') # hmm
			if not step:
				step = default_steps[0]
			return step
		raise ValueError('Unknown QSettings key: %s' % what)


	def settings_save(self):
		self.__log.debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)

		if hasattr(self, 'step'):
			prefix = self.projectname+'/step'
			settings.setValue(prefix, self.step)
			self.__log.debug("    %s: '%s'" % (prefix , settings.value(prefix, '')))
		else:
			self.__log.debug("%sPage has no steps" % self.page_type)

	def _after_build__apply_settings(self):
		SPLASH.showMessage('Loading settings 1')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)
		SPLASH.showMessage('Loading settings')

def initNoteApp(self):
	import qshot.entities.note.note_application as note_application
	# hacky - when on note page, pass the main app, in order to do reload and stuff
	# maybe apps hould just be QObject and pass signals. Nooo
	#parentApp = parent_app = self.APP if self._NAME == 'HACK SHIT-Note' else None
	noteApp = note_application.NoteGuiApp(config_page = self.config_page,
	                                      parent_app = self.APP,
	                                      parent_widget = self.widget,
	                                      projectname = self.projectname)
	return noteApp

# extracted some methods for easier merge to 3.0
def buildNotePanel(self):
	# TOTAL GODDAMN REFACTOR 2016-09-14
	tm = ttm()
	if not hasattr(self, 'noteApp'):
		self.noteApp = initNoteApp(self)
	self.note_widget = self.noteApp.build(self.widget)
	loggers.time_build(tm, 'note widget')

	if self.page_type=='Note':
		def _onNoteUpdated(self, action, data):
			self.GRID.injectRows([x.extract() for x in data])
		self.noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))
	return self.note_widget

def  buildFunkyMoviePanel(self, TAB):
	if not hasattr(self, 'HACKSHIT_EntityTab'):
		if config_projects.show_movie(self.page_type,
		                              self.config_page.get('projectname')):
			# Needs testing: Each page has a NoteApp belonging to the Notepanel
			# This is used by the InfoPanel as well. We also have a NoteApp
			# on the main App
			if not hasattr(self, 'noteApp'):
				self.noteApp = initNoteApp(self)

			from qshot.entities.movie.page.movie_widgets import MoviePanel
			panel = MoviePanel(self.widget, self.APP, self.noteApp,
				                         self.objectName()+'/MoviePanel')
			TAB.addTab(panel, qicons.apps.quicktime_grey.getQIcon(), 'Info')
			return panel