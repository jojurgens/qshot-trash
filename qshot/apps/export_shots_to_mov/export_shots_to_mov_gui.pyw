import os,sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config_tasks as config_tasks
import qshot.qt.process_dialog as process_dialog


class Window(QtGui.QDialog):
	def __init__(self, parent, projectname, seqs=None, shots=None, app_id=None):
		super(Window, self).__init__(parent)
		self.projectname = projectname
		self.seqs = seqs
		self.shots = shots
		self.steps = config_tasks.get_steps3('Shot', projectname, playable=True)
		self.setWindowTitle('Export Quicktime')
		self.setWindowModality(QtCore.Qt.NonModal)
		self.resize(800, 500)

		self.DICT = self.__dict__
		#self.setWindowFlags(Qt.WindowMinimizeButtonHint)
		self.build()


	def build(self):
		self.verticalLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.verticalLayout)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok) # QtGui.QDialogButtonBox.Cancel|

		self.verticalLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		self.processWidget = process_dialog.ProcessWidget(self, None)
		self.processWidget.setMinimumWidth(380)

		self.info = QtGui.QLabel('You can close this window. The process will continue running in the background')
		self.processWidget.verticalLayout.addWidget(self.info)
		#self.info.hide()

		self.verticalLayout.addWidget(self.processWidget)
		self.processWidget.finished.connect(self.onProcessFinished)
		#self.setLayout(lay)

		self.controlPanel = QtGui.QWidget()
		self.controlPanel.setFixedWidth(100)
		self.verticalLayout.addWidget(self.controlPanel)
		lay2 = QtGui.QVBoxLayout()
		self.controlPanel.setLayout(lay2)

		self.checkBoxes = {}
		for step in self.steps:
			step = step['code']
			cb = QtGui.QCheckBox(step)
			cb.setChecked(True)
			lay2.addWidget(cb)
			self.checkBoxes[step] = cb
		lay2.addItem(QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Fixed,
		                               QtGui.QSizePolicy.Fixed))

##		self.button = QtGui.QPushButton('Submit')
##		self.button.setStyleSheet(process_dialog.ProcessWidget._buttonStyleSheet)
##		self.button.clicked.connect(self.go)
		lay2.addWidget(self.buttonBox)
		lay2.addItem(QtGui.QSpacerItem(1, 1,
		                               QtGui.QSizePolicy.Fixed,
		                               QtGui.QSizePolicy.Expanding))

		self.addAction

	def buildCommand(self):
		steps = []
		for step, widget in self.checkBoxes.items():
			if widget.isChecked():
				steps.append(step)
		pyscript = r'C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py'
##		commands = ['"%s" "%s" "%s" "%s" "%s" 1' % (pyscript, self.projectname,
##		                                    ','.join(steps), 'x', 'x')]
		
		seqs  = ','.join(self.seqs) if self.seqs else 'x'
		shots = ','.join(self.shots) if self.shots else 'x'
		commands = [[pyscript, 
		             self.projectname,
		            ','.join(steps), 
		            seqs, shots]]	
		return commands


	def accept(self):
		commands = self.buildCommand()
		self.processWidget.setCommands(commands)
		self.processWidget.run()
		self.info.show()
		#self.buttonBox.setEnabled(False)

	def onProcessFinished(self):
		self.buttonBox.setEnabled(True)
		self.info.close()


if __name__ == "__main__":
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = QtGui.QPushButton('booger')
	layout.addWidget(widget)

	Form = Window(mainWidget, 'hakkebakke')
	mainWidget.show()
	Form.show()
	sys.exit(app.exec_())