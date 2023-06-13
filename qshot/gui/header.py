from __future__ import division

import os
import sys
import time

import _qshot_bootstrap
import qshot
import qshot.application
import qshot.config as qsconfig
import qshot.core
import qshot.filesys.stuff as fsstuff
import qshot.gui.custom_pages as custom_pages
import qshot.gui.info as info
import qshot.gui.menus as menus
import qshot.gui.misc as misc
import qshot.gui.widgets.loginWidget as loginWidget
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.style as qtstyle
import qshot.qt.widgets
from qshot.apps import qproject
from qshot import Path
from qshot import loggers
from qshot.lib.qdebug import widgets as qdebug_widgets
from qshot.qsix import unicode, basestring
from qshot.qt import QtCore, QtGui, Qt, QT_VERSION

if qsconfig.QPROJECT_HEADER:
	import qshot.ui.qshot_header3_ui as qshot_header_ui
else:
	import qshot.ui.qshot_header2_ui as qshot_header_ui

LOG = loggers.getLogger(__name__)
_STUPID_CSS_CRAP = False
_DISABLE_HEADER_ON_PAGE_SWITCH = False

_debugButtons = qshot.DEBUGMODE
_moreDebugButtons = False
_OPTIONS = {
    'button_duplicate':  _moreDebugButtons,
    'button_logwindow':  _debugButtons,
    'button_tooltip':    _debugButtons,
    'button_reload':     _moreDebugButtons,
    'button_restart':    _moreDebugButtons,
    'button_save':       _debugButtons,
    'button_wing':       _moreDebugButtons,
    'button_debugMenu':  False,
	'button_timing':     _debugButtons,
	'button_qlaunch':    True,
	'button_qclock':     qshot.DEBUGMODE,
	'button_help':       True,
    'note_count_thread': False
}

