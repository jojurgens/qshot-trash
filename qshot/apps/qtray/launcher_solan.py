import os
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.separator import Separator
from qshot.qt.darkscheme import applyScheme
import qshot.apps.qtray.ui.launcher_solan_ui as ui

class QLaunch(QtGui.QMainWindow, ui.Ui_MainWindow):
	def __init__(self, parent=None):
		super(QLaunch, self).__init__(parent)
		self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
		self.current_shot = None

		self.setupUi(self)
		#self.widget.setContentsMargins(10,10,10,10)
		self.setContentsMargins(0,0,0,0)
		self.centralwidget.setContentsMargins(0,0,0,0)
		self.centralwidget.layout().setContentsMargins(0,0,0,0)
		self.widget_2.setContentsMargins(10,10,10,10)
		self.widget_2.layout().insertWidget(2, Separator())

		import qshot.qt.omnibar.omnibar_shots as omnibar
		loader1 = omnibar.DataLoader(additional_columns=['project_id'])
		self.omnibar = omnibar.ShotOmnibar(self, loader1, autoClose=False)
		self.omnibar.setMinimumHeight(25)
		self.omnibar.somethingSelected.connect(self._on_shot_selected)
		#omnibar_widget.setupCompletion(loader1)
		self.widget_2.layout().insertWidget(1, self.omnibar)

		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.widget)
		availableGeometry = desktop.availableGeometry(self)
		QtGui.QApplication.processEvents()

		w,h = 240, 400
		self.resize(w,h)
		self.move(availableGeometry.width()-w-0,
		          availableGeometry.height()-h-0)
		print (availableGeometry.width()-w,
		          availableGeometry.height()-h)

		for thing in ('qshot','qtake','status',
		              'moviedrop', 'create_project', 'qsubmit',
		              'maya', 'maya_knutsen',
		              'rv','hiero', 'dragonframe',
		              'nuke7', 'nuke8'
		              ):
			try:
				button = getattr(self, 'b_'+thing)
				func   = getattr(self, '_launch_'+thing)
				print thing, button, func
				button.clicked.connect(func)
			except:
				print 'Fail:', thing

		applyScheme(self)


	def _on_shot_selected(self, shot):
		print 'SHOTS SELECTED', shot
		self.current_shot = shot

##	def leaveEvent(self, event):
##		if self.omnibar.hasFocus():
##			return
##		self.hide()

	def _launch_qshot(self, *x):
		os.startfile(r'C:\qvisten_pipeline\qshot-dev\qshot\main.pyw')

	def _launch_qtake(self, *x):
		os.startfile(r'C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\create_take_gui.pyw')

	def _launch_status(self, *x):
		os.startfile(r'C:\qvisten_pipeline\qshot-dev\qshot\apps\task_status.pyw')

	def _launch_moviedrop(self, *x):
		os.startfile(r'C:\qvisten_pipeline\qshot-dev\qshot\apps\export_movie\gui.pyw')

	def _launch_create_project(self, *x):
		os.startfile(r'C:\qvisten_pipeline\qscripts\qscripts\packages\qproject\qproject_current\qproject\qproject_gui.pyw')

	def _launch_qsubmit(self, *x):
		os.startfile(r'C:\qvisten_pipeline\qscripts\qscripts\packages\qrender\qrender_2_1_2\qrender\gui\_launch_rendersubmit.pyw')

	def _launch_maya(self, *x):
		os.startfile(r"C:\Program Files\Autodesk\Maya2014\bin\maya.exe")

	def _launch_hiero(self, *x):
		os.startfile(r"C:\Program Files\The Foundry\Hiero1.8v1\hiero.exe")

	def _launch_rv(self, *x):
		os.startfile(r"C:\qvisten_pipeline\programfiles\rv\bin\rv.exe")

	def _launch_maya_knutsen(self, *x):
		os.startfile(r"N:\knutsen\maya2014_Knutsen.bat")

	def _launch_nuke7(self, *x):
		os.startfile(r"C:\Program Files\Nuke7.0v4\Nuke7.0.exe")

	def _launch_nuke8(self, *x):
		os.startfile(r"D:\Program Files\Nuke8.0v3\Nuke8.0.exe")

	def _launch_dragonframe(self, *x):
		os.startfile(r"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe")



if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	window = QLaunch()
	applyScheme(window)
	window.show()
	sys.exit(app.exec_())