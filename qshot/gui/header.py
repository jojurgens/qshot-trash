##import qshot.qt
##from qshot.qt import QtCore, QtGui, Qt, __version__
import qshot
import qshot.ui.qshot_header_ui as qshot_ui
##import qshot.gui.misc as misc
from qshot.gui.main import *

extra_header_shit = False#os.getenv('USERNAME') in ('jo','joju')
SOLAN_KNUTSEN_HEADERCOLOR = False# 'qshot-dev' in __file__
SHOW_RELOADBUTT = extra_header_shit
SHOW_RESTARTBUTT = extra_header_shit
SHOW_SAVEBUTT = extra_header_shit
SHOW_DB_WARNING = True
NOTE_COUNT_THREAD = True

class Header(QtCore.QObject, qshot_ui.Ui_MainWindow):
	signal_command = QtCore.Signal(str, object)
##	signal_set_page = QtCore.pyqtSignal(str)
	# gonna move ui stuff here
	def __init__(self, parent, no_chrome):
		super(Header, self).__init__(parent)
		self._parent = parent
		self = self
		self.no_chrome = no_chrome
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
		self._setup_chrome()
		self._add_projectMenu()
		self._add_toolMenuButton()
		self._setup_dragging()
		self._debug_stuff()
		self._hide_stuff()
		self._set_stylesheet()
		self._adjust_button_widths()
		if SHOW_DB_WARNING:
			self._add_test_db_warning()

		MENU = QtGui.QMenu(self.centralwidget)
		import qshot.qt.qthelpers as qth

		qth.makeAction(MENU, 'Qvisten Assets',
	               lambda: self._parent.set_page({'code':'Qvisten',
	                                              'id': 0,
	                                              'project_type': None,
	                                              'name':'Qvisten'}, 'Asset'))
		qth.makeAction(MENU, 'Qvisten Characters',
		               lambda: self._parent.set_page({'code':'Qvisten Characters',
		                                              'id': -1,
		                                              'project_type': None,
		                                              'name':'Qvisten Characters'}, 'Asset'))
		qth.makeAction(MENU, 'Maya Rigs',
		               lambda: self._parent.set_page({'code':'mayarigs',
		                                              'id': 966,
		                                              'project_type': None,
		                                              'name':'Maya Rigs'}, 'Asset'))
		qth.makeAction(MENU, 'Blender Assets',
		               lambda: self._parent.set_page({'code':'assetlib_demo',
		                                              'id': 834,
		                                              'project_type': None,
		                                              'name':'Blender Assets'}, 'Asset'))
		MENU.addSeparator()

		qth.makeAction(MENU, 'Bug Reports',
	                   lambda: self._parent.set_page(None, 'Ticket'))

		qth.makeAction(MENU, 'Help',
		               lambda: self._parent.set_page(None, 'Help'))

		self.pageLink_Pages.setMenu(MENU)
		self.pageLink_Pages.setMinimumWidth(63)

		MENU.setStyleSheet(CONFIG.look['stylesheets']['header_menu'])

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())

		if NOTE_COUNT_THREAD:
			self.note_count_thread.start()

##		self.history_menu = HistoryMenu(self._parent)
##		self.previousButton.setContextMenuPolicy(Qt.CustomContextMenu )
##		self.previousButton.customContextMenuRequested.connect(self.history_menu.showMenu)
		#self.previousButton.setIcon(qicons2.arrow.thin_left_12.getQIcon())
		#self.nextButton.setIcon(qicons2.arrow.thin_right_12.getQIcon())

		self.button_open_projectdir.setIcon(qicons2.folder_open.getQIcon())
		self.button_open_projectdir.clicked[bool].connect(self._open_projectdir)
		self._setup_header_contextmenus()

##		for c, w in self.__dict__.items():
##			if 'pageLinkSep' in c:
##				w.hide()

	def _setup_header_contextmenus(self):
		#self.pageLink_menus = {}
		class ProjectMenuHackbang(misc.ProjectButtonMenu):
			signal_select_shit = QtCore.pyqtSignal(dict, str)
			def _on_project_selected(self, project, icon):
				name = project['name'].replace('&','&&')
				self.signal_select_shit.emit(project, self.ENTITY_TYPE)

		def switchSHIT(project, page_type):
			self._parent.set_page2(project, page_type)

		self._page_switch_menu = ProjectMenuHackbang(self.widget, self._parent, None)
		self._page_switch_menu.signal_select_shit.connect(switchSHIT)
		def contextMenuEvent(entity_type, event, button):
			self._page_switch_menu.ENTITY_TYPE = entity_type
			self._page_switch_menu.exec_(event.globalPos())

		for thing in ('Overview', 'Asset', 'Sequence', 'Shot',
		              'Version', 'Assetfile', 'Take'):
			button = getattr(self, 'pageLink_'+thing)
			button.contextMenuEvent = lambda event, et=thing,  b=button: contextMenuEvent(et, event, button)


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
##			self.noteCountLabel.setPixmap(qicons.qshot.note_yellow_10.getQPixmap())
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

