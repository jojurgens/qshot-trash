# -*- coding: utf-8
'''
wing 5

the Enter key doesnt work

Unlike Wing4, the Exceptions tab auto-scrolls to the bottom, so you have to
scroll up every time to read the error message

Isn't it more logical that the message appears at the bottom. That way, you
can read the message and then look at the closest points in the stack, just
like the way the error is printed in Python. With errors that are deep down
in the call chain, you have to scroll way down to get to the closest items,
which are usually the most interesting ones

Dragging tabs to move them between splits is nice, but why can we still only
have a dockArea on one side of the main window. I always need to have another
window containing more panels open next to the main window and would much
prefer to have a single window with dockAreas on all sides

The window is emptied when selecting 'Use Vertical Splits'

It would be good to be able to exclude files and folders when searching the
entire project. There are often lots of folders containing decrepated code,
external code or stuff likee Qt ui file, that are jst useless noise in search
results, but still good to have in the project so that you can navigate to
them easily


'''
DOCKWIDGET_SETTINGS_HACK = True
WINDOW_SAVE_GEOMETRY = True
SHOW_DEBUG_TEXT = False

NO_CHROME = True # dont show window titlebar (alpha)

import os, sys, time
import pprint
print __file__ + '\n'

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

tm = time.time()
from qshot.qt import QtCore, QtGui
from qshot.qt.QtCore import Qt
print('Qt load: %s seconds' % round(time.time()-tm))

import qshot
from qshot.gui.splashscreen import SPLASH
SPLASH.showMessage('Loading Python scripts')

import qshot.gui.ui.qshot7_ui as qshot_ui
GAGAGAG = False

##import qshot.gui.ui.qshot6_ui as qshot_ui
##GAGAGAG = True
tm = time.time()
SPLASH.showMessage('Loading qshot.lib.qpath')
from qshot.lib.qpath import Path
SPLASH.showMessage('Loading qshot.qt.window')
import qshot.qt.window as qtwindow
SPLASH.showMessage('Loading qshot.qt.icons')
import qshot.qt.icons as qicons
SPLASH.showMessage('Loading qshot')
import qshot
SPLASH.showMessage('Loading loggers')
import qshot.loggers
SPLASH.showMessage('Loading qshot.config')
import qshot.config as CONFIG
SPLASH.showMessage('Loading qshot.gui.main_pages')
import qshot.gui.main_pages
SPLASH.showMessage('Loading qshot.gui.menus')
import qshot.gui.menus as menus
SPLASH.showMessage('Loading qshot.gui.misc')
import qshot.gui.misc as misc

import qconfig.environment.environment_setup as qenv

SPLASH.showMessage('Script load: %s seconds' % round(time.time()-tm, 4))



# ==============================================================================


class QshotWindow(qtwindow.MainWindow):
	_version_number = qshot.__version_number__
	_app_id = ('qScripts','CutListGui_%s%s' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))
	name = '%s (%s) DB 2' % (qshot.__window_title__, qshot.__qscripts_version__)
	windowIcon = qicons.film.clapper_blue

	__logname = 'qgui.QshotWindow'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
	__error = qshot.loggers.register_logger(__logname+'.signals').error

	_shotpage = ['Shot2','Shot']['maya' in sys.path]
	_sql_error = ''


	def __init__(self,
	             parent=None,
	             classes = None,
	             projectname='',
	             seqname='',
	             step='',
	             columns=None,
	             FUCK_YEAH = False,
	             playback_source='server',
	             no_chrome = NO_CHROME,
	             project_only = False,
	             **kwargs):
		self.__debug('CLEAR_LOGVIEW!')
		self.DICT = self.__dict__
		tm = time.time()

		if kwargs:
			print kwargs

		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True) # don't animate combo dropdown
		# self.viewport().setAttribute(Qt.WA_AlwaysShowToolTips)#self.viewport().setAttribute(Qt.WA_AlwaysShowToolTips)

		self.classes = classes or {}
		self.BETA = True
		self.no_chrome = no_chrome
		if project_only:
			self.no_chrome = False
		self.project_only = project_only
		sql_error = None#self._test_sql_connection() # empty if everything okay
		self.qsettings = self.get_settings()

		self.globalGridConfig = {
		    'showGridLines': self.qsettings['showGridLines'],
		    'hoverCells': self.qsettings['hoverCells'],
		    'sql_error': sql_error,

		    # Widgets that have registered for QSettings saving when main window
		    # is closed. This is formatted like: {'name':<QtGui.QWidget>}
		    # Entries are made by the respective widgets' constructors
		    'widget_save': {},

		    # previously saved widget settings
		    'widget_settings': self.qsettings['widgets'],

		    # not actually grid config, clean up later
		    'playback':{
		        'playback_format': self.qsettings['playback_format'],
		        'play_audio': self.qsettings['play_audio'],
		    }
		}
		self.globalGridConfig['id'] = id(self.globalGridConfig)

		self.projectname = projectname  or self.qsettings.get('projectname', '')
		self.projectname = self.projectname or CONFIG.default_project
		# todo: set the project menu right away, before window.show()

		self.FUCK_YEAH = FUCK_YEAH

		self.config = {
		    'FUCK_YEAH': FUCK_YEAH,
		    'playback_source': playback_source
		}

		self._beta = dict([(k.replace('beta_',''),v) \
		                   for k,v in self.get_settings().items() if 'beta' in k])

		self.window = self
		self.gui = self._init_ui_()

		qtwindow.MainWindow.__init__(self, parent, **kwargs)


		# window things
		self.setWindowTitle(self.name)
		if self.project_only:
			self.setWindowTitle('qShot Projects (beta)')


		# add the initial page
		initial_page = self.qsettings.get('page')
		initial_page = initial_page or 'Project'
		initial_page = 'Project' # always (for now)
		self.__debug('set initial page: %s' % initial_page)

		# update toolbar before show
		self._update_projectbutton(self.projectname)

		if 'maya' in sys.executable:
			self.__debug('show window early if in maya')
			self.show()

		self.pages.add_page(self.projectname, initial_page)
		self.pages.set_page(self.projectname, initial_page)

		self.panels = {}

		SPLASH.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))


	def setupUi(self, parent):
		self.__debug('')

		SPLASH.showMessage('Building GUI')

		# execute the auto generated Qt Designer UI file
		self.__debug('Execute ui file')
		self.gui.setupUi(self)

		# not supported: Show gui with light color scheme
		#self.setStyleSheet('border-color: red')
		#self.setAttribute(Qt.WA_TranslucentBackground);

		if not getattr(QtGui.QApplication.instance(), 'dark'):
			#QtGui.QApplication.setStyle('Plastique')
			palette = QtGui.QPalette()

			#self.gui.scrollArea.setStyleSheet('')
			#self.gui.frame.setStyleSheet('')

			for k, v in self.gui.__dict__.items():
				if k.startswith('pageLink_'):
					button = getattr(self.gui, k)
					button.setStyleSheet('')
					button.setPalette(palette)
					button.setFlat(True)
					button.setStyleSheet('''
						QPushButton{
						    color: rgb(40,40,40);
						}
						QPushButton:pressed {
						    background-color: #3c3c3c;
						}

						QPushButton:checked {
						    color: blue;
					        background-color: transparent;
						}

						/* QPushButton:default {
						    border-color: navy; make the default button prominent
						} */
					''')

			self.gui.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())
			self.gui.top_navBar_scrollArea.setStyleSheet('')
