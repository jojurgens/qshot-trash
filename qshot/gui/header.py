import os, sys, time

import qshot
from qshot.qt import QtCore, QtGui, Qt, __version__
import qshot.ui.qshot_header_ui as qshot_ui
import qshot.gui.widgets.loginWidget as loginWidget
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.gui.misc as misc
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.configg.gui as config_gui
import qshot.qt.qtwidgets as qtw
import qshot.apps.qtray._launcher
from qshot import Path
import _qshot_core

extra_header_shit = 'qshot-dev' in __file__ or qshot.USERNAME in ('jo','joju')
SOLAN_KNUTSEN_HEADERCOLOR = False# 'qshot-dev' in __file__
SHOW_RELOADBUTT = extra_header_shit
SHOW_RESTARTBUTT = extra_header_shit
SHOW_DUPE_BUTTON = True
SHOW_SAVEBUTTON	= extra_header_shit
SHOW_DB_WARNING = True
NOTE_COUNT_THREAD = True
NO_CHROME = False
NO_CHROME_HOTSPOTS = False


class Header(QtCore.QObject, qshot_ui.Ui_MainWindow):
	signal_command = QtCore.Signal(str, object)

	def __init__(self, parent, MEGA):
		super(Header, self).__init__(parent)
		self._parent = parent
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self.APP = MEGA
		#isinstance(self.APP, _qshot_core.Application)
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self = self
		self._active = True
		self.launcher = None

		self.setupUi(parent)

	def parent(self):
		return self._parent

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
		self._setup_buttons_stylesheet()
		#self._setupHeaderButtons()
		#self._setupHeaderButtonsMenu()

		self._add_projectMenu()
		self._add_toolMenuButton()
		self._setup_chrome()
		self._setupWindowDragging()
		self._debug_stuff()
		self._hide_stuff()
		self._set_stylesheet()

		if SHOW_DB_WARNING:
			self._add_test_db_warning()

		try:
			self.loginButton.setup(self._parent) # hacky, should use signals
			self.loginButton.signal_userSelected.connect(lambda x: self.set_note_count())
		except:
			pass
		self.top_navBar_scrollAreaWidgetContents.setStyleSheet('QMenu{background-color:rgb(50,50,50)}')
		self.button_open_projectdir.setIcon(qicons.folder_open.getQIcon())
		self.button_open_projectdir.clicked[bool].connect(self._open_projectdir)

		try:
			self.noteCountLabel.setup(self._parent)
			if NOTE_COUNT_THREAD:
				self.noteCountLabel.noteCountThread.startOrRun()
		except:
			self.noteCountLabel.setText('?')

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



	def __set_note_count(self, all_notes=None, new_notes=None):
		import qshot.entities.note.page.note_page_scratch as scratch
		if all_notes:
			ARGS = all_notes[:], new_notes[:]

		if all_notes is None:
			all_notes, new_notes = scratch.get_user_note_count()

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

	def copyPasteUrlCommand(self, what):
		self._parent.currentPage()._command_delegator(what, {})

	def _showTakesLink(self, state):
		self.pageLink_Take.setVisible(state)
		self.pageLinkSep_Take.setVisible(state)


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
			self.login_button.setStyleSheet('''QPushButton{
			                                       color:rgb(50,50,50);
			                                       background-color: transparent;}
			                                   QPushButton:hover{color:orange;}''')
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

		lay = self.buttonLayout = QtGui.QHBoxLayout()
		lay.setMargin(0)
		self.horizontalLayout_3.insertLayout(1, lay)
		Button = qtw.PushButton

		helpButton = button(qicons.icons.kukmerke.QIcon, 'Show Help',
		                    lambda x: self._parent.pages.setPageXXX(None, 'Help'))

		if SHOW_SAVEBUTTON:
			saveButton = button(qicons.actions.save_grey.QIcon, 'Save Preferences',
			                    lambda *x: self._parent.settingsWrite())

		if SHOW_RELOADBUTT:
			reloadButtn = self.APP.build_reload_button()
			lay.addWidget(reloadButtn)

		if extra_header_shit:
			wingButton = button(qicons.Icon(r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png").QIcon,
			                    'WingIDE debug',
			                    lambda: self.APP.execute_command('wing_debug'))

			debugButton = button(qicons.icons.firebug_16.QIcon, 'Debug', None)
			debugButton.setMenu(misc.DebugMenu(self.toolMenu, self.APP))

			def dbErrorCommand():
				from qshot.sql.model import Shot
				shot = Shot(code=[1,2,3])
				shot.add_to_session()
				shot.commit(auto_reconnect=False)

			reconnect = button(qicons.actions.link_break.QIcon,
				               'Reconnect to Database', dbErrorCommand)
			lay.addWidget(reconnect)


		if SHOW_RESTARTBUTT:
			restartButtn = setup_restart_button(self.parent(), self.APP)
			lay.addWidget(restartButtn)

		if SHOW_DUPE_BUTTON:
			newButtn = setup_new_qshot_button(self.parent(), self.APP)
			lay.addWidget(newButtn)

		self.bugButton = button(qicons.icons.bug.getQIcon(), 'Report Bug',
		                        lambda *x: misc.report_bug(self._parent, self._parent),
		                        (30, 36))

		#QtGui.QPushButton()
##		bugButton.setIcon(qicons.icons.bug.getQIcon())
##		bugButton.setFlat(True)
##		bugButton.resize(30, 36)
##		bugButton.setToolTip('Report Bug')
##		bugButton.setStatusTip('Report Bug')
##		bugButton.setStyleSheet('color:rgb(100,100,100)')
##		bugButton.clicked.connect(lambda *x: misc.report_bug(self._parent, self._parent))
##		lay.addWidget(bugButton)
		qshot.apps.qtray._launcher.qlaunchButton(self.widget)

		self.fullScreenButton = setup_fullscreen_button(self._parent)
		lay.addWidget(self.fullScreenButton)
		lay.addWidget(self.login_button)

		if not qshot.BETA_26['copy_paste']:
			self.linkButton_2.hide()
		else:
			lay.addWidget(self.linkButton_2)
			self.linkMenu = Linkmenu(self._parent)
			self.linkMenu.copyLink.connect( lambda: self._parent.copyLink(2309309))
			self.linkMenu.pasteLink.connect(lambda: self._parent.pasteLink(2309309))
			self.linkButton_2.setMenu(self.linkMenu)

		lay.addWidget(self.toolButton)
		self.pushButton_5.setMenu(linksMenu(self))


	def _add_test_db_warning(self):
		# but what the fuck
		if not QtGui.qt5:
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
			if QtGui.PYSIDE:
				warnings.append('PySide')
			if dev:
				warnings.append('%s %s' % (qshot.__version__, dev))
			if database_config.mysql_test_database:
				warnings.append('Test DB')

			if database_config.mysql_test_database:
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
		self.projectButton.setStyleSheet('''
		                        QPushButton {
		                           color: rgb(255,227,117);}
		                        QPushButton:pressed {
		                            background-color: transparent;
		                        }''')


	def _add_toolMenuButton(self):
		self.toolButton.setText('Tools')
		self.toolButton.setMaximumWidth(80)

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
			if self._parent._unMaximisedSize:
				# window is maximized; cancel move for now
				#event.ignore()
				self._parent.toggleMaximize(restorePosition=False)
				return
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
		if NO_CHROME:
			bar.mouseDoubleClickEvent = \
			    lambda *x: self._parent.toggleMaximize(restorePosition=True)
			if NO_CHROME_HOTSPOTS:
				bar.mouseReleaseEvent = \
				    lambda event: _mouseReleaseEvent(bar, event, self._parent)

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
			self.toolButton.setStyleSheet("""QPushButton{color:rgb(164,164,164);
				                                         background-color: transparent;}
				                             QPushButton:hover{color:orange;}""")

		self.pageLink_Scene.hide()
		self.pageLinkSep_Scene.hide()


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
		else:
			self.logoButton.setIcon(qicons.qvisten.cow_big.getQIcon())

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

	@qshot.swallow
	def set_info(self, info='', page=None, caller=None):#, selected=None):
		tm = time.time()
		if self.memory_thingy.isVisible():
			self._set_memory_info(tm)
		if info == 'CLEAR':
			# bug ENTITY_LIST2 isntcleared when grid is cleared
			self.info_thingy.setText('')
			return

		if not info:
			page = page or self.daddy.currentPage() # calling owner class is for cowards
			if not page or not hasattr(page, 'get_info'):
				return
			info = page.get_info()
		self.info_thingy.setText(info+'  ')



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

def linksMenu(widget):
	pisseMENY = QtGui.QMenu(widget.centralwidget)
	qth.makeAction(pisseMENY, 'Copy Link')
	qth.makeAction(pisseMENY, 'Paste Link')
	qth.makeAction(pisseMENY, 'Add Bookmark')
	qth.makeAction(pisseMENY, 'Edit Bookmarks...')
	pisseMENY.addSeparator()
	qth.makeAction(pisseMENY, 'Shots April 21', icon=qicons.shotgun.Shot)
	qth.makeAction(pisseMENY, 'My Fixes', icon=qicons.shotgun.Shot)
	qth.makeAction(pisseMENY, 'lalala', icon=qicons.shotgun.Shot)
	qth.makeAction(pisseMENY, 'missing Assets', icon=qicons.shotgun.Asset)
	return pisseMENY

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
		self.setObjectName('Linkmenu')

		#ac1.setShortcut('Alt-c')
		#ac2.setShortcut('Alt-c')
		#self.addAction(ac1)
		#self.addAction(ac2)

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
			page = page or self.daddy.currentPage() # calling owner class is for cowards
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



class _HeaderButtons(object):

	class __ProjectMenuHackbang(projectmenu.ProjectMenu):
		signal_select_shit = QtCore.pyqtSignal(object, str)
		def _on_project_selected(self, project, icon):
			name = project['name'].replace('&','&&')
			self.signal_select_shit.emit(project, self.ENTITY_TYPE)

	def __init__(self, header):
		self._header = header
		self._mainWindow = header._parent

		self._buttons = {}
		import qshot.gui.main_pages as mp
		mp.PageManager.pages.keys()
		for pageType in mp.PageManager.pages.keys():
			button = getattr(header, 'pageLink_'+pageType, None)
			if button:
				self._buttons[pageType] = button
				button.clicked[bool].connect(lambda x, t=pageType: \
				                              self._mainWindow.setPage(t))
				self._setupHeaderButtonMenu(pageType, button)

		self.__dict__.update(self._buttons)

		self._setupProjectMenu()
		self._setupPageButtonMenu()

	def _setupProjectMenu(self):
		self._projectMenu = self.__ProjectMenuHackbang(self._header.centralwidget, None)
		self._projectMenu.signal_select_shit.connect(self.switchSHIT)

	def _setupPageButtonMenu(self):
		menu = _PagesMenu(self._header.pageLink_Pages, self._header)
		self._header.pageLink_Pages.setMenu(menu)
		self._header.pageLink_Pages.setMinimumWidth(63)
		self._header.pageButtonMenu = menu

	def _setupHeaderButtonMenu(self, code, button):
		button.contextMenuEvent = lambda event, et=code,  b=button: \
		                                     self.contextMenuEvent(et, event, button)

	def switchSHIT(self, project, page_type):
		self._mainWindow.setPage(page_type, project)

	def contextMenuEvent(self, entity_type, event, button):
		self._projectMenu.ENTITY_TYPE = entity_type
		self._projectMenu.exec_(event.globalPos())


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



class UrlMenu(QtGui.QMenu):
	copyLink_all = QtCore.Signal()
	copyLink_selected = QtCore.Signal()
	pasteLink = QtCore.Signal()
	def __init__(self, parent):
		super(UrlMenu, self).__init__(parent)
		import qshot.qt.qthelpers as qth
		qth.makeAction(self, 'Copy Link (all)',  lambda: self.copyLink_all.emit())
		qth.makeAction(self, 'Copy Link (selected)',  lambda: self.copyLink_selected.emit())
		qth.makeAction(self, 'Paste Link', lambda: self.pasteLink.emit())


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


def setup_fullscreen_button(window):
	def command(*x):
		if not getattr(window, 'FULLSCREEN', False):
			window.showFullScreen()
			button.setToolTip('Show in FullScreen')
			button.setStatusTip('Show in FullScreen')
			button.setIcon(qicons.actions.fullscreen_exit.getQIcon())
			window.FULLSCREEN = True
		else:
			window.showNormal()
			button.setToolTip('Return from FullScreen')
			button.setStatusTip('Return from FullScreen')
			button.setIcon(qicons.actions.fullscreen.getQIcon())
			window.FULLSCREEN = False

	button = qtw.PushButton(window, flat = True,
	                        fixedSize = (30, 16),
	                        objectName = window.objectName()+'/fullscreen_button',
	                        icon = qicons.actions.fullscreen.getQIcon(),
	                        tip = 'Show in FullScreen',
	                        clicked = command,
	                        APP = window.APP)
	return button