##		self._setup_bookmarks_menu()
##
##	def _setup_bookmarks_menu(self):
##		self._bookmarkMenu = BookmarkMenu(self.centralwidget, self._parent)
##		self.pushButton.setMenu(self._bookmarkMenu)

	def mark_notes_as_read(self):
		import qshot.entities.note.page.note_page_scratch as scratch
		all_notes, new_notes = scratch.get_user_note_count(mark_as_read=True)
		self.set_note_count(all_notes, new_notes)


	def show_takes(self, state):
		self.pageLink_Take.setVisible(state)
		self.pageLinkSep_Take.setVisible(state)


	def _setup_login_button(self):
		self.loginMenu = misc.LoginMenu(self.centralwidget)
		self.login_button.setMenu(self.loginMenu)
		self.loginMenu.signal_user_selected.connect(self._on_user_selected)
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
			self.login_button.setText(qshot.LoggedInUser.name.capitalize())

			# ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self._parent.current_page().page_type in ('Note', 'Task'):
					self._parent.current_page().load()

		self.set_note_count()


	def _setup_chrome(self):
		if CONFIG.SHOW_DUPE_BUTTON:
			newButtn = misc.setup_new_qshot_button(self.parent())
			self.horizontalLayout_3.insertWidget(1, newButtn)

		if SHOW_RESTARTBUTT:
			restartButtn = misc.setup_restart_button(self._parent)
			self.horizontalLayout_3.insertWidget(1, restartButtn)

		helpButton = QtGui.QPushButton()
		helpButton.setIcon(qicons.icons.kukmerke.getQIcon())
		helpButton.setFlat(True)
		helpButton.resize(30, 16)
		helpButton.setToolTip('Show Help')
		helpButton.setStatusTip('Show Help')
		self.horizontalLayout_3.insertWidget(1, helpButton)

##		maxLeftButton = QtGui.QPushButton()
##		helpButton.setToolTip('Maximize window on left side of monitor')
##		helpButton.setStatusTip('Maximize window on left side of monitor')
##		maxLeftButton.setFlat(True)
##		maxLeftButton.setMaximumSize(QtCore.QSize(16, 16))
##		maxLeftButton.setIcon(qicons2.gui.maximize_window_left.getQIcon())
##		maxLeftButton.clicked.connect(lambda *x: self._parent.setHalfBitch('left'))

