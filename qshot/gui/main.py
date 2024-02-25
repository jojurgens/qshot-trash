# -*- coding: utf-8-*-
from __future__ import print_function

# Random notes in a place that is easy to find:

# qstart maya fullgass -py3 -skip_usersetup -qscripts py3  -pyblish_lite dev  -studio dev --MAYA_VERSION 2024
# qstart maya sabeltann2 -skip_usersetup -studio dev
# bukkene 1010, sperm 1439, sabel2 1476, super 1007, momme 1008

# extract: model.py -> model.task
# extract: misc.py -> debugmenu
# extract: bootstrap.py -> argparse
# extract: qt_init -> spashscreen
# extract: apir.retire
# extract: shotfolder menus
# extract: stateful2 > tabWidget
#          step_status_config,

# MOVE STUFF:::
"""
qshot.apps.qclock_old > qshot.apps.qproject.qore_sync.qcock
qshot._timing > qshot.core._timing
qshot.context > qshot.core.context
qshot.sm > qshot.apps.sm
qshot.ui > qshot.gui.ui
"""
import os, sys, time
import warnings
import weakref
import six
TOTAL_TIME = time.time()

# --------------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

import _qshot_bootstrap
_parser = _qshot_bootstrap.global_argparse(name='Qshot', experimental=True)
ARGS, _ = _parser.parse_known_args()
del _parser, _
# --------------------------------------------------------------------------------------

import qshot
import qshot.api


qshot._QGRID_ENTITY = False

import _qshot_bootstrap
from qshot.lib import qdebug
from qshot.qsix import basestring, map2, unicode
from qshot import constants as c
from qshot import loggers
import qshot.core._timing as _timing
qshot._RUNNING_GUI = True

_tm = time.time()
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.window as qtwindow

import qshot.qgrid.constants as qgconst
import qshot.startup
import qshot.application
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.config.dbconfig as dbconfig
from qshot.apps import qproject

_timing._time_load('main packages', _tm)

import qshot.application
import qshot.gui.header as header
import qshot.gui.main_pages
import qshot.gui.misc as misc
import qshot.gui.main_config as main_config
import qshot.gui.widgets.loginWidget as loginWidget

loggers.QSHOT_LOGGER.info('Initial imports in {0:.2f} sec'.format(time.time()-_tm))
_timing._time_load('main packages - all', _tm)
_PREFSLOG = loggers.getLogger('qshot.PREFS.gui_main')

if qshot.TYPE_CHECKING:
	import qshot.entities._all as entpages
	import qshot.api.typehint_helpers as apitypes
	from qshot.gui.pages import entity_page # type: ignore # noqa
	_SPLASHSCREEN = None # type: QtGui.QSplashScreen | None # set by manage.py

# ==============================================================================


