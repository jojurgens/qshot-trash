import os, sys, time
import warnings

import qshot
from qshot.qt import QtCore, QtGui, Qt, __version__, NoCrashThread
import qshot.configg.colors.dark as dark_colors
import qshot.configg.colors.dark_stylesheet as dark_stylesheet
import qshot.qt.widgets
import qshot.gui.widgets.loginWidget as loginWidget
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.gui.misc as misc
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.configg.gui as config_gui
import qshot.qt.qtwidgets as qtw
import qshot.apps.qtray._launcher
from qshot import Path
import qshot.core

SHOW_MENUBAR = True
if SHOW_MENUBAR:
	import qshot.ui.qshot_header2_ui as qshot_ui
else:
	import qshot.ui.qshot_header_ui as qshot_ui


extra_header_shit = qshot.USERNAME in ('jo','joju')
SHOW_WMI_MEMORY = False # wmi hangs qshot
_OPTIONS = {
    'button_duplicate':  extra_header_shit,
    'button_tooltip':  extra_header_shit,
    'button_reload':     extra_header_shit,
    'button_restart':    extra_header_shit,
    'button_save':       extra_header_shit,
    'button_wing':       extra_header_shit,
    'button_debug':      extra_header_shit,
    'button_reconnect':  extra_header_shit,
    'show_db_warning':   True,
    'note_count_thread': False,
    'button_link_1':     True,
    'button_link_2':     False,
}


