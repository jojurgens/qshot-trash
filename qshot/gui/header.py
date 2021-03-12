import os, sys, time

import qshot
from qshot import Path
from  qshot import constants as c
import qshot.loggers2 as loggers
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.widgets
import qshot.gui.widgets.loginWidget as loginWidget
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.qt.style.stylesheet.dark as dark_colors
import qshot.qt.style.stylesheet.dark_stylesheet as dark_stylesheet
import qshot.config as qsconfig
import qshot.config.dbconfig as dbconfig
import qshot.icons2 as qicons
import qshot.qt.qtwidgets as qtw
import qshot.lib.debug
import qshot.commands as qscommands
import qshot.actions as actions
import qshot.gui.misc as misc
import qshot.gui.info as info
import qshot.gui.custom_pages as custom_pages
import qshot.core
import qshot.ui.qshot_header2_ui as qshot_ui # use qshot_header_ui for no menuBar
import menus

LOG = loggers.getLogger(__name__)
SHOW_MENUBAR = False

_extra_debug_buttons = qshot.USERNAME in ('jo', 'jo.jurgens') or 'dev' in __file__
_OPTIONS = {
    'button_duplicate':  _extra_debug_buttons,
    'button_logwindow':  _extra_debug_buttons,
    'button_tooltip':    _extra_debug_buttons,
    'button_reload':     _extra_debug_buttons,
    'button_restart':    _extra_debug_buttons,
    'button_save':       _extra_debug_buttons,
    'button_wing':       _extra_debug_buttons,
    'button_debug':      _extra_debug_buttons,
    'show_db_warning':   _extra_debug_buttons,
    'note_count_thread': False
}