class QshotWindow(qtwindow.FunkyWindow):
	_windowTitle = 'Qshot %s' % qshot.__version__.replace('_', ' ')
	_log = loggers.getLogger(__name__+'.QshotWindow')

	def __init__(self, parent=None, app=None, projectname='', page='', instance=None):
		# type: (QtGui.QWidget|None, qshot.application.QshotApp, str, str, int) -> None

		super(QshotWindow, self).__init__(parent)
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		self.app = app
		self._admin = False
		if instance:
			# Launching multiple Qshot windows simultaneously. Mostly for
			# debugging, and ensuring no stupid globals are causing problems
			self._instance = instance
		self.create = CreateEntityDialogs(self)

		# Group windows separately in Windows Taskbar, instead of under one Python icon
		qshot.qt.set_windows_app_id('Qshot3-%s' % qshot.EXECUTABLE)

		self._hotkeyActions = None

		self.config_global = main_config.GuiConfig(
			self, app=app,
			clear_settings=False,
			projectname=projectname,
			page=page
		)

		self.config_global.mainwindow_instance = self
		self.config_global.junior = False

		# Stores child windows/dialogs as weakrefs. Note that the majority of
		# dialogs/windows should be stored under each page, so that we can hide
		# them when the parent page is hidden
		self._dialogs = {
		    c.DLG_TASKHISTORY:[],
		    c.DLG_TASKSTATUS: [],
		    c.DLG_QTAKE: [],
		    'imageViewers': {
		        'gallery':None,
		        'gallery_windows': None,
		        'note': None,
		        'explorer': None
		    }
		}
		self.BUILDING_WINDOW = True

	def _build(self):
		_SPLASHSCREEN._showSplashMessage('Building window')
		self.setWindowTitle()
		self._log.debug('Execute ui file')

		self.gui = header.Header(self, self.app)
		self.statusbar_contents = header.StatusBarContents(self, self.statusBar())
		self.pageManager = qshot.gui.main_pages.PageManager(self.gui.centralwidget, self.app)
		self.dialogManager = qshot.gui.main_pages.DialogManager(self)

		self.pageLoader = PageLoader(self)
		self.restoreWindowSettings()

		# Set up signals and hotkeys
		self._setupSignals()
		self._hotkeys = misc.HotKeys(self)
		self._hotkeys.setup()

		# select what to show initially
		self.setProject(setPage=False)
		self.pageLoader._setInitialPage()
		self.setWindowTitle()

		# Qt options:
		# Show tooltips when hovering, even if window doesn't have focus
		self.setAttribute(Qt.WA_AlwaysShowToolTips)

		# Don't animate combo dropdown - actually this isn't on, because it made
		# some custom combo widgets fail. Can't remember which ones...
		## QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True)

		extraSpacerLayout = QtGui.QVBoxLayout()
		extraSpacerLayout.setContentsMargins(10,0,0,0)
		extraSpacerLayout.addWidget(self.pageManager)
		self.gui.verticalLayout.addLayout(extraSpacerLayout)
		self.setWindowIcon(qicons.film.clapper_red.QIcon)

	def _setupSignals(self):
		self.gui.signal_command.connect(self._command_delegator)
		self.gui.projectMenu.projectMenuChanged.connect(self.setProject)

		self.gui.logoButton.clicked[bool].connect(self.pageLoader.toggleProject)
		self.gui.logoButton.setStyleSheet('background-color: transparent')

		pm = self.pageManager
		pm.signal_gridSelectionChanged.connect(self.gridSelectionChangedSlot)

		pm.signal_data_loaded.connect(lambda *x: self._afterLoad(*x))

		pm.signal_go_to_project.connect(
		    lambda *x: self.setProject(*x)
		)
		pm.signal_command.connect(
		    lambda *x: self._command_delegator(*x))

		self.gui.previousButton.clicked.connect(lambda *x: self.pageLoader.history.go(-1))
		self.gui.nextButton.clicked.connect(lambda *x: self.pageLoader.history.go(1))

		self.pageManager.signal_beforeSwitchPage.connect(
		    lambda *x: self.dialogManager.setDialogVisibility(*x)
		)
		self.pageManager.signal_showDialog.connect(
		    lambda *x: self.dialogManager.showPanel(*x)
		)

	# ==========================================================================
	if qshot._NAVIGATION_HELPER:
		def _show________________(self): pass
	# Calling _afterShow() will initiate loading of pages. This may fail, but
	# we still want to actually show the window, so raise afterwards
	@qshot.catch_errors
	def show(self):
		self._log.debug('')
		if hasattr(self, 'DATABASE_ERROR'):
			return
		self._beforeShow()
		self._shown =  False
		self.showNormal()
		self._shown = True
		self._afterShow()

	def _beforeShow(self):
		self._log.debug('')

		if hasattr(self.config_global, 'OVERRIDE_offset_window'):
			from random import randint
			self.move(self.pos().x() + randint(1, 200),
			          self.pos().y() + randint(1, 100))
			self._log.debug('OVERRIDE_offset_window hack')

	def _afterShow(self):
		timing = getattr(self.app.gui, '_timing', {})
		timing['startup'] = time.time()-TOTAL_TIME
		if qshot.DEBUGMODE:
			windowTitle = (
				'{title} (startup: {startup:.1f})'
				.format(
					title = self._windowTitle,
					startup = timing['startup']
				)
			)
			self.setWindowTitle(windowTitle)
			QtCore.QTimer.singleShot(5000, lambda: self.setWindowTitle())

		msg = 'STARTED QSHOT in {0:.2f} sec'.format(timing['startup'])

		self._log.notice(msg)

		if hasattr(self, 'BUILDING_WINDOW'):
			del(self.BUILDING_WINDOW)
		if not (getattr(self, '_splashsScreenDeleted', False)
				and not qshot.qt.isdeleted(_SPLASHSCREEN)):
			_SPLASHSCREEN.hide()

		# Repaint the window in order to show it before load starts -
		# using QtGui.QApplication may cause crashes
		self.repaint()
		self.gui._afterShow()

		page = self.pageManager.currentPage()
		if hasattr(page, '_initialLoad'):
			# Page._initialLoad() is always called after a page has been build.
			# However, if the MainWindow is still being built, we delay loading
			# data, so we have to call initial_load() again from here
			page._initialLoad()
			self.setCursor(Qt.ArrowCursor)
			page._internal['initialLoadDone'] = True

		if hasattr(page, '_onShow'):
			page._onShow()

		import qshot.gui.header as header # avoid circular
		header._setupRestartWarning(self)

		from qshot.sql.database import database_version_warnings
		warnings = database_version_warnings(ARGS.database)
		if warnings[0]:
			if warnings[0]=='Wrong database':
				QtGui.QMessageBox.critical(self, *warnings)
				try:
					raise Exception('Wrong database')
				except:
					qshot.report_exception()
				class MessageBoxThread(QtCore.QThread):
					def run(self):
						while True:
							time.sleep(60)
							QtGui.QMessageBox.critical(
								self.parent(), 'You really need to update Qshot', warnings[1]
							)

				thread = MessageBoxThread(self)
				thread.start()
			else:
				QtGui.QMessageBox.warning(self, *warnings)

		loginWidget.unknownUserWarning(self)

	@qshot.catch_errors
	def setWindowTitle(self, title=''):
		from qshot.api._base import verbose_name
		if title in (None, '', 'Qshot'):
			pageType = (
				self.pageManager.currentPage().page_type
				if hasattr(self, 'pageManager') else ''
			)
			project = self.project['name'] if hasattr(self, 'project') else ''
			pageTypeText = ''
			for stupid, nice in [
				('Assetfile', 'Gallery'),
				('DeadJob', 'Render Jobs'),
				('TaskWorkPivot', 'Time Logs'),
				('TaskGroupDefault', 'Nfi Accounts'),
				('Taskwork', 'Time Logs'),
				('Taskgroup', 'Activities'),
				('Overview', 'Project Overview'),
				('PlayItem', 'PlayLists'),
				('Computer', 'Pooters'),
				('Software', 'Software'),
				('ColumnSchema', 'Custom Columns')
			]:
				if pageType.lower()==stupid.lower():
					pageTypeText = nice

			if not pageTypeText:
				pageTypeText = verbose_name(
					pageType, plural=True, default=pageType, spaces=True
				)

			version = qshot.__version__.replace('_', ' ')
			formatArgs = {
				'version': version,
				'pageType': pageTypeText,
				'project': (' -%s- ' % project) if project else ''
			}
			if qshot.config.experimental.MULTI_WINDOW_SUPPORT:
				if hasattr(self, 'pageManager') and pageType in self.pageManager.pages['standalone_pages']:
					title = u'Qshot {version} - {pageType}'.format(**formatArgs)
				elif pageType:
					title = u'Qshot {version}{project} {pageType}'.format(**formatArgs)
				else:
					title = u'Qshot {version}{project}'.format(**formatArgs)
			else:
				if pageType in qshot.gui.main_pages.PageManager.pages['standalone_pages']:
					title = u'Qshot {version} - {pageType}'.format(**formatArgs)
				elif pageType:
					title = u'Qshot {version}{project} {pageType}'.format(**formatArgs)
				else:
					title = u'Qshot {version}{project}'.format(**formatArgs)

		if os.getenv('WINGDB_ACTIVE'):
			title += ' (wing)'

		if qshot.DEBUGMODE:
			ram = misc.get_ram_usage()
			if ram:
				title += ' :: ' + ram

		if _qshot_bootstrap.global_argparse().parse_known_args()[0].instances > 1:
			title += ' ** %s' % self._instance

		QtGui.QMainWindow.setWindowTitle(self, title)
		return title

	def restart(self):
		self._log.debug('')
		self.app.restart(self)

	# ==========================================================================
	if qshot._NAVIGATION_HELPER:
		def _misc________________(self): pass

	def _hideThings(self, what):
		# Bug: self.parts_of_gui_hidden is an app wide setting; should be page specific
		# TODO: Move to PageLayout or something
		self._log.debug('')
		page_layout = self.pageManager.currentPage().GUI.page_layout
		if what == 'all':
			self.gui.widget.setVisible(not self.gui.widget.isVisible())
			self.currentPage().gui.toggleAllPanes()
			return

		if what=='header':
			self.gui.widget.setVisible(not self.gui.widget.isVisible())
		elif what=='sidebar':
			self.currentPage().GUI.togglePane(sideBar=True)
		elif what=='panels':
			hidden = getattr(self, 'parts_of_gui_hidden', False)

			for name in ('centerSplitter_bottomContentWidget', 'mainSplitter_contentRight'):
				widget = page_layout[name]
				if widget:
					if hidden:
						widget.show()
					else:
						widget.hide()
			self.parts_of_gui_hidden = not hidden
			if self.parts_of_gui_hidden:
				self.showPopup(u'Panels hidden. Press § to show them again')
			else:
				self.hidePopup()

	#@qshot.catch_errors
	def setFontSize(self, x='', processEvents=True):
		self._log.debug('')
		DEFAULT_SIZE = 11
		if not getattr(QtGui, 'qApp', None):
			return # pyside
		font = QtGui.QApplication.font();
		size = font.pixelSize()
		if not x:
			return
			#if getattr(cnf, 'fontSize', None):
			#    size = int(cnf.fontSize)
			#    if size==-1:
			#        cnf.fontSize=None
			#        return
			#else:
			#    return
		else:
			if size == -1:
				size = DEFAULT_SIZE
			if x=='+':
				size += 1
			elif x=='-':
				size -= 1
			else:
				size = int(x)
		font.setPixelSize(size)
		QtGui.QApplication.instance().setFont(font)
		print('setFontSize(%i)' % size)
		#self.pages.styleSheet().replace('font-size:%ipx' % cnf.fontSize, '')

	def _afterLoad(self, data):
		self._log.nag('')
		#self.statusbar_contents.setStatusbarInfo('', self.pageManager.currentPage())
		self.setWindowTitle()

	# ==========================================================================

	if qshot._NAVIGATION_HELPER:
		def _pages________________(self): pass

	def setProject(self, project=None, # type: api.ProjectEntity | api.cache.ProjectCache | dict
				   setPage=True, figureItOut=False):
		self.pageLoader._setProject(project, setPage, figureItOut)

	def setPage(
		    self,
		    pageType, # type: str
		    project=None, # type: apitypes.ProjectObject|None
		    setProject=True,
		    after_switch_args=None, # type: dict|None
		    clear=False,
		    caller='MainWindow',
		    newStyleCustomPage2017=False
		):
		# type (...) -> entity_page.EntityPage

		kwargs = qdebug.locals_to_dict(locals())
		project = project or self.project
		# Hacks for library projects that should only have a single page
		if project:
			if project['code'] == 'all_versions':
				if self.project['code'] != 'all_versions':
					self._previousProject = self.project
				elif pageType != 'Version':
					kwargs['project'] = self._previousProject
			elif pageType=='Render':
				if dbconfig.show_qube_page.getbool(project['id']):
					kwargs['pageType'] = 'Qube'
				else:
					kwargs['pageType'] = c.DEADLINE_PAGETYPE

		return self.pageLoader._setPage(**kwargs)

	def page(self):
		# type: (None) -> entity_page.EntityPage
		return self.pageManager.currentPage()

	def currentPage(self):
		# type: (None) -> entity_page.EntityPage
		return self.pageManager.currentPage()

	def reloadPage(self, reloadScripts=False):
		self.pageLoader._reloadPage()

	def showAdmin(self, onOff=None):
		if onOff is None:
			self._admin = not self._admin
		self.pageLoader._showAdmin(self._admin)

	# ==========================================================================

	if qshot._NAVIGATION_HELPER:
		def _events________________(self): pass

	def showEvent(self, event):
		self._log.debug('')
		super(QshotWindow, self).showEvent(event)
		if not self._shown:
			# Silly hack shit - old fix to force Qt to display gui elements
			# correctly. Probably not needed any more
			width, height = self.width(), self.height()
			self.resize(width, height-1)
			self._splashsScreenDeleted = True

	def closeEvent(self, event):
		self._log.debug('')
		for k in ('gallery','note'):
			imgViewer = self._dialogs['imageViewers'][k]
			if imgViewer and imgViewer.isVisible():
				imgViewer._restoreMainWindow()
				event.ignore()
				return

		if self.isMaximized():
			self.showNormal()
			QtGui.QApplication.processEvents()
			self.hide()

		self.saveWindowSettings()

		if 'python' not in qshot.EXECUTABLE:
			event.ignore()
			self.hide()
		else:
			if hasattr(self.app, 'shutdown'):
				self.app.shutdown()
			event.accept()

		"""
		if not self.app.preferences2018._cleared_settings:
			from qshot.qt import qsettings
			qsettings.auto_backup([
				('qshot-3.0', 'QshotWindow'),
				('qshot-3.0', 'OLD_CONFIG')
			])
		"""

	def gridSelectionChangedSlot(self, gridSelectionData):
		self.statusbar_contents.setStatusbarInfo(
			gridSelectionData[qgconst.SL_PAGE],
			gridSelectionData[qgconst.SL_ROWDATA]
		)

	if qshot._NAVIGATION_HELPER:
		def _save_restore_setting________________(self): pass

	@qshot.catch_errors
	def saveWindowSettings(self, echo=False, writeJson=False):
		_PREFSLOG.debug('Saving settings...')
		self.app.preferences2018.save_preferences()
		if writeJson:
			import qshot.config
			if not qshot.config.experimental.JSONPREFS:
				if qshot.__version__.startswith('4'):
					from qshot.qt.qsettings import JsonSettings
					JsonSettings(qshot.__id2__, 'QshotWindow').save()
					JsonSettings(qshot.__id2__, 'OLD_CONFIG').save()
				else:
					import qshot.qt.qsettings
					qshot.qt.qsettings.dumpAll()
		_PREFSLOG.debug('Save settings done')

	@qshot.catch_errors
	def restoreWindowSettings(self):
		_PREFSLOG.debug('')
		cnf = self.config_global.get('main_window')
		if not cnf:
			return
		if cnf.get('geometry'):
			self.restoreGeometry(cnf['geometry'])
		if cnf.get('state'):
			self.restoreState(cnf['state'], 1)
		else:
			self.resize(1300, 1000)
		self.setFontSize(processEvents=False)

	# ==========================================================================
	if qshot._NAVIGATION_HELPER:
		def __commands(self): pass

	def cmd_play(self, slected_only=False, **kwargs):
		self._log.debug('')
		page = self.pageManager.currentPage()
		if CONFIG.use_view_under_mouse: # False
			viewUnderMouse = page.pageGrid.viewUnderMouse()
			viewUnderMouse.signal_command.emit('play', {'slectedOnly':slected_only})
		else:
			if hasattr(page, 'cmd_play'):
				page.cmd_play(slected_only, **kwargs)
			else:
				print('%s pages do not support playback' % page.page_type)

	def _command_delegator(self, what, args):
		self._log.debug2(what)
		try:
			page = self.pageManager.currentPage()
		except:
			# Never mind. This will fail soon enough in any case
			qshot.RAISE_HELL('No current page found')
			pass

		if what == c.CMD_SHOW_QTAKE2:
			import qshot.entities.take.page.take_actions as take_actions
			try:
				gui = take_actions.show_qtake2(self, entity=args['entity'])
				self._dialogs[c.DLG_QTAKE].append(weakref.proxy(gui))
			except qshot.exc.NothingFoundError as err:
				self.app.show_error(str(err))
		elif what=='goToPage':
			if not args:
				qshot.RAISE_HELL('goToPage called twice?')
				return
			toPage = args.pop('page')
			if 'textSearch' in args:
				page = self.setPage(toPage, args.pop('project'),
				                    setProject = True, clear = True,
				                    after_switch_args = {'cancel_initial_load': True})
				page.setTextSearch(text=args.pop('textSearch'), **args)

		elif what in ('jump_to2', 'setSelectedSequences'):
			if 'project' not in args:
				args['project'] = self.project
			self.pageLoader.jumpTo(what, args)

		elif what == 'afterStatusGridSelectionChanged': # @2qr21
			entity_type, projectname, steps_statuses = args
			if page.page_type == entity_type and page.projectname==projectname\
			   and entity_type in ('Shot', 'Asset'):
				page.sidebar._setTaskStatusesSameAsTaskGui(steps_statuses)

			elif page.page_type=='Task':
				sb = page.sidebar
				sb.clear_filters(blockSignals=True)

				statuses = []
				for statuslist in steps_statuses.values():
					statuses.extend(statuslist)
				statuses = list(set(statuses))

				conditions = [
				    ['projectname', 'is', [projectname]],
				    ['step', 'is', list(steps_statuses.keys())],
				    ['status', 'is', statuses],
				    ['link_type', 'is', entity_type],
				]
				page.load({
					'conditions': {'conditions': conditions, 'operator': 'and'},
					'operator': 'and',
				})

		elif what=='page_selected':
			if self.__dict__.get('BUILDING_WINDOW'):
				# Don't run this when gui is still being built
				return # breakpoint 2018-10-15
			# todo: How does this work w page being built
			projectname = ''
			if page not in ('Project','Task','Note','People'):
				projectname = self.project['name']

			self.setWindowTitle()
			# Save prefs each time we switch page
			# FixMe: but only AFTER window has actually been built
			self.saveWindowSettings()

		elif what == 'setDirtyPage':
			pass
			#self.pageLoader._setDirtyPage(**args)

		elif what == 'setFontSize':
			self.setFontSize(args)

		elif what in (
			c.EXPORT_GALLERY_HTML,
			c.EXPORT_ENTITYLIST_HTML,
			c.EXPORT_FREDSFUNKYFLYER
			):
			entities = (page._pageSelectedEntities()
			            if what==c.EXPORT_FREDSFUNKYFLYER else page.ENTITY_LIST2)
			import qshot.commands
			qshot.commands.export_webpage(what, entities, **args)

		elif what=='set_dirty':
			page = self.pageManager.currentPage()
			if page.pageType==args['page_type'] and page.projectname==args['projectname']:
				page.reloadGridFromPage()
			else:
				warnings.warn('set_dirty not implemented on hidden pages')

		elif what in (
			'after_take_edited',
			'after_shoot_finished',
			'after_shoot_approved'
			):
			page = self.pageManager.currentPage()
			page.reloadGridFromPage(emit_selection_changed=True)

		elif what in (
			'runAllPageTests',
			'runPageTests',
			'runClickTest',
			'runGalleryTest',
			'runEditTest'
			):
			self.runTest(what, True)

		elif what=='stopRunningTests':
			self.runTest('', False)

		elif what=='setProjectFromSelection':
			if args['selected']:
				ent = args['selected'][0]
				self.pageLoader._setProject(ent, setPage=False, figureItOut=True)

		elif hasattr(self, what):
			# A method with matching name exist on this window class
			method = getattr(self, what)
			method(**args)

		elif hasattr(self.create, what):
			method = getattr(self.create, what)
			method(**args)

		else:
			self.app.execute_command(what, args)

	def _showPlayerPopup(self, entities, selected=None):
		selected = selected or entities
		if QtGui.QApplication.mouseButtons():
			return
		player = getattr(self, 'quickPlayDialog', None)
		if player and player.isVisible() and player.settings['auto_load']:
			player.close()
			return
		if not selected:
			return
		entity = selected[0]
		import qshot.filesys.version_path as vp
		try:
			moviepath = vp._mov_path_for_entity(entity, check_exists=False)
		except:
			moviepath = vp._mov_path_for_entity(entity, check_exists=False, forceHack=True)

		if not moviepath:
			self.showPopup('Could not find movie', 2000)
			return

		if 'python' not in qshot.EXECUTABLE:
			self.showPopup('QuickPlay not available in %s'
			               % qshot.EXECUTABLE.capitalize(), 2000)
			return

		if not player:
			from qshot.qt.mediaviewer.vlc import quickplay
			player = self.quickPlayDialog \
			    = quickplay.PopupPlayer(self.window(), self.app)
			self.pageManager.signal_gridSelectionChanged.connect(
			    lambda *x: player._parentSelectionChanged(*x))

			def playerClosed():
				#self.quickPlayDialog.deleteLater()
				self.quickPlayDialog = None
			player.closed.connect(playerClosed)

		player.setEntities(entities, selected, force=True)
		player.show()

	def showQClock(
		    self,
		    user=None,  # type: dict
		    date=None, # type: dt.date | dt.datetime | None
		    week=None, # type: int | None
		    toggle=False,
		    show=True,
		    showAddActivity=False,
		):
		from qshot.apps.qclock import app, config

		if not hasattr(self, '_qclockDialog'):
			qclock_app, window = app.show_qclock_window(
				parent = self,
				attach_errorlogger = False,
				report_exceptions = False,
				parent_app = self.app,
				exec_ = False,
				show = False
			)
			# Ugly initial positioning hack (doesn't really work)
			#pos = moveTo.pos(); pos2 = QtCore.QPoint(pos.x() - (window.width() // 2) + 13, pos.y() + 20)
			self._qclock = (qclock_app, window)
			def close(slf):
				slf.hide()
			window.close = close
		else:
			qclock_app, window = self._qclock

		if user:
			window.header.ui.userCombo.hide()
			window.header.ui.reloadButton.setText(user['shortname'])
			window.setWindowTitle('QCLock - %s' % user['shortname'])
			qclock_app._set_qclock_context(
				'loading qclock inside qshot', user=user, week=week, date=date
			)

		if window.isVisible() and toggle:
			window.hide()
		elif show:
			window.show()
		elif showAddActivity:
			window.showAddActivitiesDialog()

		def somethingHappened(what, args):
			if qshot._NAVIGATION_HELPER:
				from qshot.apps.qclock.api.queries.taskwork_pivot_query import fetch_taskworks_pivot # type: ignore # noqa
			print('qclock things:', what, unicode(args)[:200])
			if what == config.events.added_taskgroup:
				toolbar = self.currentPage().toolBar # type: entpages.taskworkpivot_toolbar.ToolBar
				if toolbar.hideZero.isChecked():
					toolbar.hideZero.setChecked(False)
				self.currentPage().loadManager.gigaLoad(select_rows=[args['task']['id']])
		window.somethingHappened.connect(somethingHappened)

	def runTest(self, what, state=None):
		from qshot.gui import _qt_tests
		#reload(_qt_tests)
		what = what.lower()
		self.gui.testRunningWIdget.setVisible(state)
		self.gui.testInfoLabel.setText('')
		self.gui.clickalotLabel.setText("Running Tests")
		if state:
			if 'allpage' in what:
				def cb(text):
					self.gui.testInfoLabel.setText(text)
				qshot.qt._RUNNING_QTEST = 'page'
				_qt_tests.runAllPageTests(self, callback=cb)
				self.showInfo('Finished page tests')

			elif 'page' in what:
				qshot.qt._RUNNING_QTEST = 'singlePage'
				_qt_tests.doPageTest(self.currentPage())

			elif 'edit' in what: # old and broken
				qshot.qt._RUNNING_QTEST = 'edit'
				self.gui.clickalotLabel.setText('Running Edit Tests')
				_qt_tests.editColumnTest(self)

			elif 'click' in what: # hidden from user
				qshot.qt._RUNNING_QTEST = 'click'
				self.gui.clickalotLabel.setText("Sir Click'a Lot")
				_qt_tests.clickGridTest(self, 9999999)

			elif 'gallery' in what: # hidden from user
				qshot.qt._RUNNING_QTEST = 'click'
				self.gui.clickalotLabel.setText("Gallery Test")
				_qt_tests.runGalleryTest(self)


			# Call this method again to remove test gui
			self.runTest('', False)
		else:
			qshot.qt._RUNNING_QTEST = False

	def _debug_info(self):
		return self.pageManager.currentPage()._debug_info()