class Header(QtCore.QObject, qshot_ui.Ui_MainWindow):
	signal_command = QtCore.Signal(str, object)
	appCommand = QtCore.pyqtSignal(str, dict)
	"""A signal that is passed all the way up to the App and executed there"""

	def __init__(self, parent, APPX):
		super(Header, self).__init__(parent)
		self._parent = parent
		self.appx = qshot.core.connect_to_app2(self, APPX, 'Header')
		isinstance(self.appx, qshot.application.QshotApp)
		self._shown = False
		self._active = True
		self.launcher = None

		self.setupUi(parent)

	def parent(self):
		return self._parent

	def _afterShow(self):
		if self._shown:
			raise Exception('Header._afterShow called twice')
		self._shown = True
		try:
			self.noteCountLabel.setup(self.appx)
			if _OPTIONS['note_count_thread']:
				self.noteCountLabel.noteCountThread.start()
		except:
			warnings.warn('NoteCountLabel fail')

	def setActive(self, state):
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

		self.headerButtons = _HeaderButtons(self)

		self._setup_login_button()
		self._add_projectMenu()

		self.toolButton.setText('Tools')
		self.toolButton.setMaximumWidth(80)
		self.toolMenu = self._addToolMenu()
		self.toolButton.setMenu(self.toolMenu)

		self._setup_chrome()
		self._setupWindowDragging()
		self._debug_stuff()
		self._hide_stuff()
		self._setStyleSheet()

		if SHOW_MENUBAR:
			self.menuWidget.layout().addWidget(self.menuBar)
			# Very hacky: Add various stuff to the menu - whether we will have a menuBar
			# is still being tested, so won't spend too much time on it at this point
			self._menuBar_toolmenu = self.toolMenu#self._addToolMenu()
			self._menuBar_toolmenu.setTitle('Tools')
			#self._menuBar_toolmenu.setStyleSheet('background-color:rgb(245,245,245);color:rgb(40,40,40)')
			self.menuBar.addMenu(self._menuBar_toolmenu)
			#self.menuBar.addMenu(self._menuBar_toolmenu.debugMenu)

			def createProject():
				import qshot.entities.project.page.project_details as prj
				self.createProjectDialog = prj.Demo(self.centralwidget)
				self.createProjectDialog.show()

			def createThing(what, appx):
				import create_entities as cr
				if what=='User':
					widget = cr.CreateUsers(self.centralwidget, appx)
				if what=='Asset':
					widget = cr.CreateAsset(self.centralwidget, appx, appx.projectname)
				if what=='Sequence':
					widget = cr.CreateSequence(self.centralwidget, appx, appx.projectname)
				if what=='Shot':
					widget = cr.CreateShots(self.centralwidget, appx, appx.projectname)
				if what=='Task':
					widget = cr.CreateConfig(self.centralwidget, appx, appx.projectname)
				widget.show()

			self.actionCreateProject.triggered.connect(createProject)
			self.actionCreateUser.triggered.connect(lambda: createThing('User', self.appx))
			self.actionCreateAsset.triggered.connect(lambda: createThing('Asset', self.appx))
			self.actionCreateSequence.triggered.connect(lambda: createThing('Sequence', self.appx))
			self.actionCreateShot.triggered.connect(lambda: createThing('Shot', self.appx))
			self.actionCreateTask.triggered.connect(lambda: createThing('Task', self.appx))

			m = QtGui.QMenu(self.menuBar); m.setTitle('Help');      self.menuBar.addMenu(m)

			#self._menuBar_toolmenu.debugMenu.setStyleSheet('background-color:rgb(245,245,245);color:rgb(40,40,40)')
			if not qshot.SCHEME=='light':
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
		if hasattr(self, 'url_frame'):
			self.url_frame.hide()
		if hasattr(self, 'url'):
			self.url.hide()
			self.pushButton_3.hide()
			self.pushButton_4.hide()
			self.pushButton_5.hide()

	def _open_projectdir(self):
		if 'path_root' not in self._parent.project:
			from qshot.sql.helpers import execute
			prp = execute('SELECT path_root FROM project where id=%i'%self._parent.project['id'])
			self._parent.project['path_root'] = prp[0]['path_root']
		root = Path(self._parent.project['path_root'])
		if not root:
			self.appCommand.emit('showAppMessage',
			                     {'level': 'error', 'title': 'Lost in space',
			                      'hello': 'eodj3ue3',
			                      'message': ('No root folder has been registered'
			                                  ' for this project')})
		elif root.exists():
			root.startfile()
		else:
			self.appCommand.emit('showAppMessage',
			                     {'level': 'error', 'title': 'Lost in space',
			                      'hello': 'eodj3ue3odld',
			                      'message': ('The registered project root'
			                                 ' folder could not be found:\n%s') % root})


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
			current_page = self._parent.current_page()
			if current_page.page_type == 'Note':
				current_page.load()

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

	def copyPasteUrlCommand(self, what):
		self._parent.page()._command_delegator(what, {})

	def _showTakesLink(self, state):
		self.pageLink_Take.setVisible(state)
		self.pageLinkSep_Take.setVisible(state)
		self.pageLink_Cut.setVisible(state)
		self.pageLinkSep_Cut.setVisible(state)
		self.pageLink_Playlist.hide()
		self.pageLinkSep_Playlist.hide() # I'm lazy


	def _setup_login_button(self):
		selectUser = qshot.LoggedInUser.name.lower()
		self.loginMenu = loginWidget.UserListMenu(self.centralwidget, selectUser)
		self.login_button.setMenu(self.loginMenu)
		self.loginMenu.signal_userSelected.connect(self._on_user_selected)
		self.login_button.setMenu(self.loginMenu)
		self._on_user_selected(self.loginMenu.user, True)


	def _on_user_selected(self, user, blockSignals=False):

		self.signal_command.emit('showPopupThing',
				                 {'message': 'You have received a new note',
				                  'timeout': 6000,
				                  'closable': True})
		if user:
			qshot.LoggedInUser.set_user(user)
			self.appx.set_widget_stylesheet('loginButton', self.login_button)
			self.login_button.setText(qshot.LoggedInUser.name.capitalize())

			# ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self._parent.page().page_type in ('Note', 'Task'):
					self._parent.current_page().load()

		#self.set_note_count()



	def _setup_chrome(self):
		def button(icon, tip, clicked, fixedSize=None):
			fixedSize = fixedSize or (30, 16)
			return Button(self._parent, '', icon,
						  flat=True, fixedSize=fixedSize,
						  toolTip = tip,
						  clicked = clicked,
						  parentLayout = lay)

		self.window_closeButton.hide()
		self.window_minimizeButton.hide()
		self.window_maximizeButton.hide()
