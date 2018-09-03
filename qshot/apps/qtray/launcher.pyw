import os, sys, time, subprocess
from functools import partial

import socket
import __main__
TM = time.time()
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
from qshot import PYTHON, PYTHONW
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.widgets.separator import Separator
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.apps.qtray.stuff as stuff
import qshot.apps.qtray.launcher_config as cnf


_QS3_USERS = ('frode','raymond','jo','martin','carl','alexander',
              'arnfinn','alvaro','randi','are','vibeke',
              'fredrik','sylvia','david','will','mads')
if (socket.gethostname().lower() in ('stasjon68','hallofframe')
    or any([qshot.USERNAME.startswith(x) for x in _QS3_USERS])):
	import qshot.apps.qtray.ui.launcher2_ui as ui
else:
	import qshot.apps.qtray.ui.launcher_ui as ui

POPUPWIDGET = (__name__!='__main__'
               and not getattr(__main__, 'CX_FREEZE', False))
POPUP_MAXIMUM_WINDOW_HEIGHT = 280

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
	_buttons_with_click_command=('qshot','qwiki', 'maya', 'mayabeta', 'nuke', 'houdini')

	def __init__(self, parent=None, standalone=POPUPWIDGET,
	             solan=True, moveStuffLala=True, cx_freeze=False):
		super(QLaunch, self).__init__(parent)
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

		#from qshot.apps.qtray import __version__
		#while not __version__[-1].isdigit():
		#	__version__ = __version__[:-1]
		from qshot import __detailed_version__
		self.setWindowTitle('QLaunch %s' % __detailed_version__)

		if hasattr(self.gui, 'label'):
			self.gui.label.hide()

		self.toolsMenu = ToolsMenu(self)
		self.gui.b_create_project.setMenu(self.toolsMenu)

		self.config = cnf.PROGRAMS

		settings = QtCore.QSettings('qscripts', 'qtray')
		self.versions = {
		    'houdini':  settings.value('houdini', 'Houdini 15.5 Elias'),
		    'nuke':     settings.value('nuke', 'Nuke 8'),
		    'maya':     settings.value('maya', 'Maya 2014'),
		    'mayabeta': settings.value('mayabeta',
		                               {'batfile': r'S:\pipeline\qscripts\studio\studio-master\launchers\sabeltann.bat',
		                                'name': r'Sabeltann\n'}),
		    'qshot':    settings.value('qshot', 'Qshot'),
		    'qube':     settings.value('qube', 'ArtistView')
		}

		self._setup_mayaBetaButton()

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

		self._setup_nuke_menu()
		self._setup_houdini_menu()
		self._setup_qube_menu()
		self._setup_qshot_menu()
		self._setup_web_menu()

		self.menu_maya = MayaMenu(self)
		self.set_app_version('maya', self.versions['maya'])
		self.gui.l_maya.setMenu(self.menu_maya)

	def _setup_app_buttons(self):
		for thing in self._buttons_with_click_command:
			try:
				button = getattr(self.gui, 'b_'+thing)
				func = partial(self._launch_application, what=thing)
				button.clicked.connect(func)
			except Exception as err:
				pass

		for thing in ('qube','dragonframe', 'rv', 'qubelocker','qtake','status',
		              'moviedrop', 'create_project', 'qsubmit', 'qsend','qshot_3',):
			button = getattr(self.gui, 'b_'+thing, None)
			if button:
				button.clicked[bool].connect(lambda b, x=thing: self.launch_something(x))

	def _setup_mayaBetaButton(self):
		self.mayaLaunchMenu = MayaLaunchMenu(self)
		self.gui.l_mayabeta.setMenu(self.mayaLaunchMenu)
		self.gui.l_mayabeta.setMinimumWidth(70)
		self.mayaLaunchMenu.mayaVersionSelected.connect(
	        lambda l, b: self.set_app_version('mayabeta', {'name': l, 'batfile': b}, launch=True))
		self.setLabelText(self.gui.l_mayabeta2, self.versions['mayabeta']['name'])

	def setLabelText(self, label, text):
		lines = []
		if ' ' in text:
			splat = text.split(' ')
			lines = [splat[0], ' '.join(splat[1:])]
		elif '\n' in text:
			lines = text.split('\n')
		else:
			lines = [text, '']

		metrics = QtGui.QFontMetrics(label.font())
		for i, line in enumerate(lines):
			elided = metrics.elidedText(line, Qt.ElideMiddle, label.width())
			lines[i] = elided
		label.setText('\n'.join(lines))

	def _setup_qshot_menu(self):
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
					                           self.set_app_version('qshot', v, True))
				action.setIcon(icon.QIcon)

		if self.versions['qshot'] in self.config['qshot_menuItems']:
			self.set_app_version('qshot', self.versions['qshot'])
		else:
			self.set_app_version('qshot', self.config['qshot_menuItems'][0])
		self.gui.l_qshot.setMenu(self.menu_qshot)

		qth.makeAction(self.menu_qshot, 'Restore Defaults',
		               lambda *x: qshot_restore_defaults(self),
		               icon = qicons.actions.undo_grey_16)


	def _setup_maya_menu(self):
		for name, path in _get_maya_versions():
			if name in ('-', 'separator'):
				self.menu_maya.addSeparator()
			else:
				callback = lambda x, v=name: self.set_app_version('maya', v, True)
				action = qth.makeAction(self.menu_maya, name,
				                        callback, qicons.logos.maya)

	def startfileandclose(self, menu, path):
		os.startfile(path)
		#menu.hide()
		if POPUPWIDGET:
			self.hide()

	def _setup_nuke_menu(self):
		self.menu_nuke = QtGui.QMenu(self)
		oldNuke = QtGui.QMenu(self.menu_nuke)
		oldNuke.setTitle('Old Nukes')
		self.menu_nuke.addMenu(oldNuke)

		for i, version in enumerate(self.config['nuke_versions']):
			menu = oldNuke if i < 15 else self.menu_nuke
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
				                               self.set_app_version('nuke', v, True))
			else:
				action = qth.makeAction(menu,
				                        cnf.get('menuLabel', version),
				                        icon=cnf['icon'])
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.set_app_version('nuke', v, True))

		if self.versions['nuke'] not in self.config['nuke']:
			self.set_app_version('nuke', self.config['nuke_default'])
		else:
			self.set_app_version('nuke', self.versions['nuke'])
		self.gui.l_nuke.setMenu(self.menu_nuke)

	def _setup_houdini_menu(self):
		# merge this with nuke method
		if hasattr(self.gui, 'b_houdini'):
			self.menu_houdini = QtGui.QMenu(self)
			for version in self.config['houdini_versions']:
				if version == '-':
					self.menu_houdini.addSeparator()
					continue
				if version not in self.config['houdini']:
					continue
				cnf = self.config['houdini'][version]
				if isinstance(cnf, list):
					icon, path = cnf
					label = version
					action = qth.makeAction(self.menu_houdini, version, icon=icon)
					action.triggered[bool].connect(lambda x, v=version: \
						                           self.set_app_version('houdini', v, True))
				else:
					action = qth.makeAction(self.menu_houdini,
						                    cnf.get('menuLabel', version),
						                    icon=cnf['icon'])
				action.triggered[bool].connect(lambda x, v=version: \
					                           self.set_app_version('houdini', v, True))

			self.set_app_version('houdini', self.versions['houdini'])
			self.gui.l_houdini.setMenu(self.menu_houdini)

	def _setup_qube_menu(self):
		self.menu_qube = QtGui.QMenu(self)
		for version in ['WranglerView', 'ArtistView']:
			icon, path = self.config['qube'][version]
			action = qth.makeAction(self.menu_qube, version, icon=icon)
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.set_app_version('qube', v, True))
		self.set_app_version('qube', self.versions['qube'])
		self.gui.l_qube.setMenu(self.menu_qube)

	def _setup_web_menu(self):
		def opentab(x):
			#import webbrowser
			#webbrowser.open_new_tab(x)
			os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s' % x)
			if POPUPWIDGET:
				self.hide()
		self.menu_web = QtGui.QMenu(self)
		self.gui.l_qwiki.setMenu(self.menu_web)
		for thing in cnf.PROGRAMS['webpages']:
			if thing=='-':
				self.menu_web.addSeparator()
			else:
				icon, path = cnf.PROGRAMS['web'][thing]
				action = qth.makeAction(self.menu_web, thing, icon=icon)
				action.triggered.connect(lambda x, t=path: opentab(t))


	def set_app_version(self, what, version=None, launch=False):
		settings = QtCore.QSettings('qscripts', 'qtray')
		if what == 'nuke':
			if version not in self.config['nuke']:
				version = self.config['nuke_default']
			self.versions['nuke'] = version
			settings.setValue('nuke', version)
			# set icon and label on button
			cnf = self.config['nuke'][version]
			self.gui.b_nuke.setIcon(cnf['icon'].getQIcon())
			self.gui.l_nuke.setText(cnf.get('buttonLabel', version))

		if what == 'houdini' and hasattr(self.gui, 'b_houdini'):
			if version not in self.config['houdini']:
				version = self.config['houdini_default']
			self.versions['houdini'] = version
			settings.setValue('houdini', version)
			# set icon and label on button
			cnf = self.config['houdini'][version]
			self.gui.b_houdini.setIcon(cnf['icon'].getQIcon())
			self.gui.l_houdini.setText(cnf.get('buttonLabel', version))

		if what == 'maya':
			self.versions['maya'] = version
			settings.setValue('maya', version)
			try:
				mayas = dict((name, [qicons.logos.maya, path])
				             for name,path in _get_maya_versions())
				puke = mayas[version]
				#self.gui.b_maya.setIcon(mayas[version][0].getQIcon())
			except:
				pass
			if version == 'Maya 2014':
				self.gui.l_maya2.setText('')
			else:
				splat = version.split(' ')
				if len(version.split(' ')) > 2:
					version = '%s %s\n%s' % (splat[0], splat[1], ' '.join(splat[2:]))
				else:
					version += '\n'
				self.gui.l_maya2.setText(version)

		if what == 'mayabeta':
			self.versions['mayabeta'] = version
			settings.setValue('mayabeta', version)
			self.setLabelText(self.gui.l_mayabeta2, self.versions['mayabeta']['name'])

		if what == 'qshot':
			self.versions['qshot'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('qshot', version)
			#self.gui.b_qshot.setIcon(self.config['qshot'][version][0].getQIcon())
			if version=='Qshot':
				self.gui.l_qshot2.setText('')
			else:
				self.gui.l_qshot2.setText(version)

		if what == 'qube':
			self.versions['qube'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('qube', version)
			#self.gui.b_qshot.setIcon(self.config['qshot'][version][0].getQIcon())
			self.gui.b_qube.setIcon(self.config['qube'][version][0].getQIcon())
			self.gui.l_qube_2.setText(version)

		if launch:
			if what in ('qube', 'dragonframe', 'rv', 'qubelocker','qtake','status',
			            'moviedrop', 'create_project', 'qsubmit','qsend',):
				self.launch_something(what)
			else:
				if hasattr(self, '_launch_'+ what):
					func = getattr(self, '_launch_'+ what)
					func()
				else:
					self._launch_application(what)

	def _launch_application(self, what):
		if what=='qshot':
			self._launch_qshot()
		elif what=='qwiki':
			os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s'\
			          % cnf.PROGRAMS['web']['qWiki'][1])
		elif what=='maya':
			version = self.versions['maya']
			mayas = dict((name, path)
			             for name,path in _get_maya_versions())
			startfile(mayas[version])
		elif what=='mayabeta':
			startfile(self.versions['mayabeta']['batfile'])
		else:
			version = self.versions[what]
			puke = self.config[what][version]
			startfile(puke['execute'], write_bat=True)
		if POPUPWIDGET:
			self.hide()

	def _launch_qshot(self, *x):
		version = self.versions['qshot']
		if version == 'Qshot Debug':
			startfile(self.config['qshot'][version][1], write_bat=True)
		else:
			puke = self.config['qshot'][version]
			if not Path(puke[1].replace('"','')).exists():
				# maybe trying to launch beta, but it has been removed from qvisten_pipeline folder
				puke = self.config['qshot']['Qshot']
			startfile(puke[1])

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


	def _on_shot_selected(self, shot):
		self.current_shot = shot

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			if POPUPWIDGET or CX_FREEZE:
				pass
			self.hide()
		else:
			super(QLaunch, self).keyPressEvent(event)

	def launch_something(self, what):
		version = self.versions.get(what)
		launch_something(what, version, self)
		#func = globals().get('launch_'+what)
		#if func:
		#	func(what, self)
		if POPUPWIDGET:
			self.hide()



def startfile(path, widget=None, write_bat=False):
	path = path.replace('"','')
	if ':' in path:
		# Qvisten UNC hack
		path = path.lower().replace('/','\\')\
		    .replace('n:',r'\\qfile01\feature')\
		    .replace('p:',r'\\qfile01\commercial')\
		    .replace('r:',r'\\qarchive01\archive')\
		    .replace('s:',r'\\qfile01\pipeline')
	if write_bat:
		bat = Path(__file__).parent / 'temp.bat'
		bat.write(path)
		bat.startfile()
	elif not os.path.exists(path):
		if widget:
			QtGui.QMessageBox.critical(widget, 'Missing',
			                           'Can\'t find '+path,
			                           QtGui.QMessageBox.Ok)
		else:
			raise OSError('Can\'t find '+path)
	else:
		#pro = subprocess.Popen(r'N:\knutsen\maya2014_Knutsen.bat',
		#                       creationflags=0x08000000)
		os.startfile(path)

def launch_qube(version, widget=None):
	import qshot.apps.qtray.stuff as stuff
	if version=='ArtistView':
		startfile(stuff.PATHS['qube_artistview'], widget)
	else:
		startfile(stuff.PATHS['qube_wranglerview'], widget)
	if POPUPWIDGET:
		widget.hide()


def launch_something(what, version, widget):
	func = globals().get('launch_'+what)
	if func:
		func(version, widget)
	else:
		path = stuff.PATHS[what]
		startfile(path, widget)

class MayaLaunchMenu(QtGui.QMenu):
	mayaVersionSelected = QtCore.Signal(str, str)
	def __init__(self, parent):
		super(MayaLaunchMenu, self).__init__(parent)
		self.DICT = self.__dict__

	def showEvent(self, event):
		self.clear()
		import qshot.qt.qthelpers as qth
		launchFolder = Path(cnf.MAYA_LAUNCHSCRIPT_FOLDER)

		bats = launchFolder.files('*.bat')
		if bats:
			for bat in bats:
				self._addBat(self, bat)

		scriptdir = Path(cnf.MAYA_LAUNCHSCRIPT_FOLDER)
		if not scriptdir.exists():
			return
		self.addSeparator()
		for subdir in launchFolder.dirs():
			self._addSubdirMenu(self, subdir)

		self.addSeparator()

		qth.makeAction(self, 'QBoot...',
		               lambda: os.startfile(cnf.QBOOT_PATH),
		               qicons.Icon(r"S:\pipeline\qscripts\studio\studio-master\studio\qboot\ui\if_command_prompt_98682.png"))

		qth.makeAction(self, 'Open LaunchScript Folder...',
		               lambda: os.startfile(cnf.MAYA_LAUNCHSCRIPT_FOLDER),
		               qicons.folders.folder_open)

		env_py = Path(cnf.MAYA_LAUNCHSCRIPT_FOLDER).parent / 'studio/environment/environment.py'
		qth.makeAction(self, 'Edit environment.py',
		               lambda: Path(env_py).selectfile(),
		               qicons.fileicons.python_file_16)

		super(MayaLaunchMenu, self).showEvent(event)

	def _addSubdirMenu(self, parent, subdir):
		bats = subdir.files('*.bat')
		if bats:
			menu = QtGui.QMenu(self)
			menu.setTitle(subdir.name.capitalize()),
			menu.setIcon(qicons.folders.folder_open.QIcon)
			parent.addMenu(menu)

			for subsub in subdir.dirs():
				self._addSubdirMenu(menu, subsub)

			for bat in bats:
				self._addBat(menu, bat)

	def _addBat(self, menu, batfile):
		text = batfile.read()
		if text.startswith(':'):
			menuLabel = buttonLabel = text[2:].split('\n')[0].strip()
		else:
			menuLabel = buttonLabel = batfile.stem.replace('_', ' ').capitalize()
		if 'qlaunch_label' in text:
			buttonLabel = text.split('qlaunch_label')[1].split('\n')[0].replace('=','').strip()

		icon = qicons.logos.houdini if 'houdini' in batfile.lower() else qicons.logos.maya
		action = qth.makeAction(menu, menuLabel, partial(self.launchMaya, buttonLabel+'\n', batfile), icon)
		return action

	def launchMaya(self, label, batfile):
		if 'houdini' in label.lower():
			os.startfile('%s') % batfile
		else:
			self.mayaVersionSelected.emit(label, batfile)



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
##		               icon=qicons2.logos.tripletex_16)

##		self.addSeparator()
##		qth.makeAction(self, 'Qube Statistics',
##		               lambda *x: os.startfile(qshot.ROOT + "/scripts/_START_JUPYTER.py"),
##		               icon=qicons.logos.qube)
##		self.addSeparator()

##		qth.makeAction(self, 'QConfig',
##		               lambda *x: os.startfile(r"C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\qshot\entities\config\page\config_page.py"),
##		               icon=qicons2.actions.config_dark)
##
##		qth.makeAction(self, 'QPuters',
##		               lambda *x: os.startfile(r"C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\qshot\entities\computer\page\computer_page.py"),
##		               icon=qicons2.actions.config_dark)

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

def qshot_restore_defaults(parent):
	parent._restore_reply = QtGui.QMessageBox.question(parent,
                                                     'Restore Setting',
                                                     ('This will restore all of Qshot\'s default settings. \n'
                                                      'Do you want to continue?'),
                                                     QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
	if parent._restore_reply==QtGui.QMessageBox.Yes:
		import qshot.gui.main
		import subprocess
		subprocess.Popen('%s "%s" clear_settings'\
	                     % (qshot.PYTHON,
	                        qshot.gui.main.__file__.replace('.pyc','.py')))


class MayaMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(MayaMenu, self).__init__(parent)

	def showEvent(self, event):
		self.clear()
		self.parent()._setup_maya_menu()
		super(MayaMenu, self).showEvent(event)


def _get_maya_versions():
	import imp
	x = imp.load_module('qtray_maya_versions',
                        *imp.find_module('qtray_maya_versions', [cnf.STUDIO_DIR]))
	return x.MAYA_VERSIONS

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

if __name__ == "__main__":
	main()