class PageLoader(object):
	_log  = loggers.getLogger(__name__+'.PageLoader')
	def __init__(self, window):
		self._log.debug('')
		self.w = window
		self.pm = window.pageManager
		self._currentAdminPage = ''
		isinstance(window, QshotWindow)

		# Ths History functionality is supposed to let us go back and forth
		# between pages, but it's a bit worthless as long as we don't also allow
		# history on page filters. We'll keep it as a reminder though - the arrow
		# buttons are hidden in the gui, so the user won't have access to the
		# functionality except with alt-left, alt-right
		try:
			from qshot.gui.misc import PageHistory
			self.history = PageHistory(self)
		except ImportError:
			pass # Doesn't matter at all if it fails

	def toggleAdmin(self, onOff):
		if onOff:
			self._setPage('Project')
		else:
			self._setPage('Overview')

	def _showAdmin(self, onOff):
		c._nav.QPROJECT # Toggle Admin bar visibility
		if onOff:
			self._setPage('Admin')
		else:
			self._setPage('Overview')

	def _setProject(self, project=None, setPage=True, figureItOut=False):
		w = self.w
		if not project:
			# Should use sys.argv, but not supported yet by QLaunch
			project = os.getenv('PROJECTNAME', w.config_global['initial_project'])

		if isinstance(project, basestring):
			try:
				project = qshot.api.ProjectCache.get(project)
			except:
				# Requested project doesn't actually exist. Maybe user spelled it wrong.
				project = qshot.config.projects.default_projects['default']

		elif figureItOut:
			selected = project
			project = None
			# if selected['entity_type'] in self.pm.pages['autoSwitchProject']:
			# Switch  project based on which entity is selected
			if selected.get('project'):
				project = qshot.api.ProjectCache.get(selected['project'])
			elif selected['entity_type'] == 'Project':
				project = selected
			elif selected['entity_type'] in self.pm.pages['autoSwitchProject']:
				project = (
					selected.get('project_id')
					or selected.get('projectname')
					or selected.get('project_id')
				)
				if project:
					project = qshot.api.ProjectCache.get(project)
			if not project:
				return

		self._log.debug('Set project: %s' % project['code'])

		if 'config' not in project:
			# Happens to qshot_testproject, for example. 2019-05-27
			self._log.warn("BUG SHITBANG 2015-04-12 - project['config'] MISSING!!")
			project['config'] = {}  #
		w.projectname = project['code']
		w.project = project

		w.gui._updateProjectButton(project, setIcon=not figureItOut)
		w.gui.projectBar.projectChanged(project)
		if hasattr(w, 'qlaunch'):
			w.qlaunch.gui.projectMenuButton.setProject(project)

		if setPage:
			# self._log.debug('call self._page().setPage(%s, %s)' % (project['code'], currentPage.page_type))
			currentPage = self.pm.currentPage()

			if currentPage is None:
				qshot.RAISE_HELL("currentPage not set; can't set project")
				return
			elif currentPage.page_type in ('Project', 'Task', 'MyTasks',
			                               'Note', 'User', 'Help'):
				self._log.nag("Set page to 'Overview'")
				self._setPage('Overview', project)
			elif currentPage.page_type in ('User', 'Render', 'Machines'):
				self._log.nag(
					"Don't set project specific page"
				)  # single page (use setting)
			else:
				self._log.nag("Set project specific page")
				self._setPage(currentPage.page_type, project)

	def _setPage(
		    self,
		    pageType, # type: str
		    project = None, # type: str | int | dict | CahcedProject | projectEntity
		    setProject = True,
		    caller = 'PageLoader',
		    addToHistory = True,
		    newStyleCustomPage2017 = False,
		    **kwargs
		):
		self._log.debug(
			'Set page: %s/%s' % (pageType, project['code'] if project else None)
		)
		c._nav.QPROJECT # window._setPage
		if pageType == 'ProjectsMain':
			pageType = 'Project'
		elif pageType=='Admin':
			pageType = self._currentAdminPage or 'Project'
		self.w._admin = pageType in qproject.ENTITY_TYPES
		self.w.gui.projectBar.toggleAdminBar(self.w._admin)
		if self.w._admin:
			self._currentAdminPage = pageType

		if pageType == 'PlayItem':
			pageType = 'Playlist'  # PlayList/PlayItem hack #93810

		if caller == 'PagesMenu':
			self.w.gui.projectBar.setCheckedLink('Pages', True)
		else:
			self.w.gui.projectBar.setCheckedLink(pageType, True)

		if project is None:
			# TODO: When adding standalone pages, project should be set to False
			project = self.w.project

		if isinstance(project, basestring) and project != 'Help':
			project = CONFIG.default_projects['NO_PROJECT']

		if setProject:
			self._setProject(project, setPage=False)

		if pageType in qicons.qproject:
			self.w.gui._updateProjectButton(
				project=None, icon=qicons.qproject[pageType]
			)

		page = self.pm._mainPagesSetPage(
			project, pageType, newStyleCustomPage2017 = newStyleCustomPage2017, **kwargs
		)

		if page not in (None, False) and addToHistory and hasattr(self, 'history'):
			self.history.add(pageType, project)
		try:
			window = page.sub_tabs._window
			if window.showHideHack:
				page.sub_tabs._window.show()
		except:
			pass
		return page

	def _reloadPage(self, reloadScripts=False):
		self._log.debug('')
		if reloadScripts:
			qshot.refresh()
		self.w.currentPage().reloadGridFromPage(emit_selection_changed=True)

	def setDirtyPage(self, page_type, projectname):
		"""
		This is only used right now to update the sequence page when the user
		sets a sequence thumbnail in the shot page - and when adding stuff to
		the project gallery. Quick hack that ought to be implemented in a much
		better way"""
		page = self.pm[page_type].get(projectname)
		if page:
			page.reloadGridFromPage('setDirtyPage', busyCursor=False)

	def _setInitialPage(self):
		def do_it():
			page = self.w.config_global.get('initial_page')
			self._log.debug(page)
			# go straight to note page if any new ones
			##if w.gui._note_count[1]:
			##    if page!='Help':
			##        page = 'Note'
			##    #self.w.show_infXXo_popup('You have %i unread notes'%w.gui._note_count[1], 10)

			if 'rv' in sys.executable:
				page = 'Shot'
			else:# or  # default initial page> move
				if 'maya' in sys.executable and not page:
					# maya silliness: default value isnt used
					page = 'Project'
				if page=='Task':
					page = 'MyTasks' # hahaha
				if page=='Render':
					page = c.DEADLINE_PAGETYPE

			if page in ('emptyWidget', None, ''):
				page = 'Help'
			self._log.debug('set initial page: %s' % page)
			_SPLASHSCREEN._showSplashMessage('Build %s page' % page)
			self._setPage(page)

		if qshot.USERNAME=='jo.jurgens':
			do_it()
		else:
			try:
				do_it()
			except Exception as err:
				# Something went wrong, so just show the default page This method
				# cannot be allowed to fail, as the entire gui will fail to load then
				self._log.exception(repr(err))
				self._setPage('Help')

				if qshot.DEBUGMODE:
					six.reraise(*sys.exc_info())

	def toggleProject(self, *x):
		self._log.debug('')
		default = qshot.api.ProjectCache.get(
			CONFIG.default_projects['default']
		)  # type: qshot.api.CachedEntity # dbconfig

		alternate = qshot.api.ProjectCache.get(
			CONFIG.default_projects['alternate']
		)  # type: qshot.api.CachedEntity

		if self.w.projectname not in (default['code'], alternate['code']):
			self._setProject(default)
		elif self.w.projectname==alternate['code']:
			self._setProject(default)
		else:
			self._setProject(alternate)

	def jumpTo(self, what, args):
		# When jumping from sequence to shot page,
		# or selecting 'Show all shots in Sequence' in shot contextmenu,
		# Then we'll just select the corresponding sequences in the seqlist.

		# When jumping from Version, Note, Take pages to Shot page,
		# on the other hand, we need to load specific shots
		toPage = args.pop('jumpToPage', args.pop('page', self.w.page().page_type))
		project = args.pop('project')
		page = self._setPage(toPage, project,
		                     setProject = True,
		                     clear = True,
		                     after_switch_args = {
		                         'cancel_initial_load': True})

		if what in ('setSelectedSequences',):
			page.setSelectedSequences(**args)
		else:
			if 'textSearch' in args:
				page.setTextSearch(args['textSearch'])
			else:
				ids = 'id:%s' % ','.join(map2(str, args['shot_ids']))
				page.setCustomSearch(ids)

		QtGui.QApplication.processEvents() # ok