##
##			line = QtGui.QFrame()
##			line.setGeometry(QtCore.QRect(320, 150, 118, 3));
##			#line.setFrameShape( QtGui.HLine);
##			#line.setFrameShadow( QtGui.Sunken);
##			self.gui.verticalLayout.addWidget(line)

##		else:
##			self.gui.infoBox.setStyleSheet('background-color: rgb(55,55,55)')

		self.setup_pages()
		self.gui.verticalLayout.addWidget(self.pages)
		#verticalLayout_3.setContentsMargins(0,0,0,0)#ltrb

		#self.pages.setContentsMargins(0,0,0,0)
		#self.gui.frame.setContentsMargins(5, 2, 0, 12)

		#-----------------------------------------------------------------------

		#self._hide_stuff()
		#self._setup_sidebar()

		self.restoreWindowSettings()

##		self.gui.button_setView_columns.hide()
##		self.gui.button_setView_thumbnails.hide()
##		self.gui.menuBar.hide()
##		self.gui.scrollArea.hide()


		# ----------------------------------------------------------------------+

		if self.no_chrome:
			self.setWindowFlags(Qt.FramelessWindowHint)#Qt.CustomizeWindowHint)#
			#close_circle = qicons.actions.close_circle.getQIcon()
			self.resizeEvent = self._no_chrome_resizeEvent
			restartButtn = misc.setup_restart_button(__file__)
			fullscreenButtn = misc.setup_fullscreen_button(self)
			self.gui.horizontalLayout_3.insertWidget(1, fullscreenButtn)
			self.gui.horizontalLayout_3.insertWidget(1, restartButtn)
			#self.gui.infoBox_closeButton.setIcon(close_circle)
			#self.gui.menubarLayout = QtGui.QHBoxLayout(self.gui.titleBar)
			#self.gui.verticalLayout_2.addLayout(self.gui.menubarLayout)
		else:
			self.gui.windowButtons.hide()
			if GAGAGAG:
				self.gui.titleBar.hide()
			self.gui.menubarLayout = QtGui.QHBoxLayout(self.gui.centralwidget)
			if hasattr(self.gui, 'menubarLayout'):
				self.gui.verticalLayout.insertLayout(0, self.gui.menubarLayout)

		self.gui.projectCombo.hide()
		self.gui.toolMenu = menus.ConfigMenu(self.gui.centralwidget, self, self._app_id)
		self.gui.toolButton.setMenu(self.gui.toolMenu)

		# ----------------------------------------------------------------------
		# Glue mouseEvent methods to the top navbar (the pretty silvery one),
		# to allow dragging it in order to move the whole window
		def _mousePressEvent(widget, event):
			if event.button() == Qt.LeftButton:
				widget.moving = True
				widget.offset = event.pos()

		def _mouseMoveEvent(widget, event, parentWindow):
			if widget.moving:
				parentWindow.move(event.globalPos()-widget.offset)

		bar = self.gui.top_navBar_scrollAreaWidgetContents
		bar.moving = False
		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mouseMoveEvent = lambda event: _mouseMoveEvent(bar, event, self)

		# ----------------------------------------------------------------------


		if hasattr(self.gui, 'menuBar'):
			from qshot.qt.widgets.separator import Separator
			sep = Separator(self.gui.centralwidget)
			self.gui.verticalLayout.insertWidget(1, sep)

			self.gui.menubarLayout.addWidget(self.gui.menuBar)
			self.gui.menubarLayout.setMargin(0)
			self.gui.menubarLayout.setSpacing(0)
			self.gui.verticalLayout.setMargin(0)
			self.gui.verticalLayout.setSpacing(0)

			if self.no_chrome:
				self.gui.menubarLayout.addWidget(restart)
				spacerItem = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
				self.gui.menubarLayout.addItem(spacerItem)
			else:
				spacerItem = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
				self.gui.menubarLayout.addItem(spacerItem)
				self.gui.menubarLayout.addWidget(restart)

			self.url_field = QtGui.QLineEdit()
			self.url_field.setPlaceholderText('url')
			#self.url_field.setMinimumWidth(600)
			#self.url_field.setMaximumWidth(250)
			self.gui.menubarLayout.addWidget(self.url_field)
			self.gui.menubarLayout.addWidget(QtGui.QLabel('  '))

			KUK = QtGui.QLineEdit()
			KUK.setPlaceholderText('Search...')
			KUK.setMinimumWidth(100)
			KUK.setMaximumWidth(150)
			self.gui.menubarLayout.addWidget(KUK)
			self.gui.menubarLayout.addWidget(QtGui.QLabel('  '))


			fullscreen = QtGui.QPushButton()
			self.gui.menubarLayout.addWidget(fullscreen)
			fullscreen.setIcon(qicons.actions.fullscreen.getQIcon())
			fullscreen.setFlat(True)
			fullscreen.resize(16, 16)
			self.FULLSCREEN = False
			def FULLSCREN(*x):
				if not self.FULLSCREEN:
					self.showFullScreen()
					fullscreen.setIcon(qicons.actions.fullscreen_exit.getQIcon())
					self.FULLSCREEN = True
				else:
					self.showNormal()
					fullscreen.setIcon(qicons.actions.fullscreen.getQIcon())
					self.FULLSCREEN = False
			fullscreen.clicked.connect(FULLSCREN)


		if SHOW_DEBUG_TEXT:
			self.fuckThis = QtGui.QLabel()
			self.fuckThis.setTextFormat(QtCore.Qt.RichText)
			self.gui.verticalLayout_4.addWidget(self.fuckThis)


		if CONFIG.debug['show_layout_labels']:
			from qshot.gui.widgets import RotatedLabel
			self.gui.verticalLayout.insertWidget(0, QtGui.QLabel('gui.verticalLayout'))
			self.gui.horizontalLayout_2.insertWidget(0, QtGui.QLabel('gui.horizontalLayout_2'))

	def paintEvent(self, event):
		'''Draw border around window if no chrome'''
		super(QshotWindow, self).paintEvent(event)
		if self.no_chrome:
			rect = self.rect()
			x,y,w,h,l,r = rect.x(), rect.y(), rect.width(), rect.height(), \
				rect.left(), rect.right()
			painter = QtGui.QPainter()

			painter.begin(self)

			pen = QtGui.QPen(QtGui.QColor(30,30,30))
			pen.setWidth(1)
			painter.setPen(pen)

			painter.drawLine(x, y, x, h) # left
			painter.drawLine(w-1, y, w-1, h) # right
			painter.drawLine(x, h-1, w, h-1) # bottom

			painter.save()
			painter.restore()

	def setup_pages(self):
		self.pages = qshot.gui.main_pages.Pages(self.gui.centralwidget,
	                                            globalGridConfig = self.globalGridConfig)

		self.pages.set_window_title.connect(self.set_window_title)
		self.pages.set_url.connect(self.set_url)
		self.pages.view_selection_changed.connect(self.on_view_selection_changed)
		self.pages.show_panel.connect(self.show_panel)
		self.pages.database_error.connect(self.show_database_error)
		self.pages.set_pagebuttons_checkstate.connect(self._set_pagebuttons_checkstate)

		#self.show_processlist()


