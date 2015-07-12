import os, sys, time
"""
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
"""
import qshot
from qshot.qt import QtCore, QtGui, Qt, __version__
import qshot.ui.qshot_header_ui as qshot_ui
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.gui.misc as misc
import qshot._config as CONFIG
import qshot.icons2 as qicons
import qshot.configg.gui as config_gui
from qshot import Path
##import qshot.gui.misc as misc
#from qshot.gui.main import *

extra_header_shit = os.getenv('USERNAME') in ('jo','joju')
SOLAN_KNUTSEN_HEADERCOLOR = False# 'qshot-dev' in __file__
SHOW_RELOADBUTT = 1
SHOW_RESTARTBUTT = True
SHOW_DUPE_BUTTON = True
SHOW_SAVEBUTT = extra_header_shit
SHOW_DB_WARNING = True
NOTE_COUNT_THREAD = True
NO_CHROME = False
NO_CHROME_HOTSPOTS = False


class Header(qshot_ui.Ui_MainWindow):
	def __init__(self, parent, no_chrome):
		self._parent = parent
		self = self
		self.no_chrome = no_chrome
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
		self._whatev = _GuiWhatever(self, self)

		self.headerButtons = _HeaderButtons(self)

		self._setup_buttons_stylesheet()
		self._setup_chrome()
		#self._setupHeaderButtons()
		#self._setupHeaderButtonsMenu()

		self._add_projectMenu()
		self._add_toolMenuButton()
		self._setup_dragging()
		self._debug_stuff()
		self._hide_stuff()
		self._set_stylesheet()
		self._adjust_button_widths()

		if SHOW_DB_WARNING:
			self._add_test_db_warning()

		self.loginButton.setup(self._parent) # hacky, should use signals
		self.loginButton.signal_userSelected.connect(lambda x: self.set_note_count())

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())


		self._whatev.fistfuck()

		self.button_open_projectdir.setIcon(qicons.folder_open.getQIcon())
		self.button_open_projectdir.clicked[bool].connect(self._open_projectdir)

		self.noteCountLabel.setup(self._parent)
		if NOTE_COUNT_THREAD:
			self.noteCountLabel.noteCountThread.start()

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



	def copyPasteUrlCommand(self, what):
		self._parent.currentPage()._command_delegator(what, {})

	def _showTakesLink(self, state):
		self.pageLink_Take.setVisible(state)
		self.pageLinkSep_Take.setVisible(state)


	def _setup_chrome(self):
		if SHOW_DUPE_BUTTON:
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

		if SHOW_SAVEBUTT:
			savButt = QtGui.QPushButton()
			savButt.setFlat(True)
			savButt.setIcon(qicons.actions.save_grey.QIcon)
			savButt.clicked.connect(lambda *x: self._parent.settingsWrite())
			self.horizontalLayout_3.insertWidget(1, savButt)
		if SHOW_RELOADBUTT:
			reloadButtn = misc.setup_reload_button(__file__)
			self.horizontalLayout_3.insertWidget(1, reloadButtn)
		if extra_header_shit:
			wingButton = QtGui.QPushButton()
			wingButton.setIcon(qicons.Icon(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\icons\wingIDE.png").getQIcon())
			wingButton.setFlat(True)
			wingButton.resize(30, 16)
			self.horizontalLayout_3.insertWidget(1, wingButton)
			wingButton.clicked.connect(misc.wingDebug)

		helpButton.clicked[bool].connect(lambda x: self._parent.pages.setPage(None, 'Help'))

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

			self.horizontalLayout_3.insertWidget(7, self.loginButton)
			self.horizontalLayout_3.insertWidget(8, self.toolButton)
			#self.horizontalLayout_3.insertWidget(9, self.button_open_projectdir_2)
			self.button_open_projectdir_2.setMenu(linksMenu(self))

			self.menubarLayout = QtGui.QHBoxLayout(self.centralwidget)
			if hasattr(self, 'menubarLayout'):
				self.verticalLayout.insertLayout(0, self.menubarLayout)

		def show_qtray_man(parent, button):
			import qshot.apps.qtray.launcher as launcher
			launcher.buildParentedLauncher(parent, button)

		qtrayIcon = qicons.qvistenIcons.qvistenGreen
		if 'qshot-dev' in __file__.lower():
			qtrayIcon = qicons.qvistenIcons.qvistenRed
		elif '/qshot/' not in __file__:
			qtrayIcon = qicons.qvistenIcons.qvistenYellow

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

		self.toolMenu = misc.ConfigMenu(self._parent,
		                                self._parent, self._parent._app_id)
		self.toolButton.setMenu(self.toolMenu)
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
				#event.ignore()
				self._parent.toggleMaximize(restorePosition=False)
				return
			if widget.moving:
				#print event.pos(), QtGui.QCursor.pos()
				#offset = [QtCore.QPoint(0,0),widget.offset][self.no_chrome]
				offset = widget.offset
				if not self.no_chrome:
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
		self.pageLink_Home.hide()
		self.pageLinkSep_Home.hide()
		self.pageLink_Take.hide()
		self.pageLinkSep_Take.hide()
		self.pageLink_Task.hide()
		self.pageLinkSep_Task.hide()

		if qshot.EXECUTABLE in ('hiero', 'nuke'):
			self.top_navBar_scrollArea.hide()
			for k in ('Overview','Asset','Assetfile'):
				if hasattr(self, 'pageLinkSep_'+k):
					getattr(self, 'pageLinkSep_'+k).hide()
				getattr(self, 'pageLink_'+k).hide()
			self.pageLinkSep_Movie.hide()
			self.widget.setMaximumHeight(30)
			self.previousButton.hide()
			self.nextButton.hide()
			self.menu_frame.hide()

			#self.horizontalLayout_4.addWidget(self.loginButton)
			self.horizontalLayout_4.addWidget(self.toolButton)
			self.toolButton.setIcon(qicons.actions.config.QIcon)
			self.toolButton.setStyleSheet("""QPushButton{color:rgb(164,164,164);
				                                         background-color: transparent;}
				                             QPushButton:hover{color:orange;}""")

		self.pageLink_Scene.hide()
		self.pageLinkSep_Scene.hide()

		self._whatev.leftLinkButton(self.qshotButton)
		self.pushButton.hide()

		#else:
		#	self.qshotButton.hide()


##		if qshot.EXECUTABLE=='maya':
##			self.top_navBar_scrollArea.hide()
##			self.widget.setMaximumHeight(29)

		if qshot._SESSION['location'] == 'grini':
			self.pageLink_Overview.hide()
			self.pageLinkSep_Overview.hide()
			self.pageLink_MyTasks.hide()
			self.pageLinkSep_Task_2.hide()
			self.pageLinkSep_Pages.hide()
			self.pageLink_Pages.hide()
			self.pageLink_Version.hide()
			self.pageLinkSep_Version.hide()


	def _set_stylesheet(self):
		self.top_navBar_scrollArea.setStyleSheet(CONFIG.look['stylesheets']['header'])
		self.subTopBar.setStyleSheet(CONFIG.look['stylesheets']['header_subBar'])

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())


	def _setup_buttons_stylesheet(self):
		for k, v in self.__dict__.items():
			if k.startswith('pageLink_'):
				button = getattr(self, k)
				if isinstance(button.parent(), QtGui.QFrame):
					button.setStyleSheet(CONFIG.look['stylesheets']['subheader_buttons'])
				else:
					button.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])

		if not getattr(QtGui.QApplication.instance(), 'dark', True):
			for k, v in self.__dict__.items():
				if k.startswith('pageLink_'):
					button = getattr(self, k)
					#button.setPalette(palette)
					button.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])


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
			#self.logoButton.setIcon(qicons.qvisten.cow_big.getQIcon())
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
	def setCheckedLink(self, pageType, blockSignals=True):
		name = 'pageLink_'+pageType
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

	@qshot.catch_errors2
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
	qth.makeAction(fitteMENY, 'Gallery',  lambda: qw.setPage('Assetfile'))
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
		signal_select_shit = QtCore.pyqtSignal(dict, str)
		def _on_project_selected(self, project, icon):
			name = project['name'].replace('&','&&')
			self.signal_select_shit.emit(project, self.ENTITY_TYPE)

	def __init__(self, header):
		self._header = header
		self._mainWindow = header._parent

		self._buttons = {}
		for pageType in ('Home', 'Project', 'MyTasks', 'User', 'Note', 'Assetfile',
		            'Overview', 'Asset', 'Sequence', 'Scene', 'Shot', 'Task', 'Version',
		            'Cut', 'Take', 'Movie'):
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