##		lay = self.buttonLayout = QtGui.QHBoxLayout()
##		lay.setMargin(0)
##		lay.setContentsMargins(0,0,0,0)
##		self.horizontalLayout_3.insertLayout(1, lay)
		lay = self.horizontalLayout_3
		Button = qtw.PushButton

		helpButton = button(qicons.icons.kukmerke.QIcon, 'Show Help',
				            lambda x: self._parent.pages.setPageXXX(None, 'Help'))

		if _OPTIONS['button_save']:
			saveButton = button(qicons.actions.save_grey.QIcon, 'Save Preferences',
						        lambda *x: self._parent.settingsWrite())

		if _OPTIONS['button_reload']:
			reloadButtn = self.appx.build_reload_button()
			lay.addWidget(reloadButtn)

		if _OPTIONS['button_tooltip']:
			tooltipButton = button(qicons.icons.info_12.QIcon,
			                       'Add widget tooltips',
			                       lambda: qth.addWidgetToolTips(self.appx.window))
			lay.addWidget(reloadButtn)

		if _OPTIONS['button_wing']:
			wingButton = button(qicons.Icon(r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png").QIcon,
						        'WingIDE debug',
						        lambda: self.appx.execute_command('wing_debug'))

		if _OPTIONS['button_debug']:
			debugButton = button(qicons.icons.firebug_16.QIcon, 'Debug', None)
			debugButton.setMenu(misc.DebugMenu(self.toolMenu, self.appx))

			def printTiming():
				import qshot._timing
				qshot._timing.printTiming2016(self.appx)

			timingButton = button(qicons.qshot.shot_retime.QIcon, 'Timing', printTiming)
			debugButton.setMenu(misc.DebugMenu(self.toolMenu, self.appx))

		if _OPTIONS['button_reconnect']:
			def dbErrorCommand():
				from qshot.sql.model import Shot
				shot = Shot(code=[1,2,3])
				shot.add_to_session()
				shot.commit(auto_reconnect=False)

			reconnect = button(qicons.actions.link_break.QIcon,
						       'Reconnect to Database', dbErrorCommand)
			lay.addWidget(reconnect)

		if _OPTIONS['button_restart']:
			restartButtn = setup_restart_button(self.parent(), self.appx)
			lay.addWidget(restartButtn)

		if _OPTIONS['button_duplicate']:
			newButtn = setup_new_qshot_button(self.parent(), self.appx)
			lay.addWidget(newButtn)

		self.bugButton = button(qicons.icons.bug.getQIcon(), 'Report Bug',
				                lambda *x: misc.report_bug(self._parent, self._parent),
				                (30, 36))

		qshot.apps.qtray._launcher.qlaunchButton(self.widget)
		lay.addWidget(self.login_button)

		for w in (self.linkButton, self.linkButton_2):
			w.setIcon(qicons.icons.link24.QIcon)
			w.linkMenu = Linkmenu(w)
			w.linkMenu.copyLink.connect( lambda: self.appx.copy_link())
			w.linkMenu.pasteLink.connect(lambda: self.appx.paste_link())
			w.setMenu(w.linkMenu)

		if _OPTIONS['button_link_1']:
			lay.addWidget(self.linkButton_2)
		self.linkButton_2.setVisible(_OPTIONS['button_link_1'])
		self.linkButton.setVisible(_OPTIONS['button_link_2'])

		lay.addWidget(self.toolButton)

	def _add_test_db_warning(self):
		import database_config
		warnings = []

		path = __file__.replace('\\','/')
		dev = ''
		if 'qshot/qshot/' in path:
			pass
		elif 'qshot/qshot-dev/' in path:
			pass
		else:
			dev = Path(qshot.ROOT).up(1).name.replace('qshot-','')
		if qshot.QT_VERSION != 'PyQt4':
			warnings.append(qshot.QT_VERSION)
		if dev:
			warnings.append('%s %s' % (qshot.__version__, dev))
		if database_config.mysql_test_database:
			warnings.append('Test DB')

		if database_config.mysql_test_database:
			self.test_db_warning.setStyleSheet('color:red; font-size:20; '
						                      'font-weight:bold; text-align:right')
			self.test_db_warning.setText(' - '.join(warnings))
		elif dev:
			self.test_db_warning.setStyleSheet('color:grey; font-size:18;font-weight:bold')
			self.test_db_warning.setText(' - '.join(warnings))

		if dev or database_config.mysql_test_database:
			self.test_db_warning.setToolTip(path+'\n'+qshot.get_environment()['text'])


	def _add_projectMenu(self):
		self.projectMenu = projectmenu.ProjectMenu(self.projectButton,
				                                   self.projectButton)
		self.projectButton.setMenu(self.projectMenu)
		# dont think this stylesheet works, or it's being set elsewhere as well
		self.appx.set_widget_stylesheet('header_projectButton', self.projectButton)


	def _addToolMenu(self):
		menu = misc.ConfigMenu(self._parent, self.appx)
		menu.signal_command.connect(self.signal_command)
		menu.signal_restore_defaults.connect(self._parent.restore_settings)
		menu.signal_save_settings.connect(self._parent.config_global.save)

		menu.show_database_connections.connect(
			lambda: misc.show_database_connections(self._parent))

		def show_database_queries():
			misc.show_database_queries(self._parent)
		menu.signal_show_database_queries.connect(show_database_queries)

		def show_task_history(projectname):
			import qshot
			pyscript = qshot.ROOT + '/apps/history/task_history.pyw'
			import subprocess
			subprocess.Popen('%s %s %s' % (qshot.PYTHON, pyscript, projectname))
##			import qshot.gui.history as history
##			self.task_history_window = history.show_history('Task',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)
		menu.signal_show_task_history.connect(show_task_history)

		def show_editorial_history(projectname):
			pyscript = qshot.ROOT + '/apps/history/editorial_history.pyw'
			import subprocess
			subprocess.Popen('%s %s %s' % (qshot.PYTHON, pyscript, projectname))
##			import qshot.gui.history as history
##			self.editorial_history_window = history.show_history('Editorial',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)
		menu.signal_show_editorial_history.connect(show_editorial_history)

		menu.show_about_qshot.connect(
			lambda: misc.show_about_qshot(self._parent))
		return menu




	def _setupWindowDragging(self, noChrome=False):
		"""
		Glue mouseEvent methods to the top navbar, to allow dragging it in order
		to move the whole window."""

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

		def _mouseReleaseEvent(widget, event, parentWindow):
			x,y = QtGui.QCursor.pos().x(), QtGui.QCursor.pos().y()
			if y==0:
				self._parent.toggleMaximize()
			elif x==0:
				self._parent.setHalfBitch('left')
			elif x in (1919,1920):
				self._parent.setHalfBitch('right')

		bar = self.top_navBar_scrollAreaWidgetContents
		bar.moving = False
		bar.mouseDoubleClickEvent = \
			lambda *x: self._parent.toggleMaximize(restorePosition=True)

		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mouseMoveEvent = lambda event: _mouseMoveEvent(bar, event, self._parent)


	def _debug_stuff(self):
		if CONFIG.debug['show_layout_labels']:
			from qshot.qt.widgets.misc import RotatedLabel
			self.verticalLayout.insertWidget(0, QtGui.QLabel('gui.verticalLayout'))
			self.horizontalLayout_2.insertWidget(0, QtGui.QLabel('gui.horizontalLayout_2'))


	def _hide_stuff(self):
		for c in ('pageLink_Home', 'pageLinkSep_Home', 'pageLink_Take', 'pageLinkSep_Take',
				  'pageLink_Task', 'pageLinkSep_Task'):
			if c in self.__dict__:
				self.__dict__[c].hide()

		if self._parent.config_global.junior or qshot.EXECUTABLE in ('hiero','puke','rv'):
			self.top_navBar_scrollArea.hide()
			if qshot.EXECUTABLE in ('hiero','nuke','rv'):
				hideTabs = hideTabs = ('Overview', 'Asset', qshot.ASSETFILE, 'Playlist', 'Cut', 'Movie')
			else:#elif qshot.EXECUTABLE == 'maya':
				hideTabs = ('Overview','Version','Playlist','Cut','Movie')
			for k in hideTabs:
				if hasattr(self, 'pageLinkSep_'+k):
					getattr(self, 'pageLinkSep_'+k).hide()
				if hasattr(self, 'pageLink_'+k):
					getattr(self, 'pageLink_'+k).hide()

			self.widget.setMaximumHeight(30)
			self.nextButton.hide()
			self.previousButton.hide()
			self.linkButton.hide()
			#self.horizontalLayout_4.addWidget(self.loginButton)
			self.horizontalLayout_4.addWidget(self.toolButton)
			self.toolButton.setIcon(qicons.actions.config.QIcon)
			self.appx.set_widget_stylesheet('header_toolButton', self.toolButton)

		self.pageLink_Scene.hide()
		self.pageLinkSep_Scene.hide()


	def _setStyleSheet(self):
		setStyle = self.appx.set_widget_stylesheet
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


	def _adjust_button_widths(self):
		if config_gui.SCHEME == 'motif':
			for k in dir(self):
				if 'pageLink_' in k and 'Sep' not in k:
					widget = getattr(self, k)
					widget.setMinimumWidth(widget.width()+30)
		elif os.name=='posix' \
			 or 'nuke' in sys.executable.lower()\
			 or not getattr(QtGui.QApplication.instance(), 'dark', True):
			for k in dir(self):
				if 'pageLink_' in k and 'Sep' not in k:
					widget = getattr(self, k)
					widget.setMinimumWidth(widget.width()+10)


	def _update_projectbutton(self, project):
		self.projectMenu.setProject(project, blockSignals=True)

		self.logoButton.setIconSize(QtCore.QSize(60, 60))
		if 'pelle' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.pelle.getQIcon())
		elif 'elias' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.elias.getQIcon())
		elif 'knerten' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.knerten.getQIcon())
		elif 'olsenbanden' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.olsenbanden.getQIcon())
		elif 'knutsen' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.knutsen.getQIcon())
		elif 'solan' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.ludvig.getQIcon())
		elif project['code'] == 'odd':
			self.logoButton.setIcon(qicons.qvisten.odd.getQIcon())
		elif 'hakkebakke' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.klatremus.getQIcon())
		elif 'rulletrappen' == project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.rulletrappen.getQIcon())
		elif project['code'] == 'big_buck_bunny':
			self.logoButton.setIcon(qicons.qvisten.big_buck_bunny.getQIcon())
		elif project['code'] in ('all','assetlib','assetlib_demo'):
			self.logoButton.setIcon(qicons.qvisten.stratos.getQIcon())
		elif 'kongsberg' in project['code']:
			self.logoButton.setIcon(qicons.qvisten.kongsberg.getQIcon())
		elif 'kutoppen' in project['code']:
			self.logoButton.setIcon(qicons.qvisten.kutoppen.getQIcon())
			self.logoButton.setIconSize(QtCore.QSize(60, 50))
		else:
			self.logoButton.setIcon(qicons.qvisten.qvisten_logo_black.getQIcon())
			#self.logoButton.setMinimumWidth(100)
			self.logoButton.setIconSize(QtCore.QSize(60, 60))