##	def _test_sql_connection(self):
##		self.__debug('')
##		SPLASH.showMessage('Connecting to database')
##		from qshot.sql.helpers import execute
##		if 'jj' in __file__:
##			processlist = execute('SHOW PROCESSLIST')
##		try:
##			processlist = execute('SHOW PROCESSLIST')
##		except Exception as err:
##			return '%s: %s' % (err.__class__.__name__, err)
##		return ''


	def show_database_connections(self):
		self.__debug('')
		from qshot.sql.helpers import execute
		processlist = execute('SHOW PROCESSLIST')
		hosts = {}
		for process in processlist:
			hostname = process['Host'].split('.')[0].split(':')[0]
			hosts.setdefault(hostname, 0)
			hosts[hostname] += 1

		text = '%i database connections\n' % (len(processlist))
		text += '\n'.join(['%s: %i'%(k,v) for k,v in hosts.items()])

		self.show_message('Database Connections', text)

	def __build(): pass

	def _init_ui_(self):
		self.__debug('execute ui file')
		return qshot_ui.Ui_MainWindow()


##	def _hide_stuff(self):
##		self.__debug('')
##		if hasattr(self, 'pageLink_Render'):
##			self.gui.pageLink_Render.hide()
##		if hasattr(self, 'pageLink_Render'):
##			self.gui.pageLinkSep_Take.hide()


