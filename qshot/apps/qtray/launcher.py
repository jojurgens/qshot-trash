import os, time, subprocess
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.separator import Separator
from qshot import Path
import qshot.apps.qtray.ui.launcher_ui as ui
PYTHON = 'c:/python26/python.exe'
QSHOT = 'C:/qvisten_pipeline/qshot-dev'

def read_config():
	tm = time.time()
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

class QLaunch(QtGui.QMainWindow, ui.Ui_MainWindow):
	def __init__(self, parent=None, standalone=False):
		super(QLaunch, self).__init__(parent)
		self._standalone = standalone
		self.paths = read_config()
		self.platform = 'win'
		if not standalone:
			self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)

		self.setupUi(self)
		#self.widget.setContentsMargins(10,10,10,10)
		self.setContentsMargins(0,0,0,0)
		self.centralwidget.setContentsMargins(0,0,0,0)
		self.centralwidget.layout().setContentsMargins(0,0,0,0)
		self.widget_2.setContentsMargins(10,10,10,10)

		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.widget)
		availableGeometry = desktop.availableGeometry(self)
		QtGui.QApplication.processEvents()

		w,h = 290, 590
		self.resize(w,h)
		self.move(availableGeometry.width()-w-5,
		          availableGeometry.height()-h)
		print (availableGeometry.width()-w,
		          availableGeometry.height()-h)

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
			except:
				print 'Fail:', thing

	def leaveEvent(self, event):
		if not self._standalone:
			self.hide()

	def _launch_qshot(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/main.pyw' % (PYTHON, QSHOT))

	def _launch_qtake(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/programs/dragon/create_take_gui.pyw' % (PYTHON, QSHOT))

	def _launch_status(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/apps/task_status.pyw' % (PYTHON, QSHOT))

	def _launch_moviedrop(self, *x):
		process = subprocess.Popen(r'%s %s/qshot/apps/export_movie/gui.pyw' % (PYTHON, QSHOT))

	def _launch_create_project(self, *x):
		os.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qproject/qproject_current/qproject/qproject_gui.pyw')

	def _launch_qsubmit(self, *x):
		os.startfile(r'C:/qvisten_pipeline/qscripts/qscripts/packages/qrender/qrender_2_1_2/qrender/gui/_launch_rendersubmit.pyw')

	def _launch_maya(self, *x):
		os.startfile(r"C:/Program Files/Autodesk/Maya2014/bin/maya.exe")

	def _launch_hiero(self, *x):
		os.startfile(r"C:/Program Files/The Foundry/Hiero1.8v1/hiero.exe")

	def _launch_rv(self, *x):
		os.startfile(r"C:/qvisten_pipeline/programfiles/rv/bin/rv.exe")

	def _launch_maya_knutsen(self, *x):
		os.startfile(r"N:/knutsen/maya2014_Knutsen.bat")

	def _launch_nuke7(self, *x):
		os.startfile(r"C:/Program Files/Nuke7.0v4/Nuke7.0.exe")

	def _launch_nuke8(self, *x):
		os.startfile(r"D:/Program Files/Nuke8.0v3/Nuke8.0.exe")

	def _launch_dragonframe(self, *x):
		os.startfile(r"C:/Program Files (x86)/DZED/Dragonframe/Dragonframe.exe")



if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	window = QLaunch(standalone=True)
	window.show()
	sys.exit(app.exec_())