##	def mousePressEvent(self, event): # doesnt work with Qlaunch hiding
##		super(QshotWindow, self).mousePressEvent(event)
##		if self.launcher and self.launcher.isVisible():
##			self.launcher.hide()

	def setCheckedLink(self, pageType, blockSignals=True):
		name = 'pageLink_'+str(pageType)
		if hasattr(self, name):
			button = getattr(self, name)
			button.blockSignals(blockSignals)
			button.setChecked(True)
			button.blockSignals(False)


class StatusBarContents(object):
	def __init__(self, daddy, statusbar):
		self.daddy = daddy
		self.statusbar = statusbar
		self.build()

##	def paintEvent(self, event):
##		super(StatusBarContents, self).paintEvent(event)
##		r = self.rect()
##		painter = QtGui.QPainter(self)
##		fontColor = QtGui.QColor(11,222,222)
##		painter.setPen(fontColor.toRgb())
##		painter.drawText(x + 20,
##		                 y + 2,
##		                 w - 6,
##		                 h - 2,
##		                 Qt.AlignLeft | Qt.AlignTop,
##		                 'satan')

	def build(self):
		class MoveWindowMenu(QtGui.QMenu):
			def __init__(self, parent):
				super(MoveWindowMenu, self).__init__(parent)
				qth.makeAction(self, 'Move window', self.moveWindow)
				qth.makeAction(self, 'Move window', self.moveWindow)

			def copyText(self, *x):
				text = self.text()
				if '/' in text:
					tokens = text.split('/')
					tokens2 = tokens[1].split(' ')
					text = tokens[0] + ' ' + ' '.join(tokens2[1:])
				clipboard = QtGui.QApplication.clipboard()
				clipboard.setText(text)

			def moveWindow(self, *x):
				"""Header kept being forced outside the screen on Sylvia's tiny computer, so did this"""
				self.parent().move(50,50)
				self.parent().resize(666,666)

		self.infoLabel = qshot.qt.widgets.LabelWithMenu(self.daddy)
		self.infoLabel.infoLabelMenu = MoveWindowMenu(self.daddy)
		self.infoLabel.setMenu(self.infoLabel.infoLabelMenu)

		self.infoLabel.setMinimumWidth(70)
		self.infoLabel.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.infoLabel.setAlignment(Qt.AlignRight)

		self.memoryLabel = QtGui.QLabel('memory usage')
		self.infoLabel.setMinimumWidth(70)
		self.memoryLabel.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.memoryLabel.setAlignment(Qt.AlignRight)

		self.statusbar.addPermanentWidget(self.memoryLabel)
		self.statusbar.addPermanentWidget(self.infoLabel)
		self.statusbar.setSizeGripEnabled(False)
		self.statusbar.setStyleSheet('border: 0px')

		if not SHOW_WMI_MEMORY:
			self.memoryLabel.hide()

	#@qshot.swallow
	def set_info(self, info='', page=None, caller=None, selectedEntities=None):
		tm = time.time()
		if self.memoryLabel.isVisible():
			self._setMemoryInfo()
		if info == 'CLEAR':
			# bug ENTITY_LIST2 isntcleared when grid is cleared
			self.infoLabel.setText('')
			return

		if not info:
			page = page or self.daddy.currentPage() # calling owner class is for cowards
			if not page or not hasattr(page, 'get_info'):
				return
			info = page.get_info(selectedEntities)
		self.infoLabel.setText(info+'  ')

	_wmi_inited = False

	@qshot.swallow
	def _setMemoryInfo(self):
		# This can sometimes be extremely slow, so it should be disabled by default
		# I think I tried putting it in a QThread at some point, but must have done
		# something wrong, cause it still caused hangs
		if not SHOW_WMI_MEMORY:
			return
		tm = time.time()
		try:
			from wmi import WMI
			w = WMI('.')
			query =  w.query(("SELECT WorkingSet FROM Win32_PerfRawData_PerfProc_Process "
		                      "WHERE IDProcess=%d" % os.getpid()))
			result = int(query[0].WorkingSet) / 1024.0 / 1024.0

			if result > 1800:
				if not hasattr(self, 'MEMORY_WARNING'):
					self.show_message('My head is gonna explode',
				                      'qShot is running out of memory. Please restart')
					self.MEMORY_WARNING = True

			result = str(round(result, 2))
			self.memoryLabel.setText(
		        '<font color=grey>Memory: %s mb (%s)</font>' % (result, round(time.time()-tm, 4)))
			#if not 'jxj' in __file__:
			#	self.memoryLabel.hide()
			if not self._wmi_inited:
				print 'wmi:', round(time.time()-tm, 4)
				self.__class__._wmi_inited = True
		except Exception as err:
			self.memoryLabel.setText(str(err))