##	def _setup_sidebar(self):
##		# totally decrepated old solan sidebar
##		return

##
##		# dockWidget
##		self.gui.dockWidget.setMaximumHeight(200)
##		self.gui.dockWidget.setGeometry(0,0,400,300)
##		self.gui.dockWidget.setMinimumHeight(200)
##		self.gui.dockWidget.setMaximumHeight(200)
##		QtGui.QApplication.processEvents()
##		self.gui.dockWidget.setMaximumHeight(2000)

##		self.gui.dockWidgetContents.resize(QtCore.QSize(100, 200))
##		self.gui.webView.setGeometry(0,0,400,300)
##		self.gui.dockWidgetContents.setGeometry(0,0,400,300)


	def show(self):
		self.__debug('')
		# if projectname isnt't passed by user, use same as last session
		# (stored in settings)
		projectname = self.projectname or self.getSetting('current_project', '')#PYSIDE
		#    or QtCore.toString(self.getSetting('current_project', ''))

		#self.gui.infoBox.hide()

		if projectname:
			self.__debug('set initial project to '+projectname)
			self.set_projectname(projectname)
		else:
			self.__debug('set initial project to PELLE (hack)')
			self.set_projectname(CONFIG.default_project)

##		if DOCKWIDGET_SETTINGS_HACK:
##			self.gui.dockWidget.setMinimumWidth(self.gui.dockWidget.WIDTH)
##			self.gui.dockWidget.setMaximumWidth(self.gui.dockWidget.WIDTH)
##			self.gui.dockWidget.setMinimumHeight(self.gui.dockWidget.HEIGHT)
##			self.gui.dockWidget.setMaximumHeight(self.gui.dockWidget.HEIGHT)

		self.__debug('call super show')
		#super(QshotWindow, self).show()
		self.showNormal()

		if self.project_only:
			self.gui.top_navBar_scrollArea.hide()
			self.gui.subTopBar.hide()

		QtGui.QApplication.processEvents()
		self.shown = True

##		if DOCKWIDGET_SETTINGS_HACK:
##			self.gui.dockWidget.setMinimumWidth(0)
##			self.gui.dockWidget.setMaximumWidth(2000)
##			self.gui.dockWidget.setMinimumHeight(0)
##			self.gui.dockWidget.setMaximumHeight(2000)

		SPLASH.hide()

		import qshot.gui.misc as misc

##		self.gui.infoBox_closeButton.setIcon(qicons.actions.close_circle.getQIcon())
##		self.gui.infoBox_closeButton.clicked.connect(lambda x: self.gui.infoBox.hide())
##		self.gui.infoBoxLabel.setText('qShot has been updated to '+qshot.__version_string__)

		#self.show_hide_updates_bar()

		#yweah = misc.CoolShit(None)
		#self.gui.verticalLayout_4.insertWidget(0, yweah)

		# show update info
		#import qshot.gui.misc as misc