class Header(QtCore.QObject, qshot_header_ui.Ui_MainWindow):
	signal_command = QtCore.Signal(str, object)

	def __init__(self, parent, APPX):
		super(Header, self).__init__(parent)
		LOG.debug('')
		self._parent = parent
		import qshot.gui.main as x
		isinstance(parent, x.QshotWindow)

		self.appx = qshot.core.connect_to_app2(self, APPX, 'Header')
		isinstance(self.appx, qshot.application.QshotApp)

		self._shown = False
		self._active = True
		self.setupUi(parent)

		self.projectBar = ProjectNavBar(self)
		# Hide bunch'a buttons
		self.projectBar.projectChanged(None)
		self.projectBar.toggleAdminBar(False)

	def parent(self):
		return self._parent

	def _afterShow(self):
		if self._shown:
			#qshot.RAISE_HELL('Header._afterShow called twice')
			return
		self._shown = True
		##try:
		##	self.noteCountLabel.setup(self.appx)
		##	if _OPTIONS['note_count_thread']:
		##		LOG.debug('Start noteCountThread')
		##		self.noteCountLabel.noteCountThread.start()
		##except Exception as err:
		##	LOG.exception(err)
		self.noteCountLabel.hide()
		self.login_button.setIcon(qicons.qshot.User.QIcon)
		self.toolButton.setIcon(qicons.actions.config_dark.QIcon)

	def setActive(self, state):
		if _DISABLE_HEADER_ON_PAGE_SWITCH:
			LOG.nag(str(state))
			self._active = state
			if not state:
				self.widget.setCursor(Qt.BusyCursor)
				self.widget.setEnabled(False)
				QtCore.QTimer.singleShot(3000, lambda: self.setActive(True))
			else:
				self.widget.setEnabled(True)
				self.widget.setCursor(Qt.ArrowCursor)

	def setupUi(self, parent):
		super(Header, self).setupUi(parent)
		self.noteCountLabel.hide()
		self.restartWarningWidget.hide()

		# Disabled release notes popup. Need to figure out a better way
		self.releaseNotesWidget.hide()

		self.testRunningWIdget.hide()
		self.testStopButton.clicked.connect(
			lambda: self.signal_command.emit('stopRunningTests', {})
		)

		self._setupLoginButton()
		self._addProjectMenu()

		self.toolButton.setText('Tools')
		self.toolButton.setMaximumWidth(80)
		self.toolMenu = self._addToolMenu(self._parent)
		self.toolButton.setMenu(self.toolMenu)

		self._addButtons()
		self._setupWindowDragging()
		if not _STUPID_CSS_CRAP:
			self._setStyleSheet()
		self._setupMenuBar()
		self._addDatabaseInfo()
		self._addGitInfo()

		try:
			self.loginButton.setup(self._parent) # hacky, should use signals
			self.loginButton.userSelectedSignal.connect(lambda x: self.set_note_count())
		except:
			pass
		self.button_open_projectdir.setIcon(qicons.folder_open.getQIcon())
		self.button_open_projectdir.clicked[bool].connect(self.openProjectDir)
		#self._setup_noteCountLabel()
		self.widget.setMaximumHeight(100)
		if not _STUPID_CSS_CRAP:
			def qt5_being_stupid(event):
				self._stupidButtonStyleSheetFix()
				QtGui.QWidget.showEvent(self.widget, event)
			self.widget.showEvent = lambda event: qt5_being_stupid(event)

	if not _STUPID_CSS_CRAP:
		def _stupidButtonStyleSheetFix(self):
			mainHeaderButtons = [self.pageLink_MyTasks, self.pageLink_Note, self.pageLink_Pages]
			if not qsconfig.QPROJECT_HEADER:
				mainHeaderButtons.extend([self.pageLink_Project,
										  self.pageLink_User])

			for butt in mainHeaderButtons:
				butt.setAutoFillBackground(True)
				butt.setStyleSheet("""
	                     QPushButton{
	                          color:rgb(74,74,74);
							  background-color: rgb(245,245,245);
							  border: 0px solid transparent;
	                      }
	                      QPushButton:hover{
	                          color:orange;
	                      }
	                      QPushButton:checked{
	                          color: blue;
	                      }
	                      QPushButton:focus:pressed {
	                           color:orange;
	                      }
					""")

	def _setupMenuBar(self):
		self._mainMenuBarHack = menus.MainMenuBar(self, self.menuBar)
		self.menuWidget.layout().addWidget(self.menuBar)

		self.menuWidget.layout().addWidget(self.menuBar)
		# Very hacky: Add various stuff to the menu - whether we will have a menuBar
		# is still being tested, so won't spend too much time on it at this point

		toolmenu = self._addToolMenu(self.menuBar)
		toolmenu.setTitle('Tools')
		self.menuBar.addMenu(toolmenu)

		debugMenu = misc.DebugMenu(self.menuBar, self.appx)
		debugMenu.signal_debugMenuCommand.connect(self.signal_command)
		self.menuBar.addMenu(debugMenu)

	def makeMinimalGui(self):
		# Junior version, without top header
		# FixMe - buttons to select top pages - projects, users, tasks etc
		self.top_navBar_scrollArea.hide()
		self.widget.setMaximumHeight(30)
		self.nextButton.hide()
		self.previousButton.hide()
		self.horizontalLayout_4.addWidget(self.toolButton)
		self.toolButton.setIcon(qicons.actions.config.QIcon)
		self.releaseNotesWidget.hide()
		self.appx.gui.set_widget_stylesheet('header_toolButton', self.toolButton)

	def openProjectDir(self):
		LOG.debug('')
		fsstuff.open_projectdir(self._parent.project, self.widget)

	"""
	def __set_note_count(self, all_notes=None, new_notes=None):
		import qshot.entities.note.page.note_page_scratch as note_page_scratch
		if all_notes:
			ARGS = all_notes[:], new_notes[:]

		if all_notes is None:
			all_notes, new_notes = note_page_scratch.get_user_note_count()

		count_all, count_new = len(all_notes), len(new_notes)

		if self._note_count != (None, None) \
		   and count_new > self._note_count[1]:
			self.signal_command('showPopupThing', {'message': 'You have received a new note',
						                           'timeout': 6000,
						                           'closable': True})
			if self._parent.currentPage().page_type == 'Note':
				self._parent.currentPage().load()

		self._note_count = count_all, count_new
		self.noteCountLabel.hide()

		if count_new:
			self.noteCountLabel.setText('%i' % count_new)
			self.noteCountLabel.set StyleSheet(qtstyle.STYLESHEET.noteCountLabel)
			self.noteCountLabel.show()

		elif all_notes:
			count_notes = [n for n in all_notes if n['type'] == 'todo']
			if count_notes:
				self.noteCountLabel.setText('%i'%len(count_notes))
				self.noteCountLabel.set StyleSheet(colo)
				self.noteCountLabel.show()
	"""

	def _setupLoginButton(self):
		selectUser = qshot.LoggedInUser.name.lower()
		LOG.nag('Set user to %s' % selectUser)
		self.loginMenu = loginWidget.UserListMenu(self.centralwidget, selectUser)
		self.login_button.setMenu(self.loginMenu)
		self.loginMenu.userSelectedSignal.connect(self._onUserSelected)
		self.login_button.setMenu(self.loginMenu)
		self._onUserSelected(self.loginMenu.user, True)

	def _onUserSelected(self, user, blockSignals=False):
		LOG.debug(unicode(user))
		#self.signal_command.emit('showPopupThing',
		#		                 {'message': 'You have received a new note',
		#		                  'timeout': 6000,
		#		                  'closable': True})
		if user:
			user = qshot.LoggedInUser.set_user(user)
			username = user.shortname.capitalize()

			self.appx.gui.set_widget_stylesheet('loginButton', self.login_button)
			self.login_button.setText(username)
			try:
				self.login_button.setToolTip(('<table>'
				                              u'<tr><td><b>Name:</b>         </td><td>{name}</td></tr>'
					                          u'<tr><td><b>Login:</b>        </td><td>{login}</td></tr>'
					                          u'<tr><td><b>Mail:</b>         </td><td>{email}</td></tr>'
					                          u'<tr><td><b>Gui Name:</b> </td><td>{shortname}</td></tr>'
					                          u'<tr><td><b>Id:</b>           </td><td>{id}</td></tr>'
				                              '</table>').format(**user.__dict__))
			except Exception as err:
				self.login_button.setToolTip(repr(err))

			font = self.login_button.font()
			fontMetrics = QtGui.QFontMetrics(font)
			textWidth = fontMetrics.width(username)
			self.login_button.setMinimumWidth(50+textWidth)

			# ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self._parent.currentPage().page_type in ('Note', 'Task'):
					self._parent.currentPage().reloadGridFromPage()

	def _addButtons(self):
		def button(icon, tip, clicked, objectName='', fixedSize=None, **kwargs):
			assert isinstance(objectName, basestring)
			if not objectName:
				objectName = '%sButton' % tip.replace(' ', '')
			fixedSize = fixedSize or (30, 16)
			return qtw.PushButton(self._parent, kwargs.pop('text', ''), icon,
								  flat=True, fixedSize=fixedSize,
								  toolTip = tip,
								  clicked = clicked,
								  parentLayout = self.horizontalLayout_3,
								  **kwargs)

		lay = self.horizontalLayout_3

		if _OPTIONS['button_help']:
			button(qicons.icons.kukmerke.QIcon, 'Show Help',
				   lambda x: self._parent.setPage('Help', None))

		if qshot._PY3 and not qshot._MAC:
			butt = button(qicons.logos.python.QIcon,
						  ' '.join(sys.version), None, 'py3butt',
						  text = 'Python 3',
						  styleSheet='color:red; font-weight: bold')
			butt.setFixedWidth(100)

		if _OPTIONS['button_qclock']:
			self.qclockButton = button(qicons.launcher.clock.QIcon, 'QClock', None)
			self.qclockButton.clicked.connect(lambda: toggleQclock(self.appx, self.qclockButton))

		if _OPTIONS['button_qlaunch']:
			self.qlaunchButton = button(qicons.qvisten.qvisten_bw.QIcon, 'QLaunch', None)
			self.qlaunchButton.clicked.connect(lambda: toggleQlaunch(self.appx, self.qlaunchButton))


		if _OPTIONS['button_save']:
			button(qicons.actions.save_grey.QIcon, 'Save Preferences',
				   lambda *x: self._parent.saveWindowSettings())

		if _OPTIONS['button_reload']:
			qdebug_widgets.makeReloadButton(self.widget, lay)

		if _OPTIONS['button_tooltip']:
			button(qicons.icons.info_12.QIcon,
				   'Add widget tooltips',
				   lambda: qth.addWidgetToolTips(self.appx.window))

		if _OPTIONS['button_wing']:
			qdebug_widgets.makeWingButton(self.widget, lay)

		if _OPTIONS['button_debugMenu']:
			b = button(qicons.icons.firebug_16.QIcon, 'Debug', None)
			b.setMenu(misc.DebugMenu(self.toolMenu, self.appx))

		if _OPTIONS['button_timing']:
			def printTiming():
				import qshot._timing as qst
				qst.printTiming2016(clear=True)
			button(qicons.qshot.shot_retime.QIcon, 'Timing', printTiming)

		if _OPTIONS['button_logwindow']:
			logButton = button(qicons.icons.log.QIcon, 'Logging', None)
			levelMenu = loggers.logLevelMenu(self.parent())
			logButton.setMenu(levelMenu)

		if _OPTIONS['button_restart']:
			# egg, will this mapped to correct app on restart?
			button(qicons.actions.undo_grey_16.getQIcon(), 'Restart',
					lambda *x: self.appx.restart(exit=True))

		if _OPTIONS['button_duplicate']:
			button(qicons.actions.duplicate_window.getQIcon(), 'Start new Qshot',
					lambda *x: self.appx.restart(exit=False))

		lay.addWidget(self.login_button)
		lay.addWidget(self.toolButton)

	def _addDatabaseInfo(self):
		LOG.nag('')
		warnings = []
		path = __file__.replace('\\','/')
		dev_version = ''
		if qshot.deploy_config and qshot.deploy_config.QSHOT3_MASTER not in path:
			dev_version = os.path.split(os.path.dirname(os.path.dirname(qshot.__file__)))[-1]
			warnings.append(dev_version)
		if QT_VERSION != 'PyQt4':
			warnings.append(QT_VERSION)
		if qshot.database_config().test_db:
			warnings.append('Test DB')
		elif qshot.database_config().sqlite:
			warnings.append('SQLITE')

		if qshot.database_config().test_db:
			self.test_db_warning.setStyleSheet(
				'color:red; font-size:20; '
				'font-weight:bold; text-align:right'
			)
			self.test_db_warning.setText(' - '.join(warnings))
		#else:
		#	self.test_db_warning.setText('database: %s' % qshot.database_config().hostname)

		if dev_version or qshot.database_config().test_db:
			self.test_db_warning.setToolTip(path+'\n'+qshot.get_environment()['text'])

	def _addGitInfo(self):
		def setLabel():
			text = self._gitProcess.readAllStandardOutput().data().decode().strip()
			if text and text!='master':
				if text=='develop':
					text = 'dev'
				lineBreak = '\n' if self.test_db_warning.text() else ''
				text =  'Qshot %s version%s%s' % (text, lineBreak, self.test_db_warning.text())
				self.test_db_warning.setText(text)

		#git branch --show-current
		p = self._gitProcess = QtCore.QProcess()
		p.readyReadStandardOutput.connect(setLabel)
		gitdir = (qshot.PACKAGE_ROOT if Path(qshot.PACKAGE_ROOT, '.git').exists()
				  else _qshot_bootstrap.deploy_config.ROOT)
		command = 'git -C "%s" branch --show-current' % gitdir
		p.start(command)

	def _addProjectMenu(self):
		self.projectMenu = projectmenu.ProjectMenu(self.projectButton,
				                                   self.projectButton)
		self.projectButton.setMenu(self.projectMenu)
		# dont think this stylesheet works, or it's being set elsewhere as well
		self.appx.gui.set_widget_stylesheet('header_projectButton', self.projectButton)

	def _addToolMenu(self, parent):
		menu = misc.ConfigMenu(parent, self.appx)
		menu.signal_command.connect(self.signal_command)
		menu.signal_restore_defaults.connect(self.appx.preferences2018.clear_preferences)
		menu.signal_save_settings.connect(self._parent.config_global.save)

		menu.show_about_qshot.connect(
			lambda: misc.show_about_qshot(self._parent))
		return menu

	def _setupWindowDragging(self, noChrome=False):
		"""
		Glue mouseEvent methods to the top navbar, to allow dragging it in order
		to move the whole window.

		This is kind'a broken...
		"""
		def _mousePressEvent(widget, event):
			if event.button() == Qt.LeftButton:
				if self._parent.isMaximized():
					event.ignore()
					return
				widget.moving = True
				widget.offset = event.pos()

		def _mouseMoveEvent(widget, event, parentWindow):
			if widget.moving:
				offset = widget.offset
				if not noChrome: ## blahhhrgggj
					offset = QtCore.QPoint(offset.x()+10,offset.y()+30)
				parentWindow.move(event.globalPos()-offset)

		bar = self.top_navBar_scrollAreaWidgetContents
		bar.moving = False

		def toggleMaximize(window, restorePosition=True):
			if window.isMaximized():
				window.showNormal()
			else:
				window.showMaximized()

		bar.mouseDoubleClickEvent = \
			lambda *x: toggleMaximize(self._parent, restorePosition=True)
		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mouseMoveEvent = lambda event: _mouseMoveEvent(bar, event, self._parent)

	if not _STUPID_CSS_CRAP:
		def _setStyleSheet(self):
			LOG.nag('')
			headerStyle = qtstyle.STYLESHEET.headerStyle
			self.top_navBar_scrollArea.setStyleSheet(headerStyle('header')) # qtstyle
			self.subTopBar.setStyleSheet(headerStyle('header_subBar')) # qtstyle

			for k, widget in self.__dict__.items():
				if isinstance(widget, QtGui.QPushButton)\
				   and widget.whatsThis() == 'top':
					widget.setStyleSheet(headerStyle('header_buttons'))  # qtstyle
			self.subTopBar_scrollArea.setStyleSheet(headerStyle('subheader_buttons'))  # qtstyle

			# This makes ToolButton menu dark when torn off:
			self.top_navBar_scrollAreaWidgetContents\
				.setStyleSheet('QMenu{{background-color:rgb({},{},{})}}'\
					           .format(*qtstyle.Colors.window))


	def _updateProjectButton(self, project, icon=None, showCow=True, setIcon=True):
		if project:
			self.projectMenu.setProject(project, blockSignals=True)
		if not setIcon:
			return

		if project:
			LOG.nag(project['code'])
			if project['code'] in ('qshot_test_project', 'momme'):
				if not hasattr(self, 'movieLabel'):
					self.movieLabel = QTextMovieLabel(
						'', qshot.STORAGE + '/placeholders/jelly-cow.gif', 64, 64
					)
					self.verticalLayout_4.insertWidget(0, self.movieLabel)
				self.movieLabel.show()
				self.logoButton.hide()
				if showCow:
					self.projectMenu.setProject(project, blockSignals=True)
					return
			else:
				if hasattr(self, 'movieLabel'):
					self.movieLabel.hide()
					self.logoButton.show()

		if not icon:
			import qshot.api.project as api_project

			icon = api_project.get_project_logo(project['code'])
		if icon:
			if isinstance(icon, qicons.Icon):
				icon = icon.QIcon
			self.logoButton.setIcon(icon)
			self.logoButton.setIconSize(QtCore.QSize(60, 50))
		else:
			self.logoButton.setIcon(qicons.qvisten.qvisten_logo_black.getQIcon())



