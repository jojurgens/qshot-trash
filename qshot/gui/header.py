__main__ = ['Header','NoteCount', 'StatusBarContents']

import time,os
import qshot
from qshot.qt import QtCore, QtGui, Qt, __version__
import qshot.qt.qtwidgets as qtw
from qshot import Path
import qshot.config as CONFIG
import qshot.config.dbconfig as dconf
import qshot.ui.qshot_header_ui as qshot_ui
import qshot.gui.misc as misc
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot._shameful_hacks as shame
import qshot.gui.widgets.loginWidget as loginWidget
import qshot.gui.widgets.projectmenu as projectmenu
from qshot.config import default_projects
from qshot.gui.main import *
import qshot.gui.info as info
import _qshot_core

extra_header_shit = qshot.USERNAME=='jo'
SHOW_RELOADBUTT = extra_header_shit
SHOW_RESTARTBUTT = extra_header_shit
SHOW_SAVEBUTT = extra_header_shit
SHOW_DB_WARNING = True
NOTE_COUNT_THREAD = True
SHOW_WMI_MEMORY = 'qshot-dev' in __file__

class Header(QtCore.QObject, qshot_ui.Ui_MainWindow):
	signal_command = QtCore.Signal(str, object)
##	signal_set_page = QtCore.pyqtSignal(str)
	# gonna move ui stuff here
	def __init__(self, parent, MEGA):
		super(Header, self).__init__(parent)
		self._parent = parent
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self.APP = MEGA
		#isinstance(self.APP, _qshot_core.Application)
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self = self
		self._note_count = None,None
		self._active = True
		self.launcher = None

		if NOTE_COUNT_THREAD:
			self.note_count_thread = NoteCountThread(parent)
			self.note_count_thread.got_count.connect(self.set_note_count)

	def parent(self):
		return self._parent

	def setActive(self, state):
		self._active = state
		if not state:
			self.widget.setCursor(Qt.BusyCursor)
			self.widget.setEnabled(False)
			QtCore.QTimer.singleShot(6000, lambda: self.setActive(True))
		else:
			self.widget.setEnabled(True)
			self.widget.setCursor(Qt.ArrowCursor)


	def setupUi(self, parent):
		super(Header, self).setupUi(parent)
