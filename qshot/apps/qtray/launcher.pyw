import os, sys, time, subprocess, socket
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.widgets.separator import Separator
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.apps.qtray.stuff as stuff

if qshot.USERNAME in ('jo','joju', 'alexander'):
	import qshot.apps.qtray.ui.launcher2_ui as ui
else:
	import qshot.apps.qtray.ui.launcher_ui as ui


PYTHON = 'c:/python26/python.exe'
PYTHONW = PY_QSHOT = PY_QTRAY = PY_QTAKE = 'c:/python26/pythonw.exe'
if os.path.exists('c:/python26/qvisten_pythons/qshot.exe'):
	PY_QSHOT = 'c:/python26/qvisten_pythons/qshot.exe'
if os.path.exists('c:/python26/qvisten_pythons/qtake.exe'):
	PY_QTAKE = 'c:/python26/qvisten_pythons/qtake.exe'

QSHOT = qshot.ROOT
OMNIBAR = False

PROGRAMS  = {
		    'nuke_versions': ['Nuke 9', 'NukeX 9', 'NukeX 9 Assist', 'Nuke 9 (no scripts/plugins)', '-', 'Nuke Studio'],
		    'nuke_default': 'Nuke 9',
            'nuke': {
##		        'Nuke 7':  [qicons.logos.nuke7,
##		                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'],
##		        'NukeX 7': [qicons.logos.nuke7,
##		                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKEx.bat'],
##		        'Nuke 8':  [qicons.logos.nuke8,
##		                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE8.bat'],
##		        'NukeX 8': [
##                    qicons.logos.nuke8,
##                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKEx8.bat'],
		        'Nuke 9':  [
                    qicons.logos.nuke9,
                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE9.bat'],
		        'NukeX 9': [
                    qicons.logos.nukeX9,
                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE9.bat --nukex'],
		        'NukeX 9 Assist': [
                    qicons.logos.nuke9,
                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE9.bat --nukeassist'],
		        'Nuke 9 (no scripts/plugins)': [
                    qicons.logos.nuke9grey,
                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE9.bat --safe -V'],
		        'Nuke Studio': [
                    qicons.logos.nukeStudio,
                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE9.bat --studio'],
		        },
		    'qshot': {
		        'Qshot':        [qicons.launcher.qshot,
		                         r'"C:\qvisten_pipeline\qshot\qshot\MAIN.pyw"'],
		        'Qshot Beta':   [qicons.launcher.qshot,
		                         r'"C:\qvisten_pipeline\qshot_beta\qshot\MAIN.pyw"'],
		        'Qshot Alpha':   [qicons.launcher.qshot,
		                         r'"C:\qvisten_pipeline\qshot-dev\qshot\MAIN.pyw"'],
		        'Qshot Debug':  [qicons.launcher.qshot,
		                         r'"C:\qvisten_pipeline\qshot\qshot\gui\main.py"'],
##		        'Qshot 2.2.4':  [qicons.launcher.qshot,
##		                         r"S:\pipeline\qscripts\qshot\qshot_2_2_4\qshot\MAIN.pyw"],
##		        'Qshot 2.2.9':  [qicons.launcher.qshot,
##		                         "S:\pipeline\qscripts\qshot\qshot_2_2_9\qshot\MAIN.pyw"],
##		        'Qshot 2.3.0':    [qicons.launcher.qshot,
##		                         "S:\pipeline\qscripts\qshot\qshot_2_3_0\qshot\MAIN.pyw"],
##		        'Qshot 2.3.2':    [qicons.launcher.qshot,
##		                         "S:\pipeline\qscripts\qshot\qshot_2_3_3\qshot\MAIN.pyw"],
##		        'Qshot 2.3.3':    [qicons.launcher.qshot,
##		                         "S:\pipeline\qscripts\qshot\qshot_2_3_3\qshot\MAIN.pyw"],
##		        'Qshot 2.3.4':    [qicons.launcher.qshot,
##		                         "S:\pipeline\qscripts\qshot\qshot_2_3_4\qshot\MAIN.pyw"],
##		        'Qshot 2.3.7 (old)':    [qicons.launcher.qshot,
##		                         "S:\pipeline\qscripts\qshot\qshot_2_3_7\qshot\MAIN.pyw"]
		        'Qshot 2.3.8 (old)':    [qicons.launcher.qshot,
		                         "S:\pipeline\qscripts\deploy\qshot_2_3_8\qshot\MAIN.pyw"]
		        },
		    'maya': {
		        'Maya 2014': [qicons.logos.maya,
		                      r'C:\Program Files\Autodesk\Maya2014\bin\maya.exe'],
		        'Knutsen':   [qicons.logos.maya,
                              r"N:\knutsen\maya2014_Knutsen.bat"],
		        'Knutsen/Arnold': [qicons.logos.maya,
                                   r"N:\knutsen\maya2014_Knutsen_with_License.bat"],
		        'Qscripts Beta': [qicons.logos.maya,
                                  r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qtools\maya2014_beta.bat"],
		        'Qscripts Alpha': [qicons.logos.maya,
                                   r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qtools\maya2014_jj.bat"],
                'No Scripts': [qicons.logos.maya,
                               r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qtools\maya2014_no_scripts.bat"],
		        },
		    'qube': {
		        'WranglerView': [qicons.logos.qube,
		                          'sldslklskd'],
		        'ArtistView': [qicons.logos.qube_artistview,
		                          'sldslklskd'],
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
		#POPUPWIDGET = standalone

##		self.paths = read_config()
		self.platform = 'win'
		if POPUPWIDGET:
			self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
			self.setMaximumHeight(POPUP_MAXIMUM_WINDOW_HEIGHT)
		self.current_entity = None
		self.gui = ui.Ui_MainWindow()
		self.gui.setupUi(self)
		self.layout().setMargin(0)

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
		self._setup_maya_menu()
		self._setup_qube_menu()
		self._setup_qshot_menu()


	def _setup_app_buttons(self):
		for thing in ('qshot','qwiki', 'maya', 'nuke'):
			try:
				button = getattr(self.gui, 'b_'+thing)
				func   = getattr(self, '_launch_'+thing)
				button.clicked.connect(func)
			except Exception as err:
				print 'Fail:', thing, err
				pass

		for thing in ('qube','dragonframe', 'rv', 'qubelocker','qtake','taskstatus',
		              'moviedrop', 'create_project', 'qsubmit','conform',):
			button = getattr(self.gui, 'b_'+thing, None)
			if button:
				button.clicked[bool].connect(lambda b, x=thing: self.launch_something(x))


	def _setup_qshot_menu(self):
		# qshot
		self.menu_qshot = QtGui.QMenu(self)
		qshot_versions = ['Qshot', '-', 'Qshot Debug', 'Qshot 2.3.7 (old)']#, 'Qsh2ot 2.3.0', 'Qshot 2.2.4']
		if Path('c:/qvisten_pipeline/qshot_beta').exists()\
	       and qshot.USERNAME in ('jo','joju','carl', 'martin.a'):
			qshot_versions.insert(2, 'Qshot Beta')
		if Path('c:/qvisten_pipeline/qshot-dev').exists()\
	       and qshot.USERNAME in ('jo','joju'):
			qshot_versions.insert(3, 'Qshot Alpha')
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
				if version=='Qshot 2.3.6':
					label = 'Qshot 2.3.6 (previous version)'
				else:
					label = version
				action = qth.makeAction(self.menu_qshot, label)
			action.triggered[bool].connect(lambda x, v=version: \
		                               self.set_app_version('qshot', v))
		self.set_app_version('qshot', self.versions['qshot'])
		self.gui.l_qshot.setMenu(self.menu_qshot)

	def _setup_maya_menu(self):
		self.menu_maya = QtGui.QMenu(self)
		for version in ['Maya 2014', 'Knutsen', 'Knutsen/Arnold',
	                    'Qscripts Beta', 'Qscripts Alpha', 'No Scripts']:
			icon, path = self.config['maya'][version]
			action = qth.makeAction(self.menu_maya, version, icon=icon)
			action.triggered[bool].connect(lambda x, v=version: \
		                                   self.set_app_version('maya', v))
		self.set_app_version('maya', self.versions['maya'])
		self.gui.l_maya.setMenu(self.menu_maya)


	def _setup_nuke_menu(self):
		self.menu_nuke = QtGui.QMenu(self)
		for version in self.config['nuke_versions']:
			if version == '-':
				self.menu_nuke.addSeparator()
				continue
			icon, path = self.config['nuke'][version]
			action = qth.makeAction(self.menu_nuke, version, icon=icon)
			action.triggered[bool].connect(lambda x, v=version: \
		                                   self.set_app_version('nuke', v))
		self.set_app_version('nuke', self.versions['nuke'])
		self.gui.l_nuke.setMenu(self.menu_nuke)

	def _setup_qube_menu(self):
		self.menu_qube = QtGui.QMenu(self)
		for version in ['WranglerView', 'ArtistView']:
			icon, path = self.config['qube'][version]
			action = qth.makeAction(self.menu_qube, version, icon=icon)
			action.triggered[bool].connect(lambda x, v=version: \
		                                   self.set_app_version('qube', v))
		self.set_app_version('qube', self.versions['qube'])
		self.gui.l_qube.setMenu(self.menu_qube)


	def set_app_version(self, what, version=None):
		if what == 'nuke':
			if version not in self.config['nuke']:
				version = self.config['nuke_default']
			self.versions['nuke'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('nuke', version)
			self.gui.b_nuke.setIcon(self.config['nuke'][version][0].getQIcon())
			label = version
			if label  == 'Nuke 9 (no scripts/plugins)':
				label = 'N Default'
			if label  == 'Nuke Studio':
				label = 'N Studio'
			self.gui.l_nuke.setText(label)
		if what == 'maya':
			self.versions['maya'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('maya', version)
			self.gui.b_maya.setIcon(self.config['maya'][version][0].getQIcon())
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

	def _launch_nuke(self, *x):
		version = self.versions['nuke']
		puke = self.config['nuke'][version]
		self.startfile(puke[1], write_bat=True)
		if POPUPWIDGET:
			self.hide()

	def _launch_maya(self, *x):
		version = self.versions['maya']
		puke = self.config['maya'][version]
		print puke[1]
		self.startfile(puke[1])
		if POPUPWIDGET:
			self.hide()

	def _launch_qshot(self, *x):
		version = self.versions['qshot']
		puke = self.config['qshot'][version]
		if not Path(puke[1].replace('"','')).exists():
			# maybe trying to launch beta, but it has been removed from qvisten_pipeline folder
			puke = self.config['qshot']['Qshot']
		self.startfile(puke[1])
		if POPUPWIDGET:
			self.hide()

	def tearoff(self, *x):
		self.startfile(__file__.replace('.pyc','.pyw'))
		self.hide()


	def show(self):
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.gui.widget)
		availableGeometry = desktop.availableGeometry(self)
		self.resize(272,365)
		self.move(1,2000)
		super(QLaunch, self).show()
		QtGui.QApplication.processEvents()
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

	def startfile(self, path, write_bat=False):
		startfile(path, self, write_bat=write_bat)

	def launch_something(self, what):
		version = self.versions.get(what)
		launch_something(what, version, self)
		#func = globals().get('launch_'+what)
		#if func:
		#	func(what, self)
		if POPUPWIDGET: self.hide()

##	def _launch_qubelocker(self, *x):
##		import qshot.apps.qtray.stuff as stuff
##		self.startfile(stuff.PATHS['qubelocker'])
##		if POPUPWIDGET: self.hide()

##	def _launch_qtake(self, *x):
##		self.startfile(QSHOT+'/programs/dragon/create_take_gui.pyw')
##		if POPUPWIDGET: self.hide()

##	def _launch_schedule(self, *x):
##		self.startfile(QSHOT+'/programs/dragon/_launch_schedule.pyw')
##		if POPUPWIDGET: self.hide()

##	def _launch_status(self, *x):
##		self.startfile(QSHOT+'/apps/task_status.pyw')
##		if POPUPWIDGET: self.hide()

##	def _launch_moviedrop(self, *x):
##		self.startfile(QSHOT+'/apps/export_movie/gui.pyw')
##		if POPUPWIDGET: self.hide()

##	def _launch_conform(self, *x):
##		os.startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_window.pyw")
##		if POPUPWIDGET: self.hide()

##	def _launch_create_project(self, *x):
##		self.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qproject/qproject_current/qproject/qproject_gui.pyw')

	def _launch_qsubmit(self, *x):
		if 'qshot-dev' in __file__:
			self.startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_page.py")
		else:
			self.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qrender/qrender_2_1_2/qrender/gui/_launch_rendersubmit.pyw')
		if POPUPWIDGET: self.hide()

	def _launch_hiero(self, *x):
		self.startfile(r"C:/Program Files/The Foundry/Hiero1.8v1/hiero.exe")
		if POPUPWIDGET: self.hide()

##	def _launch_rv(self, *x):
##		self.startfile(r"C:/qvisten_pipeline/programfiles/rv/bin/rv.exe")
##		if POPUPWIDGET: self.hide()

	def _launch_maya_knutsen(self, *x):
		self.startfile(r"N:/knutsen/maya2014_Knutsen.bat")
		if POPUPWIDGET: self.hide()

##	def _launch_dragonframe(self, *x):
##		self.startfile(r"C:/Program Files (x86)/DZED/Dragonframe/Dragonframe.exe")
##		if POPUPWIDGET: self.hide()

	def _launch_qwiki(self, *x):
		import webbrowser
		webbrowser.open_new_tab('http://qwiki')
		if POPUPWIDGET: self.hide()


def startfile(path, widget=None, write_bat=False):
	path = path.replace('"','')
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
		os.startfile(path)

def launch_qube(version, widget=None):
	import qshot.apps.qtray.stuff as stuff
	if version=='ArtistView':
		startfile(stuff.PATHS['qube_artistview'], widget)
	else:
		startfile(stuff.PATHS['qube_wranglerview'], widget)
	if POPUPWIDGET: self.hide()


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

		qth.makeAction(self, 'QConfig',
		               lambda *x: os.startfile("C:\qvisten_pipeline\qshot-dev\qshot\entities\config\page\config_page.pyw"),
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
	pos = button.pos()
##	pos = QtGui.QCursor().pos()
	pos = top.mapToGlobal(pos)
##	print 'BUTT POS', pos
##	#pos = launch.mapFromGlobal(pos)
##	#pos = top
##	print 'MOVE POS', pos
##	#pos = QtCore.QPoint((pos.x()-launch.width()/2) + 3,
##	#                    pos.y())#+383
	pos = QtCore.QPoint((pos.x()-launch.width()/2) + 15,
	                    pos.y()+22)#+383
	parent.launcher.move(pos)
	parent.parent().config_global.save()
	return launch
if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	window = QLaunch()
	window.show()
	sys.exit(app.exec_())