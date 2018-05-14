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

if os.getenv('USERNAME', os.getenv('USER')) in ('frode','raymond','jo','carl','randi','are',
                                                'alexander','alvaro','martin','arnfinn',):
	# Maya beta/Qshot 3
	import qshot.apps.qtray.ui.launcher2_ui as ui
else:
	import qshot.apps.qtray.ui.launcher_ui as ui

POPUPWIDGET = (__name__!='__main__'
               and not getattr(__main__, 'CX_FREEZE', False))
POPUP_MAXIMUM_WINDOW_HEIGHT = 300

if POPUPWIDGET:
	import qshot.qt.projexui.xpopupwidget as xpopupwidget
	class _base(xpopupwidget.XPopupWidget):#, ui.Ui_MainWindow):
		pass
else:
	class _base(QtGui.QMainWindow):#, ui.Ui_MainWindow):
		pass


if os.path.exists('c:/python27/qvisten_pythons/qshot.exe'):
	PY_QSHOT = 'c:/python27/qvisten_pythons/qshot.exe'
else:
	PY_QSHOT = 'c:/python27/qvisten_pythons/pythonw.exe'

QSHOT = qshot.ROOT
OMNIBAR = False
NUKE_BAT = r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'
NUKE3 = True
MAYA_LAUNCHSCRIPT_FOLDER = r"S:\pipeline\qscripts\studio\studio-dev\launchers"