##		self.centralwidget.setStyleSheet('')
		self._setup_login_button()
		self._setup_buttons_stylesheet()
		self._add_projectMenu()
		self._add_toolMenuButton()
		self._setup_chrome()
		self._setupWindowDragging()
		self._debug_stuff()
		self._hide_stuff()
		self._set_stylesheet()
		if SHOW_DB_WARNING:
			self._add_test_db_warning()

		MENU = QtGui.QMenu(self.centralwidget)
		import qshot.qt.qthelpers as qth

		# 2.6.2
		def setSpecialPage(project, page):
			self._parent.set_page(project, page, set_project=True)

		prj = default_projects

		qth.makeAction(MENU, 'Job Applications',
	                   lambda: setSpecialPage(None, 'Candidate'))
		MENU.addSeparator()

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

		self.pageLink_Pages.setMenu(MENU)
		self.pageLink_Pages.setMinimumWidth(63)

		MENU.setStyleSheet(CONFIG.look['stylesheets']['header_menu'])
		self.top_navBar_scrollAreaWidgetContents.setStyleSheet('QMenu{background-color:rgb(50,50,50)}')

		if NOTE_COUNT_THREAD:
			self.note_count_thread.start()

		self.button_open_projectdir.setIcon(qicons2.folder_open.getQIcon())
		self.button_open_projectdir.clicked[bool].connect(self._open_projectdir)
		self._setup_header_contextmenus()

	def showEvent(self, event):
		self.statusBar
		_setupMemoryThread

	def _setup_header_contextmenus(self):
		class ProjectMenuHackbang(projectmenu.ProjectMenu):
			signal_select_shit = QtCore.pyqtSignal(dict, str)
			def _on_project_selected(self, project, icon):
				name = project['name'].replace('&','&&')
				self.signal_select_shit.emit(project, self.ENTITY_TYPE)

		def switchSHIT(project, page_type):
			self._parent.set_page2(project, page_type)

		self._page_switch_menu = ProjectMenuHackbang(self.widget, button=None)
		self._page_switch_menu.signal_select_shit.connect(switchSHIT)
		shame._obfuscate_headerButton_contextMenu(self)


	def _open_projectdir(self):
		if 'path_root' not in self._parent.project:
			from qshot.sql.helpers import execute
			prp = execute('SELECT path_root FROM project where id=%i'%self._parent.project['id'])
			self._parent.project['path_root'] = prp[0]['path_root']
		root = Path(self._parent.project['path_root'])
		if not root:
			self._parent.show_error('Lost in space',
			        'No root folder has been registered for this project')
		elif root.exists():
			root.startfile()
		else:
			self._parent.show_error('Lost in space',
			        'The registered project folder could not be found:\n%s' % root)

	def set_note_count(self, all_notes=None, new_notes=None):
		import qshot.entities.note.page.note_page_scratch as scratch
		if all_notes:
			ARGS = all_notes[:], new_notes[:]

		if all_notes is None:
			all_notes, new_notes = scratch.get_user_note_count()

		count_all, count_new = len(all_notes), len(new_notes)

		if self._note_count != (None, None) \
		   and count_new > self._note_count[1]:
			self._parent.show_info_popup('You have received a new note', 6000)
			current_page = self._parent.current_page()
			if current_page.page_type == 'Note':
				current_page.load()

		self._note_count = count_all, count_new

		self.noteCountLabel.hide()

		if count_new:
			self.noteCountLabel.setText('%i' % count_new)
			self.noteCountLabel.setStyleSheet("""border-radius: 5px;
			                                     background: red;
			                                     border: 1px solid rgb(88,88,88,222);
			                                     color: white;
			                                     font-weight: bold;
			                                     font-size: 11px;
			                                     margin-left: 4px;
			                                     margin-bottom: 9px;
			                                     padding: 2px""")
			self.noteCountLabel.show()

		elif all_notes:
			count_notes = [n for n in all_notes if n['type'] == 'todo']
			if count_notes:
				self.noteCountLabel.setText('%i'%len(count_notes))
				self.noteCountLabel.setStyleSheet("""border-radius: 5px;
			                                     background: grey;
			                                     border: 1px solid rgb(88,88,88,222);
			                                     color: white;
			                                     font-size: 10px;
			                                     margin-left: 4px;
			                                     margin-bottom: 9px;
			                                     padding: 2px""")
				self.noteCountLabel.show()

	def mark_notes_as_read(self):
		import qshot.entities.note.page.note_page_scratch as scratch
		all_notes, new_notes = scratch.get_user_note_count(mark_as_read=True)
		self.set_note_count(all_notes, new_notes)


	def _showHideLinkButtons(self, project):
		# Ugly hack - I'm a lazy bastard:
		showTake = (project['technique']=='Stop Motion'\
		            or project['code']=='knerten4')
		self.pageLink_Take.setVisible(showTake)
		self.pageLinkSep_Take.setVisible(showTake)

		#if project['code'] not in [
		#    'Amnesty_international', 'aukrust_maaneferd', 'elias', 'hakkebakke', 'knerten4',
		#    'knutsen', 'Kongsberg_DC', 'kongsberg_ics', 'kongsberg_kda', 'kongsberg_protector',
		#    'kongsberg_UAE', 'Kreftforeningen_krafttak', 'Kuddle_2016', 'kutoppen', 'morkel',
		#    'nsb_app_2017', 'odd', 'olsenbanden_2016', 'pode', 'pondus', 'rulletrappen',
		#    'solan2', 'solan3', 'stratos_melky']:
		#	#SELECT projectname FROM renderjob GROUP BY projectnameolsenbanden_2016
		#from qshot.api.
		showRender = dconf.show_render_page.getbool(project['id'])
		self.pageLink_Render.setVisible(showRender)
		self.pageLinkSep_Render.setVisible(showRender)

		self.pageLink_Cut.hide()
		self.pageLinkSep_Cut.hide()


	def _setup_login_button(self):
		selectUser = qshot.LoggedInUser.name.lower()
		self.loginMenu = loginWidget.UserListMenu(self.centralwidget, selectUser)
		self.login_button.setMenu(self.loginMenu)
		self.loginMenu.signal_userSelected.connect(self._on_user_selected)
		self.login_button.setMenu(self.loginMenu)
		self._on_user_selected(self.loginMenu.user, True)



	def _on_user_selected(self, user, blockSignals=False):
		if user:
			qshot.LoggedInUser.set_user(user)
			self.login_button.setStyleSheet('''
			QPushButton{
				   color:rgb(50,50,50);
				   background-color: transparent;}
			QPushButton:hover{color:orange;}''')
			username = qshot.LoggedInUser.name.capitalize()
			self.login_button.setText(username)

			font = self.login_button.font()
			fontMetrics = QtGui.QFontMetrics(font)
			textWidth = fontMetrics.width(username)
			self.login_button.setMinimumWidth(50+textWidth)
			#QtGui.QApplication.processEvents()

			# ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self._parent.current_page().page_type in ('Note', 'Task'):
					self._parent.current_page().load()


		self.set_note_count()


	def _setup_chrome(self):
		self.window_closeButton.hide()
		self.window_minimizeButton.hide()
		self.window_maximizeButton.hide()

		buttonLayout = QtGui.QHBoxLayout()
		buttonLayout.setMargin(0)
		self.horizontalLayout_3.insertLayout(1, buttonLayout)
		import qshot.qt.qtwidgets as qtwidgets
		Button = qtwidgets.PushButton

		def button(icon, tip, clicked):
			return Button(self._parent, '', icon,
		                    flat=True, fixedSize=(30, 16),
		                    toolTip = tip,
		                    clicked = clicked,
		                    parentLayout = buttonLayout)

		helpButton = button(qicons.icons.kukmerke.QIcon, 'Show Help',
		                    lambda x: self._parent.pages.set_page(None, 'Help'))

		if SHOW_SAVEBUTT:
			saveButton = button(qicons.actions.save_grey.QIcon, 'Save Preferences',
		                    lambda *x: self._parent.settingsWrite())

		if SHOW_RELOADBUTT:
			reloadButtn = self.APP.build_reload_button()
			buttonLayout.addWidget(reloadButtn)

		if extra_header_shit:
			import qshot.lib.debug as dbg
			wingButton = dbg.build_wing_button(self._parent)
			buttonLayout.addWidget(wingButton)

			debugButton = button(qicons.icons.firebug_16.QIcon, 'Debug', None)
			debugButton.setMenu(misc.DebugMenu(self.toolMenu, self.APP))

		if SHOW_RESTARTBUTT:
			restartButtn = setup_restart_button(self.parent(), self.APP)
			buttonLayout.addWidget(restartButtn)

		if CONFIG.SHOW_DUPE_BUTTON:
			newButtn = setup_new_qshot_button(self.parent(), self.APP)
			buttonLayout.addWidget(newButtn)

		bugButton = QtGui.QPushButton()
		bugButton.setIcon(qicons.icons.bug.getQIcon())
		bugButton.setFlat(True)
		bugButton.resize(30, 36)
		bugButton.setToolTip('Report Bug')
		bugButton.setStatusTip('Report Bug')
		bugButton.setStyleSheet('color:rgb(100,100,100)')
		bugButton.clicked.connect(lambda *x: misc.report_bug(self._parent, self._parent))
		buttonLayout.addWidget(bugButton)

		##qtrayIcon = qicons.qvistenIcons.qvistenGreen
		##qtrayIcon = qicons.qvistenIcons.qvisten_bw
		###qtrayIcon = qicons.launcher.launch
		##qtrayIcon = qicons.qvistenIcons.qvisten_bw
		##qtrayButton = QtGui.QPushButton()
		##qtrayButton.setIcon(qtrayIcon.getQIcon())
		##qtrayButton.setFlat(True)
		##qtrayButton.resize(30, 36)
		##qtrayButton.setToolTip('Show Qlaunch')
		##qtrayButton.setStatusTip('Show Qlaunch')
		##qtrayButton.setStyleSheet('color:rgb(100,100,100)')
		##qtrayButton.clicked.connect(lambda *x: show_qtray_man(self, qtrayButton))
		##buttonLayout.addWidget(qtrayButton)

		buttonLayout.addWidget(self.login_button)

		if not qshot.BETA_26['copy_paste']:
			self.linkButton_2.hide()
		else:
			buttonLayout.addWidget(self.linkButton_2)
			self.linkMenu = Linkmenu(self._parent)
			self.linkMenu.copyLink.connect( lambda: self._parent.copyLink(2309309))
			self.linkMenu.pasteLink.connect(lambda: self._parent.pasteLink(2309309))
			self.linkButton_2.setMenu(self.linkMenu)

		buttonLayout.addWidget(self.toolButton)


		def show_qtray_man(parent, button):
			import qshot.scratch
			qshot.scratch.qtrayGAGA(parent, button)


	def _add_test_db_warning(self):
		# but what the fuck
		if not QtGui.qt5:
			import database_config
			warning = ' '

			path = __file__.replace('\\','/')
			dev = ''
			if 'qshot/qshot/' in path:
				pass
			elif 'qshot/qshot-dev/' in path:
				pass
			else:
				dev = Path(qshot.ROOT).up(1).name.replace('qshot-','')

			if dev:
				warning = '%s %s' % (qshot.__version__, dev)
			if database_config.mysql_test_database:
				warning += '\nUsing test database'

			if database_config.mysql_test_database:
				if database_config.mysql_test_database:
					self.test_db_warning.setStyleSheet('color:red; font-size:20; '
						                               'font-weight:bold; text-align:right')
				self.test_db_warning.setText(warning)
			elif dev:
				self.test_db_warning.setStyleSheet('color:grey; font-size:18;font-weight:bold')
				self.test_db_warning.setText(warning)

			if dev or database_config.mysql_test_database:
				self.test_db_warning.setToolTip(path+'\n'+qshot.get_environment()['text'])


	def _add_projectMenu(self):
		self.projectMenu = projectmenu.ProjectMenu(self.centralwidget, self.projectButton)
		self.projectButton.setMenu(self.projectMenu)
		self.projectButton.setStyleSheet('''
		                        QPushButton {
		                           color: rgb(255,227,117);}
		                        QPushButton:pressed {
		                            background-color: transparent;
		                        }''')


	def _add_toolMenuButton(self):
		self.toolButton.setText('Tools')
		self.toolButton.setIcon(qicons.actions.config_dark.getQIcon())
		self.toolButton.setMaximumSize(QtCore.QSize(80, 16777215))

		self.toolMenu = misc.ConfigMenu(self._parent, MEGA=self.APP)
		self.toolButton.setMenu(self.toolMenu)
		self.toolMenu.signal_command.connect(self.signal_command)
		self.toolMenu.signal_restore_defaults.connect(self._parent.restore_settings)
		self.toolMenu.signal_save_settings.connect(self._parent.config_global.save)

		self.toolMenu.show_database_connections.connect(
	        lambda: misc.show_database_connections(self._parent))

		def show_database_queries():
			misc.show_database_queries(self._parent)
		self.toolMenu.signal_show_database_queries.connect(show_database_queries)

		def show_task_history(projectname):
			import qshot
			pyscript = qshot.ROOT + '/apps/history/task_history.pyw'
			import subprocess
			subprocess.Popen('%s %s %s' % (qshot.PYTHON, pyscript, projectname))
