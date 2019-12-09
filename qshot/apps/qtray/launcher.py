import os, sys, time, subprocess
from functools import partial

import os, socket
import __main__
TM = time.time()
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	os.environ['QTRAY_LOGGING'] = '1'
# ------------------------------------------------------------------------------

import qshot
from qshot import _PYTHON, _PYTHONW
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.widgets.separator import Separator
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.apps.qtray.stuff as stuff
import qshot.apps.qtray.launcher_config as cnf
import qshot.apps.qtray.program_env_menu as env_menu
import qshot.apps.qtray.ui.launcher_ui as ui
import qshot.loggers2 as loggers

if __name__=='__main__':
	_qslogger = loggers.getLogger('qshot')
	_qslogger.setLevel(1)
	if 'logview' in sys.argv:
		loggers.addSocketHandler()

LOG = loggers.getLogger('qshot.qtray.launcher')


POPUPWIDGET = (__name__!='__main__'
               and not getattr(__main__, 'CX_FREEZE', False))
POPUP_MAXIMUM_WINDOW_WIDTH = 273
POPUP_MAXIMUM_WINDOW_HEIGHT = 590

QSETTINGS_ID = ('qscripts', 'qlaunch-3.0-beta51o')
PROJECTMENU_TEST = False

if POPUPWIDGET:
	import qshot.qt.projexui.xpopupwidget as xpopupwidget
	class _base(xpopupwidget.XPopupWidget):#, ui.Ui_MainWindow):
		def __init__(self, *args, **kwargs):
			super(_base, self).__init__(*args, **kwargs)
			self._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
			self._scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
			self._resizable = False
			self._sizeGrip.hide()
			self._leftSizeGrip.hide()
else:
	class _base(QtGui.QMainWindow):#, ui.Ui_MainWindow):
		pass

