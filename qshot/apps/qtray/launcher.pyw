import os, sys, time, subprocess
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
import qshot.icons as qicons
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.widgets.separator import Separator
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.apps.qtray.ui.launcher_ui as ui
PYTHON = 'c:/python26/python.exe'
PYTHONW = PY_QSHOT = PY_QTRAY = PY_QTAKE = 'c:/python26/pythonw.exe'
if os.path.exists('c:/python26/qvisten_pythons/qshot.exe'):
	PY_QSHOT = 'c:/python26/qvisten_pythons/qshot.exe'
if os.path.exists('c:/python26/qvisten_pythons/qtake.exe'):
	PY_QTAKE = 'c:/python26/qvisten_pythons/qtake.exe'

QSHOT = qshot.ROOT
OMNIBAR = False

POPUPWIDGET = True
if __name__=='__main__':
	POPUPWIDGET = False

if POPUPWIDGET:
	import qshot.qt.projexui.xpopupwidget as xpopupwidget
	class _base(xpopupwidget.XPopupWidget, ui.Ui_MainWindow):
		pass
else:
	class _base(QtGui.QMainWindow, ui.Ui_MainWindow):
		pass

##class QLaunch(xpopupwidget.XPopupWidget, ui.Ui_MainWindow):
class QLaunch(_base):
	def __init__(self, parent=None, standalone=False):
		super(QLaunch, self).__init__(parent)
		self.layout().setMargin(0)
		#POPUPWIDGET = standalone