##			import qshot.gui.history as history
##			self.task_history_window = history.show_history('Task',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)
		self.toolMenu.signal_show_task_history.connect(show_task_history)

		def show_editorial_history(projectname):
			pyscript = qshot.ROOT + '/apps/history/editorial_history.pyw'
			import subprocess
			subprocess.Popen('%s %s %s' % (qshot.PYTHON, pyscript, projectname))
##			import qshot.gui.history as history
##			self.editorial_history_window = history.show_history('Editorial',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)
		self.toolMenu.signal_show_editorial_history.connect(show_editorial_history)

		self.toolMenu.show_about_qshot.connect(
	        lambda: misc.show_about_qshot(self._parent))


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

		bar = self.top_navBar_scrollAreaWidgetContents
		bar.moving = False
		#bar.mouseDoubleClickEvent = self._parent.toggleMaximize
		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mouseMoveEvent = lambda event: _mouseMoveEvent(bar, event, self._parent)


	def _debug_stuff(self):
		if CONFIG.debug['show_layout_labels']:
			from qshot.gui.widgets import RotatedLabel
			self.verticalLayout.insertWidget(0, QtGui.QLabel('gui.verticalLayout'))
			self.horizontalLayout_2.insertWidget(0, QtGui.QLabel('gui.horizontalLayout_2'))


	def _hide_stuff(self):
		for c in ('pageLink_Home', 'pageLinkSep_Home', 'pageLink_Take', 'pageLinkSep_Take',
		          'pageLink_Task', 'pageLinkSep_Task'):
			if c in self.__dict__:
				self.__dict__[c].hide()

		if qshot.EXECUTABLE == 'hiero':
			self.top_navBar_scrollArea.hide()
			for k in ('Overview','Asset','Assetfile'):
				if hasattr(self, 'pageLinkSep_'+k):
					getattr(self, 'pageLinkSep_'+k).hide()
				getattr(self, 'pageLink_'+k).hide()
			self.pageLinkSep_Movie.hide()
			self.widget.setMaximumHeight(30)

		self.linkButton.hide()
		self.pageLink_Scene.hide()
		self.pageLinkSep_Scene.hide()
		self.pageLink_Cut.hide()
		self.pageLinkSep_Cut.hide()

		if qshot.EXECUTABLE=='maya':
			self.top_navBar_scrollArea.hide()
			self.widget.setMaximumHeight(29)

		# Just hide back/forwards buttons by removing the icon. We'll still
		# have them in the gui to maintain the spacing
		self.previousButton.setIcon(qicons.Icon('boom').QIcon)
		self.nextButton.setIcon(qicons.Icon('boom').QIcon)

	def _set_stylesheet(self):
		self.top_navBar_scrollArea.setStyleSheet(CONFIG.look['stylesheets']['header'])
		if qshot._I_HATE_THIS_SHIT:
			self.subTopBar.setStyleSheet('background-color: darkblue;')
		else:
			self.subTopBar.setStyleSheet(CONFIG.look['stylesheets']['header_subBar'])

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())


	def _setup_buttons_stylesheet(self):
		self.subTopBar_scrollArea.setStyleSheet(
		    CONFIG.look['stylesheets']['subheader_buttons'])
		for k, widget in self.__dict__.items():
			if isinstance(widget, QtGui.QPushButton)\
			   and widget.whatsThis() == 'top':
				widget.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])
	def __adjust_button_widths(self):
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


	def _set_pagebuttons_checkstate(self, currentpage): # kind'a decrepatish
		currentpage = str(currentpage)
		#self.__debug('')
		pageLink_buttons = dict((name, widget) for name, widget in self.__dict__.items() \
		                        if name.startswith('pageLink'))
		for name, widget in pageLink_buttons.items():
			widget.setChecked(name=='pageLink_'+currentpage)


	def _update_projectbutton(self, project):
		self.projectMenu.set_project(project, blockSignals=True)
		if project['code']=='qshot_test_project':
			if not hasattr(self, 'movieLabel'):
				self.movieLabel = QTextMovieLabel('', r'S:\pipeline\qshot_storage2\placeholders\jelly-cow.gif', 64, 64)
				self.verticalLayout_4.insertWidget(0, self.movieLabel)
			self.movieLabel.show()
			self.logoButton.hide()
		else:
			if hasattr(self, 'movieLabel'):
				self.movieLabel.hide()
				self.logoButton.show()

		self.logoButton.setIconSize(QtCore.QSize(60, 60))
		if 'pelle' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.pelle.getQIcon())
		elif 'elias' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.elias.getQIcon())
		elif 'knerten' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.knerten.getQIcon())
		elif 'olsenbanden' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.olsenbanden.getQIcon())
		elif 'sabeltann' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.sabeltann.getQIcon())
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