class _GuiWhatever(object):
	def __init__(self, parent, owner):
		self.parent = parent
		self.owner = owner

	def leftLinkButton(self, button):
		button.setMenu(linksMenu(self.parent))
		button.setText('')
		button.setFixedWidth(50)
		button.setIcon(qicons.icons.link.QIcon)

	def fistfuck(self):
		self = self.parent
		self.urlMenu = UrlMenu(self.centralwidget)
		if hasattr(self, 'linkButton'):
			self.linkButton.setMenu(self.urlMenu)
			self.urlMenu.copyLink_all.connect(     lambda: self.copyPasteUrlCommand('copyLink_all'))
			self.urlMenu.copyLink_selected.connect(lambda: self.copyPasteUrlCommand('copyLink_selected'))
			self.urlMenu.pasteLink.connect(        lambda: self.copyPasteUrlCommand('pasteLink'))


"""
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




# DEPRECATED:


##		self._setup_bookmarks_menu()
##
##	def _setup_bookmarks_menu(self):
##		self._bookmarkMenu = BookmarkMenu(self.centralwidget, self._parent)
##		self.pushButton.setMenu(self._bookmarkMenu)


##		self.history_menu = HistoryMenu(self._parent)
##		self.previousButton.setContextMenuPolicy(Qt.CustomContextMenu )
##		self.previousButton.customContextMenuRequested.connect(self.history_menu.showMenu)
		#self.previousButton.setIcon(qicons.arrow.thin_left_12.getQIcon())
		#self.nextButton.setIcon(qicons.arrow.thin_right_12.getQIcon())