##			try:
##				misc.show_updates(self.gui.centralwidget, qshot.__version_string__)
##			except:
##				pass

		if self.globalGridConfig['sql_error']:
			self.show_error('Database error',
			                ('Could not connect to the database.\n'
			                 'A lot of functionality will not be available.\n\n'
			                 'The error message was:\n' + self.globalGridConfig['sql_error']))

		if os.name=='posix' or 'nuke' in sys.executable.lower()\
		   or not getattr(QtGui.QApplication.instance(), 'dark'):
			for k in dir(self.gui):
				if 'pageLink_' in k and 'Sep' not in k:
					widget = getattr(self.gui, k)
					widget.setMinimumWidth(widget.width()+10)

		# copy rfv, imagemagick etc locally
		qenv.qt_checkout_required_programs(self.gui.centralwidget)


	def show_hide_updates_bar(self):
		self.gui.infoBox.hide()
		raise Exception('desecrated')
		SHOW_UPDATES = False
		if SHOW_UPDATES:
			def show_updates(*x):
				self.gui.infoBox.hide()
				misc.show_updates(self.gui.centralwidget, qshot.__version_string__)
				self.qsettings['changeLogRead'] = qshot.__version_number__

			self.gui.infoBox_closeButton.clicked.connect(lambda x: self.gui.infoBox.hide())
			self.gui.infoBox_whatsNewButton.clicked.connect(lambda x: show_updates())

			if self.qsettings['changeLogRead']==qshot.__version_number__\
		       or 'jj' not in __file__:
				self.gui.infoBox.hide()
		else:
			self.gui.infoBox.hide()


	if SHOW_DEBUG_TEXT:
		def set_debug_text(self, text=''):
			if text:
				self.fuckThis.setText(text)
			elif text is False:
				self.fuckThis.setText('')
			else:
				model = self.current_page().model()
				self.fuckThis.setText('sorting: %s, grouping: %s' \
			                          % (model.modelSortConfig, model.modelGroupBy))
				##		'colname: %s - sortBy: %s/%s: %s, sortTaskBy: %s' \
				##		                % (colname, model.modelSortBy[0],
				##		                   ('asc','desc')[model.modelSortBy[1]==Qt.DescendingOrder],
				##		                   model.modelSortBy[0],
				##		                   model.modelSortConfig))
	else:
		def set_debug_text(self, text=''):
			pass


	def set_url(self, YEAH):
		self.url_field.setText(str(YEAH))
		self.url_field.setToolTip('<pre>%s</pre>'%pprint.pformat(YEAH))


	def set_window_title(self, info='', selected=None):
		self.__debug('')
		return
		title = qshot.__window_title__

		if self.project_only:
			self.setWindowTitle('qShot Projects')

		#if selected:
		info = self.current_page().get_info(selected)

		if info:
			title += '  -  '+info

		self.setWindowTitle(title)


	def __slots(): pass


	def initSlots(self):
		#self.signals_slots = Connections(self)
		self.__debug('QshotWindow > super')
		super(QshotWindow, self).initSlots()
		self.__debug('super > QshotWindow')

		# linkbar
		self.gui.pageLink_Project.clicked.connect(
		    lambda x:self.pages.set_page(self.projectname, 'Project'))

		self.gui.pageLink_User.clicked.connect(
		    lambda x:self.pages.set_page('', 'User'))

		self.gui.pageLink_Sequence.clicked.connect(
		    lambda x:self.pages.set_page(self.projectname, 'Sequence'))

		self.gui.pageLink_Sequence.clicked.connect(
		    lambda x:self.pages.set_page(self.projectname, 'Sequence'))

		self.gui.pageLink_Shot.clicked.connect(
		    lambda x:self.pages.set_page(self.projectname, 'Shot'))

		self.gui.pageLink_Cut.clicked.connect(
		    lambda x:self.pages.set_page(self.projectname, 'Cut'))

		if hasattr(self.gui, 'pageLink_Take'):
			self.gui.pageLink_Take.clicked.connect(
			    lambda x:self.pages.set_page(self.projectname, 'Take'))

		if hasattr(self.gui, 'pageLink_Shotgun'):
			self.gui.pageLink_Shotgun.clicked.connect(
			    lambda x:self.pages.set_page(self.projectname, 'Shotgun'))

		if hasattr(self.gui, 'pageLink_Render'):
			self.gui.pageLink_Render.clicked.connect(
			    lambda x:self.pages.set_page(self.projectname, 'Render'))

##		if hasattr(self.gui, 'pageLink_Project'):
##			self.gui.pageLink_Project.clicked.connect(
##			    lambda x:self.pages.set_page(self.projectname, 'Project'))
##			self.gui.pageLink_User.clicked.connect(
##			    lambda x:self.pages.set_page(self.projectname, 'User'))

		self.gui.projectCombo.projectChanged.connect(self.set_projectname)

		def _toggle_project(*x):
			if self.projectname=='solan':
				self.set_projectname('pelle2')
			else:
				self.set_projectname('solan')
		self.gui.logoButton.clicked.connect(_toggle_project)

		self.closeEvent = self.closeEvent

		self.initHotkeys()

		# main window actions
		self.gui.actionRestore_Defaults.triggered.connect(self.restore_settings)

		self.gui.actionShow_Log_Window.triggered.connect(
		    lambda: os.startfile(qshot.rootdir_qscripts + '/external/logview/logview2.pyw'))

		self.gui.actionShow_Database_Connections.triggered.connect(
		    lambda: self.show_database_connections())

		self.gui.actionCreateProject.triggered.connect(
		    lambda: os.startfile((qshot.rootdir + '/apps/create_project/create_project_gui.pyw')))

		self.gui.actionCreateUser.triggered.connect(
		    lambda: self.show_create_entity_dialog('User'))

	def show_create_entity_dialog(self, entity_type):
		self.__debug('')
		import qshot.gui.create_entities as cr
		#reload(cr)
		dialog = cr.show_dialog(self.gui.centralwidget, entity_type)

