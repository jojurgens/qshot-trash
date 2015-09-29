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
	def __init__(self, parent, projectname, app_id=None):
		super(Window, self).__init__(parent)
		self.projectname = projectname
		self.steps = config_tasks.get_steps3('Shot', projectname, playable=True)
		self.setWindowTitle('Export Quicktime')
		self.DICT = self.__dict__
		#self.setWindowFlags(Qt.WindowMinimizeButtonHint)
		self.build()


	def build(self):
		Dialog = self
		Dialog.setWindowModality(QtCore.Qt.NonModal)

		self.verticalLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.verticalLayout)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok) # QtGui.QDialogButtonBox.Cancel|

		self.verticalLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		lay2 = QtGui.QVBoxLayout()

		self.processWidget = process_dialog.ProcessWidget(self, None)
		self.processWidget.setMinimumWidth(350)

		self.info = QtGui.QLabel('You can close this window. The process will continue running in the background')
		self.processWidget.verticalLayout.addWidget(self.info)
		self.info.hide()

		self.verticalLayout.addWidget(self.processWidget)
		self.processWidget.finished.connect(self.onProcessFinished)
		#self.setLayout(lay)
		self.verticalLayout.addLayout(lay2)

		self.checkBoxes = {}
		for step in self.steps:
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


	def accept(self):
		steps = []
		for step, widget in self.checkBoxes.items():
			if widget.isChecked():
				steps.append(step)
		pyscript = r'C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py'
##		commands = ['"%s" "%s" "%s" "%s" "%s" 1' % (pyscript, self.projectname,
##		                                    ','.join(steps), 'x', 'x')]
		commands = [[pyscript, self.projectname,
		             ','.join(steps), 'x', 'x']]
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