class QLaunch(_base):
	_buttons_with_click_command = ('qshot2','qshot3','qwiki', 'maya', 'mayaBETA',
	                               'nuke', 'houdini', 'qube')

	def __init__(self, parent=None, standalone=POPUPWIDGET,
	             solan=True, moveStuffLala=True, cx_freeze=False, trayWidget=None):
		super(QLaunch, self).__init__(parent)
		LOG.info('')
		self.layout().setMargin(0)
		self.DICT = self.__dict__
		self._moveStuffLala = moveStuffLala
		self._cx_freeze = cx_freeze
		self._trayWidget = trayWidget
		if cx_freeze:
			global POPUPWIDGET
			POPUPWIDGET = False

		self.platform = 'win'
		self.current_entity = None

		self.gui = ui.Ui_MainWindow()
		self.gui.setupUi(self)

		from qshot.apps.qtray import __version__
		self.setWindowTitle('QLaunch %s' % __version__)

		if hasattr(self.gui, 'label'):
			self.gui.label.hide()

		self.toolsMenu = ToolsMenu(self)
		self.gui.b_create_project.setMenu(self.toolsMenu)

		self.config = cnf.PROGRAMS

		# Set the various default for which app versions to use, using saved
		# settings, with fallback to defaults
		self.versions = self.defaults()
		self._setupButtonMenus('maya')
		self._setupButtonMenus('mayaBETA')
		self._setupButtonMenus('houdini')

		if POPUPWIDGET:
			self.setAnchor(self.Anchor.BottomCenter)
			self.gui.centralwidget.setStyleSheet('')
			self._dialogButton.hide()
			self._closeButton.hide()

		else:
			if hasattr(self.gui, 'b_tearoff'):
				self.gui.b_tearoff.hide()
				self.gui.b_close.hide()
			set_windows_app_id('QLaunch')

			# Only show close button
			self.setWindowFlags(self.windowFlags() | QtCore.Qt.CustomizeWindowHint)
			self.setWindowFlags(self.windowFlags() & QtCore.Qt.WindowCloseButtonHint)

		self.gui.l_qlaunch.setToolTip(('<font color=black>'
		                               '<b>Executable:</b> %s<br><br>'
		                               '<b>Script:</b> %s<br><br>'
		                               '%s')\
		                              % (sys.executable, __file__, '<br>'.join(sys.path)))

		self.setContentsMargins(0,0,0,0)
		#self.gui.centralwidget.setContentsMargins(0,0,0,0)
		#self.gui.centralwidget.layout().setContentsMargins(0,0,0,0)
		#self.gui.widget_2.setContentsMargins(10,10,10,10)
		self._setup_app_buttons()
		if hasattr(self.gui, 'b_tearoff'):
			self.gui.b_tearoff.clicked.connect(self.tearoff) # PySide OK

		self._setupNukeMenu()
		self._setupQubeMenu()
		self._setupQshotMenu()
		self._setupWebMenu()

		if PROJECTMENU_TEST:
			self.projectMenuTest()

	def defaults(self):
		qsettings = QtCore.QSettings(*QSETTINGS_ID)
		data = {
		    'houdini':  qsettings.value('houdini',
		                              {'batfile': cnf.DEFAULT_HOUDINI_BAT,
		                               'name': r'Sabeltann 16.5.323_core'}),
		    'nuke':         qsettings.value('nuke', 'Nuke 77'),
		    'maya':         qsettings.value('maya',
		                               {'batfile': cnf.DEFAULT_MAYA_BAT,
		                                'name': r'Sabeltann'}),
		    'mayaBETA':     qsettings.value('mayaBETA',
		                               {'batfile': cnf.DEFAULT_MAYA_DEV_BAT,
		                                'name': r'Sabeltann'}),
		    'qshot2':        qsettings.value('qshot2', 'Qshot'),
		    'qshot3':        qsettings.value('qshot3', 'Qshot'),
		    'qube':          qsettings.value('qube', 'WranglerView')
		}

		if not Path(data['maya']['batfile']).exists():
			# Saved bat missing, revert to default
			data['maya'] = {'batfile': cnf.DEFAULT_MAYA_BAT}

		if not Path(data['mayaBETA']['batfile']).exists():
			# Saved bat missing, revert to default
			data['mayaBETA'] = {'batfile': cnf.DEFAULT_MAYA_DEV_BAT}

		data['maya']['name'], data['maya']['shortname'] \
		    = env_menu.get_startscript_name(data['maya']['batfile'])

		data['mayaBETA']['name'], data['mayaBETA']['shortname'] \
		    = env_menu.get_startscript_name(data['mayaBETA']['batfile'])

		return data

	def _setup_app_buttons(self):
		"""Setup click actions on buttons"""
		for thing in self._buttons_with_click_command:
			LOG.nag("Connect click on button 'b_%s'" % thing)
			button = getattr(self.gui, 'b_'+thing)
			func = partial(self.launchApplication, what=thing)
			button.clicked.connect(func) # PySide OK

		for thing in ('dragonframe', 'rv', 'qubelocker','qtake','status',
		              'moviedrop', 'create_project', 'qsubmit', 'qsend','qshot_3',):
			LOG.nag("Connect click on button 'b_%s'" % thing)
			button = getattr(self.gui, 'b_'+thing, None)
			if button:
				button.clicked[bool].connect(lambda b, x=thing: self.launchSomething(x))

	def _setupButtonMenus(self, what):
		LOG.nag("Setup menus on button 'b_%s'" % what)
		if what=='maya':
			menu = self.MayaEnvMenu = env_menu.MayaEnvMenu(self, 'master')
			label, label2 = self.gui.l_maya, self.gui.l_maya2
		elif what=='mayaBETA':
			menu = self.mayaBETALaunchMenu = env_menu.MayaEnvMenu(self, 'dev')
			label, label2 = self.gui.l_mayaBETA, self.gui.l_mayaBETA2
		else:
			menu = self.HoudiniEnvMenu = env_menu.HoudiniEnvMenu(self, 'dev')
			label, label2 = self.gui.l_houdini, self.gui.l_houdini2

		# Can't just set menu on info text button, as we don't get enough room
		# for the label text then
		label.setMenu(menu)
		label2.clicked.connect(lambda: menu.exec_(QtGui.QCursor.pos())) # PySide OK

		# When a version is selected from the menu, we'll call setAppVersion
		# in order to update label and set the default versuon to be used when
		# clicking the button
		menu.programVersionSelected.connect(
			lambda l, b: self.setAppVersion(what, {'name': l, 'batfile': b}, launch=True))

		version = self.versions[what]
		self.setLabelText(label2, version.get('shortname', version.get('name')))

	def setLabelText(self, label, text):
		LOG.nag(text)
		lines = []
		text = text.strip()
		if ' ' in text:
			splat = text.split(' ')
			lines = [splat[0], ' '.join(splat[1:])]
		elif '\n' in text:
			lines = text.split('\n')
		else:
			lines = [text, ' ']
		if len(lines)==1:
			lines.append('')

		metrics = QtGui.QFontMetrics(label.font())
		for i, line in enumerate(lines):
			elided = metrics.elidedText(line, Qt.ElideMiddle, label.width())
			lines[i] = elided
		label.setText('\n'.join(lines))

	def _setupQshotMenu(self):
		LOG.debug('')
		self.menu_qshot = QtGui.QMenu(self)

		for i, version in enumerate(self.config['qshot_menuItems']):
			if version=='-':
				self.menu_qshot.addSeparator()
				continue
			if version not in self.config['qshot3']:
				continue
			icon, path = self.config['qshot3'][version]
			if callable(path):
				action = qth.makeAction(self.menu_qshot, version, callback=path, icon=icon)
			elif Path(path.split(' ')[0]).exists():
				if i == 0:
					action = qth.makeAction(self.menu_qshot, 'Qshot 3 (default)')
				else:
					label = version.replace(' (old)', '')
					action = qth.makeAction(self.menu_qshot, label)
				action.triggered[bool].connect(lambda x, v=version: \
					                           self.setAppVersion('qshot', v, True))
				action.setIcon(icon.QIcon)

		if self.versions['qshot3'] in self.config['qshot_menuItems']:
			self.setAppVersion('qshot3', self.versions['qshot3'])
		else:
			self.setAppVersion('qshot3', self.config['qshot_menuItems'][0])
		self.gui.l_qshot3.setMenu(self.menu_qshot)

		qth.makeAction(self.menu_qshot, 'Update Qshot',
		               lambda *x: startfile(r"S:\pipeline\qscripts\deploy\deploy.py"),
		               icon = qicons.film.clapper_blue)

		qth.makeAction(self.menu_qshot, 'Restore Defaults',
		               lambda *x: qshotRestoreDefaults(self),
		               icon = qicons.actions.undo_grey_16)

	def _setupNukeMenu(self):
		LOG.debug('')
		self.menu_nuke = QtGui.QMenu(self)

		for i, version in enumerate(self.config['nuke_versions']):
			if version == '-':
				self.menu_nuke.addSeparator()
				continue
			if version not in self.config['nuke']:
				continue
			cnf = self.config['nuke'][version]
			if isinstance(cnf, list):
				icon, path = cnf
				label = version
				action = qth.makeAction(self.menu_nuke, version, icon=icon)
				action.triggered[bool].connect(lambda x, v=version: \
				                               self.setAppVersion('nuke', v, True))
			else:
				action = qth.makeAction(self.menu_nuke,
				                        cnf.get('menuLabel', version),
				                        icon=cnf['icon'])
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.setAppVersion('nuke', v, True))

		if self.versions['nuke'] not in self.config['nuke']:
			self.setAppVersion('nuke', self.config['nuke_default'])
		else:
			self.setAppVersion('nuke', self.versions['nuke'])
		self.gui.l_nuke.setMenu(self.menu_nuke)

	def _setupQubeMenu(self):
		LOG.debug('')
		self.menu_qube = QtGui.QMenu(self)
		for version in ['WranglerView', 'ArtistView', 'QubeUi']:
			entry = self.config['qube'][version]
			action = qth.makeAction(self.menu_qube, version, icon=entry['icon'])
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.setAppVersion('qube', v, True))
		self.setAppVersion('qube', self.versions['qube'])
		self.gui.l_qube.setMenu(self.menu_qube)

	def _setupWebMenu(self):
		LOG.debug('')
		self.menu_web = QtGui.QMenu(self)
		self.gui.l_qwiki.setMenu(self.menu_web)
		for name in cnf.PROGRAMS['webpages']:
			if name=='-':
				self.menu_web.addSeparator()
			else:
				icon, url = cnf.PROGRAMS['web'][name]
				action = qth.makeAction(self.menu_web, name, icon=icon)
				#action.triggered.connect(lambda x, n=name, u=path: self.openWebPage(n, t))
				action.triggered.connect(partial(self.openWebPage, name, url))

	def setAppVersion(self, what, version=None, launch=False):
		LOG.info(what)
		qsettings = QtCore.QSettings(*QSETTINGS_ID)
		if what == 'nuke':
			if version not in self.config['nuke']:
				version = self.config['nuke_default']
			self.versions['nuke'] = version
			qsettings.setValue('nuke', version)
			# set icon and label on button
			cnf = self.config['nuke'][version]
			self.gui.b_nuke.setIcon(cnf['icon'].getQIcon())
			self.gui.l_nuke.setText(cnf.get('buttonLabel', version))

		elif what in ('maya', 'mayaBETA', 'houdini'):
			self.versions[what] = version
			qsettings.setValue(what, version)
			label = getattr(self.gui, 'l_%s2' % what)
			self.setLabelText(label, version['name'])

		elif what == 'qshot':
			self.versions['qshot3'] = version
			qsettings.setValue('qshot', version)
			##self.gui.b_qshot.setIcon(self.config['qshot3'][version][0].getQIcon())
			if version=='Qshot':
				self.gui.l_qshot2.setText('')
			else:
				self.gui.l_qshot2.setText(version)

		elif what == 'qube':
			self.versions['qube'] = version
			qsettings.setValue('qube', version)
			##self.gui.b_qshot.setIcon(self.config['qshot3'][version][0].getQIcon())
			self.gui.b_qube.setIcon(self.config['qube'][version]['icon'].getQIcon())
			self.gui.l_qube_2.setText(version)
		QtGui.QApplication.processEvents()

		if launch:
			if what in ('dragonframe', 'rv', 'qubelocker','qtake','status',
			            'moviedrop', 'create_project', 'qsubmit','qsend',):
				self.launchSomething(what)
			else:
				if hasattr(self, '_launch_'+ what):
					func = getattr(self, '_launch_'+ what)
					func()
				else:
					self.launchApplication(what)

	def launchApplication(self, what):
		LOG.info(what)
		if what.startswith('qshot'):
			self.launchQshot(what)

		elif what=='qwiki':
			os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s'\
			          % cnf.PROGRAMS['web']['QWiki'][1])

		elif what in ('maya', 'mayaBETA', 'houdini'):
			version = self.versions[what]
			batfile = Path(self.versions[what]['batfile'])
			if not batfile.exists():
				# Check if bat exists when user clicks button. We do check this
				# at startup, but the current default one may have been deleted in the meantime
				QtGui.QMessageBox.critical(self, 'Missing LaunchScript',
				                           ('Cannot find %s. It may have been deleted.\n'
				                            'Please select another option in the menu') % batfile.name,
				                           QtGui.QMessageBox.Ok)
				return


			bat_name = version['batfile'].replace('\\','/').split('launchers/')[-1]
			LOG.info("Start environment '%s' using '%s'"% (version['name'], bat_name))

			report("Start {what} - {name}".format(what=what, name=version['name']),
			                                extra_data = {'startscript': version['batfile']})

			startfile(self.versions[what]['batfile'], send_report=False)

		else:
			version = self.versions[what]
			entry = self.config[what][version]
			if 'name' in entry:
				report('Start %s' % entry['name'], {'command': entry['execute']})
			startfile(entry['execute'], write_bat=entry.get('write_bat', True), send_report='name' not in entry)

		if POPUPWIDGET:
			self.hide()

	def launchQshot(self, what):
		LOG.info('qshot')
		if what=='qshot2':
			startfile(self.config['qshot2']['Qshot'][1], write_bat=False)
		else:
			version = self.versions['qshot3']
			if version == 'Qshot Debug':
				startfile(self.config['qshot3'][version][1], write_bat=True)
			else:
				entry = self.config['qshot3'][version]
				if not Path(entry[1].replace('"','')).exists():
					# maybe trying to launch beta, but it has been removed from qvisten_pipeline folder
					entry = self.config['qshot3']['qshot3']
				startfile(entry[1])
		if POPUPWIDGET:
			self.hide()

	def launchSomething(self, what):
		LOG.info(what)
		version = self.versions.get(what)
		launchSomething(what, version, self)
		if POPUPWIDGET:
			self.hide()

	def openWebPage(self, name, url):
		report('Open web page: %s' % name, {'url': url})
		os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s' % url)
		if POPUPWIDGET:
			self.hide()

	def tearoff(self, *x):
		cmd = r'C:\Python27\pythonw.exe %s' % Path(__file__).parent + '\\launcher_start.pyw'
		import subprocess
		subprocess.Popen(cmd)
		self.hide()

	def show(self):
		super(QLaunch, self).show()
		QtGui.QApplication.processEvents() # ok

		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.gui.widget)
		availableGeometry = desktop.availableGeometry(self)
		desktopWidth, desktopHeight = availableGeometry.width(), availableGeometry.height()
		w, h = self.width(), self.height()

		LOG.debug('availableGeometry: %ix%i' %  (availableGeometry.width(), availableGeometry.height()))
		LOG.debug('width/height: %ix%i' %  (w, h))

		if not hasattr(self, '_shown'):
			self.move(desktopWidth - w - [25, 1][POPUPWIDGET],
				      desktopHeight - h - [50, -75][POPUPWIDGET])
			if POPUPWIDGET:
				self.setMinimumWidth(POPUP_MAXIMUM_WINDOW_WIDTH)
				self.setMaximumWidth(POPUP_MAXIMUM_WINDOW_WIDTH)
				self.setMinimumHeight(POPUP_MAXIMUM_WINDOW_HEIGHT)
				self.setMaximumHeight(POPUP_MAXIMUM_WINDOW_HEIGHT)
			self._shown = True
		self.raise_()
		self.setFocus()
		QtGui.QApplication.processEvents()
		# goddamn raise not working at times
		self.raise_()

		##try:
		##	import datetime as dt
		##	from qshot.apps.qtray import __version__
		##	screenGrab = QtGui.QPixmap.grabWindow(QtGui.QApplication.desktop().winId(),
		##		                                  desktopWidth-400, desktopHeight-150,
		##		                                  400, 200)
		##	screenGrab.save(
		##		r'S:\pipeline\qscripts\deploy\old\qlaunch\qtray-%s__%s_%s.png' \
		##		% (__version__, os.getenv('COMPUTERNAME', 'klklkl'),
		##		   dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')))
		##except:
		##	pass

		# Alternative approach:
		# Position widget right above icon. Actually, we don't want that.
		# We DO want it to show on the right monitor (sometimes it doesnt),
		# but always in the corner, with only the tiny arrow doodah poistioned
		# above tray icon
		##if POPUPWIDGET:
		##	if self._trayWidget is not None:
		##		##if not hasattr(self, '_shown'):
		##		##	self.move(self._trayWidget.geometry().x() - (w / 2) + 20,
		##		##		      self._trayWidget.geometry().y() - (h - 70))
		##		##	self._shown = True
		##		##else:
		##		self.move(self._trayWidget.geometry().x() - (w / 2) + 10,
		##	              self._trayWidget.geometry().y() - (h + 5))
		##	else:
		##		self.move(desktopWidth  - w - [25, 1][POPUPWIDGET],
		##		          desktopHeight - h - [50, -85][POPUPWIDGET])
		##	self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
		##else:
		##	self.move(desktopWidth - w - [25, 1][POPUPWIDGET],
		##		      desktopHeight - h - [50, -90][POPUPWIDGET])

	##if 'qshot-dev' in __file__:
	##	def closeEvent(self, e):
	##		self.showMinimized()
	##		e.ignore()

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			self.hide()
		else:
			super(QLaunch, self).keyPressEvent(event)

	def projectMenuTest(self):
		from qshot.gui.widgets import projectmenu
		lay = QtGui.QHBoxLayout()
		button = projectmenu.ProjectMenuButton2(self)
		#from qshot.qt.darkscheme import applyScheme
		#applyScheme(self)
		import qshot.qt.style
		qshot.qt.style.applyQshotStyle(self)
		#button.setStyleSheet('background:rgb(55,55,55);color:white')
		lay.setContentsMargins(10, 0, 10, 0) # ltrb
		lay.addWidget(button)
		self.gui.verticalLayout_18.insertLayout(1, lay)
		self.gui.centralwidget.setMinimumHeight(self.gui.centralwidget.minimumHeight()+button.height()+6)
		self.gui.logoButton.setIcon(qicons.qvisten.knutsen.QIcon)

