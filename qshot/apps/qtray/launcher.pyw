import os, sys, time, subprocess, socket
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.widgets.separator import Separator
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.apps.qtray.stuff as stuff

def _get_maya_versions():
	try:
		import imp
		x = imp.load_module('qtray_maya_versions',
			                *imp.find_module('qtray_maya_versions',
			                                [r'S:\pipeline\qscripts\qscripts_current\qscripts']))
		MAYA_VERSIONS = x.MAYA_VERSIONS
	
	except:
		MAYA_VERSIONS = [
		    ['Maya 2016',      r"S:\pipeline\programfiles\maya2016_current.bat"],
		    ['separator',      'separator'],
		    ['Odd',            r'N:\Odd\maya2016_odd.bat'],
		    #['Odd Qscripts 2', r'N:\Odd\maya2016_odd_qs2.bat'],
		    ['separator',      'separator'],
		    ['Olsenbanden',    r"P:\olsenbanden_2016\maya2016_olsen.bat"],
		    ['separator',      'separator'],
		    ['Elias',          r'N:\elias\maya2016_elias.bat'],
		    ['Elias Beta',     r'N:\elias\maya2016_elias_beta.bat'],
		    #['Elias Qscripts 2',r'N:\elias\maya2016_elias_qs2.bat'],
		    ['separator',      'separator'],
		    #['Kongsberg KDA',  r'P:\kongsberg_kda\maya2016_kongsber_kda.bat'],
		    ['separator',      'separator'],
		    ['Knutsen',        r'N:\knutsen\maya2014_Knutsen.bat'],
		    ['Knutsen/Arnold', r'N:\knutsen\maya2014_Knutsen_with_License.bat'],
		    ['separator',      'separator'],
		    ['Maya 2014',      r"S:\pipeline\programfiles\maya2014_current.bat"],
		    ['Qscripts Beta',  r"s:\pipeline\programfiles\maya2016_beta.bat"],
		    ['No Scripts',     r"s:\pipeline\programfiles\maya2016_no_scripts.bat"]]
	return MAYA_VERSIONS

import qshot.apps.qtray.ui.launcher_ui as ui


PYTHON = 'c:/python26/python.exe'
PYTHONW = PY_QSHOT = PY_QTRAY = PY_QTAKE = 'c:/python26/pythonw.exe'
if os.path.exists('c:/python26/qvisten_pythons/qshot.exe'):
	PY_QSHOT = 'c:/python26/qvisten_pythons/qshot.exe'
if os.path.exists('c:/python26/qvisten_pythons/qtake.exe'):
	PY_QTAKE = 'c:/python26/qvisten_pythons/qtake.exe'

QSHOT = qshot.ROOT
OMNIBAR = False
NUKE_BAT = r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'