# FixMe: SHow admin or project menu depending on whats clicked
"""
class _AdminMenu(QtGui.QMenu):
	def __init__(self, parent, header):
		super(_AdminMenu, self).__init__(parent)
		self.setTearOffEnabled(True)

		self._header = header

		from qshot.apps.qproject import SIMPLE_PAGES_CONFIG
		for entry in SIMPLE_PAGES_CONFIG:
			if not entry:
				self.addSeparator()
			else:
				qth.makeAction(
			        self, '    ' + entry['name'],
			        lambda x, typ=entry['entity_type']:  self._setPageHack(typ, None),
			        entry['icon'].QIcon
			    )
		self.addSeparator()

	def _setPageHack(self, pageType, project, newStyleCustomPage2017=False):
		from  qshot.gui import main_pages
		if pageType not in main_pages.PageManager.pages['standalone_pages'] \
		   and project and project['code'] not in ('qvisten_assets', 'all_versions'):
			qshot.RAISE_HELL('Not a standalone page')
			return

		# Yeah, I know. Use signals for this
		self._header._parent.setPage(pageType, project,
		                             newStyleCustomPage2017=newStyleCustomPage2017, caller='PagesMenu')
		self._header.pageLink_Pages.setChecked(True)
"""

class ProjectNavBarWidget(QtGui.QFrame):
	pass


