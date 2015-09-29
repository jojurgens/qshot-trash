import os,sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

from qshot.qt import QtCore, QtGui
import qshot.config_tasks as config_tasks


class Window(QtGui.QDialog):
	def __init__(self, parent, projectname, app_id=None):
		super(Window, self).__init__(parent)
		self.steps = config_tasks.get_steps3('Shot', projectname, playable=True)
		self.setWindowTitle('Export Quicktime')

		widget = QtGui.QWidget(self)	
		#self.setCentralWidget(widget)
		lay = QtGui.QVBoxLayout(widget)	
		lay.addWidget(QtGui.QLabel(projectname))
		self.setLayout(lay)

		self.checkBoxes = {}
		for step in self.steps:
			cb = QtGui.QCheckBox(step)
			cb.setChecked(True)
			lay.addWidget(cb)
			self.checkBoxes[step] = step
			
		self.button = QtGui.QPushButton('Submit')
		self.button.clicked.connect(self.go)
		lay.addWidget(self.button)
		
	def go(self):
		steps = []
		for step, widget in self.checkBoxes.items():
			if widget.isChecked():
				steps.append(step)

		QtGui.QMessageBox.information(','.join(steps))

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	#ui = uic.loadUi('export_shots_to_mov.ui')
	Form = Window(None, 'hakkebakke')
	#Form.setupUi(Form)
	Form.show()
	Window(None, 'knutsen').show()
	Window(None, 'hakkebakke').show()
	sys.exit(app.exec_())