##		dialog.after_save.connect(self._on_saved)
##		dialog.shotgun_submit_done.connect(
##		    lambda: self.load('shotgun_submit_done', clear=False))


	def initHotkeys(self):
		# we just use functions instead of lambdas a few places so we can set breakpoint
		def seqPromp(*x):
			self.current_page()._set_seq_combo_focus()

		self.hotkey_actions = (
		    ('Ctrl+Space', lambda: self.cmd_play(),                 'Play all in Rv'),
		    ('Space',      lambda: self.cmd_play(True),             'Play selected in Rv'),

		    ('Ctrl+Left',  lambda: self.current_page().set_sequence_prev(), 'Go to previous sequence (left arrow button)'),
		    ('Ctrl+Right', lambda: self.current_page().set_sequence_next(), 'Go to next sequence (right arrow button)'),

		    ('-','-','-'),
		    ('Q',          seqPromp, 'Set focus to Sequence menu. (Type Q, then a sequence number and hit tab or enter)'),
		    ('-','-','-'),

		    ('Alt+1',      lambda: self.current_page().set_step(1), 'Select first pipeline step in step menu'),
		    ('Alt+2',      lambda: self.current_page().set_step(2), 'Select second pipeline step in step menu'),
		    ('Alt+3',      lambda: self.current_page().set_step(3), 'Select third pipeline step in step menu'),
		    ('-','-','-'),

		    ('Alt+Q',      lambda: self.pages.set_page('Sequence'),       'Go to Sequence page'),
		    ('Alt+S',      lambda: self.pages.set_page('Shot'),           'Go to Shot page'),
		    ('Alt+T',      lambda: self.pages.set_page('Take'),           'Go to Take page (solan)'),
		    ('Alt+R',      lambda: self.pages.set_page('Render'),         'Go to Render page'),
		    ('-','-','-'),

		    ('F1',         self.show_help, 'Show Help'),
		    #('F5',         self.reload_page, 'Reload'),
		    #('Ctrl-R',     reload_page, 'Reload'),
		    ('-','-','-'),

		    ('Alt+O',      lambda: self.set_projectname('solan'), 'Show Solan'),
		    ('Alt+P',      lambda: self.set_projectname('pelle2'),'Show Pelle2'),

		    ('Esc', None, 'Deselect rows'),
		    ('Backspace',  lambda: self.__debug('CLEAR_LOGVIEW!'), 'Debug stuff'),

		    #('Ctrl+S',     self.sidebar.save, 'Save Changes (Solan shots only)'),
		)


		# hotkey actions
		for hotkey, callback, x in self.hotkey_actions:
			if hotkey=='-' or callback is None:
				continue
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

		def set_thumbnail_size(sz):
			self.__debug('set_thumbnail_size %i'%sz)
			self.current_page()._set_thumbnail_size(sz)


	def _on_changed_beta_settings(self, name, value):
		self.__debug('')
		name = str(name)
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('beta_'+name, value)
		self._beta[name] = value

		if name == 'projectpaths':
			self.current_page().load('main._on_changed_beta_settings')


	def __pages(self):
		pass

	# linkbar
	def set_projectname(self, projectname):
		self.__debug('')
		self.set_window_title('')
		projectname = str(projectname)

		current_page = self.current_page()

		self.projectname = str(projectname)
		self.gui.projectCombo.setValue(projectname, blockSignals=True)
##		self.gui.pageLinkSep_Shot.setVisible(self.projectname=='solan')
##		self.gui.pageLink_Cut.setVisible(True)
##		self.gui.pageLinkSep_Cut.setVisible(False)
##		if hasattr(self.gui, 'pageLink_Take'):
##			self.gui.pageLink_Take.setVisible(self.projectname=='solan')
##			self.gui.pageLinkSep_Take.setVisible(False)#self.projectname=='solan')

		self._update_projectbutton(projectname)

		if current_page.type in ('Project', 'User', 'Render', 'Machines'):
			pass # single page (use setting)
		else:
			self.pages.set_page(self.projectname, 'Shot')

		if hasattr(self, 'url_field'):
			self.url_field.setText('p=%s'%projectname)