def startfile(path, widget=None, write_bat=False, send_report=True):
	LOG.info(path)
	if ':' in path:
		# Qvisten UNC hack
		if os.name=='posix':
			path = path.lower().replace('/','\\')\
				       .replace('n:', r'\\qfile02')\
				       .replace('p:', r'\\qfile02')\
				       .replace('r:', r'\\qarchive01\archive')\
				       .replace('s:', r'\\qfile02\pipeline')
	if write_bat:
		bat = Path(__file__).parent / 'temp.bat'
		bat.write(path)
		bat.startfile()
		if send_report:
			report('Start %s (temp bat)' % path)
	elif not os.path.exists(path):
		if widget:
			QtGui.QMessageBox.critical(widget, 'Missing',
			                           'Can\'t find '+path,
			                           QtGui.QMessageBox.Ok)
		else:
			raise OSError('Can\'t find '+path)
	else:
		if send_report:
			report('Start %s' % path)
		os.startfile(path)


def startfile2(executable='', filepath='', args='', widget=None,  send_report=True,
               write_bat=False, **swallow):
	LOG.info(filepath)
	if ':' in filepath:
		# Qvisten UNC hack
		if os.name=='posix':
			filepath = filepath.lower().replace('/','\\')\
				       .replace('n:', r'\\qfile02')\
				       .replace('p:', r'\\qfile02')\
				       .replace('r:', r'\\qarchive01\archive')\
				       .replace('s:', r'\\qfile02\pipeline')
	command = '%s %s %s' % (executable, filepath, args)
	#if write_bat:
	#	bat = filepath(__file__).parent / 'temp.bat'
	#	bat.write(filepath)
	#	bat.startfile()
	#	if send_report:
	#		report('Start %s (temp bat)' % filepath)
	if not os.path.exists(filepath):
		if widget:
			QtGui.QMessageBox.critical(widget, 'Missing',
			                           'Can\'t find '+filepath,
			                           QtGui.QMessageBox.Ok)
		else:
			raise OSError('Can\'t find\n'+filepath)
	else:
		if send_report:
			report('Start %s' % filepath)
		if not executable:
			executable = 'C:\Python27\python.exe',
		subprocess.Popen('%s %s %s' % (executable, filepath, args)) # should use Qt command thing here, with error reporting