##		maxRightButton = QtGui.QPushButton()
##		helpButton.setToolTip('Maximize window on right side of monitor')
##		helpButton.setStatusTip('Maximize window on right side of monitor')
##		maxRightButton.setFlat(True)
##		maxRightButton.setMaximumSize(QtCore.QSize(18, 16))
##		maxRightButton.setIcon(qicons2.gui.maximize_window_right.getQIcon())
##		maxRightButton.clicked.connect(lambda *x: self._parent.setHalfBitch('right'))
##
##		self.horizontalLayout_3.setSpacing(0)
##		self.horizontalLayout_3.insertWidget(1, QtGui.QLabel(' '))
##		self.horizontalLayout_3.insertWidget(1, maxRightButton)
##		self.horizontalLayout_3.insertWidget(1, maxLeftButton)
		if SHOW_SAVEBUTT:
			savButt = QtGui.QPushButton()
			savButt.setFlat(True)
			savButt.setIcon(qicons2.actions.save_grey.QIcon)
			savButt.clicked.connect(lambda *x: self._parent.settingsWrite())
			self.horizontalLayout_3.insertWidget(1, savButt)
		if SHOW_RELOADBUTT:
			reloadButtn = misc.setup_reload_button()
			self.horizontalLayout_3.insertWidget(1, reloadButtn)
		if extra_header_shit:
			wingButton = QtGui.QPushButton()
			wingButton.setIcon(qicons.Icon(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\icons\wingIDE.png").getQIcon())
			wingButton.setFlat(True)
			wingButton.resize(30, 16)
			self.horizontalLayout_3.insertWidget(1, wingButton)
			wingButton.clicked.connect(misc.wingDebug)

		helpButton.clicked[bool].connect(lambda x: self._parent.pages.set_page(None, 'Help'))

		if self.no_chrome:
			self.window_minimizeButton.clicked[bool].connect(self._parent.showMinimized)
			self.window_maximizeButton.clicked[bool].connect(self._parent.toggleMaximize)
			if qshot.qt.PYSIDE:
				self.window_closeButton.clicked[bool].connect(self._parent.close)
			self.window_closeButton.setIcon(qicons.gui.windows7_close.getQIcon())
			self.window_minimizeButton.setIcon(qicons.gui.windows7_minimize.getQIcon())
			self.window_maximizeButton.setIcon(qicons.gui.windows7_maximize.getQIcon())
			#helpButton.setText('Help')
			#helpButton.setStyleSheet('color:rgb(100,100,100)')
		else:
			self.window_closeButton.hide()
			self.window_minimizeButton.hide()
			self.window_maximizeButton.hide()

			self.horizontalLayout_3.insertWidget(7, self.login_button)
			self.horizontalLayout_3.insertWidget(8, self.toolButton)

			self.menubarLayout = QtGui.QHBoxLayout(self.centralwidget)
			if hasattr(self, 'menubarLayout'):
				self.verticalLayout.insertLayout(0, self.menubarLayout)


		def show_qtray_man(parent, button):
			import qshot.scratch
			reload(qshot.scratch)
			qshot.scratch.qtrayGAGA(parent, button)

		qtrayIcon = qicons.qvistenIcons.qvisten_bw
		#qtrayIcon = qicons.qvistenIcons.qvistenGreen
##		if 'qshot-dev' in __file__.lower():
##			qtrayIcon = qicons.qvistenIcons.qvistenRed
##		elif '/qshot/' not in __file__:
##			qtrayIcon = qicons.qvistenIcons.qvistenYellow


		bugButton = QtGui.QPushButton()
		bugButton.setIcon(qicons.icons.bug.getQIcon())
		bugButton.setFlat(True)
		bugButton.resize(30, 36)
##		bugButton.setText('Report Bug')
		bugButton.setToolTip('Report Bug')
		bugButton.setStatusTip('Report Bug')
		bugButton.setStyleSheet('color:rgb(100,100,100)')
		bugButton.clicked.connect(lambda *x: misc.report_bug(self._parent, self._parent))
		self.horizontalLayout_3.insertWidget(1, bugButton)

		carlButton = QtGui.QPushButton()
		carlButton.setIcon(qicons.icons.heart.getQIcon())
		carlButton.setFlat(True)
		carlButton.resize(30, 36)
		carlButton.setStyleSheet('color:rgb(100,100,100)')
		def showKLJHKLJH(*x):
			dlg = misc.ShowOnceDialog(self._parent)
			dlg.show()
		carlButton.clicked.connect(showKLJHKLJH)
		self.horizontalLayout_3.insertWidget(1, carlButton)

		qtrayButton = QtGui.QPushButton()
		qtrayButton.setIcon(qtrayIcon.getQIcon())
		qtrayButton.setFlat(True)
		qtrayButton.resize(30, 36)
		qtrayButton.setToolTip('Show Qlaunch')
		qtrayButton.setStatusTip('Show Qlaunch')
		qtrayButton.setStyleSheet('color:rgb(100,100,100)')
		qtrayButton.clicked.connect(lambda *x: show_qtray_man(self, qtrayButton))
		self.horizontalLayout_3.insertWidget(6, qtrayButton)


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
				dev = Path(qshot.rootdir).up(1).name.replace('qshot-','')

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
		self.projectMenu = misc.ProjectButtonMenu(self.centralwidget,
	                                              self._parent, self.projectButton)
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

		self.toolMenu = misc.ConfigMenu(self._parent, self._parent._app_id)
		self.toolButton.setMenu(self.toolMenu)
		self.toolMenu.signal_command.connect(self.signal_command)
		self.toolMenu.signal_restore_defaults.connect(self._parent.restore_settings)
		self.toolMenu.signal_save_settings.connect(self._parent.config_global.save)

		self.toolMenu.show_database_connections.connect(
	        lambda: misc.show_database_connections(self._parent))

		def show_database_queries():
			misc.show_database_queries(self._parent)
		self.toolMenu.signal_show_database_queries.connect(show_database_queries)

		def show_task_history():
			here = Path(__file__).parent / '_task_history.pyw'
			here.startfile()
##			import qshot.gui.history as history
##			self.task_history_window = history.show_history('Task',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)

		self.toolMenu.signal_show_task_history.connect(show_task_history)

		def show_editorial_history():
			here = Path(__file__).parent / '_editorial_history.pyw'
			here.startfile()

##			import qshot.gui.history as history
##			self.editorial_history_window = history.show_history('Editorial',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)

		self.toolMenu.signal_show_editorial_history.connect(show_editorial_history)

		self.toolMenu.show_about_qshot.connect(
	        lambda: misc.show_about_qshot(self._parent))


	def _setup_dragging(self):
		# ----------------------------------------------------------------------
		# Glue mouseEvent methods to the top navbar,
		# to allow dragging it in order to move the whole window
		# TODO: doubleClick to maximize
		def _mousePressEvent(widget, event):
			if self._parent._unMaximisedSize:
				event.ignore()
				return
			if event.button() == Qt.LeftButton:
				widget.moving = True
				widget.offset = event.pos()

		def _mouseMoveEvent(widget, event, parentWindow):
			if self._parent._unMaximisedSize:
				# window is maximized; cancel move for now
				#self._parent.toggleMaximize()
				event.ignore()
				return
			if widget.moving:
				#print event.pos(), QtGui.QCursor.pos()
				#offset = [QtCore.QPoint(0,0),widget.offset][self.no_chrome]
				offset = widget.offset
				if not self.no_chrome:
					offset = QtCore.QPoint(offset.x()+10,offset.y()+30)
				parentWindow.move(event.globalPos()-offset)

		bar = self.top_navBar_scrollAreaWidgetContents
		bar.moving = False
		bar.mouseDoubleClickEvent = self._parent.toggleMaximize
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

##		if self.confing_page['projectname'] not in ('knutsen','solan2'):
##			self.pageLink_Cut.hide() # 2.37 CutPage
##			self.pageLinkSep_Cut.hide()

		if qshot.EXECUTABLE == 'hiero':
			self.top_navBar_scrollArea.hide()
			for k in ('Overview','Asset','Assetfile'):
				if hasattr(self, 'pageLinkSep_'+k):
					getattr(self, 'pageLinkSep_'+k).hide()
				getattr(self, 'pageLink_'+k).hide()
			self.pageLinkSep_Movie.hide()
			self.widget.setMaximumHeight(30)

		self.linkButton.hide()
		#if not CONFIG.IS_DEV2:
		self.pageLink_Scene.hide()
		self.pageLinkSep_Scene.hide()
		self.pageLink_Cut.hide()
		self.pageLinkSep_Cut.hide()

		if qshot.EXECUTABLE=='maya':
			self.top_navBar_scrollArea.hide()
			self.widget.setMaximumHeight(29)

##		if qshot.LOCATION == 'grini':
##			self.pageLink_Overview.hide()
##			self.pageLinkSep_Overview.hide()
##			self.pageLink_MyTasks.hide()
##			self.pageLinkSep_Pages.hide()
##			self.pageLink_Pages.hide()
##			self.pageLink_Version.hide()
##			self.pageLinkSep_Version.hide()


	def _set_stylesheet(self):
		self.top_navBar_scrollArea.setStyleSheet(CONFIG.look['stylesheets']['header'])
		self.subTopBar.setStyleSheet(CONFIG.look['stylesheets']['header_subBar'])

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())


	def _setup_buttons_stylesheet(self):
		self.subTopBar_scrollArea.setStyleSheet(
		    CONFIG.look['stylesheets']['subheader_buttons'])
		for k, widget in self.__dict__.items():
			if isinstance(widget, QtGui.QPushButton)\
			   and widget.whatsThis() == 'top':
				widget.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])
