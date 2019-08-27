import os, sys, time, subprocess
from functools import partial

import os, socket
import __main__
TM = time.time()
# ------------------------------------------------------------------------------
if __name__=='__main__':
	# set sys.path
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	os.environ['QTRAY_LOGGING'] = '1'
# ------------------------------------------------------------------------------

import qshot
from qshot import PYTHON, PYTHONW
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.widgets.separator import Separator
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.apps.qtray.stuff as stuff
import qshot.apps.qtray.launcher_config as cnf
import qshot.apps.qtray.launch_program as launch_program

import qshot.loggers as loggers
if __name__=='__main__':
	_rootlogger = loggers.register_logger('qshot')
	_rootlogger.setLevel(1)
LOG = loggers.register_logger('qshot.qtray.launcher')

OLD_MAYA = False
##if os.getenv('USERNAME').lower() in ('jo', 'raymond', 'randi', 'henrik.linnes', 'morten.o'):
##	import qshot.apps.qtray.ui.launcher3_beta_ui as ui
##else:
import qshot.apps.qtray.ui.launcher3_ui as ui

CX_FREEZE = False
POPUPWIDGET = (__name__!='__main__'
               and not getattr(__main__, 'CX_FREEZE', False))
POPUP_MAXIMUM_WINDOW_HEIGHT = 280
QSETTINGS_ID = ('qscripts', 'qtray-2.7.6')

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

##if Path('c:/qvisten_pipeline/qshot-dev').exists()\
##   and qshot.USERNAME in ('jo','joju'):
##	cnf.PROGRAMS['qshot_menuItems'].insert(2, 'Qshot Dev')

class QLaunch(_base):
	_buttons_with_click_command = ('qshot','qwiki', 'maya', 'mayaBETA', 'nuke', 'houdini')

	def __init__(self, parent=None, standalone=POPUPWIDGET,
	             solan=True, moveStuffLala=True, cx_freeze=False):
		super(QLaunch, self).__init__(parent)
		LOG.info('')
		self.layout().setMargin(0)
		self.DICT = self.__dict__
		self._moveStuffLala = moveStuffLala
		self._cx_freeze = cx_freeze
		if cx_freeze:
			global POPUPWIDGET
			POPUPWIDGET = False

		self.platform = 'win'
		if POPUPWIDGET:
			self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
			self.setMaximumHeight(POPUP_MAXIMUM_WINDOW_HEIGHT)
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

		qsettings = QtCore.QSettings(*QSETTINGS_ID)
		# Set the various default for which app versions to use, using saved
		# settings, with fallback to defaults
		self.versions = {
		    'houdini':  qsettings.value('houdini',
		                              {'batfile': cnf.DEFAULT_HOUDINI_BAT,
		                               'name': r'Sabeltann 16.5.323_core'}),
		    'nuke':         qsettings.value('nuke', 'Nuke 8'),
		    'maya':         qsettings.value('maya',
		                               {'batfile': cnf.DEFAULT_MAYA_BAT,
		                                'name': r'Sabeltann'}),
		    'mayaBETA':     qsettings.value('mayaBETA',
		                               {'batfile': cnf.DEFAULT_MAYABETA_BAT,
		                                'name': r'Sabeltann'}),
		    'qshot':        qsettings.value('qshot', 'Qshot'),
		    'qube':         qsettings.value('qube', 'ArtistView')
		}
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

		self.gui.l_qlaunch.setToolTip(('<font color=black>'
		                               '<b>Executable:</b> %s<br><br>'
		                               '<b>Script:</b> %s<br><br>'
		                               '%s')\
		                              % (sys.executable, __file__, '<br>'.join(sys.path)))

		self.setContentsMargins(0,0,0,0)
		self.gui.centralwidget.setContentsMargins(0,0,0,0)
		self.gui.centralwidget.layout().setContentsMargins(0,0,0,0)
		self.gui.widget_2.setContentsMargins(10,10,10,10)