def launchSomething(what, version, widget):
	LOG.info(what)
	func = globals().get('launch_'+what)
	if func:
		report('QLaunch %s' % what)
		func(version, widget)
	else:
		path = stuff.PATHS[what]
		startfile(path, widget)


class ToolsMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(ToolsMenu, self).__init__(parent)
		self.DICT = self.__dict__
		import qshot.apps.qtray.qtray as qtray
		self._qtrayMenu = qtray.StandaloneMenu(self)
		import qshot.qt.qthelpers as qth
		acs = self._qtrayMenu.actions

		for entry in cnf.PROGRAMS['toolsMenu']:
			if not entry:
				self.addSeparator()
			else:
				qth.makeAction(self, entry['label'],
				               partial(startfile2, parent=self, **entry),
				               icon=qicons.Icon(entry['icon']).QIcon)

		self.addSeparator()
		self.addMenu(self._qtrayMenu.menus['Rv'])
		self.addMenu(self._qtrayMenu.menus['Programs'])
		self.addMenu(self._qtrayMenu.menus['Python'])
		self.addSeparator()

def qshotRestoreDefaults(parent):
	parent._restore_reply = QtGui.QMessageBox.question(parent,
                                                     'Restore Setting',
                                                     ('This will restore all of Qshot\'s default settings. \n'
                                                      'Do you want to continue?'),
                                                     QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
	if parent._restore_reply==QtGui.QMessageBox.Yes:
		report('Restore Qshot defaults')
		import qshot.gui.main
		import subprocess
		subprocess.Popen('%s "%s" clear_settings'\
	                     % (qshot._PYTHON,
	                        qshot.gui.main.__file__.replace('.pyc','.py')))

def main(cx_freeze=False):
	import sys
	qapp = QtGui.QApplication(sys.argv)
	window = QLaunch(cx_freeze=cx_freeze)
	if 'qshot-devs' in __file__:
		window.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.WindowTitleHint | QtCore.Qt.CustomizeWindowHint)
	window.show()
	LOG.info('Loaded QLaunch in {0:.2f} seconds'.format(time.time()-TM))
	qapp.exec_()
	sys.exit(0)