class CreateEntityDialogs(object):
	def __init__(self, window):
		self.window = window # type: QshotWindow
		self.dialogs = {}

	def showCreateProject(self):
		from qshot.apps.qproject.dialog import dialog_factory
		app, dialog = dialog_factory(self.window, 'create')
		dialog.createdProject.connect(
			lambda prj: self.entitiesCreated([prj])
		)
		self._trackDialog('project', dialog)
		return dialog

	def showCreateUser(self):
		import qshot.gui.create_entities as cr
		dialog = cr.show_dialog(self.window, self.window.app, 'User')
		dialog.after_save.connect(self.entitiesCreated)
		self._trackDialog('user', dialog)
		return dialog

	def showCreateShot(self, project=None, sequence=None, page=None, **kwargs):
		if not project:
			project = self.window.currentPage().project

		if not sequence and kwargs.get('entities'):
			sequence = kwargs['entities'][0]['seqname']

		import qshot.entities.shot.editor.shot_editor_gui as gui
		dialog = gui.run(self.window, project, sequence)

		def savedShots(page, shots):
			page = page or self.window.currentPage()
			if page.page_type=='Shot':
				page.setSelectedSequences([shots[0]['seqname']])
				self.entitiesCreated(shots)

		def selectedSequence(page, seq):
			page = page or self.window.currentPage()
			if page.page_type=='Shot':
				page.setSelectedSequences([seq])

		dialog.createdSequence.connect( lambda seq: selectedSequence(page, seq))
		dialog.selectedSequence.connect(lambda seq: selectedSequence(page, seq))
		dialog.savedShots.connect(lambda shots: savedShots(page, shots))

		self._trackDialog('shot', dialog)
		return dialog

	def _trackDialog(self, entity_type, dialog):
		# FixMe: Multiople dialogs of same type
		# We don't really need this except when running Qt tests, so deal with it later
		entity_type = entity_type.lower()

		def closeEvent(entity_type, this, event):
			this.dialogs.pop(entity_type)
			event.accept()

		dialog.closeEvent = lambda event: closeEvent(entity_type, self, event)
		self.dialogs[entity_type] = dialog

	def showCreateAsset(self, project=None):
		if not project:
			project = self.window.currentPage().project
			if project['code']=='NO_PROJECT':
				self.window.showError('Please go to the asset page to do this')
				return

		import qshot.gui.create_entities as cr
		dialog = cr.DialogWrapper(self.window, self.window.app, 'Asset', project['code'])
		dialog.show()
		self._trackDialog('asset', dialog)
		return dialog

	def entitiesCreated(self, entities):
		# Look for any existing pages and reload them with the new entities
		entity_type = entities[0]['entity_type']
		if entity_type in ('Project', 'User'):
			pages = [
				p for p in self.window.pageManager._allPages
				if p.page_type==entity_type
			]
		else:
			pages = [
				p for p in self.window.pageManager._allPages
				if p.page_type==entity_type and p.project['id']==entities[0]['project_id']
			]

		for page in pages:
			page.reloadGridFromPage(
				include_ids = [ent['id'] for ent in entities],
				select_rows = [ent['id'] for ent in entities]
			)
		if entity_type == 'Project':
			from qshot.api import ProjectCache
			ProjectCache._clear_projectcache()
			self.window.setPage('Overview', entities[0])


def launch(**kwargs):
	import qshot.gui.manage as manage
	qapp, splashscreen = qshot.gui.manage._showSplashScreen()
	app, gui = manage.launch(None, splashscreen, **kwargs)
	qapp.exec_()
main = launch

if __name__=='__main__':
	# Try to use __main__.py in the same folder as this
	launch()