##			# quickhack
##			if current_page.__class__.__name__=='ShotPage2' and projectname!='solan':
##				self.pages.set_page('Shot2')
##			else:
##				self.pages.set_page(current_page.type)


	def _update_projectbutton(self, projectname):
		self.__debug('')
		icon1 = QtGui.QIcon()
		if projectname=='solan':
			icon1.addPixmap((qicons.ICONS + 'icons/qvisten/ludvig.png').getQPixmap(), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		else:
			icon1.addPixmap(QtGui.QPixmap((qicons.ICONS + 'icons/qvisten/pelle.png').getQPixmap()), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		#self.gui.logoButton.setIcon(icon1)
		QtGui.QApplication.processEvents()


	# linkbar
	def _set_pagebuttons_checkstate(self, currentpage):
		currentpage = str(currentpage)
		self.__debug('')
		pageLink_buttons = dict((name,widget) for name, widget in self.gui.__dict__.items() \
		                        if name.startswith('pageLink'))
		for name, widget in pageLink_buttons.items():
			#if hasattr(self.gui, 'pageLink_%s' % butt):
			#	getattr(self.gui, 'pageLink_%s' % butt).setChecked(butt==currentpage)
			widget.setChecked(name=='pageLink_'+currentpage)
			if name=='pageLink_'+currentpage:
				print 'pageLink_'+name, name=='pageLink_'+currentpage


##		if currentpage.startswith('Shot'):
##			self.gui.pageLinkSep_Shot.setChecked(True)

##		if self.globalGridConfig['sql_error']:
##			for butt in ('Project', 'User', 'Take'):
##				try:
##					getattr(self.gui, 'pageLink_%s' % butt).hide()
##					getattr(self.gui, 'pageLinkSep_%s' % butt).hide()
##					getattr(self.gui, 'pageLinkSep_Shot').hide()
##				except:
##					pass


	def current_page(self):
		return self.pages.current_page()

	#---------------------------------------------------------------------------

	def __save_restore_setting(self):
		pass

	def closeEvent(self, event):
		self.__debug('')
		self.settingsWrite()

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs,
			# so as not to write the current setting over again.
			self.__debug('Cancel settingsSave')
			event.accept()
			return

		for etype, project_pages in self.pages.pages.items():
			if isinstance(project_pages, dict):
					for page in project_pages.values():
						page.settings_save()
			elif project_pages:
				project_pages.settings_save()

		event.accept()


	def get_settings(self):
		self.__debug('')

		qsettings = QtCore.QSettings(*qshot.__id__)
		settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())

		qsettings.beginGroup("MainWindow") # gotta clean this shit up, man
		settings.update(dict((k, qsettings.value(k)) for k in qsettings.allKeys()))
		settings['MainWindow'] = dict((k, qsettings.value(k)) for k in qsettings.allKeys())
		qsettings.endGroup()

		required = ('window_geometry', 'window_state', 'version', 'projectname',
		            'changeLogRead', 'page', 'changeLogRead', 'hoverCells')
		for k in required:
			settings[k] = settings.get(k)

		settings['showGridLines'] = settings.get('showGridLines', True)
		settings['playback_format'] = settings.get('playback_format', 'proxy')
		settings['play_audio'] = settings.get('play_audio', True)

		qsettings.beginGroup('widgets')
		settings['widgets'] = dict((k,qsettings.value(k))\
		                           for k in qsettings.allKeys())

		return settings


	def settingsWrite(self):
		self.__debug('')
		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if that's the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')

			settings = QtCore.QSettings(*qshot.__id__)
			return

		settings = QtCore.QSettings(*qshot.__id__)

		settings.setValue('showGridLines',  self.globalGridConfig['showGridLines'])
		settings.setValue('hoverCells',     self.globalGridConfig['hoverCells'])
		settings.setValue('play_audio',     self.globalGridConfig['playback']['play_audio'])
		settings.setValue('playback_format',self.globalGridConfig['playback']['playback_format'])

		settings.setValue('version', qshot.__version_number__)
		settings.setValue('projectname', self.projectname)
		settings.setValue('page', self.current_page().type)
		settings.setValue('changeLogRead', self.qsettings['changeLogRead'])

		settings.beginGroup('MainWindow')
		settings.setValue('window_geometry', self.saveGeometry())
		settings.setValue('window_state', self.saveState(1))

		settings.endGroup()

		prjdetails = self.pages.pages['Project'].gui.gui
		settings.setValue('project_splitters', {
		    'splitter1_geo': prjdetails.grid_subtabs_splitter.saveGeometry(),
		    'splitter1_state': prjdetails.grid_subtabs_splitter.saveState(),
		    'splitter2_geo': prjdetails.grid_details_splitter.saveGeometry(),
		    'splitter2_state': prjdetails.grid_details_splitter.saveState()})

		SETTINGS = qshot.gui.settings.Settings(self.gui.centralwidget)
		#self.gui.
		SETTINGS.save()


	def restore_settings(self):
		self.__debug('')

		self.restoreWindowSettings()
		settings = QtCore.QSettings(*qshot.__id__)
		settings.clear()
		self._RESTORED_DEFAULTS = True

		QtGui.QMessageBox.information(self.gui.centralwidget,
				                'Restored grid defaults',
				                'Restart qShot to see changes',
				                QtGui.QMessageBox.Ok)


	def restoreWindowSettings(self):
		if self.qsettings['window_geometry']:
			self.restoreGeometry(self.qsettings['window_geometry'])
			self.restoreState(self.qsettings['window_state'], 1)


	#---------------------------------------------------------------------------
	def __show_stuff(self):
		pass

	def show_message(self, title, message):
		self.__debug('')
		QtGui.QMessageBox.information(self.gui.centralwidget, title,  message,
		                              QtGui.QMessageBox.Ok)

	def show_error(self, title, message):
		self.__debug('')
		QtGui.QMessageBox.critical(self.gui.centralwidget, title,  message,
		                           QtGui.QMessageBox.Ok)

	def show_database_error(self, err):
		self.__debug('')
		if isinstance(err, (list, tuple)):
			err = err[0]
		from qlib.error_handling import stacktrace
		trace = stacktrace(err)
		print '\n'.join(trace)

		from qshot.qgrid._dependencies.window2 import Dialog

		win = Dialog(self,
		             title='Database Error',
		             text='\n'.join(trace),
			         buttons=False,
			         width=400, height=200, font='courier',
			         horizontalLayout=False)
		win.layout.insertWidget(0,
		        QtGui.QLabel(("A database error has ocurred. Please wait a few seconds and try again.\n"
		                      "If the problem persists, email the message below to jo@qvisten.no and restart qShot.\n")))
		win.show()

	def show_stacktrace(self, err):
		self.__debug('')
		if isinstance(err, (list, tuple)):
			err = err[0]
		from qlib.error_handling import stacktrace
		trace = stacktrace(err)
		print '\n'.join(trace)

		from qshot.qgrid._dependencies.window2 import Dialog

		win = Dialog(self,
		             title='Python Error',
		             text='\n'.join(trace),
			         buttons=False,
			         width=620, height=400, font='courier',
			         horizontalLayout=False)
		win.layout.insertWidget(0,
		        QtGui.QLabel(("An error has ocurred.\n"
		                      "Please email the message below to jo@qvisten.no and restart qShot.\n")))
		win.show()


	def show_question(self, title, message):
		self.__debug('')
		reply = QtGui.QMessageBox.question(self.gui.centralwidget,
		                        title, message,
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)

		return reply==QtGui.QMessageBox.Yes


	def show_help(self, *x):
		self.__debug('')
		html = '<b>HotKeys:</b><br><table>'
		for hotkey, x, text in self.hotkey_actions:
			if hotkey=='-':
				html += '</table><hr color=grey><table>'
				#html += '</table><table style="color: grey" width=100%><tr><td></td></tr><table>'
			else:
				html += '<tr><td width=100>%s</td><td>%s</td></tr>' % (hotkey, text)
		html += '</table>'
		self.textWindow('Help', html, font='')


	def show_panel(self, what):
		self.__debug('')
		import qshot.gui.infopanels as infopanels
		what = str(what)
		panel_args = {'parent': self.gui.centralwidget,
		              'buttons': False, 'app_id': self._app_id,
		              'width': 500, 'height': 680}

		if hasattr(self.panels, what):
			self.panels[what]['window'].show()
		else:
			if what=='render':
				panel = infopanels.FootagePanel(title='Render Info', **panel_args)
				self.panels[what] = {
				    'gui': panel,
				    'show_on_page': ['Shot'],
				    'show_with_project': []
				}
				self.update_info_windows(panel)

			if what == 'take':
				panel = infopanels.TakePanel(title='Take Info', **panel_args)
				self.panels[what] = {
				    'gui': panel,
				    'show_on_page': ['Take'],
				    'show_with_project': []
				}
				# silly signal must be on main gui
				# TakePanel should have been owned by EntityPage
				panel.play_take.connect(self._play_take)

		rows = self.current_page().view().getSelected()
		for window in self.panels.values():
			if window['gui'].isVisible():
				window['gui'].update(rows)


	def on_view_selection_changed(self, selected):
		tm = time.time()
		self.__debug('on_view_selection_changed() START')
		# update any visible info_windows (panels)
		# selected, as passed by, view.selectedSIgnal, is dict of stuff.
		# Should it be just indexes?
		selected = [s for s in selected if not s.treeItemx.isGroupingRow]
		self.update_info_windows(selected)
		if hasattr(self, 'sidebar') and self.sidebar.isVisible():
			self.sidebar.update(selected)

		info = self.current_page().get_info(selected)
		self.set_window_title(selected=selected)
		self.set_debug_text()
		self.__debug('on_view_selection_changed() DONE: %s sec' % round(time.time()-tm))


	def update_info_windows(self, what, rows=None):
		self.__debug('')
		rows = rows or self.current_page().view().getSelected()
		current_pagetype = self.current_page().type
		windows = []
		for window in self.panels.values():
			if window['gui'].isVisible():
				window['gui'].update(rows)

	#---------------------------------------------------------------------------

	def __commands(self):
		pass


	def _play_take(self, takename=None):
		self.__debug('')
		shotlist = self.current_page().SHOTLIST.play_takes(takenames=[str(takename)])

	def cmd_play(self, slected_only=False):
		self.__debug('')
		self.current_page().cmd_play(slected_only)


	def cmd_export_csv(self):
		self.__debug('')
		from qshot.lib.dicts import odict
		page = self.current_page()
		data_orig = page.SHOTLIST.extract(deepcopy=True)
		data = []
		for d in data_orig:
			if d['status']=='ip':
				continue
			dd = odict()
			for k in ('name', 'sequence', 'shot', 'layer', 'take'):
				dd[k] = d[k]
			#dd['finished'] = d['finished']
			#dd['path'] = d['image_sequence'].replace('N:/solan/footage/takes.csv','')
			#dd['notes'] = d['notes']
			#data.append(dd)
			d['imseq_status'] = d['imseq']['status']
			d['missing_frames'] = d['imseq']['missing_frames']
			#d['synced'] = d['synced']['value']

			for k in ('tech', '_sql', '_source_obj', 'imseq', 'image_sequence_info',
			          'seconds', 'cut_duration', 'audio', 'nicename'):
				d.pop(k, None)

			#if 'imseq' in d:# and '_sql' in d['imseq']:
			#	d['imseq'] = d['imseq'].copy()
			#	d['imseq'].pop('_sql', None)
			d.pop('imseq_info', None)
			d.pop('imseq_info', None)
			data.append(d)

		from qshot.sql.util.write_csv import write_csv
		csv = Path('N:/solan/footage/reports/takes.csv').append_date(now=True)
		try:
			write_csv(
			    fieldnames = data[0].keys(),
			    dictrows = data,
			    filename = csv)
		except Exception as err:
			page.show_error(title = err.__class__.__name__,
			                err = err)

		csv.startfile()
		QtGui.QMessageBox.information(self, 'Happy Monkey',
		                              'Set Separator options to tab when opening in OpenOffice',
		                              QtGui.QMessageBox.Ok)

	#def mousePressEvent(self, event):
	#	focused_widget = QtGui.QApplication.focusWidget()
	#	print focused_widget


def makeIconButton(owner, layout=None, text='', icon=None, slot=None,
                   flat=True, iconWidth=16, iconHeight=16, enabled=True, tooltip=''):
	button = QtGui.QPushButton(owner)
	button.setText(text)
	if icon:
		button.setIcon(icon.getQIcon())
		button.setIconSize(QtCore.QSize(iconWidth, iconHeight))
	button.setFlat(flat)

	if layout:
		layout.addWidget(button)

	if slot:
		button.clicked.connect(slot)

	button.setEnabled(enabled)

	if tooltip:
		button.setToolTip(tooltip)
		button.setStatusTip(tooltip)
	return button





def main():
	cuts = QshotWindow.launch(dark=True)

if __name__=='__main__':
	cuts = QshotWindow.launch(dark=True)