class StatusBarContents(object):
	def __init__(self, daddy, statusbar):
		self.daddy = daddy
		self.statusbar = statusbar
		self.build()

	def paintEvent(self, event):
		super(StatusBarContents, self).paintEvent(event)
		r = self.rect()
		painter = QtGui.QPainter(self)
		fontColor = QtGui.QColor(111,222,222)
		painter.setPen(fontColor.toRgb())
		painter.drawText(x + 20,
		                     y + 2,
		                     w - 6,
		                     h - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     'satan')


	def build(self):
		class LabelWithMenu(QtGui.QLabel):
			def contextMenuEvent(self, event):
				import qshot.qt.qthelpers as qth
				menu = QtGui.QMenu(self)
				action = qth.makeAction(menu, 'Copy', self.copyText)
				action = qth.makeAction(menu, 'Move window', self.moveWindow)
				menu.exec_(event.globalPos())

			def moveWindow(self, *x):
				window = self.parent().parent()
				window.move(50,50)
				window.resize(666,666)

			def copyText(self, *x):
				text = self.text()
				if '/' in text:
					tokens = text.split('/')
					tokens2 = tokens[1].split(' ')
					text = tokens[0] + ' ' + ' '.join(tokens2[1:])
				clipboard = QtGui.QApplication.clipboard()
				clipboard.setText(text)


		self.info_thingy = LabelWithMenu(self.daddy)
		self.info_thingy.setMinimumWidth(70)
		self.info_thingy.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.info_thingy.setAlignment(Qt.AlignRight)

		self.memory_thingy = QtGui.QLabel('')
		self.memory_thingy.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.memory_thingy.setAlignment(Qt.AlignRight)
		#self.memory_thingy.setMinimumWidth(1)
		#self.memory_thingy.setMaximumWidth(1)

		self.qshot_version = QtGui.QLabel('')
		self.qshot_version.setStyleSheet('border: 0px solid yellow; padding:2px')

		versionstr = 'qshot %s' % (qshot.__version_string__)
		self.qshot_version.setMinimumWidth(80)
		self.qshot_version.setMaximumWidth(80)

		if CONFIG.IS_DEV:
			import datetime
			versionstr = 'qshot %s - %s' % (qshot.__version_string__,
			                    str(datetime.datetime.now()).split(' ')[1].split('.')[0])
			self.qshot_version.setMinimumWidth(111)
			self.qshot_version.setMaximumWidth(111)

		self.qshot_version.setText(versionstr)

		self.statusbar.addPermanentWidget(self.qshot_version)
		self.statusbar.addPermanentWidget(self.memory_thingy)
		self.statusbar.addPermanentWidget(self.info_thingy)
		self.statusbar.setSizeGripEnabled(False)
		self.statusbar.setStyleSheet('border: 0px')

		if not SHOW_WMI_MEMORY:
			self.memory_thingy.hide()
		self.qshot_version.hide()


	@qshot.swallow
	def set_info(self, text='', page=None, caller=None):#, selected=None):
		if self.memory_thingy.isVisible():
			self._setMemoryInfo()
		if text == 'CLEAR':
			# bug ENTITY_LIST2 isntcleared when grid is cleared
			self.info_thingy.setText('')
			return

		if not text and page:
			text = info.StatusBarInfo(page.page_type, page.ENTITY_LIST2, page.selectedEntities())
			text = text.text()
		self.info_thingy.setText(text+'  ')

	_wmi_inited = False

	@qshot.swallow
	def _setMemoryInfo(self):
		# This can sometimes be extremely slow, so it should be disabled by default
		# I think I tried putting it in a QThread at some point, but must have done
		# something wrong, cause it still caused hangs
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
			self.memory_thingy.setText(
		        '<font color=grey>Memory: %s mb (%s)</font>' % (result, round(time.time()-tm, 4)))
			#if not 'jxj' in __file__:
			#	self.memory_thingy.hide()
			if not self._wmi_inited:
				print 'wmi:', round(time.time()-tm, 4)
				self.__class__._wmi_inited = True
		except Exception as err:
			self.memory_thingy.setText(str(err))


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