class Header(QtCore.QObject, qshot_ui.Ui_MainWindow):
	signal_command = QtCore.Signal(str, object)
	appCommand = QtCore.pyqtSignal(str, dict)
	"""A signal that is passed all the way up to the App and executed there"""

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

	def parent(self):
		return self._parent

	def _afterShow(self):
		if self._shown:
			#qshot.RAISE_HELL('Header._afterShow called twice')
			return
		self._shown = True

		#if qshot.DEBUGMODE:
		#	self.noteCountLabel.setup(self.appx)
		#	LOG.debug('Start noteCountThread')
		#	self.noteCountLabel.noteCountThread.start()
		self.noteCountLabel.hide()
		self.login_button.setIcon(qicons.qshot.User.QIcon)
		self.toolButton.setIcon(qicons.actions.config_dark.QIcon)

	def setActive(self, state):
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
		LOG.nag('')
		super(Header, self).setupUi(parent)

		self._setup_login_button()
		self._add_projectMenu()

		self.toolButton.setText('Tools')
		self.toolButton.setMaximumWidth(80)
		self.toolMenu = self._addToolMenu()
		self.toolButton.setMenu(self.toolMenu)

		self._addButtons()
		self._setupWindowDragging()
		self._setStyleSheet()

		self._mainMenuBarHack = menus.MainMenuBar(self, self.menuBar)
		self.menuWidget.layout().addWidget(self.menuBar)

		if 1:#SHOW_MENUBAR:
			self.menuWidget.layout().addWidget(self.menuBar)
			# Very hacky: Add various stuff to the menu - whether we will have a menuBar
			# is still being tested, so won't spend too much time on it at this point
			self._menuBar_toolmenu = self.toolMenu#self._addToolMenu()
			self._menuBar_toolmenu.setTitle('Tools')
 			self.menuBar.addMenu(self._menuBar_toolmenu)

			m = QtGui.QMenu(self.menuBar);
			m.setTitle('Help');
			self.menuBar.addMenu(m)

			#self._menuBar_toolmenu.debugMenu.setStyleSheet('background-color:rgb(245,245,245);color:rgb(40,40,40)')
			if not qshot._GUI_STYLE=='light':
				self.menuBar.setStyleSheet("""
QMenuBar {
    background-color: rgb(245,245,245);
	color: rgb(60,60,60);
}

QMenuBar::item {
    spacing: 3px; /* spacing between menu bar items */
    padding: 1px 4px;
    background: transparent;
    /*border-radius: 4px;*/
}

QMenuBar::item:selected { /* when selected using mouse or keyboard */
    background: rgb(215,215,215);
}
QMenuBar::item:pressed {
    background: rgb(215,215,215);
}
QMenu {
	color: rgb(60,60,60);
    background-color: white;
    margin: 2px; /* some spacing around the menu */
}

QMenu::item {
    padding: 2px 25px 2px 20px;
    border: 1px solid transparent; /* reserve space for selection border */
}

QMenu::item:selected {
    border-color: darkblue;
    background: rgba(100, 100, 100, 150);
}

QMenu::icon:checked { /* appearance of a 'checked' icon */
    background: gray;
    border: 1px inset gray;
    position: absolute;
    top: 1px;
    right: 1px;
    bottom: 1px;
    left: 1px;
}

QMenu::separator {
    height: 2px;
    background: lightblue;
    margin-left: 10px;
    margin-right: 5px;
}

QMenu::indicator {
    width: 13px;
    height: 13px;
}
""")
		if _OPTIONS['show_db_warning']:
			self._add_test_db_warning()

		try:
			self.loginButton.setup(self._parent) # hacky, should use signals
			self.loginButton.signal_userSelected.connect(lambda x: self.set_note_count())
		except:
			pass
		self.top_navBar_scrollAreaWidgetContents.setStyleSheet('QMenu{background-color:rgb(50,50,50)}')
		self.button_open_projectdir.setIcon(qicons.folder_open.getQIcon())
		self.button_open_projectdir.clicked[bool].connect(self._open_projectdir)

		#self._setup_noteCountLabel()

		# if the ui file contains the url and link buttons, hide them
		for name in ('url_frame', 'url', 'pushButton_3', 'pushButton_4', 'pushButton_5'):
			if hasattr(self, name):
				getattr(self, name).hide()

		# junior version, no top header - not currently in use
		##if self._parent.config_global.junior or qshot.EXECUTABLE in ('hiero','puke','rv'):
		##	self.top_navBar_scrollArea.hide()
		##	self.widget.setMaximumHeight(30)
		##	self.nextButton.hide()
		##	self.previousButton.hide()
		##	self.linkButton.hide()
		##	self.horizontalLayout_4.addWidget(self.toolButton)
		##	self.toolButton.setIcon(qicons.actions.config.QIcon)
		##	self.appx.gui.set_widget_stylesheet('header_toolButton', self.toolButton)

	def _open_projectdir(self):
		qscommands.open_projectdir(self._parent.project, self.widget)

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
			self.noteCountLabel.setStyleSheet(dark_stylesheet.noteCountLabel)
			self.noteCountLabel.show()

		elif all_notes:
			count_notes = [n for n in all_notes if n['type'] == 'todo']
			if count_notes:
				self.noteCountLabel.setText('%i'%len(count_notes))
				self.noteCountLabel.setStyleSheet(colo)
				self.noteCountLabel.show()

	def _setup_login_button(self):
		selectUser = qshot.LoggedInUser.name.lower()
		LOG.nag('Set user to %s' % selectUser)
		self.loginMenu = loginWidget.UserListMenu(self.centralwidget, selectUser)
		self.login_button.setMenu(self.loginMenu)
		self.loginMenu.signal_userSelected.connect(self._on_user_selected)
		self.login_button.setMenu(self.loginMenu)
		self._on_user_selected(self.loginMenu.user, True)

	def _on_user_selected(self, user, blockSignals=False):
		LOG.debug('')
		self.signal_command.emit('showPopupThing',
				                 {'message': 'You have received a new note',
				                  'timeout': 6000,
				                  'closable': True})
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
		LOG.nag('')
		def button(icon, tip, clicked, fixedSize=None):
			fixedSize = fixedSize or (30, 16)
			return Button(self._parent, '', icon,
						  flat=True, fixedSize=fixedSize,
						  toolTip = tip,
						  clicked = clicked,
						  parentLayout = lay)
		lay = self.horizontalLayout_3
		Button = qtw.PushButton

		helpButton = button(qicons.icons.kukmerke.QIcon, 'Show Help',
				            lambda x: self._parent.setPage('Help', None))

		if _OPTIONS['button_save']:
			saveButton = button(qicons.actions.save_grey.QIcon, 'Save Preferences',
						        lambda *x: self._parent.settingsWrite())

		if _OPTIONS['button_reload']:
			reloadButtn = qshot.lib.debug.build_debug_button('reload', self.widget, lay)

		if _OPTIONS['button_tooltip']:
			tooltipButton = button(qicons.icons.info_12.QIcon,
			                       'Add widget tooltips',
			                       lambda: qth.addWidgetToolTips(self.appx.window))
			lay.addWidget(reloadButtn)

		if _OPTIONS['button_wing']:
			reloadButtn = qshot.lib.debug.build_debug_button('wing', self.widget, lay)

		if _OPTIONS['button_debug']:
			debugButton = button(qicons.icons.firebug_16.QIcon, 'Debug', None)
			debugButton.setMenu(misc.DebugMenu(self.toolMenu, self.appx))

			def printTiming():
				import qshot._timing as qst
				qst.printTiming2016(clear=True)

			timingButton = button(qicons.qshot.shot_retime.QIcon, 'Timing', printTiming)
			debugButton.setMenu(misc.DebugMenu(self.toolMenu, self.appx))

		if _OPTIONS['button_logwindow']:
			logButton = button(qicons.icons.log.QIcon, 'Logging!', None)
			levelMenu = loggers.logLevelMenu(self.parent())
			logButton.setMenu(levelMenu)

		if _OPTIONS['button_restart']:
			restartButtn = setup_restart_button(self.parent(), self.appx)
			lay.addWidget(restartButtn)

		if _OPTIONS['button_duplicate']:
			newButtn = setup_new_qshot_button(self.parent(), self.appx)
			lay.addWidget(newButtn)

		self.bugButton = button(qicons.icons.bug.getQIcon(), 'Report Bug',
				                lambda *x: misc.report_bug(self._parent, self._parent),
				                (30, 36))
		self.bugButton.hide()

		lay.addWidget(self.login_button)

		##import _gui_deprecated
		##_gui_deprecated.setupLinkMenuButtons(self, lay)
		lay.addWidget(self.toolButton)

	def _add_test_db_warning(self):
		LOG.nag('')
		warnings = []

		path = __file__.replace('\\','/')
		dev_version = ''
		if qshot.deploy_config and qshot.deploy_config.QSHOT3_MASTER not in path:
			dev_version = os.path.split(os.path.dirname(os.path.dirname(qshot.__file__)))[-1]
			warnings.append(dev_version)
		if qshot.QT_VERSION != 'PyQt4':
			warnings.append(qshot.QT_VERSION)
		if qshot.database_config.test_db:
			warnings.append('Test DB')
		elif qshot.database_config.sqlite:
			warnings.append('SQLITE')

		if qshot.database_config.test_db:
			self.test_db_warning.setStyleSheet('color:red; font-size:20; '
						                      'font-weight:bold; text-align:right')
			self.test_db_warning.setText(' - '.join(warnings))
		#elif dev_version:
		#	self.test_db_warning.setStyleSheet('color:grey; font-size:18;font-weight:bold')
		#	self.test_db_warning.setText(' - '.join(warnings))
		else:
			self.test_db_warning.setStyleSheet('color:grey; font-size:18;font-weight:bold')
			self.test_db_warning.setText('database: %s' % qshot.database_config._mysql_hostname)


		if dev_version or qshot.database_config.test_db:
			self.test_db_warning.setToolTip(path+'\n'+qshot.get_environment()['text'])

	def _add_projectMenu(self):
		LOG.nag(str(projectmenu))
		self.projectMenu = projectmenu.ProjectMenu(self.projectButton,
				                                   self.projectButton)
		self.projectButton.setMenu(self.projectMenu)
		# dont think this stylesheet works, or it's being set elsewhere as well
		self.appx.gui.set_widget_stylesheet('header_projectButton', self.projectButton)

	def _addToolMenu(self):
		LOG.nag('')
		menu = misc.ConfigMenu(self._parent, self.appx)
		menu.signal_command.connect(self.signal_command)
		menu.signal_restore_defaults.connect(self.appx.preferences2018.clear_preferences)
		menu.signal_save_settings.connect(self._parent.config_global.save)

		menu.show_database_connections.connect(
			lambda: misc.show_database_connections(self._parent))

		menu.show_about_qshot.connect(
			lambda: misc.show_about_qshot(self._parent))
		return menu

	def _setupWindowDragging(self, noChrome=False):
		"""
		Glue mouseEvent methods to the top navbar, to allow dragging it in order
		to move the whole window.

		This is kind'a broken...
		"""
		LOG.nag('')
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

	def _setStyleSheet(self):
		LOG.nag('')
		setStyle = self.appx.gui.set_widget_stylesheet
		setStyle('headerStyle',  self.top_navBar_scrollArea, 'topHeader')
		setStyle('headerStyle',  self.subTopBar,             'subHeader')
		setStyle('headerStyle',  self.subTopBar_scrollArea,  'subHeaderButtons')

		for k, widget in self.__dict__.items():
			if isinstance(widget, QtGui.QPushButton)\
			   and widget.whatsThis() == 'top':
				setStyle('headerStyle',  widget,  'topHeaderButtons')

		# This makes ToolButton menu dark when torn off:
		self.top_navBar_scrollAreaWidgetContents\
			.setStyleSheet('QMenu{{background-color:rgb({0},{0},{0})}}'\
				           .format(dark_colors.look.colors.window))

	def _update_projectbutton(self, project, showCow=True):
		LOG.nag(project['code'])
		if project['code'] in ('qshot_test_project', 'momme'):
			if not hasattr(self, 'movieLabel'):
				self.movieLabel = QTextMovieLabel('', qshot.STORAGE + '/placeholders/jelly-cow.gif', 64, 64)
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

		self.projectMenu.setProject(project, blockSignals=True)
		#self.logoButton.setIconSize(QtCore.QSize(60, 60))

		import qshot.api.project as api_project
		icon = api_project.get_project_logo(project['code'])
		if icon:
			self.logoButton.setIcon(icon.QIcon)
			#if project['code'] in ('kutoppen', 'kutoppen2', 'reven'):
			self.logoButton.setIconSize(QtCore.QSize(60, 50))
		else:
			self.logoButton.setIcon(qicons.qvisten.qvisten_logo_black.getQIcon())