##			if k.startswith('pageLink_'):
##				button = getattr(self, k)
##				if isinstance(button.parent(), QtGui.QFrame):
##					button.setStyleSheet(CONFIG.look['stylesheets']['subheader_buttons'])
##				else:
##					button.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])
##
##		if not getattr(QtGui.QApplication.instance(), 'dark', True):
##			for k, v in self.__dict__.items():
##				if k.startswith('pageLink_'):
##					button = getattr(self, k)
##					#button.setPalette(palette)
##					button.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])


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


	def _set_pagebuttons_checkstate(self, currentpage): # kind'a decrepatish
		currentpage = str(currentpage)
		#self.__debug('')
		pageLink_buttons = dict((name,widget) for name, widget in self.__dict__.items() \
		                        if name.startswith('pageLink'))
		for name, widget in pageLink_buttons.items():
			widget.setChecked(name=='pageLink_'+currentpage)


	def _update_projectbutton(self, project):
		self.projectMenu.set_project(project, blockSignals=True)

		if 'pelle' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.pelle.getQIcon())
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
		else:
			self.logoButton.setIcon(qicons.qvisten.cow_big.getQIcon())
		if SOLAN_KNUTSEN_HEADERCOLOR:
			if project['code'] == 'solan2':
				self.subTopBar.setStyleSheet('background-color: rgb(36,75,49);')
			elif project['code'] == 'knutsen':
				self.subTopBar.setStyleSheet('background-color: rgb(43,43,143);')
			else:
				self.subTopBar.setStyleSheet(CONFIG.look['stylesheets']['header_subBar'])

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
				action = qth.makeAction(menu, 'Move window', self.move_window)
				menu.exec_(event.globalPos())

			def move_window(self, *x):
				window = self.parent().parent()
				window.move(50,50)
				window.resize(666,666)


		self.info_thingy = LabelWithMenu(self.daddy)
		self.info_thingy.setMinimumWidth(70)
		self.info_thingy.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.info_thingy.setAlignment(Qt.AlignRight)

		self.memory_thingy = QtGui.QLabel('faen')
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

		self.memory_thingy.hide()
		self.qshot_version.hide()


	def set_info(self, info='', page=None, caller=None):#, selected=None):
		tm = time.time()
		if self.memory_thingy.isVisible():
			self._set_memory_info(tm)
		if info == 'CLEAR':
			# bug ENTITY_LIST2 isntcleared when grid is cleared
			self.info_thingy.setText('')
			return

		if not info:
			page = page or self.daddy.current_page() # calling owner class is for cowards
			if not page or not hasattr(page, 'get_info'):
				return
			info = page.get_info()
		self.info_thingy.setText(info+'  ')