# WMI Mmemory info QThread - seems this won't work, gui just hangs
"""
def _setupMemoryThread(self, parent):
	if not self.memoryInfoThread:
		self.memoryInfoThread = MemoryInfoThread(parent)
		self.memoryInfoThread.run()
		self.memoryInfoThread.got_data.connect(lambda x: self._setMemoryInfo(x))
class MemoryInfoThread(QtCore.QThread):
	got_data = QtCore.pyqtSignal(int)
	sleep = 10
	def run(self):
		try:
			from wmi import WMI
			w = WMI('.')
			w.query(("SELECT WorkingSet FROM Win32_PerfRawData_PerfProc_Process "
			         "WHERE IDProcess=%d" % os.getpid()))
		except:
			return
		while 1:
			query =  w.query(("SELECT WorkingSet FROM Win32_PerfRawData_PerfProc_Process "
			                  "WHERE IDProcess=%d" % os.getpid()))
			result = int(query[0].WorkingSet) / 1024.0 / 1024.0
			self.got_data.emit(result)
			time.sleep(self.sleep)
"""

##	def _setMemoryInfo2(self, tm):
##		try:
##			from wmi import WMI
##			w = WMI('.')
##			query =  w.query(("SELECT WorkingSet FROM Win32_PerfRawData_PerfProc_Process "
##		                      "WHERE IDProcess=%d" % os.getpid()))
##			result = int(query[0].WorkingSet) / 1024.0 / 1024.0
##
##			if result > 1800:
##				if not hasattr(self, 'MEMORY_WARNING'):
##					self.show_message('My head is gonna explode',
##				                      'qShot is running out of memory. Please restart')
##					self.MEMORY_WARNING = True
##
##			result = str(round(result, 2))
##			self.memoryLabel.setText(
##		        '<font color=grey>Memory: %s mb (%s)</font>' % (result, round(time.time()-tm, 4)))
##			##qshot.PRINT('wmi: %s' % round(time.time()-tm, 4), dev=True)
##		except Exception as err:
##			self.memoryLabel.setText(str(err))