class ProjectNavBar(object):
	"""
	HACK! The navbar contents are built along with Header,
	but we're gradually moving functionality to this class.
	This will eventually become a QWidget
	"""

	class _ProjectMenuHackbang(projectmenu.ProjectMenu):
		headerProjectMenuChanged = QtCore.pyqtSignal(object, str)
		def _projectSelected(self, project, icon):
			self.headerProjectMenuChanged.emit(project, self.ENTITY_TYPE)

		headerProjectMenuChanged = QtCore.pyqtSignal(object, str)
		def _projectSelected(self, project, icon):
			self.headerProjectMenuChanged.emit(project, self.ENTITY_TYPE)

	def __init__(self,
				 header # type: qshot.gui.header.Header
				 ):
		self._header = header
		self._mainWindow = header._parent # type: qshot.gui.main.QshotWindow

		self._mainHeaderButtons = {
			'Task': self._header.pageLink_MyTasks,
			'Note': self._header.pageLink_Note,
			'pages': self._header.pageLink_Pages,
		}
		if qsconfig.QPROJECT_HEADER:
			self._mainHeaderButtons['admin'] = self._header.adminButton
		else:
			self._mainHeaderButtons['Project'] = self._header.pageLink_Project
			self._mainHeaderButtons['User'] = self._header.pageLink_User

		self._entityButtons   = {}
		self._qprojectButtons = {}

		for k, widget in self._header.__dict__.items():
			if k.startswith('pageLink_'):
				pageType = k.split('_')[-1]
				if qsconfig.QPROJECT_HEADER and pageType in qproject.ENTITY_TYPES:
					self._qprojectButtons[pageType] = widget
				else:
					self._entityButtons[pageType] = widget

				widget.clicked[bool].connect(
					lambda x, t=pageType: self._mainWindow.setPage(t)
				)
				widget.contextMenuEvent = (
					lambda event, et=pageType, b=widget:
					self.contextMenuEvent(et, event, widget)
				)

		if hasattr(self._header, 'adminButton'):
			self._header.adminButton.clicked.connect(
				lambda: self._mainWindow.showAdmin()
			)

		self._setupProjectMenu()
		self._setupPageButtonMenu()