##		if OMNIBAR:
##			self._setup_omnibar()
		self._setup_app_buttons()
		if hasattr(self.gui, 'b_tearoff'):
			self.gui.b_tearoff.clicked.connect(self.tearoff)

		self._setupNukeMenu()
		self._setupQubeMenu()
		self._setupQshotMenu()
		self._setupWebMenu()

	def _setup_app_buttons(self):
		"""Setup click actions on buttons"""
		for thing in self._buttons_with_click_command:
			LOG.nag("Connect click on button 'b_%s'" % thing)
			button = getattr(self.gui, 'b_'+thing)
			func = partial(self.launchApplication, what=thing)
			button.clicked.connect(func)

		for thing in ('qube','dragonframe', 'rv', 'qubelocker','qtake','status',
		              'moviedrop', 'create_project', 'qsubmit', 'qsend','qshot_3',):
			LOG.nag("Connect click on button 'b_%s'" % thing)
			button = getattr(self.gui, 'b_'+thing, None)
			if button:
				button.clicked[bool].connect(lambda b, x=thing: self.launchSomething(x))

	def _setupButtonMenus(self, what):
		LOG.nag("Setup menus on button 'b_%s'" % what)
		if what=='maya':
			menu = self.mayaLaunchMenu = launch_program.MayaLaunchMenu(self)
			label, label2 = self.gui.l_maya, self.gui.l_maya2
		elif what=='mayaBETA':
			menu = self.mayaBETALaunchMenu = launch_program.MayaBETALaunchMenu(self)
			label, label2 = self.gui.l_mayaBETA, self.gui.l_mayaBETA2
		else:
			menu = self.houdiniLaunchMenu = launch_program.HoudiniLaunchMenu(self)
			label, label2 = self.gui.l_houdini, self.gui.l_houdini2

		# Can't just set menu on info text button, as we don't get enough room
		# for the label text then
		label.setMenu(menu)
		label2.clicked.connect(lambda *x: menu.exec_(QtGui.QCursor.pos()))

		# When a version is selected from the menu, we'll call setAppVersion
		# in order to update label and set the default versuon to be used when
		# clicking the button
		menu.programVersionSelected.connect(
	        lambda l, b: self.setAppVersion(what, {'name': l, 'batfile': b}, launch=True))
		self.setLabelText(label2, self.versions[what]['name'])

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
			if version not in self.config['qshot']:
				continue
			icon, path = self.config['qshot'][version]
			if callable(path):
				action = qth.makeAction(self.menu_qshot, version, callback=path, icon=icon)
			elif Path(path.split(' ')[0]).exists():
				if i == 0:
					action = qth.makeAction(self.menu_qshot, 'Qshot (default)')
				else:
					label = version.replace(' (old)', '')
					action = qth.makeAction(self.menu_qshot, label)
				action.triggered[bool].connect(lambda x, v=version: \
					                           self.setAppVersion('qshot', v, True))
				action.setIcon(icon.QIcon)

		if self.versions['qshot'] in self.config['qshot_menuItems']:
			self.setAppVersion('qshot', self.versions['qshot'])
		else:
			self.setAppVersion('qshot', self.config['qshot_menuItems'][0])
		self.gui.l_qshot.setMenu(self.menu_qshot)

		qth.makeAction(self.menu_qshot, 'Restore Defaults',
		               lambda *x: qshotRestoreDefaults(self),
		               icon = qicons.actions.undo_grey_16)

	def startfileandclose(self, menu, path):
		LOG.info(path)
		os.startfile(path)
		#menu.hide()
		if POPUPWIDGET:
			self.hide()

	def _setupNukeMenu(self):
		LOG.debug('')
		self.menu_nuke = QtGui.QMenu(self)
		oldNuke = QtGui.QMenu(self.menu_nuke)
		oldNuke.setTitle('Old Nukes')
		self.menu_nuke.addMenu(oldNuke)

		for i, version in enumerate(self.config['nuke_versions']):
			menu = oldNuke if i < 13 else self.menu_nuke
			if version == '-':
				menu.addSeparator()
				continue
			if version not in self.config['nuke']:
				continue
			cnf = self.config['nuke'][version]
			if isinstance(cnf, list):
				icon, path = cnf
				label = version
				action = qth.makeAction(menu, version, icon=icon)
				action.triggered[bool].connect(lambda x, v=version: \
				                               self.setAppVersion('nuke', v, True))
			else:
				action = qth.makeAction(menu,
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
		for version in ['WranglerView', 'ArtistView']:
			icon, path = self.config['qube'][version]
			action = qth.makeAction(self.menu_qube, version, icon=icon)
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.setAppVersion('qube', v, True))
		self.setAppVersion('qube', self.versions['qube'])
		self.gui.l_qube.setMenu(self.menu_qube)

	def _setupWebMenu(self):
		LOG.debug('')
		def opentab(x):
			#import webbrowser
			#webbrowser.open_new_tab(x)
			os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s' % x)
			if POPUPWIDGET:
				self.hide()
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
			self.versions['qshot'] = version
			qsettings.setValue('qshot', version)
			##self.gui.b_qshot.setIcon(self.config['qshot'][version][0].getQIcon())
			if version=='Qshot':
				self.gui.l_qshot2.setText('')
			else:
				self.gui.l_qshot2.setText(version)

		elif what == 'qube':
			self.versions['qube'] = version
			qsettings.setValue('qube', version)
			##self.gui.b_qshot.setIcon(self.config['qshot'][version][0].getQIcon())
			self.gui.b_qube.setIcon(self.config['qube'][version][0].getQIcon())
			self.gui.l_qube_2.setText(version)

		if launch:
			if what in ('qube', 'dragonframe', 'rv', 'qubelocker','qtake','status',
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
		if what=='qshot':
			self.launchQshot()

		elif what=='qwiki':
			os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s'\
			          % cnf.PROGRAMS['web']['QWiki'][1])

		elif what in ('maya', 'mayaBETA', 'houdini'):
			version = self.versions[what]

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
			startfile(entry['execute'], write_bat=True, send_report='name' not in entry)

		if POPUPWIDGET:
			self.hide()

	def launchQshot(self, *x):
		LOG.info('qshot')
		version = self.versions['qshot']
		if version == 'Qshot Debug':
			startfile(self.config['qshot'][version][1], write_bat=True)
		else:
			puke = self.config['qshot'][version]
			if not Path(puke[1].replace('"','')).exists():
				# maybe trying to launch beta, but it has been removed from qvisten_pipeline folder
				puke = self.config['qshot']['Qshot']
			startfile(puke[1])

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
		startfile(__file__.replace('.pyc','.pyw'))
		self.hide()

	def show(self):
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.gui.widget)
		availableGeometry = desktop.availableGeometry(self)
		self.resize(272,365)
		self.move(1,2000)
		super(QLaunch, self).show()
		QtGui.QApplication.processEvents() # ok
		w,h = self.width(), self.height()