class ProjectNavBar(object):
	"""
	HACK! The navbar contents are built along with Header,
	but we're gradually moving functionality to this class.
	This will eventually become a QWidget
	"""

	class _ProjectMenuHackbang(projectmenu.ProjectMenu):
		signal_select_shit = QtCore.pyqtSignal(object, str)
		def _on_project_selected(self, project, icon):
			name = project['name'].replace('&','&&')
			self.signal_select_shit.emit(project, self.ENTITY_TYPE)

	def __init__(self, header):
		self._header = header
		self._mainWindow = header._parent
		self._buttons = {}
		import qshot.gui.main_pages as mp

		for k, widget in self._header.__dict__.items():
			if k.startswith('pageLink_'):
				pageType = k.split('_')[-1]
				#for pageType in mp.PageManager.pages.keys():
				#button = getattr(header, 'pageLink_'+pageType, None)
				#if button:
				self._buttons[pageType] = widget
				widget.clicked[bool].connect(lambda x, t=pageType: \
					                         self._mainWindow.setPage(t))
				widget.contextMenuEvent = lambda event, et=pageType,  b=widget: \
					self.contextMenuEvent(et, event, widget)
		self.__dict__.update(self._buttons)
		self._setupProjectMenu()
		self._setupPageButtonMenu()

	def _setupProjectMenu(self):
		self._projectMenu = self._ProjectMenuHackbang(self._header.centralwidget, None)
		self._projectMenu.signal_select_shit.connect(self.switchSHIT)

	def _setupPageButtonMenu(self):
		menu = custom_pages.CustomPagesMenu(self._header.pageLink_Pages,
		                                    self._header)
		self._header.pageLink_Pages.setMenu(menu)
		self._header.pageLink_Pages.setMinimumWidth(63)
		self._header.pageButtonMenu = menu

	def switchSHIT(self, project, page_type):
		self._mainWindow.setPage(page_type, project)

	def projectChanged(self, project):
		projectname = (project['code'] if project else None)
		LOG.nag(projectname)
		hideTabs = ['Home', 'Task', 'Scene', 'Cutlist', 'Playlist',
		            'Cut', 'Take', 'Movie', 'Render', 'Slate']

		hideOverride = []
		if 1:#projectname and 1:#projectname in qsconfig.projects.show_movie(self.pagety):
			LOG.nag('Show Movie tab')
			hideOverride.append('Movie')

		if projectname in ('kardemommeby',): # dbconfig
			hideOverride.append('Slate')

		if projectname in qsconfig.projects.has_takes:
			LOG.nag('Show Take tab')
			hideOverride.append('Take')
			dbconfig.show_render_page.getbool(1003)

		if project and dbconfig.show_render_page.getbool(project['id']):
			LOG.nag('Show Render tab')
			hideOverride.append('Render')

		if projectname in qsconfig.projects.has_review:
			LOG.nag('Show Review/Playlist tabs')
			hideOverride.append('Playlist')

		if projectname in qsconfig.projects.has_cutlists:
			LOG.nag('Show Cutlist tabs')
			hideOverride.append('Cutlist')

		for k, widget in self._header.__dict__.items():
			if k.startswith('pageLink'):
				name = k.split('_')[-1]
				if name in hideTabs:
					widget.hide()
				if name in hideOverride:
					widget.show()

		# Just hide back/forwards buttons by removing the icon. We'll still
		# have them in the gui to maintain the spacing
		self._header.previousButton.setIcon(qicons.Icon('boom').QIcon)
		self._header.nextButton.setIcon(qicons.Icon('boom').QIcon)

	def contextMenuEvent(self, entity_type, event, button):
		self._projectMenu.ENTITY_TYPE = entity_type
		self._projectMenu.exec_(event.globalPos())

	def setCheckedLink(self, pageType, blockSignals=True):
		LOG.nag('')
		name = 'pageLink_'+str(pageType)
		for k, v in self._header.__dict__.items():
			if k.startswith('pageLink_') and isinstance(v, QtGui.QPushButton):
				button = getattr(self._header, name, None)
				if button:
					v.blockSignals(blockSignals)
					v.setChecked(k==name)
					v.blockSignals(False)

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

	@qshot.swallow
	def setStatusbarInfo(self, page=None, selectedRowsData=None, clear=False, caller=None):
		if clear:
			text = ''
		elif page:
			text = info.StatusBarInfo(page.page_type, page.ENTITY_LIST2, page._pageSelectedEntities())
			text = text.text()
		self.infoLabel.setText(text+'  ')