##		self.paths = read_config()
		self.platform = 'win'
		if POPUPWIDGET:
			self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
		self.current_entity = None

		self.setupUi(self)
		self.layout().setMargin(0)

		self.config = {
		    'nuke': {
		        'Nuke 7':  [qicons.logos.nuke7,
		                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'],
		        'NukeX 7': [qicons.logos.nuke7,
		                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKEx.bat'],
		        'Nuke 8':  [qicons.logos.nuke8,
		                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE8.bat'],
		        'NukeX 8': [qicons.logos.nuke8,
		                    r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKEx8.bat']
		        },
		    'qshot': {
		        'Qshot': [qicons.launcher.qshot,
		                  r'"C:\qvisten_pipeline\qshot\qshot\MAIN.pyw"'],
		        'Qshot debug':  [qicons.launcher.qshot,
		                         r'"C:\qvisten_pipeline\qshot\qshot\gui\main.py"'],
		        'Qshot 2.2.4':  [qicons.launcher.qshot,
		                         r"S:\pipeline\qscripts\qshot\qshot_2_2_4\qshot\MAIN.pyw"],
		        'Qshot 2.2.9': [qicons.launcher.qshot,
		                        "S:\pipeline\qscripts\qshot\qshot_2_2_9\qshot\MAIN.pyw"]
		        },
		    'maya': {
		        'Maya 2014': [qicons.logos.maya,
		                      r'C:\Program Files\Autodesk\Maya2014\bin\maya.exe'],
		        'Knutsen': [qicons.logos.maya,
		                         r"N:\knutsen\maya2014_Knutsen.bat"],
		        'Knutsen/Arnold': [qicons.logos.maya,
		                         r"N:\knutsen\maya2014_Knutsen_with_License.bat"],
		        'Qscripts Beta': [qicons.logos.maya,
		                         r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qtools\maya2014_beta.bat"],
		        'Qscripts Alpha': [qicons.logos.maya,
		                           r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qtools\maya2014_jj.bat"],
		        'No Scripts': [qicons.logos.maya,
		                           r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qtools\maya2014_no_scripts.bat"],
		        }

		}

		settings = QtCore.QSettings('qscripts', 'qtray')
		self.versions = {
		    'nuke': settings.value('nuke', 'Nuke 7'),
		    'maya': settings.value('maya', 'Maya 2014'),
		    'qshot': settings.value('qshot', 'Qshot')
		}


		"""
		palette = self.centralWidget().palette()
		brush = QtGui.QBrush(QtGui.QColor(0, 255, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Base, brush)

		brush = QtGui.QBrush(QtGui.QColor(255, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.WindowText, brush)
		palette.setBrush(QtGui.QPalette.Text, brush)
		self.centralWidget().setPalette(palette)
		#/*\nQWidget#centralwidget {\n	border: 1px solid black;\n}\n*/
		"""
		#self.widget.setStyleSheet('background-color:rgb(45,45,45)')
		#self.setStyleSheet('background-color:rgb(62,62,62); color:white')

		if POPUPWIDGET:
			self.setAnchor(self.Anchor.BottomCenter)
			self.centralwidget.setStyleSheet('')
			self._dialogButton.hide()
			self._closeButton.hide()
		else:
			self.b_tearoff.hide()
			self.b_close.hide()
			set_windows_app_id('QLaunch')

		self.l_qlaunch.setToolTip('<font color=black><b>%s</b><br><br>%s' % (__file__, '<br>'.join(sys.path)))

		self.setContentsMargins(0,0,0,0)
		self.centralwidget.setContentsMargins(0,0,0,0)
		self.centralwidget.layout().setContentsMargins(0,0,0,0)
		self.widget_2.setContentsMargins(10,10,10,10)

		if OMNIBAR:
			self._setup_omnibar()
		self._setup_app_buttons()
		self.b_tearoff.clicked.connect(self.tearoff)

		# nuke
		self.menu_nuke = QtGui.QMenu(self)
		for version in ['Nuke 7', 'NukeX 7', 'Nuke 8', 'NukeX 8']:
			icon, path = self.config['nuke'][version]
			action = qth.makeAction(self.menu_nuke, version, icon=icon)
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.set_app_version('nuke', v))
		self.set_app_version('nuke', self.versions['nuke'])
		self.l_nuke.setMenu(self.menu_nuke)


		# maya
		self.menu_maya = QtGui.QMenu(self)
		for version in ['Maya 2014', 'Knutsen', 'Knutsen/Arnold',
		                'Qscripts Beta', 'Qscripts Alpha', 'No Scripts']:
			icon, path = self.config['maya'][version]
			action = qth.makeAction(self.menu_maya, version, icon=icon)
			action.triggered[bool].connect(lambda x, v=version: \
			                               self.set_app_version('maya', v))
		self.set_app_version('maya', self.versions['maya'])
		self.l_maya.setMenu(self.menu_maya)


		# qshot
		self.menu_qshot = QtGui.QMenu(self)
		for i, version in enumerate(['Qshot', 'Qshot debug', 'Qshot 2.2.9', 'Qshot 2.2.4']):
			if i == 1:
				self.menu_qshot.addSeparator()
			icon, path = self.config['qshot'][version]
			if i == 0:
				action = qth.makeAction(self.menu_qshot, 'Qshot 2.3')
			else:
				action = qth.makeAction(self.menu_qshot, version)
			action.triggered[bool].connect(lambda x, v=version: \
		                               self.set_app_version('qshot', v))
		self.set_app_version('qshot', self.versions['qshot'])
		self.l_qshot.setMenu(self.menu_qshot)


	def set_app_version(self, what, version=None):
		if what == 'nuke':
			self.versions['nuke'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('nuke', version)
			self.b_nuke.setIcon(self.config['nuke'][version][0].getQIcon())
			self.l_nuke.setText(version)
		if what == 'maya':
			self.versions['maya'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('maya', version)
			self.b_maya.setIcon(self.config['maya'][version][0].getQIcon())
			if version == 'Maya 2014':
				self.l_maya2.setText('')
			else:
				self.l_maya2.setText(version)
		if what == 'qshot':
			self.versions['qshot'] = version
			settings = QtCore.QSettings('qscripts', 'qtray')
			settings.setValue('qshot', version)
			#self.b_qshot.setIcon(self.config['qshot'][version][0].getQIcon())
			if version=='Qshot':
				self.l_qshot2.setText('')
			else:
				self.l_qshot2.setText(version)



	def _launch_nuke(self, *x):
		version = self.versions['nuke']
		puke = self.config['nuke'][version]
		os.startfile(puke[version][1])
		if POPUPWIDGET:
			self.hide()


	def _launch_maya(self, *x):
		version = self.versions['maya']
		puke = self.config['maya'][version]
		print puke[1]
		os.startfile(puke[1])
		if POPUPWIDGET:
			self.hide()


	def _launch_qshot(self, *x):
		version = self.versions['qshot']
		puke = self.config['qshot'][version]
		print puke[1]
		os.startfile(puke[1])
		if POPUPWIDGET:
			self.hide()
##	def _launch_qshot(self, *x):
##		os.startfile(QSHOT+'/MAIN.pyw')
##		if POPUPWIDGET: self.hide()


	def _launch_nuke(self, *x):
		version = self.versions['nuke']
		puke = {
		    'Nuke 7':  [qicons.logos.nuke7, r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE.bat'],
		    'NukeX 7': [qicons.logos.nuke7, r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKEx.bat'],
		    'Nuke 8':  [qicons.logos.nuke8, r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKE8.bat'],
		    'NukeX 8': [qicons.logos.nuke8, r'\\qfile01\pipeline\pipeline\programfiles\robocopyFromServerToLocalAndStart_NUKEx8.bat']}
		os.startfile(puke[version][1])
		if POPUPWIDGET:
			self.hide()

	def _setup_app_buttons(self):
		for thing in ('qshot','qtake','status',
	                  'moviedrop', 'create_project', 'qsubmit',
	                  'maya', 'rv', 'nuke'):
			try:
				button = getattr(self, 'b_'+thing)
				func   = getattr(self, '_launch_'+thing)
				print thing, button, func
				button.clicked.connect(func)
				button.setStyleSheet("""
QPushButton {
   padding: 5px;
}
QPushButton::hover {
   border: 1px solid lightBlue;
   background-color:rgb(76,76,76)
}
QPushButton::pressed {
   border: 1px solid lightBlue;
   background-color:rgb(90,90,90)
}""")
			except Exception as err:
				print 'Fail:', thing, err
				pass

	def tearoff(self, *x):
		#self.setWindowFlags(QtCore.Qt.Window)
		#self.show()
		os.startfile(__file__.replace('.pyc','.pyw'))
		self.hide()

	def show(self):
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.widget)
		availableGeometry = desktop.availableGeometry(self)

		if POPUPWIDGET:
			w,h = 280, 410
			self.resize(w,h)
			self.move(availableGeometry.width()-265 ,
					  availableGeometry.height()-490)
			print (availableGeometry.width()-w, availableGeometry.height()-h)
		else:
			w,h = 270, 410
			if not OMNIBAR:
				h = 10
			self.resize(w,h)
			self.move(availableGeometry.width()-290 ,
					  availableGeometry.height()-515)
			print (availableGeometry.width()-w, availableGeometry.height()-h)
		super(QLaunch, self).show()
		self.raise_()


	def _setup_omnibar(self):
		import qshot.qt.omnibar.omnibar_shots as omnibar
		loader1 = omnibar.DataLoader(additional_columns=['project_id'])
		self.omnibar = omnibar.ShotOmnibar(self, loader1, autoClose=False)
		self.omnibar.setMinimumHeight(25)
		self.omnibar.somethingSelected.connect(self._on_shot_selected)
		#omnibar_widget.setupCompletion(loader1)
		self.widget_2.layout().insertWidget(1, self.omnibar)
		self.widget_2.layout().insertWidget(2, Separator())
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
				#sys.exit(0)
			else:
				self.hide()
		else:
			super(QLaunch, self).keyPressEvent(event)



	def _launch_qtake(self, *x):
		os.startfile(QSHOT+'/programs/dragon/create_take_gui.pyw')
		if POPUPWIDGET: self.hide()

	def _launch_schedule(self, *x):
		os.startfile(QSHOT+'/programs/dragon/_launch_schedule.pyw')
		if POPUPWIDGET: self.hide()
	def _launch_status(self, *x):
		os.startfile(QSHOT+'/apps/task_status.pyw')
		#process = subprocess.Popen(r'%s %s/qshot/apps/task_status.pyw' % (PYTHONW, QSHOT))
		if POPUPWIDGET: self.hide()

	def _launch_moviedrop(self, *x):
		os.startfile(QSHOT+'/apps/export_movie/gui.pyw')
		#process = subprocess.Popen(r'%s %s/qshot/apps/export_movie/gui.pyw' % (PYTHONW, QSHOT))
		if POPUPWIDGET: self.hide()

	def _launch_create_project(self, *x):
		os.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qproject/qproject_current/qproject/qproject_gui.pyw')

	def _launch_qsubmit(self, *x):
		os.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qrender/qrender_2_1_2/qrender/gui/_launch_rendersubmit.pyw')
		if POPUPWIDGET: self.hide()

	def _launch_hiero(self, *x):
		os.startfile(r"C:/Program Files/The Foundry/Hiero1.8v1/hiero.exe")
		if POPUPWIDGET: self.hide()

	def _launch_rv(self, *x):
		os.startfile(r"C:/qvisten_pipeline/programfiles/rv/bin/rv.exe")
		if POPUPWIDGET: self.hide()

	def _launch_maya_knutsen(self, *x):
		os.startfile(r"N:/knutsen/maya2014_Knutsen.bat")
		if POPUPWIDGET: self.hide()

	def _launch_dragonframe(self, *x):
		os.startfile(r"C:/Program Files (x86)/DZED/Dragonframe/Dragonframe.exe")
		if POPUPWIDGET: self.hide()



if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	#widget = QtGui.QWidget()
	window = QLaunch()
	#layout = QtGui.QHBoxLayout(widget)
	#layout.addWidget(window)
	window.show()
	sys.exit(app.exec_())

#'C:/qvisten_pipeline/qshot-dev'
##
##import pprint
##def read_config():
##	tm = time.time()
##	try:
##		import yaml
##	except:
##		import qshot
##		sys.path.append(qshot.ROOT_EXTERNAL)
##		import yaml
##
##	try:
##		from yaml import CLoader as Loader, CDumper as Dumper
##	except ImportError:
##		from yaml import Loader, Dumper
##	pth = QSHOT+'/apps/qtray/paths.yml'
##	data = [x for x in yaml.load_all(Path(pth).read())]
##	print yaml, round(time.time()-tm, 3)
##
##	pprint.pprint(data)
####	app_paths = {}
####	for k, v in data[0].items():
####		app, platform = k.split('_')
####		app_paths.setdefault(app, {})
####		app_paths[app][platform] = v
####	return app_paths
##read_config()
##
##OMNIBAR = False
##POPUPWIDGET = True