PROGRAMS  = {
		    'nuke_versions': ['Nuke 9', 'NukeX 9', 'NukeX 9 Assist',
                              'Nuke 9 (no scripts/plugins)',
                              '-', 
                              'Nuke 10', 'NukeX 10', 'NukeX 10 Assist',
                              'Nuke 10 (no scripts/plugins)',
                              '-',
                              'Nuke Studio',
                              '-', 
                              'Nuke 9/Qshot 3 beta', 'NukeX 9/Qshot 3 beta', 'Nuke 9 Assist/Qshot 3 beta',
                              '-', 
                              'Nuke 10/Qshot 3 beta', 'NukeX 10/Qshot 3 beta', 'Nuke 10 Assist/Qshot 3 beta'],
		    'nuke_default': 'Nuke 9',
            'nuke': {

		        'Nuke 9':  {
                    'icon': qicons.logos.nuke9,
                    'execute': NUKE_BAT + ' nuke9'},

		        'NukeX 9': {
                        'icon': qicons.logos.nukeX9,
                        'execute': NUKE_BAT + ' nuke9 --nukex'},

		        'NukeX 9 Assist': {
                    'buttonLabel': 'N9 Assist',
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

                'Nuke 9/Qshot 3 beta': {
                    'buttonLabel': 'N9-beta',
                    'icon': qicons.logos.nuke9,
                    'execute': NUKE_BAT + ' nuke9beta'},

		        'NukeX 9/Qshot 3 beta': {
                    'buttonLabel': 'N9X-beta',
                    'icon': qicons.logos.nukeX9,
                    'execute': NUKE_BAT + ' nuke9beta --nukex'},

		        'Nuke 9 Assist/Qshot 3 beta': {
                    'buttonLabel': 'N9-a bta',
                    'icon': qicons.logos.nukeX9,
                    'execute': NUKE_BAT + ' nuke9beta --nukeassist'},


                'Nuke 10/Qshot 3 beta': {
                    'buttonLabel': 'N10-beta',
                    'icon': qicons.logos.nuke9,
                    'execute': NUKE_BAT + ' nuke10beta'},

		        'NukeX 10/Qshot 3 beta': {
                    'buttonLabel': 'N10X-beta',
                    'icon': qicons.logos.nukeX9,
                    'execute': NUKE_BAT + ' nuke10beta --nukex'},

		        'Nuke 10 Assist/Qshot 3 beta': {
                    'buttonLabel': 'N10 asst',
                    'icon': qicons.logos.nukeX9,
                    'execute': NUKE_BAT + ' nuke10beta --nukeassist'},


##                'Nuke 10/Qshot 3 beta': {
##                    'buttonLabel': 'N9-beta',
##                    'icon': qicons.logos.nuke9,
##                    'execute': NUKE_BAT + ' nuke10beta'},
##
##		        'NukeX 10/Qshot 3 beta': {
##                    'buttonLabel': 'N9X-beta',
##                    'icon': qicons.logos.nukeX9,
##                    'execute': NUKE_BAT + ' nuke10beta --nukex'},
		        },


		    'qshot': {
		        'Qshot':        [qicons.launcher.qshot,
		                         r'"C:\qvisten_pipeline\qshot\qshot\MAIN.pyw"'],
		        'Qshot Debug':[qicons.launcher.qshot,
                               r'"C:\qvisten_pipeline\qshot\qshot\gui\main.py log"'],
		        'Qshot 3 Alpha':[qicons.launcher.qshot,
		                         r'"C:\qvisten_pipeline\qshot_beta\qshot\MAIN.pyw"'],
		        'Qshot Dev':    [qicons.launcher.qshot,
                                 r'"C:\qvisten_pipeline\qshot-dev\qshot\MAIN.pyw"'],
		        'Qshot 2.5.6':  [qicons.launcher.qshot,
                                "S:\pipeline\qscripts\deploy\qshot_2_5_6\qshot\MAIN.pyw"],
		        },

		    #'maya': dict((name, [qicons.logos.maya, path]) for name,path in MAYA_VERSIONS),

		    'qube': {
		        'WranglerView': [qicons.logos.qube,
		                          'sldslklskd'],
		        'ArtistView': [qicons.logos.qube_artistview,
		                          'sldslklskd'],
            },

		    'web': {
		        'qWiki': [qicons.logos.wiki,
                          'http://qwiki/index.php?title=Main_Page'],
		        'Install': [qicons.actions.install, 'http://install'],
            }
}

POPUPWIDGET = True
POPUP_MAXIMUM_WINDOW_HEIGHT = 300

if __name__=='__main__':
	POPUPWIDGET = False

if POPUPWIDGET:
	import qshot.qt.projexui.xpopupwidget as xpopupwidget
	class _base(xpopupwidget.XPopupWidget):#, ui.Ui_MainWindow):
		pass
else:
	class _base(QtGui.QMainWindow):#, ui.Ui_MainWindow):
		pass

class QLaunch(_base):
	def __init__(self, parent=None, standalone=POPUPWIDGET, solan=True, moveStuffLala=True):
		super(QLaunch, self).__init__(parent)
		self.layout().setMargin(0)
		self.DICT = self.__dict__
		self._moveStuffLala = moveStuffLala

		self.platform = 'win'
		if POPUPWIDGET:
			self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
			self.setMaximumHeight(POPUP_MAXIMUM_WINDOW_HEIGHT)
		self.current_entity = None

		self.gui = ui.Ui_MainWindow()
		self.gui.setupUi(self)
		self.gui.label.hide()

##		self.gui.logoButton.setIcon(qicons.launcher.launch.QIcon)
##		self.gui.logoButton.setIconSize(QtCore.QSize(32, 32))
##
##		#self.layout().setMargin(10)

		mmmemeneu = ToolsMenu(self)

		self.gui.b_create_project.setMenu(mmmemeneu)

		self.config = PROGRAMS

		settings = QtCore.QSettings('qscripts', 'qtray')
		self.versions = {
		    'nuke': settings.value('nuke', 'Nuke 8'),
		    'maya': settings.value('maya', 'Maya 2014'),
		    'qshot': settings.value('qshot', 'Qshot'),
		    'qube': settings.value('qube', 'ArtistView')
		}

		if POPUPWIDGET:
			self.setAnchor(self.Anchor.BottomCenter)
			self.gui.centralwidget.setStyleSheet('')
			self._dialogButton.hide()
			self._closeButton.hide()
		else:
			self.gui.b_tearoff.hide()
			self.gui.b_close.hide()
			set_windows_app_id('QLaunch')

		self.gui.l_qlaunch.setToolTip('<font color=black><b>%s</b><br><br>%s' % (__file__, '<br>'.join(sys.path)))

		self.setContentsMargins(0,0,0,0)
		self.gui.centralwidget.setContentsMargins(0,0,0,0)
		self.gui.centralwidget.layout().setContentsMargins(0,0,0,0)
		self.gui.widget_2.setContentsMargins(10,10,10,10)

		if OMNIBAR:
			self._setup_omnibar()
		self._setup_app_buttons()
		self.gui.b_tearoff.clicked.connect(self.tearoff)

		self._setup_nuke_menu()
		self._setup_qube_menu()
		self._setup_qshot_menu()
		self._setup_web_menu()

		self.menu_maya = MayaMenu(self)
		self.set_app_version('maya', self.versions['maya'])
		self.gui.l_maya.setMenu(self.menu_maya)


	def _setup_app_buttons(self):
		for thing in ('qshot','qwiki', 'maya', 'nuke'):
			try:
				button = getattr(self.gui, 'b_'+thing)
				func   = getattr(self, '_launch_'+thing)
				button.clicked.connect(func)
			except Exception as err:
				print 'Fail:', thing, err
				pass

		for thing in ('qube','dragonframe', 'rv', 'qubelocker','qtake','status',
		              'moviedrop', 'create_project', 'qsubmit','qsend',):
			button = getattr(self.gui, 'b_'+thing, None)
			if button:
				button.clicked[bool].connect(lambda b, x=thing: self.launch_something(x))


	def _setup_qshot_menu(self):
		# qshot
		self.menu_qshot = QtGui.QMenu(self)
		qshot_versions = ['Qshot', '-', 'Qshot Debug',
		                  'Qshot 2.5.6',]
		if Path('c:/qvisten_pipeline/qshot_beta').exists()\
	       and qshot.USERNAME in ('jo','joju'):
			qshot_versions.insert(2, 'Qshot 3 Alpha')
		if Path('c:/qvisten_pipeline/qshot-dev').exists()\
	       and qshot.USERNAME in ('jo','joju'):
			qshot_versions.insert(3, 'Qshot Dev')
		for i, version in enumerate(qshot_versions):
			if version=='-':
				self.menu_qshot.addSeparator()
				continue
			if version not in self.config['qshot']:
				continue
			icon, path = self.config['qshot'][version]
			if i == 0:
				action = qth.makeAction(self.menu_qshot, 'Qshot '+qshot.__version__)
			else:
				label = version.replace(' (old)', '')
				action = qth.makeAction(self.menu_qshot, label)
			action.triggered[bool].connect(lambda x, v=version: \
		                               self.set_app_version('qshot', v, True))
		self.set_app_version('qshot', self.versions['qshot'])
		self.gui.l_qshot.setMenu(self.menu_qshot)


	def _setup_maya_menu(self):
		for name, path in _get_maya_versions():
			if name in ('-', 'separator'):
				self.menu_maya.addSeparator()
			else:
				callback = lambda x, v=name: self.set_app_version('maya', v, True)
				action = qth.makeAction(self.menu_maya, name,
				                        callback, qicons.logos.maya)

		self.menu_maya.addSeparator()
		action = qth.makeAction(self.menu_maya, 'Maya Launcher...',
	                            lambda: self.startfileandclose(self.menu_maya, 
		                                                       r"S:\pipeline\qscripts\qscripts_current\qscripts\apps\maya\startup\set_maya_env.pyw"),
		                        qicons.launcher.launch)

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

		self.set_app_version('nuke', self.versions['nuke'])
		self.gui.l_nuke.setMenu(self.menu_nuke)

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
			import webbrowser
			webbrowser.open_new_tab(x)
		self.menu_web = QtGui.QMenu(self)
		self.gui.l_qwiki.setMenu(self.menu_web)
		for thing in ['qWiki', 'Install']:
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
			self.gui.l_qube2.setText(version)

		if launch:
			if what in ('qube', 'dragonframe', 'rv', 'qubelocker','qtake','status',
		            'moviedrop', 'create_project', 'qsubmit','qsend',):
				print "self.launch_something(%s))" % what
				self.launch_something(what)
			else:
				func = getattr(self, '_launch_'+ what)
				func()

	def _launch_nuke(self, *x):
		version = self.versions['nuke']
		puke = self.config['nuke'][version]
		print puke['execute']
		startfile(puke['execute'], write_bat=True)
		if POPUPWIDGET:
			self.hide()


	def _launch_maya(self, *x):
		version = self.versions['maya']
		mayas = dict((name, path) 
		             for name,path in _get_maya_versions())
		print mayas[version]
		startfile(mayas[version])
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
		print 'availableGeometry',  availableGeometry.width(), availableGeometry.height()
		print 'widthh/height    ', w,h
		#chrome_w = [20, 2][POPUPWIDGET]
		#chrome_h = [40, 0][POPUPWIDGET]
		self.move(availableGeometry.width()  - w - [15,1][POPUPWIDGET],
		          availableGeometry.height() - h - [40,1][POPUPWIDGET])
		self.raise_()
		self.setFocus()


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
		print 'SHOTS SELECTED', shot
		self.current_shot = shot

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			if POPUPWIDGET:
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
		if POPUPWIDGET: self.hide()

	def _launch_qsubmit(self, *x):
		if 'qshot-dev' in __file__:
			startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_page.py")
		else:
			startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qrender/qrender_2_1_2/qrender/gui/_launch_rendersubmit.pyw')
		if POPUPWIDGET: self.hide()

	def _launch_qwiki(self, *x):
		import webbrowser
		webbrowser.open_new_tab('http://qwiki')
		if POPUPWIDGET: self.hide()


def startfile(path, widget=None, write_bat=False):
	path = path.replace('"','')
	if ':' in path:
		# Qvisten UNC hack
		path = path.lower().replace('/','\\')\
		                   .replace('n:',r'\\qfile01\feature')\
		                   .replace('p:',r'\\\\qfile01\commercial')\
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
	if POPUPWIDGET: widget.hide()


def launch_something(what, version, widget):
	func = globals().get('launch_'+what)
	if func:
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
		qth.makeAction(self, 'ScreenGrab',
		               lambda *x: os.startfile(qshot.ROOT + '/qt/tank/launch.pyw'),
		               icon=qicons.Icon(r"C:\qvisten_pipeline\qshot\icons\launcher\screengrab.png"))
		acs = self._qtrayMenu.actions
		#self.addAction(acs['Environment Setup'])
		#self.addAction(acs['Render HealthCheck'])
		#self.addAction(acs['Create Project'])
		def fuckThisShit():
			import qshot.apps.published.published_window as pub
			self.fuckWindow = pub.PublishedWindow(parent, None)
			self.fuckWindow.show()

		qth.makeAction(self, 'Qshot Loader Alpha',
		               lambda *x: os.startfile(r"c:\qvisten_pipeline\qshot-dev\qshot\apps\published\published_window.py"),
		               icon=qicons.qshot.load4)

		qth.makeAction(self, 'QConfig',
		               lambda *x: os.startfile("C:\qvisten_pipeline\qshot_beta\qshot\entities\config\page\config_page.pyw"),
		               icon=qicons.actions.config_dark)
		qth.makeAction(self, 'QConfig',
		               lambda *x: os.startfile("C:\qvisten_pipeline\qshot_beta\qshot\entities\config\page\config_page.pyw"),
		               icon=qicons.actions.config_dark)
		qth.makeAction(self, 'Restore Qshot defaults', self._qshot_restore,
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

	def _qshot_restore(self, *x):
		self._restore_reply = QtGui.QMessageBox.question(self,
			                                'Restore Setting',
			                                ('This will restore all of Qshot\'s default settings setttings. \n'
			                                 'You should only use this if Qshot crashes during startup.\n'
			                                 'Do you want to continue?'),
			                                QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
		if self._restore_reply==QtGui.QMessageBox.Yes:
			import qshot.gui.main
			import subprocess
			subprocess.Popen('c:/python26/python.exe "%s" clear_settings'\
		                     % qshot.gui.main.__file__.replace('.pyc','.py'))

class MayaMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(MayaMenu, self).__init__(parent)

	def showEvent(self, event):
		self.clear()
		self.parent()._setup_maya_menu()
		super(MayaMenu, self).showEvent(event)



def qlaunchButton(parent):
	qtrayIcon = qicons.qvistenIcons.qvistenGreen
	qtrayIcon = qicons.qvistenIcons.qvisten_bw
	#qtrayIcon = qicons.launcher.launch
	qtrayIcon = qicons.qvistenIcons.qvisten_bw
	qlaunchButton = QtGui.QPushButton()
	qlaunchButton.setIcon(qtrayIcon.getQIcon())
	qlaunchButton.setFlat(True)
	qlaunchButton.resize(30, 36)
	qlaunchButton.setToolTip('Show Qlaunch')
	qlaunchButton.setStatusTip('Show Qlaunch')
	qlaunchButton.setStyleSheet('color:rgb(100,100,100)')
	qlaunchButton.clicked.connect(lambda *x: buildParentedLauncher(parent, qlaunchButton))
	return qlaunchButton


def buildParentedLauncher(parent, button):
	"""Build a QLaunch widget as child of another widget, for example Qshot window"""
	top = button.topLevelWidget()
	if not parent.launcher:
		launch = parent.launcher = QLaunch(top)#, moveStuffLala=False)
		launch.setAnchor(launch.Anchor.TopCenter)
		launch.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
		launch.setStyleSheet("background-color:rgb(55,55,55)")
		launch.gui.widget.setStyleSheet("background-color:rgb(35,35,35)")
	else:
		launch = parent.launcher
	if launch.isVisible():
		launch.hide()
		return

	launch.show()
	availableGeometry = QtGui.QDesktopWidget().availableGeometry()

	pos = button.pos()
##	pos = QtGui.QCursor().pos()
	pos = top.mapToGlobal(pos)
##	print 'BUTT POS', pos
##	#pos = launch.mapFromGlobal(pos)
##	#pos = top
##	print 'MOVE POS', pos
##	#pos = QtCore.QPoint((pos.x()-launch.width()/2) + 3,
##	#                    pos.y())#+383
	if availableGeometry.height() - pos.y() > launch.height()-50:
		# position below
		pos = QtCore.QPoint((pos.x()-launch.width()/2) + 15,
		                    pos.y() + 20)
		launch.setAnchor(xpopupwidget.XPopupWidget.Anchor.TopCenter)

	else:
		# position above
		pos = QtCore.QPoint((pos.x()-launch.width()/2) + 15,
		                    pos.y() - launch.height())#+383
		launch.setAnchor(xpopupwidget.XPopupWidget.Anchor.BottomCenter)

	parent.launcher.move(pos)
	try:
		# if in Qshot window
		parent.parent().config_global.save()
	except:
		pass
	return launch


if __name__ == "__main__":
	import sys
	qapp = QtGui.QApplication(sys.argv)
	window = QLaunch()
	#window.setWindowIcon(qicons.launcher.launch.QIcon)
	window.show()
	sys.exit(qapp.exec_())