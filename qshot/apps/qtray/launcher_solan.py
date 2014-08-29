import os, sys, time, subprocess
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.separator import Separator
from qshot import Path
import qshot.apps.qtray.ui.launcher_solan_ui as ui

PYTHON = 'c:/python26/python.exe'
PYTHONW = PY_QSHOT = PY_QTRAY = PY_QTAKE = 'c:/python26/pythonw.exe'
if os.path.exists('c:/python26/qvisten_pythons/qshot.exe'):
	PY_QSHOT = 'c:/python26/qvisten_pythons/qshot.exe'
if os.path.exists('c:/python26/qvisten_pythons/qtake.exe'):
	PY_QTAKE = 'c:/python26/qvisten_pythons/qtake.exe'

QSHOT = 'C:/qvisten_pipeline/qshot'

def read_config():
	tm = time.time()
	try:
		import yaml
	except:
		sys.path.append(r'C:\qvisten_pipeline\qshot\external')
		import yaml
		
	try:
		from yaml import CLoader as Loader, CDumper as Dumper
	except ImportError:
		from yaml import Loader, Dumper
	pth = r'%s/qshot/apps/qtray/paths.yml' % QSHOT
	data = [x for x in yaml.load_all(Path(pth).read())]
	print yaml, round(time.time()-tm, 3)
	app_paths = {}
	for k, v in data[0].items():
		app, platform = k.split('_')
		app_paths.setdefault(app, {})
		app_paths[app][platform] = v
	return app_paths

OMNIBAR = False
POPUPWIDGET = True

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
		self._standalone = standalone
		

		self.paths = read_config()
		self.platform = 'win'
		if not standalone:
			self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
		self.current_entity = None

		self.setupUi(self)
		self.layout().setMargin(0)
		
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

		self.l_qlaunch.setToolTip('<font color=black><b>%s</b><br><br>%s' % (__file__, '<br>'.join(sys.path)))

		self.setContentsMargins(0,0,0,0)
		self.centralwidget.setContentsMargins(0,0,0,0)
		self.centralwidget.layout().setContentsMargins(0,0,0,0)
		self.widget_2.setContentsMargins(10,10,10,10)

		if OMNIBAR:
			self._setup_omnibar()
		self._setup_app_buttons()

	def _setup_app_buttons(self):
			for thing in ('qshot','qtake','status',
					      'moviedrop', 'create_project', 'qsubmit',
					      'maya', 'maya_knutsen',
					      'rv','hiero', 'dragonframe',
					      'nuke7', 'nuke8'):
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
				except:
					print 'Fail:', thing

	def show(self):
			
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.widget)
		availableGeometry = desktop.availableGeometry(self)
		
		if POPUPWIDGET:
			w,h = 245, 2
			if not OMNIBAR:
				h = 10
			self.resize(w,h)
			self.move(availableGeometry.width()-w-5, availableGeometry.height()-330)
			print (availableGeometry.width()-w, availableGeometry.height()-h)
		else:
			w,h = 238, 400
			if not OMNIBAR:
				h = 10
			self.resize(w,h)
			self.move(availableGeometry.width()-w ,
					  availableGeometry.height()-249)
			print (availableGeometry.width()-w, availableGeometry.height()-h)
		super(QLaunch, self).show()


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
			self.hide()
		super(QLaunch, self).keyPressEvent(event)


	def _launch_qshot(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/main.pyw' % (PY_QSHOT, QSHOT))
		if not self._standalone: self.hide()

	def _launch_qtake(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/programs/dragon/create_take_gui.pyw' % (PY_QTAKE, QSHOT))
		if not self._standalone: self.hide()

	def _launch_status(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/apps/task_status.pyw' % (PYTHONW, QSHOT))
		if not self._standalone: self.hide()

	def _launch_moviedrop(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/apps/export_movie/gui.pyw' % (PYTHONW, QSHOT))
		if not self._standalone: self.hide()

	def _launch_create_project(self, *x):
		os.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qproject/qproject_current/qproject/qproject_gui.pyw')

	def _launch_qsubmit(self, *x):
		os.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qrender/qrender_2_1_2/qrender/gui/_launch_rendersubmit.pyw')
		if not self._standalone: self.hide()

	def _launch_maya(self, *x):
		os.startfile(r"C:/Program Files/Autodesk/Maya2014/bin/maya.exe")
		if not self._standalone: self.hide()

	def _launch_hiero(self, *x):
		os.startfile(r"C:/Program Files/The Foundry/Hiero1.8v1/hiero.exe")
		if not self._standalone: self.hide()

	def _launch_rv(self, *x):
		os.startfile(r"C:/qvisten_pipeline/programfiles/rv/bin/rv.exe")
		if not self._standalone: self.hide()

	def _launch_maya_knutsen(self, *x):
		os.startfile(r"N:/knutsen/maya2014_Knutsen.bat")
		if not self._standalone: self.hide()

	def _launch_nuke7(self, *x):
		os.startfile(r"C:/Program Files/Nuke7.0v4/Nuke7.0.exe")
		if not self._standalone: self.hide()

	def _launch_nuke8(self, *x):
		os.startfile(r"D:/Program Files/Nuke8.0v3/Nuke8.0.exe")
		if not self._standalone: self.hide()

	def _launch_dragonframe(self, *x):
		os.startfile(r"C:/Program Files (x86)/DZED/Dragonframe/Dragonframe.exe")
		if not self._standalone: self.hide()



if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	window = QLaunch()
	window.show()
	sys.exit(app.exec_())