##		print 'availableGeometry',  availableGeometry.width(), availableGeometry.height()
##		print 'widthh/height    ', w,h
##		#chrome_w = [20, 2][POPUPWIDGET]
##		#chrome_h = [40, 0][POPUPWIDGET]
		if self._cx_freeze:
			self.move(0, availableGeometry.height() - h - 40)
		else:
			self.move(availableGeometry.width()  - w - [15,1][POPUPWIDGET],
				      availableGeometry.height() - h - [40,1][POPUPWIDGET])
		self.raise_()
		self.setFocus()

	if 'qshot-dev' in __file__:
		def closeEvent(self, e):
			self.showMinimized()
			e.ignore()

##	def _setup_omnibar(self):
##		import qshot.qt.omnibar.omnibar_shots as omnibar
##		loader1 = omnibar.DataLoader(additional_columns=['project_id'])
##		self.omnibar = omnibar.ShotOmnibar(self, loader1, autoClose=False)
##		self.omnibar.setMinimumHeight(25)
##		self.omnibar.somethingSelected.connect(self._on_shot_selected)
##		#omnibar_widget.setupCompletion(loader1)
##		self.gui.widget_2.layout().insertWidget(1, self.omnibar)
##		self.gui.widget_2.layout().insertWidget(2, Separator())
####		else:
####			for x in ('l_select_shot', 'b_open_in_qshot', 'b_open_folder', 'b_play_shot', 'b_play_sequence'):
####				getattr(self, x).hide()

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			if POPUPWIDGET or CX_FREEZE:
				pass
			self.hide()
		else:
			super(QLaunch, self).keyPressEvent(event)

	def launch_something(self, what):
		LOG.info(what)
		version = self.versions.get(what)
		launch_something(what, version, self)
		#func = globals().get('launch_'+what)
		#if func:
		#	func(what, self)
		if POPUPWIDGET:
			self.hide()


def startfile(path, widget=None, write_bat=False):
	LOG.info(path)
	path = path.replace('"','')
	if ':' in path:
		# Qvisten UNC hack
		path = path.lower().replace('/','\\')\
		    .replace('n:',r'\\qfile02')\
		    .replace('p:',r'\\qfile02')\
		    .replace('r:',r'\\qarchive01\archive')\
		    .replace('s:',r'\\qfile02\pipeline')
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