import qshot.qt.qthelpers as qth
def pageButtonMenu(widget):
	fitteMENY = QtGui.QMenu(widget.centralwidget)
	qw = widget._parent
	qth.makeAction(fitteMENY, 'Projects', lambda: qw.setPage('Project'))
	qth.makeAction(fitteMENY, 'Users',    lambda: qw.setPage('User'))
	qth.makeAction(fitteMENY, 'Tasks',    lambda: qw.setPage('Task'))
	qth.makeAction(fitteMENY, 'Notes',    lambda: qw.setPage('Note'))
	fitteMENY.addSeparator()
	qth.makeAction(fitteMENY, 'Overview', lambda: qw.setPage('Overview'))
	qth.makeAction(fitteMENY, 'Assets',   lambda: qw.setPage('Asset'))
	qth.makeAction(fitteMENY, 'Gallery',  lambda: qw.setPage(qshot.ASSETFILE))
	return fitteMENY

class Linkmenu(QtGui.QMenu):
	copyLink = QtCore.Signal()
	pasteLink = QtCore.Signal()

	def __init__(self, parent):
		super(Linkmenu, self).__init__(parent)
		self.setObjectName('Linkmenu')

		from qshot.qt.qthelpers import makeAction
		ac1 = makeAction(self, 'Copy Link',
				         lambda *x: self.copyLink.emit(),
				         qicons.icons.link24)
		ac2 = makeAction(self, 'Paste Link',
				         lambda *x: self.pasteLink.emit(),
				         qicons.icons.link24)
		self.addSeparator()
		qth.makeAction(self, 'Add Bookmark')
		qth.makeAction(self, 'Edit Bookmarks...')
		self.addSeparator()
		qth.makeAction(self, 'Shots April 21', icon=qicons.shotgun.Shot)
		qth.makeAction(self, 'My Fixes', icon=qicons.shotgun.Shot)
		qth.makeAction(self, 'lalala', icon=qicons.shotgun.Shot)
		qth.makeAction(self, 'missing Assets', icon=qicons.shotgun.Asset)