class NoteCountLabel(qshot.qt.widgets.LabelWithMenu):
	def setup(self, APPX):
		self.hide()

		self.appx = qshot.core.connect_to_app2(self, APPX, 'NoteCountLabel')
		self._noteCount = None,None
		sleep_seconds = 10 if qshot.DEBUGMODE else 60 #self.appx.dbconfig.get('NoteCountThread-sleep')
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
		if qshot.database_config.sqlite:
			return
		# Do not execute queries here, just tell the main thread to do stuff?
		while 1:
			try:
				import qshot.entities.note.page.note_page_scratch as note_page_scratch
				all_notes, new_notes = \
					note_page_scratch.get_user_note_count()
				#print 'got it', len(all_notes), len(new_notes)
				self.got_count.emit(all_notes, new_notes)
			except:
				pass # probably temp db disconnect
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
		y = (self.height() + p.fontMetrics().xHeight()) / 2
		##p.drawText(x, y, self._text)
		p.end()

	def sizeHint(self):
		##fm = QtGui.QFontMetrics(self.font()) # fm.width(self._text)
		return QtCore.QSize(self._movieWidth + 6, self._movieHeight)


def setup_restart_button(parent, APPX):
	# egg, will this mapped to correct app on restart?
	import qshot.application
	isinstance(APPX, qshot.application.QshotApp)
	button = qtw.PushButton(parent,
		                    flat=True,
		                    fixedSize=(30, 16),
		                    objectName = parent.objectName()+'/restart_button',
		                    icon = qicons.actions.undo_grey_16.getQIcon(),
		                    tip = 'Restart')
	# BUG @93493 App.connect_signal not working here - wrong args passed to lambda
	##APPX.connect_signal(button.clicked,
	##                    lambda *x: APPX.restart(exit=True, pyw=not qshot.DEV))
	button.clicked.connect(lambda *x: APPX.restart(exit=True))
	return button

def setup_new_qshot_button(parent, APPX):
	# egg, will this mapped to correct app on restart?
	button = qtw.PushButton(parent, flat = True,
		                    fixedSize = (30, 16),
		                    objectName = parent.objectName()+'/new_qshot_button',
		                    icon = qicons.actions.duplicate_window.getQIcon(),
		                    tip = 'Start new Qshot')
	# BUG @93493 App.connect_signal not working here - wrong args passed to lambda
	##APPX.connect_signal(button.clicked,
	##                    lambda *x: APPX.restart(exit=False, pyw=True))
	button.clicked.connect(lambda *x: APPX.restart(exit=False, pyw=True))
	return button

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