class NoteCountThread(QtCore.QThread):
	got_count = QtCore.pyqtSignal(list, list)

	def run(self):
		# Do not execute queries here, just tell the main thread to do stuff?
		while 1:
			import qshot.entities.note.page.note_page_scratch as scratch
			all_notes, new_notes = scratch.get_user_note_count()
			self.got_count.emit(all_notes, new_notes)
			time.sleep(60)


class Linkmenu(QtGui.QMenu):
	copyLink = QtCore.Signal()
	pasteLink = QtCore.Signal()
	def __init__(self, parent):
		super(Linkmenu, self).__init__(parent)
		from qshot.qt.qthelpers import makeAction
		ac1 = makeAction(self, 'Copy Link',
		                lambda *x: self.copyLink.emit(),
		                qicons.icons.link24)
		ac2 = makeAction(self, 'Paste Link',
		                 lambda *x: self.pasteLink.emit(),
		                 qicons.icons.link24)

		#ac1.setShortcut('Alt-c')
		#ac2.setShortcut('Alt-c')
		#self.addAction(ac1)
		#self.addAction(ac2)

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

def setup_restart_button(parent, APP):
	clicked = lambda *x: APP.restart(exit=True, pyw='qshot-dev' not in __file__)
	button = qtw.PushButton(parent,
	                        flat=True,
	                        fixedSize=(30, 16),
	                        objectName = parent.objectName()+'/restart_button',
	                        icon = qicons.actions.undo_grey_16.getQIcon(),
	                        tip = 'Restart',
	                        clicked = clicked,
	                        APP = APP)
	return button


def setup_new_qshot_button(parent, APP):
	button = qtw.PushButton(parent, flat = True,
	                        fixedSize = (30, 16),
	                        objectName = parent.objectName()+'/new_qshot_button',
	                        icon = qicons.actions.duplicate_window.getQIcon(),
	                        tip = 'Start new Qshot',
	                        clicked = lambda *x: APP.restart(exit=False, pyw=True),
	                        APP = APP)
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
			import _qshot_core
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