class _ProjectMenuHackbang(projectmenu.ProjectMenu):
	signal_select_shit = QtCore.pyqtSignal(object, str)
	def _on_project_selected(self, project, icon):
		name = project['name'].replace('&','&&')
		self.signal_select_shit.emit(project, self.ENTITY_TYPE)

class _HeaderButtons(object):

	def __init__(self, header):
		self._header = header
		self._mainWindow = header._parent

		import qshot._shameful_hacks
		qshot._shameful_hacks._obfuscate_headerButton_contextMenu(self, header)

		self.__dict__.update(self._buttons)

		self._setupProjectMenu()
		self._setupPageButtonMenu()

	def _setupProjectMenu(self):
		self._projectMenu = _ProjectMenuHackbang(self._header.centralwidget, None)
		self._projectMenu.signal_select_shit.connect(self.switchSHIT)

	def _setupPageButtonMenu(self):
		menu = _PagesMenu(self._header.pageLink_Pages, self._header)
		self._header.pageLink_Pages.setMenu(menu)
		self._header.pageLink_Pages.setMinimumWidth(63)
		self._header.pageButtonMenu = menu

	def switchSHIT(self, project, page_type):
		self._mainWindow.setPage(page_type, project)

	def contextMenuEvent(self, entity_type, event, button):
		self._projectMenu.ENTITY_TYPE = entity_type
		self._projectMenu.exec_(event.globalPos())


"""
		# 2.6.2
		def setSpecialPage(project, page):
			self._parent.set_page(project, page, set_project=True)

		prj = default_projects
		qth.makeAction(MENU, 'Qvisten Assets',
	               lambda: setSpecialPage(prj['qvisten_assets'], 'Asset'))
		qth.makeAction(MENU, 'Qvisten Characters',
		               lambda: setSpecialPage(prj['qvisten_characters'], 'Asset'))
		qth.makeAction(MENU, 'Maya Rigs',
		               lambda: setSpecialPage(prj['mayarigs'], 'Asset'))
		qth.makeAction(MENU, 'Blender Assets',
		               lambda: setSpecialPage(prj['assetlib_demo'], 'Asset'))
		MENU.addSeparator()
		qth.makeAction(MENU, 'Qshot Test Project',
		               lambda: setSpecialPage(prj['qshot_test_project'], 'Asset'))
		MENU.addSeparator()

		qth.makeAction(MENU, 'Bug Reports',
	                   lambda: setSpecialPage(None, 'Ticket'))

		qth.makeAction(MENU, 'Help',
		               lambda: setSpecialPage(None, 'Help'))
"""

class _PagesMenu(QtGui.QMenu):
	def __init__(self, parent, header):
		super(_PagesMenu, self).__init__(parent)
		import qshot.qt.qthelpers as qth
		self._header = header

		qth.makeAction(self, 'Qvisten Assets',
				       lambda: self.setPage('Asset',
				                            CONFIG.default_projects['qvisten_assets']))
		qth.makeAction(self, 'Qvisten Characters',
				       lambda: self.setPage('Asset',
				                            CONFIG.default_projects['qvisten_characters']))
		qth.makeAction(self, 'Qvisten Stop Motion',
				       lambda: self.setPage('Asset',
				                            CONFIG.default_projects['qvisten_stopmotion']))
		self.addSeparator()
		qth.makeAction(self, 'Maya Rigs',
				       lambda: self.setPage('Asset',
				                            CONFIG.default_projects['mayarigs']))
		qth.makeAction(self, 'Blender Assets',
				       lambda: self.setPage('Asset',
				                            CONFIG.default_projects['assetlib_demo']))
		self.addSeparator()

		qth.makeAction(self, 'Bug Reports',
				       lambda: self.setPage('Ticket', None))

		qth.makeAction(self, 'Help',
				       lambda: self.setPage('Help', None))

		self.setStyleSheet(CONFIG.look['stylesheets']['header_menu'])

	def setPage(self, pageType, project):
		self._header._parent.setPage(pageType, project, caller='PagesMenu')
		self._header.pageLink_Pages.setChecked(True)