##		def qt5_being_stupid(event):
##			self._stupidStyleSheetFix()
##			QtGui.QWidget.showEvent(self._header.widget, event)
##		self._header.widget.showEvent = lambda event: qt5_being_stupid(event)


	def _setupProjectMenu(self):
		self._projectMenu = self._ProjectMenuHackbang(self._header.subTopBar, None)
		self._projectMenu.headerProjectMenuChanged.connect(self.switchSHIT)

	#def _setupAdminMenu(self):
	#	for w in (self._header.adminButton, self._header.subTopBar_qproject):
	#		menu = _AdminMenu(w, None)

	def _setupPageButtonMenu(self):
		menu = custom_pages.CustomPagesMenu(
			self._header.pageLink_Pages,
			self._header
		)
		self._header.pageLink_Pages.setMenu(menu)
		self._header.pageLink_Pages.setMinimumWidth(63)
		self._header.pageButtonMenu = menu

		if qsconfig.QPROJECT_HEADER:
			menu = custom_pages.QProjectPagesMenu(
				self._header.pageLink_qprojectPagesMore,
				self._header,
				'more'
			)
			self._header.pageLink_qprojectPagesMore.setMenu(menu)

			menu = custom_pages.QProjectPagesMenu(
				self._header.pageLink_qprojectServicePages,
				self._header,
				'services'
			)
			self._header.pageLink_qprojectServicePages.setMenu(menu)

	def switchSHIT(self, project, page_type):
		self._mainWindow.setPage(page_type, project)

	def projectChanged(self, project):
		projectname = (project['code'] if project else None)
		LOG.nag('projectChanged %s' % projectname)
		hideTabs = [
			'Home', 'Task', 'Scene', 'Cutlist', 'Playlist',
			'Cut', 'Take', 'Movie', 'Slate', 'Element'
		]

		hasMovie = (
			'2020_for_our_air 2020_partnertrailer accellerator aukrustdoku'
			' aukrust_preshow elias hakkebakke kardemommeby'
			' kardemomme_pitch knerten4 knerten5 knutsen knutsen2 kutoppen kutoppen2'
			' odd olsenbanden_2016 pode reven sabeltann solan2 solan3 traktorbanen').split(' ')
		if projectname not in hasMovie:
			hideTabs.append('Movie')

		hideOverride = []

		if projectname in ('kardemommeby',): # dbconfig
			hideOverride.append('Slate')

		if qshot._ELEMENTS:
			hideOverride.append('Element')

		if projectname in qsconfig.projects.has_takes: # dbconfig
			LOG.nag('Show Take tab')
			hideOverride.append('Take')

		hideOverride.append('Playlist')
		#if projectname in qsconfig.projects.has_cutlists:
		#	LOG.nag('Show Cutlist tabs')
		#	hideOverride.append('Cutlist')

		for k, widget in self._header.__dict__.items():
			if k.startswith('pageLink'):
				name = k.split('_')[-1]
				if name in hideTabs and name not in hideOverride:
					widget.hide()
				if name in hideOverride:
					widget.show()

		self._header.pageLinkSep_Movie.show()
		self._header.pageLinkSep_Playlist.hide()
		self._header.pageLink_Playlist.setText('Playlists')
		self._header.pageLink_Playlist.setMinimumSize(QtCore.QSize(55, 0))
		self._header.pageLink_Playlist.setMaximumSize(QtCore.QSize(55, 24))

		# Just hide back/forwards buttons by removing the icon. We'll still
		# have them in the gui to maintain the spacing
		self._header.previousButton.setIcon(qicons.Icon('boom').QIcon)
		self._header.nextButton.setIcon(qicons.Icon('boom').QIcon)
		LOG.nag('Show/hide Project navbar buttons %s %s' % (hideTabs, hideOverride))

	def contextMenuEvent(self, entity_type, event, button):
		if _STUPID_CSS_CRAP:
			self._stupidStyleSheetFix()
		self._projectMenu.ENTITY_TYPE = entity_type
		self._projectMenu.exec_(event.globalPos())

	def setCheckedLink(self, pageType, blockSignals=True):
		name = 'pageLink_'+str(pageType)
		for k, v in self._header.__dict__.items():
			if k.startswith('pageLink_') and isinstance(v, QtGui.QPushButton):
				button = getattr(self._header, name, None)
				if button:
					v.blockSignals(blockSignals)
					v.setChecked(k==name)
					v.blockSignals(False)

	def toggleAdminBar(self, show=False):
		if show and not qsconfig.QPROJECT_HEADER:
			self.toggleAdminBar(False)
			return
		ui = self._header

		if not hasattr(self._header, 'adminButton'):
			ui.subTopBar_qproject.setVisible(False)
			return

		ui.adminButton.setChecked(show)
		ui.adminButton.setVisible(qsconfig.QPROJECT_HEADER)
		ui.subTopBar_qproject.setVisible(show)
		if show:
			ui.widget.setFixedHeight(129)
		else:
			self._mainWindow.setUpdatesEnabled(False)
			ui.widget.setFixedHeight(100)
			self._mainWindow.setUpdatesEnabled(True)

	if _STUPID_CSS_CRAP:
		def _stupidStyleSheetFix(self):
			import qshot.gui.header as hore
			reload(hore)
			hore.FucCSS(self)