##		qth.makeAction(self, 'ScreenGrab',
##		               lambda *x: os.startfile(qshot.ROOT + '/qt/tank/launch.pyw'),
##		               icon=qicons.Icon(r"C:\qvisten_pipeline\qshot\icons\launcher\screengrab.png"))
		acs = self._qtrayMenu.actions

		#self.addAction(acs['Environment Setup'])
		#self.addAction(acs['Render HealthCheck'])
		#self.addAction(acs['Create Project'])

##		self.addSeparator()
##		qth.makeAction(self, 'Tripletex Sync',
##		               lambda *x: os.startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\apps\schedule\tripletex_import.py"),
##		               icon=qicons.logos.tripletex_16)

##		self.addSeparator()
##		qth.makeAction(self, 'Qube Statistics',
##		               lambda *x: os.startfile(qshot.ROOT + "/scripts/_START_JUPYTER.py"),
##		               icon=qicons.logos.qube)
##		self.addSeparator()

##		qth.makeAction(self, 'QConfig',
##		               lambda *x: os.startfile(r"C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\qshot\entities\config\page\config_page.py"),
##		               icon=qicons.actions.config_dark)
##
##		qth.makeAction(self, 'QPuters',
##		               lambda *x: os.startfile(r"C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\qshot\entities\computer\page\computer_page.py"),
##		               icon=qicons.actions.config_dark)

		self.addSeparator()
		qth.makeAction(self, 'Update Qshot',
		               lambda *x: os.startfile(r"S:\pipeline\qscripts\deploy\deploy.py"),
		               icon = qicons.film.clapper_blue)

		qth.makeAction(self, 'Restore Qshot defaults',
		               lambda *x: qshot_restore_defaults(self),
		               icon = qicons.film.clapper_red)

		self.addSeparator()
		qth.makeAction(self, 'Logging',
		               lambda *x: subprocess.Popen(r'C:\python27\pythonw.exe C:\qvisten_pipeline\qshot_testing\qshot-3\external\logview\MAIN.pyw'),
		               icon = qicons.Icon(r"C:\qvisten_pipeline\qshot_testing\qshot-3\external\logview\ui\atagar.com__section_devLog.png").QIcon)

		qth.makeAction(self, 'Asset Data',
		               lambda *x: subprocess.Popen(r'C:\python27\pythonw.exe S:\pipeline\qscripts\qscripts\qscripts_2.2.2\qscripts\packages\asset_tools\gui.pyw'),
		               icon = qicons.shotgun.Asset.QIcon)

		self.addSeparator()
		self.addMenu(self._qtrayMenu.menus['Rv'])
		self.addMenu(self._qtrayMenu.menus['Programs'])
		self.addMenu(self._qtrayMenu.menus['Python'])
		self.addSeparator()

		#self.addAction(self._qtrayMenu.actions['Restart'])

##		qth.makeAction(self, 'Microsoft Project Sync...',
##		               self._show_msproject_sync,
##		               icon=qicons.apps.msproject)
##		qth.makeAction(self, 'Export Assets to MsProject Csv',
##		               lambda *x: self._export_qshot_csv('asset'),
##		               icon=qicons.apps.msproject)
##		qth.makeAction(self, 'Export Shots to MsProject Csv',
##		               lambda *x: self._export_qshot_csv('shot'),
##		               icon=qicons.apps.msproject)

##	def _show_msproject_sync(self, *x):
##		pyfile = qshot.ROOT + '/apps/schedule/msproject_sync_gui.py'
##		os.startfile(pyfile)
##
##	def _export_qshot_csv(self, what):
##		pyfile = qshot.ROOT + '/apps/schedule/export_qshot_%s_csv.py' % what
##		print pyfile
##		os.startfile(pyfile)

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
	                     % (qshot.PYTHON,
	                        qshot.gui.main.__file__.replace('.pyc','.py')))

def main(cx_freeze=False):
	import sys
	app = QtGui.QApplication(sys.argv)
	window = QLaunch(cx_freeze=cx_freeze)
	if 'qshot-devs' in __file__:
		#window.setWindowFlags(Qt.CustomizeWindowHint | Qt.Popup);
		window.setWindowFlags(QtCore.Qt.Window | QtCore.Qt.WindowTitleHint | QtCore.Qt.CustomizeWindowHint)
	#window.setWindowIcon(qicons.launcher.qlaunch.QIcon)
	window.show()
	#print 'Loaded Qload in %s secs' % round(time.time()-TM, 3)
	app.exec_()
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