class Reporter(object):
	__shared_state = {'rollbar': None}
	def __init__(self):
		self.__dict__ = self.__shared_state
		if not self.rollbar:
			try:
				import rollbar
				rollbar.init('86a3776776ee401f97a1991a08f70d00', qshot.__version__.split('-')[0])
				self.rollbar = rollbar
			except:
				pass

	def send_message(self, msg, extra_data=None):
		extra_data = extra_data or {}
		extra_data.update({'username': os.getenv('USERNAME')})
		if self.rollbar:
			start_prefix = msg.lower().startswith('start ') or msg.lower().startswith('maya ')
			msg = (msg.replace('\\', '/')
			          .split('qshot_testing/')[-1]
			          .split('qshot_pipeline/')[-1]
			          .split('pfx/qube/bin/')[-1]
			          .split('pipeline/programfiles/')[-1]
			          .split('//qfile02/pipeline/pipeline/')[-1]
			          .split('//S:/pipeline/')[-1] )
			if start_prefix and not msg.lower().startswith('start '):
				msg = 'Start '+msg
			self.rollbar.report_message(msg.strip(), 'info', extra_data=extra_data)

_REPORTER = None
def report(*args, **kwargs):
	global _REPORTER
	if _REPORTER is None:
		_REPORTER = Reporter()
	_REPORTER.send_message(*args, **kwargs)

if __name__ == "__main__":
	main()