PROGRAMS  = {
    'nuke_versions': ['Nuke 9', 'NukeX 9', 'NukeX 9 Assist',
                      'Nuke 9 (no scripts/plugins)',
                      '-',
                      'Nuke 10', 'NukeX 10', 'NukeX 10 Assist',
                      'Nuke 10 (no scripts/plugins)',
                      '-',
                      'Nuke 11', 'NukeX 11', 'NukeX 11 Assist',
                      'Nuke 11 (no scripts/plugins)',
                      '-',
                      'Nuke Studio',
                      'HieroPlayer'],
    'nuke_default': 'Nuke 10',
    'nuke': {
        'Nuke 9':  {
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke9'},

        'NukeX 9': {
            'icon': qicons.logos.nukeX9,
            'execute': NUKE_BAT + ' nuke9 --nukex'},

        'NukeX 9 Assist': {
            'buttonLabel': 'Assist 9',
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke9 --nukeassist'},

        'Nuke 9 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_BAT + ' nuke9 --safe -V'},

        'Nuke 10':  {
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke10'},

        'NukeX 10': {
            'icon': qicons.logos.nukeX9,
            'execute': NUKE_BAT + ' nuke10 --nukex'},

        'NukeX 10 Assist': {
            'buttonLabel': 'Assist 10',
            'icon': qicons.logos.nuke9,
            'execute': NUKE_BAT + ' nuke10 --nukeassist'},

        'Nuke 10 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_BAT + ' nuke10 --safe -V'},

        'Nuke Studio': {
            'buttonLabel': 'N Studio',
            'icon': qicons.logos.nukeStudio,
            'execute': NUKE_BAT + ' nuke10 --studio'},

        'HieroPlayer': {
            'buttonLabel': 'Hiero Pl',
            'icon': qicons.logos.hiero,
            'execute': NUKE_BAT + ' nuke10 --player'},

        'Nuke 11':  {
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT + ' nuke11beta'},

        'NukeX 11': {
            'icon': qicons.logos.nukeX7,
            'execute': NUKE_BAT + ' nuke11beta --nukex'},

        'NukeX 11 Assist': {
            'buttonLabel': 'Assist 11',
            'icon': qicons.logos.nuke7,
            'execute': NUKE_BAT + ' nuke11beta --nukeassist'},

        'Nuke 11 (no scripts/plugins)': {
            'buttonLabel': 'N Default',
            'icon': qicons.logos.nuke9grey,
            'execute': NUKE_BAT + ' nuke11beta --safe -V'},

      },
    'houdini': {
        'Houdini 15.0 Elias': {
            'buttonLabel': 'Hou 15.0',
            'icon': qicons.logos.houdini,
            'execute': r"N:\elias\houdini_15.0_elias.bat"},
        'Houdini 15.5 Elias': {
            'buttonLabel': 'Hou 15.5',
            'icon': qicons.logos.houdini,
            'execute': r"N:\elias\houdini_15.0_elias.bat"}},
    'houdini_versions': ['Houdini 15.0 Elias', 'Houdini 15.5 Elias'],


    'qshot': {
        'Qshot':        [qicons.film.clapper_blue,
                        r'%s\qshot_main.pyw' % qshot.ROOT_PACKAGE],
        'Qshot Debug':  [qicons.icons.command_prompt_16,
                         r'%s\gui\main.py log' % qshot.ROOT],
        'Qshot 2.7':   [qicons.film.clapper_red,
                         r'C:\qvisten_pipeline\qshot_testing\qshot-2.7\qshot_main.pyw'],
        'Qshot Previous Version':  [qicons.film.clapper_green,
                                    r"S:\pipeline\qscripts\deploy\qshot_2_6_10\qshot_main.pyw"],
        'Qshot Dev':    [qicons.icons.firebug_16,
                         r'c:\qvisten_pipeline\qshot-dev\qshot_main.pyw'],
        },

    'qshot_menuItems': ['Qshot', '-', 'Qshot Debug', '-', 'Qshot 2.7', 'Qshot Previous Version'],

    #'maya': dict((name, [qicons.logos.maya, path]) for name,path in MAYA_VERSIONS),

    'qube': {
        'WranglerView': [qicons.logos.qube,
                         'sldslklskd'],
        'ArtistView': [qicons.logos.qube_artistview,
                       'sldslklskd'],
        },

    'web': {
        'qWiki':      [qicons.logos.google_sites_16,
                       'https://sites.google.com/a/qvisten.no/qwiki/'],
        'Install':    [qicons.actions.install,
                       'http://install.qvisten.no/'],
        'Licenses':   [qicons.icons.info_12,
                       'http://license_usage.qvisten.no/'],
        'Sabeltann Wiki': [qicons.qvisten.kutoppen,
                          'https://sites.google.com/a/qvisten.no/sabeltann-wiki/'],	    
        'Kutoppen Wiki': [qicons.qvisten.kutoppen,
                          'https://sites.google.com/a/qvisten.no/kutoppen-wiki/home?pli=1'],
        'Elias Wiki': [qicons.qvisten.elias,
                       'https://sites.google.com/a/qvisten.no/elias-wiki/'],
        'Rv Docs': [qicons.apps.rv,
                    'http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html'],
        'Qube Docs': [qicons.apps.qube,
                    'http://docs.pipelinefx.com/display/QUBE/Qube%21+Documentation'],
        'Tripletex': [qicons.logos.tripletex,
                    'https://www.tripletex.no/']
    },
    'webpages': ['qWiki','Install','Licenses','Kutoppen Wiki','Elias Wiki','-','Tripletex']
}

if Path('c:/qvisten_pipeline/qshot-dev').exists()\
   and qshot.USERNAME in ('jo','joju'):
	PROGRAMS['qshot_menuItems'].insert(2, 'Qshot Dev')

class QLaunch(_base):
	_buttons_with_click_command=('qshot','qwiki', 'maya', 'nuke', 'houdini')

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

		if hasattr(self.gui, 'b_mayabeta'):
			self.mayaLaunchMenu = MayaLaunchMenu(self)
			self.gui.b_mayabeta.setMenu(self.mayaLaunchMenu)

		self.config = PROGRAMS

		settings = QtCore.QSettings('qscripts', 'qtray')
		self.versions = {
		    'houdini': settings.value('houdini', 'Houdini 15.5 Elias'),
		    'nuke':    settings.value('nuke', 'Nuke 8'),
		    'maya':    settings.value('maya', 'Maya 2014'),
		    'qshot':   settings.value('qshot', 'Qshot'),
		    'qube':    settings.value('qube', 'ArtistView')
		}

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

		if OMNIBAR:
			self._setup_omnibar()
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


	def _setup_qshot_menu(self):
		# qshot
		self.menu_qshot = QtGui.QMenu(self)

		for i, version in enumerate(self.config['qshot_menuItems']):
			if version=='-':
				self.menu_qshot.addSeparator()
				continue
			if version not in self.config['qshot']:
				continue
			icon, path = self.config['qshot'][version]
			if Path(path.split(' ')[0]).exists():
				if i == 0:
					action = qth.makeAction(self.menu_qshot, 'Qshot (default)')
				else:
					label = version.replace(' (old)', '')
					action = qth.makeAction(self.menu_qshot, label)
				action.triggered[bool].connect(lambda x, v=version: \
					                           self.set_app_version('qshot', v, True))
				action.setIcon(icon.QIcon)
		self.set_app_version('qshot', self.versions['qshot'])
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
		for version in self.config['nuke_versions']:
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
				                               self.set_app_version('nuke', v, True))
			else:
				action = qth.makeAction(self.menu_nuke,
				                        cnf.get('menuLabel', version),
				                        icon=cnf['icon'])
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.set_app_version('nuke', v, True))

		if self.versions['nuke'] not in self.config['nuke']:
			self.set_app_version('nuke', self.config['nuke_default'])
		else:
			self.set_app_version('nuke', self.versions['nuke'])
		self.gui.l_nuke.setMenu(self.menu_nuke)
#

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
		for thing in PROGRAMS['webpages']:
			if thing=='-':
				self.menu_web.addSeparator()
			else:
				icon, path = PROGRAMS['web'][thing]
				action = qth.makeAction(self.menu_web, thing, icon=icon)
				action.triggered.connect(lambda x, t=path: opentab(t))


	def set_app_version(self, what, version=None, launch=False):
		if what == 'nuke':
			if version not in self.config['nuke']:
				version = self.config['nuke_default']
			self.versions['nuke'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('nuke', version)
			# set icon and label on button
			cnf = self.config['nuke'][version]
			self.gui.b_nuke.setIcon(cnf['icon'].getQIcon())
			self.gui.l_nuke.setText(cnf.get('buttonLabel', version))

		if what == 'houdini' and hasattr(self.gui, 'b_houdini'):
			if version not in self.config['houdini']:
				version = self.config['houdini_default']
			self.versions['houdini'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('houdini', version)
			# set icon and label on button
			cnf = self.config['houdini'][version]
			self.gui.b_houdini.setIcon(cnf['icon'].getQIcon())
			self.gui.l_houdini.setText(cnf.get('buttonLabel', version))

		if what == 'maya':
			self.versions['maya'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('maya', version)
			try:
				mayas = dict((name, [qicons.logos.maya, path])
				             for name,path in _get_maya_versions())
				puke = mayas[version]
				self.gui.b_maya.setIcon(mayas[version][0].getQIcon())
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
			          % PROGRAMS['web']['qWiki'][1])
		elif what=='maya':
			version = self.versions['maya']
			mayas = dict((name, path)
			             for name,path in _get_maya_versions())
			startfile(mayas[version])
		else:
			version = self.versions[what]
			puke = self.config[what][version]
			print puke['execute']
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

	def _setup_omnibar(self):
		import qshot.qt.omnibar.omnibar_shots as omnibar
		loader1 = omnibar.DataLoader(additional_columns=['project_id'])
		self.omnibar = omnibar.ShotOmnibar(self, loader1, autoClose=False)
		self.omnibar.setMinimumHeight(25)
		self.omnibar.somethingSelected.connect(self._on_shot_selected)
		#omnibar_widget.setupCompletion(loader1)
		self.gui.widget_2.layout().insertWidget(1, self.omnibar)
		self.gui.widget_2.layout().insertWidget(2, Separator())
##		else:
##			for x in ('l_select_shot', 'b_open_in_qshot', 'b_open_folder', 'b_play_shot', 'b_play_sequence'):
##				getattr(self, x).hide()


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

	def _launch_qsubmit(self, *x):
		if 'qshot-dev' in __file__:
			startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_page.py")
		else:
			startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qrender/qrender_2_1_2/qrender/gui/_launch_rendersubmit.pyw')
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
	def __init__(self, parent):
		super(MayaLaunchMenu, self).__init__(parent)
		self.DICT = self.__dict__

	def showEvent(self, event):
		self.clear()
		import qshot.qt.qthelpers as qth

		qth.makeAction(self, 'QBoot...',
		               lambda: os.startfile(r"S:\pipeline\qscripts\studio\studio-dev\qboot.pyw"),
		               qicons.Icon(r"S:\pipeline\qscripts\studio\studio-dev\studio\qboot\ui\if_command_prompt_98682.png"))

		scriptdir = Path(MAYA_LAUNCHSCRIPT_FOLDER)
		if not scriptdir.exists():
			return
		self.addSeparator()
		items = []
		for f in scriptdir.files('*.bat'):
			text = f.read()
			if text.startswith('::'):
				label = text[2:].split('\n')[0].strip()
				items.append([label, f])
			else:
				items.append([f.stem, f])

		for label, bat in items:
			qth.makeAction(self, label, partial(os.startfile, bat), qicons.logos.maya)


		self.addSeparator()
		qth.makeAction(self, 'Open LaunchScript Folder...',
		               lambda: os.startfile(r"S:\pipeline\qscripts\studio\studio-dev\launchers"),
		               qicons.folders.folder_open)
		qth.makeAction(self, 'Edit environment.py',
		               lambda: Path("S:\pipeline\qscripts\studio\studio-dev\studio\environment\environment.py").selectfile(),
		               qicons.fileicons.python_file_16)

		super(MayaLaunchMenu, self).showEvent(event)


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
##		               lambda *x: os.startfile(QSHOT + "/scripts/_START_JUPYTER.py"),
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
	studiodir = r'S:\pipeline\qscripts\studio\studio_1.0\studio'
	if 'qshot-dev' in __file__:
		studiodir = r'S:\pipeline\qscripts\studio\studio-dev\studio'
	import imp
	x = imp.load_module('qtray_maya_versions',
                        *imp.find_module('qtray_maya_versions', [studiodir]))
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