class NoteCountLabel(qshot.qt.widgets.LabelWithMenu):

	def setup(self, APPX):
		self.appx = qshot.core.connect_to_app2(self, APPX, 'NoteCountLabel')
		self._noteCount = None,None
		sleep_seconds = self.appx.dbconfig.get('NoteCountThread-sleep')
		self.noteCountThread = NoteCountThread(self, sleep_seconds)
		self.noteCountThread.got_count.connect(self.setCount)

		self.menu = QtGui.QMenu(self)
		qth.makeAction(self.menu, 'Refresh', self.refresh)
		self.setMenu(self.menu)
		self.setText('x')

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
		# Do not execute queries here, just tell the main thread to do stuff?
		while 1:
			import qshot.entities.note.page.note_page_scratch as note_page_scratch
			all_notes, new_notes = \
				note_page_scratch.get_user_note_count()
			#print 'got it', len(all_notes), len(new_notes)
			self.got_count.emit(all_notes, new_notes)
			time.sleep(self.sleep_seconds)



def setup_restart_button(parent, APPX):
	# egg, will this mapped to correct app on restart?
	button = qtw.PushButton(parent,
		                    flat=True,
		                    fixedSize=(30, 16),
		                    objectName = parent.objectName()+'/restart_button',
		                    icon = qicons.actions.undo_grey_16.getQIcon(),
		                    tip = 'Restart',
		                    APPX = APPX)
	# BUG @93493 App.connect_signal not working here - wrong args passed to lambda
	##APPX.connect_signal(button.clicked,
	##                    lambda *x: APPX.restart(exit=True, pyw='qshot-dev' not in __file__))
	button.clicked.connect(lambda *x: APPX.restart(exit=True, pyw='qshot-dev' not in __file__))
	return button


def setup_new_qshot_button(parent, APPX):
	# egg, will this mapped to correct app on restart?
	button = qtw.PushButton(parent, flat = True,
		                    fixedSize = (30, 16),
		                    objectName = parent.objectName()+'/new_qshot_button',
		                    icon = qicons.actions.duplicate_window.getQIcon(),
		                    tip = 'Start new Qshot',
		                    APPX = APPX)
	# BUG @93493 App.connect_signal not working here - wrong args passed to lambda
	##APPX.connect_signal(button.clicked,
	##                    lambda *x: APPX.restart(exit=False, pyw=True))
	button.clicked.connect(lambda *x: APPX.restart(exit=False, pyw=True))
	return button


def _setupRestartWarning(window):
	SLEEP = 300
	class VersionCheckThread(QtCore.QThread):
		showUpdateWarning = QtCore.Signal()
		def __init__(window, parent):
			super(VersionCheckThread, window).__init__(parent)
			window.versionFile = ''
			window.machines = []
			window._version_check = window.getVersion()
			window._version_on_startup = window._version_check

		def getVersion(window):
			import qshot.core
			files = Path(qshot.ROOT_PACKAGE).files('version_*')
			if files:
				window.machines = [f.strip().lower() for f in files[0].read().split('\n') if f]
				return files[0].stem


		def run(window):
			while 1:
				window._version_check = window.getVersion()
				if window._version_check and window._version_check != window._version_on_startup:
					window.showUpdateWarning.emit()
					break
				time.sleep(SLEEP)
	# --------------------------------------------------------------------------
	def showUpdateMessage():
		if hasattr(window, 'RESTARTWARNING_SHOWN'):
			return
		window.RESTARTWARNING_SHOWN = True

		gui = window.gui
		gui.restartWarningWidget.show()
		gui.restartButton.clicked.connect(lambda *x: window.restart())
		gui.restartDismissButton.clicked.connect(lambda *x: gui.restartWarningWidget.hide())

		QtGui.QMessageBox.warning(window, 'Restart',
				                  'Qshot has been updated. Please restart as soon as possible.',
				                  QtGui.QMessageBox.Ok)
	# --------------------------------------------------------------------------

	# disable VersionCheckThread until tomorrow
	window._checkVersionThread = VersionCheckThread(window)
	window._checkVersionThread.showUpdateWarning.connect(showUpdateMessage)
	window._checkVersionThread.start()