def FucCSS(self):
	reload(qtstyle.STYLESHEET)
	headerStyle = qtstyle.STYLESHEET.headerStyle

	##for butt in self._mainHeaderButtons.values():
	##	print(butt.objectName())
	##	butt.setAutoFillBackground(True)
	##	butt.setStyleSheet(headerStyle('topButton'))

	for butt in self._entityButtons.values():
		butt.setAutoFillBackground(True)
		butt.setStyleSheet(headerStyle('entityTypeButton'))

	for butt in self._qprojectButtons.values():
		butt.setAutoFillBackground(True)
		butt.setStyleSheet(headerStyle('entityTypeButton'))

	#self.top_navBar_scrollAreaWidgetContents.setStyleSheet('QMenu{background-color:rgb(50,50,50)}')

	#self._header.menuBar.setStyleSheet(headerStyle('header'))
	self._header.top_navBar_scrollArea.setStyleSheet(headerStyle('driteFaen'))
##		self._header.top_navBar_scrollAreaWidgetContents.setStyleSheet(headerStyle('header'))
##		self._header.subTopBar.setStyleSheet(headerStyle('entityBar'))
##		self._header.subTopBar.setAutoFillBackground(True)
##
####		if hasattr(self._header, 'subTopBar_qproject'):
####			for w in (
####				self._header.subTopBar_qproject,
####				self._header.subTopBar_qproject_scrollArea,
####				self._header.subTopBar_qproject_widgetContents
####				):
####				w.setAutoFillBackground(True)
####				w.setStyleSheet(headerStyle('adminBar'))
####			self._header.subTopBar_qproject_widgetContents.setStyleSheet('background-color: green')
##
##
##
##		self._header.subTopBar_qproject.setStyleSheet('background-color: green')
##		self._header.subTopBar_qproject.setAutoFillBackground(True)
##
##		# This makes ToolButton menu dark when torn off:
##		self._header.top_navBar_scrollAreaWidgetContents\
##			.setStyleSheet('QMenu{{background-color:rgb({},{},{})}}'\
##				           .format(*qtstyle.Colors.window))



