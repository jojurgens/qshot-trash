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
from qshot.qt.widgets.separator import Separator


class Window(QtGui.QDialog):
	def __init__(self, parent, projectname, 
	             seqs=None, shots=None, app_id=qshot.__id__):
		super(Window, self).__init__(parent)
		self.projectname = projectname
		self.seqs = seqs
		self.shots = shots
		self.steps = config_tasks.get_steps3('Shot', projectname, playable=True)

		self.setWindowTitle('Export Quicktime')
		self.setWindowModality(QtCore.Qt.NonModal)
		self._app_id = app_id
		self.resize(800, 500)

		self.DICT = self.__dict__
		#self.setWindowFlags(Qt.WindowMinimizeButtonHint)
		self.build()
		self.applySettings()


	def build(self):
		settings = self.settings()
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
		self.controlPanel.setFixedWidth(145)
		self.verticalLayout.addWidget(self.controlPanel)
		lay2 = QtGui.QVBoxLayout()
		self.controlPanel.setLayout(lay2)

		self.checkBoxes = {}
		for step in self.steps:
			step = step['code']
			cb = QtGui.QCheckBox(step.capitalize())
			cb.setChecked(True)
			lay2.addWidget(cb)
			self.checkBoxes[step] = cb

		lay2.addWidget(Separator())

		for code, label, default in [('create', 'Create missing', True),
		                             ('update', 'Update outdated', True),
		                             ('overwrite', 'Overwrite unchanged', False)]:
##		                             ('latest', 'Latest Version Only', True)]:
			cb = QtGui.QCheckBox(label)
			cb.setChecked(default)
##			if code=='latest': # bah
##				cb.setDisabled(True)
##				lay2.addWidget(Separator())
			lay2.addWidget(cb)
			self.checkBoxes[code] = cb
		    
			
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
		
		seqs  = ','.join(self.seqs) if self.seqs else 'x'
		shots = ','.join(self.shots) if self.shots else 'x'
		commands = [[pyscript, 
		             self.projectname,
		            ','.join(steps), 
		            ','.join(self.seqs) if self.seqs else 'x', 
		            ','.join(self.shots) if self.shots else 'x',
		            str(self.checkBoxes['create'].isChecked()),
		            str(self.checkBoxes['update'].isChecked()),
		            str(self.checkBoxes['overwrite'].isChecked())
		            ]]	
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

	def closeEvent(self, event):
		self.saveSettings()
		super(Window, self).closeEvent(event)

	def settings(self):
		return QtCore.QSettings(*self._app_id)\
		       .value('export_shots_to_mov-'+self.projectname, {}) 
	
	def saveSettings(self):
		values = dict((k, cb.isChecked()) for k,cb in self.checkBoxes.items())
		QtCore.QSettings(*self._app_id)\
		    .setValue('export_shots_to_mov-'+self.projectname, values)

	def applySettings(self, settings=None):
		settings = settings or self.settings()
		if settings:
			for k, v in settings.items():
				if k in self.checkBoxes:
					self.checkBoxes[k].setChecked(v)


if __name__ == "__main__":
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = QtGui.QPushButton('booger')
	layout.addWidget(widget)

	Form = Window(mainWidget, 'hakkebakke',
	              shots = [u'q002.0_s001.5', u'q002.0_s002.0',
	                       u'q002.0_s003.0', u'q002.0_s004.0'])
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(Form)
	mainWidget.show()
	Form.show()
	sys.exit(app.exec_())