class NoteCountThread(QtCore.QThread):
	got_count = QtCore.pyqtSignal(list, list)

	def run(self):
		# Do not execute queries here, just tell the main thread to do stuff?
		while 1:
			import qshot.entities.note.page.note_page_scratch as scratch
			all_notes, new_notes = scratch.get_user_note_count()
			self.got_count.emit(all_notes, new_notes)
			time.sleep(60)


# GODDAMN BIZARRO BUTTFUCKER
"""
class StatusBarContents(object):
	def __init__(self, daddy, statusbar):
		self.daddy = daddy
		self.statusbar = statusbar
		self.infoText = ''

		def painEvent(event):
			slef = self.statusbar
			QtGui.QStatusBar.paintEvent(slef, event)
			r = slef.rect()
			painter = QtGui.QPainter(slef)
			fontColor = QtGui.QColor(222,222,222)
			painter.setPen(fontColor.toRgb())
			painter.drawText(r.x() + r.width()-250,
			                 r.y() + 5,
			                 250,
			                 20,
			                 Qt.AlignRight | Qt.AlignTop,
			                 self.infoText+'  ')
		self.statusbar.paintEvent = painEvent

		self.build()

	def build(self):
		self.memory_thingy = QtGui.QLabel('faen')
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
		self.statusbar.setSizeGripEnabled(True)

		self.memory_thingy.hide()
		self.qshot_version.hide()


	def set_info(self, info='', page=None, caller=None):#, selected=None):
		tm = time.time()
		if self.memory_thingy.isVisible():
			self._set_memory_info(tm)

		if not info:
			page = page or self.daddy.current_page() # calling owner class is for cowards
			if not page or not hasattr(page, 'get_info'):
				return
			info = page.get_info()
		self.infoText = info
		self.statusbar.repaint()

##	def _set_memory_info(self, tm):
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
##			self.memory_thingy.setText(
##		        '<font color=grey>Memory: %s mb (%s)</font>' % (result, round(time.time()-tm, 4)))
##			#if not 'jxj' in __file__:
##			#	self.memory_thingy.hide()
##			#prinxt 'wmi:', round(time.time()-tm, 4)
##		except Exception as err:
##			self.memory_thingy.setText(str(err))
"""