class StatusBarContents(object):
	def __init__(self, daddy, statusbar):
		self.daddy = daddy
		self.statusbar = statusbar
		self.build()

	def build(self):
		class MoveWindowMenu(QtGui.QMenu):
			def __init__(self, parent, window):
				super(MoveWindowMenu, self).__init__(parent)
				self._window = window
				qth.makeAction(self, 'Copy Status Text', self.copyText)
				qth.makeAction(self, 'Move window', self.moveWindow)

			def copyText(self, *x):
				text = self.parent().text()
				if '/' in text:
					tokens = text.split('/')
					tokens2 = tokens[1].split(' ')
					text = tokens[0] + ' ' + ' '.join(tokens2[1:])
				clipboard = QtGui.QApplication.clipboard()
				clipboard.setText(text)

			def moveWindow(self, *x):
				"""Header kept being forced outside the screen on Sylvia's tiny computer, so did this"""
				self._window.move(50,50)
				self._window.resize(666,666)

		self.infoLabel = qshot.qt.widgets.LabelWithMenu(self.daddy)
		self.infoLabel.infoLabelMenu = MoveWindowMenu(self.infoLabel, self.daddy)
		self.infoLabel.setMenu(self.infoLabel.infoLabelMenu)

		self.infoLabel.setMinimumWidth(70)
		self.infoLabel.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.infoLabel.setAlignment(Qt.AlignRight)

		self.statusbar.addPermanentWidget(self.infoLabel)
		self.statusbar.setSizeGripEnabled(False)
		self.statusbar.setStyleSheet('border: 0px')

	@qshot.catch_errors
	def setStatusbarInfo(self, page=None, selectedRowsData=None, clear=False, caller=None):
		if clear:
			text = ''
		elif page:
			text = info.StatusBarInfo(page.page_type, page.ENTITY_LIST2, page._pageSelectedEntities())
			text = text.text()
		self.infoLabel.setText(text+'  ')


class NoteCountLabel(qshot.qt.widgets.LabelWithMenu):
	def setup(self, APPX):
		self.appx = qshot.core.connect_to_app2(self, APPX, 'NoteCountLabel')
		self._noteCount = None,None
		sleep_seconds = 30
		self.noteCountThread = NoteCountThread(self, sleep_seconds)
		self.noteCountThread.got_count.connect(self.setCount)

		self.menu = QtGui.QMenu(self)
		qth.makeAction(self.menu, 'Refresh', self.refresh)
		self.setMenu(self.menu)

	def refresh(self):
		all_notes, new_notes = scratch.get_user_note_count()
		self.setCount(all_notes, new_notes)

	def setCount(self, all_notes, new_notes):
		if all_notes:
			ARGS = all_notes[:], new_notes[:]

		count_all, count_new = len(all_notes), len(new_notes)
		self._noteCount = count_all, count_new
		if not count_all and not count_new:
			self.hide()
			return

		if self._noteCount != (None, None) \
		   and count_new > self._noteCount[1]:
			self.mainWindow.show_info_popup('You have received a new note', 10000)
			currentPage = self.mainWindow.currentPage()
			if currentPage.page_type == 'Note':
				currentPage.load()

		if count_new:
##			self.setPixmap(qicons.qshot.note_yellow_10.getQPixmap())
			self.setText('%i' % count_new)
			self.setStyleSheet("""border-radius: 5px;
			                      background: red;
			                      border: 1px solid rgb(88,88,88,222);
			                      color: white;
			                      font-weight: bold;
			                      font-size: 11px;
			                      margin-left: 4px;
			                      margin-bottom: 9px;
			                      padding: 2px""")
			self.show()

		elif all_notes:
			count_notes = [n for n in all_notes if n['type'] == 'todo']
			if count_notes:
				self.setText('%i'%len(count_notes))
				self.setStyleSheet("""border-radius: 5px;
			                          background: grey;
				                      border: 1px solid rgb(88,88,88,222);
				                      color: white;
				                      font-size: 10px;
				                      margin-left: 4px;
				                      margin-bottom: 9px;
				                      padding: 2px""")
				self.show()

	def markAsRead(self):
		# Called from, note_toolbar (hacky)
		import qshot.entities.note.page.note_page_scratch as note_page_scratch
		all_notes, new_notes = note_page_scratch.get_user_note_count(mark_as_read=True)
		self.set_note_count(all_notes, new_notes)


class NoteCountThread(QtCore.QThread):
	got_count = QtCore.pyqtSignal(list, list)
	def __init__(self, parent, sleep_seconds):
		super(NoteCountThread, self).__init__(parent)
		self.sleep_seconds = sleep_seconds

	def run(self):
		if qshot.database_config().sqlite:
			return
		# Do not execute queries here, just tell the main thread to do stuff?
		while 1:
			import qshot.entities.note.page.note_page_scratch as note_page_scratch
			all_notes, new_notes = \
				note_page_scratch.get_user_note_count()
			#print 'got it', len(all_notes), len(new_notes)
			self.got_count.emit(all_notes, new_notes)
			time.sleep(self.sleep_seconds)


class QTextMovieLabel(QtGui.QLabel):
	def __init__(self, text, fileName, w, h):
		QtGui.QLabel.__init__(self)
		m = QtGui.QMovie(fileName)
		m.setScaledSize(QtCore.QSize(w,h))
		m.start()
		self.setMovie(m)

	def setMovie(self, movie):
		QtGui.QLabel.setMovie(self, movie)
		s=movie.currentImage().size()
		self._movieWidth = s.width()
		self._movieHeight = s.height()

	def paintEvent(self, evt):
		QtGui.QLabel.paintEvent(self, evt)
		p = QtGui.QPainter(self)
		p.setFont(self.font())
		x = self._movieWidth + 6
		y = (self.height() + p.fontMetrics().xHeight()) // 2
		##p.drawText(x, y, self._text)
		p.end()

	def sizeHint(self):
		return QtCore.QSize(self._movieWidth + 6, self._movieHeight)

def _setupRestartWarning(window):
	"""
	Check the name of a file named version_{version-number} in the Qshot root folder. When
	a new version of Qshot id deployed and the name is changed, we'll show an
	update warning in the gui header. We don't use the actual Qshot version
	number, since we may not need the users to restart after some tiny update
	was deployed."""
	# Vary the time between each check. This is so that when we deploy to everyone,
	# they won't all restart Qshot at the same time - in case there's an error
	import random
	SLEEP = random.randint(60, 600)

	class VersionCheckThread(QtCore.QThread):
		showUpdateWarning = QtCore.Signal()
		def __init__(self, parent):
			super(VersionCheckThread, self).__init__(parent)
			self.version = self.getVersion()

		def getVersion(self):
			import qshot.core
			files = Path(qshot.PACKAGE_ROOT).files('version_*')
			if files:
				return files[0].name

		def run(self):
			while 1:
				version = self.getVersion()
				if version != self.version:
					self.showUpdateWarning.emit()
					break
				time.sleep(SLEEP)
	# --------------------------------------------------------------------------
	def showUpdateMessage():
		if hasattr(window, 'RESTARTWARNING_SHOWN'):
			return
		window.RESTARTWARNING_SHOWN = True

		gui = window.gui
		gui.restartWarningWidget.show()
		gui.restartButton_2.clicked.connect(lambda *x: window.restart())
		gui.restartDismissButton_2.clicked.connect(lambda *x: gui.restartWarningWidget.hide())

		QtGui.QMessageBox.warning(window, 'Restart',
				                  'Qshot has been updated. Please restart as soon as possible.',
				                  QtGui.QMessageBox.Ok)
		# -----------------------------------------------------
	window._checkVersionThread = VersionCheckThread(window)
	window._checkVersionThread.showUpdateWarning.connect(showUpdateMessage)
	window._checkVersionThread.start()


def toggleQclock(qshot_app, button):
	if not getattr(qshot_app.window, 'qclock', None):
		from qshot.apps.qclock import app as qclockapp
		qclock_app, window = qclockapp.show_qclock_window(
			parent=qshot_app.window,
			user=None,
			date=None,
			week=None,
			filters=None,
			splashscreen=False,
			attach_errorlogger=False,
			report_exceptions=False,
			exec_=False,
			show=False)

		# Ugly initial positioning hack (doesn't really work)
		#pos = button.pos()
		#pos2 = QtCore.QPoint(pos.x() - (window.width() // 2) + 13,
		#					 pos.y() + 20)
		#window.move(pos2)
		qshot_app.window.qclock = window
		def close(slf):
			slf.hide()
		window.close = close
	else:
		window = qshot_app.window.qclock

	if window.isVisible():
		window.hide()
	else:
		window.show()



def toggleQlaunch(app, button):
	pos = button.pos()
	if not hasattr(app.window, 'qlaunch'):
		try:
			from qlaunch import launcher
		except ImportError:
			import sys
			sys.path.append(r'S:\pipeline\qscripts\qlaunch\qlaunch-master')
			from qlaunch import launcher

		launcher.QSETTINGS_ID = ('qlaunch', 'qlaunch-qshot')

		lunch = launcher.QLaunch(button, app.window.projectname)
		lunch.gui.setAnchor(lunch.gui.Anchor.TopCenter)
		lunch.gui.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
		lunch.gui.setStyleSheet("background-color:rgb(45,45,45)")
		lunch.gui.gui.b_close.hide()
		lunch.gui.gui.b_tearoff.hide()

		# Ugly initial positioning hack (doesn't really work)
		pos2 = QtCore.QPoint(pos.x() - (launcher.POPUP_MAXIMUM_WINDOW_WIDTH // 2) + 13,
							 pos.y() + 20)
		lunch.gui.move(pos2)
		app.window.qlaunch = lunch
	else:
		lunch = app.window.qlaunch

	if lunch.gui.isVisible():
		lunch.gui.hide()
	else:
		QtGui.QApplication.processEvents()
		lunch.gui.show()
		pos2 = QtCore.QPoint(pos.x() - (lunch.gui.width() // 2) + 13, pos.y() + 30)
		pos3 = app.window.mapToGlobal(pos2)
		lunch.gui.move(pos3)
	return lunch