import os,sys, imp
import datetime as dt
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

import qshot
from qshot.qt import QtCore, Qt, QtGui
import qshot.config.tasks as config_tasks
import qshot.qt.process_dialog as process_dialog
import qshot.qt.widgets.pathWidget as pathWidget
from qshot.qt.widgets.separator import Separator


class Window(QtGui.QDialog):
	_windowTitle = 'Export Quicktime'
	_label = 'Exporting %i Shots'
	def __init__(self, parent,
	             seqs=None, shots=None, project=None, app_id=qshot.__id__):
		super(Window, self).__init__(parent)
		if project:
			self.project = project
		elif seqs:
			self.project = seqs[0]['project']
		else:
			self.project = shots[0]['project']

		self.seqs = seqs
		self.shots = shots
		self.steps = config_tasks.get_steps3('Shot', self.project['code'], playable=True)
		self.checkBoxes = {}

		self.setWindowTitle(self._windowTitle)
		self.setWindowModality(Qt.NonModal)
		self._app_id = app_id
		self.resize(800, 500)

		self.DICT = self.__dict__
		#self.setWindowFlags(Qt..WindowMinimizeButtonHint)
		self.buildWindow()
		self.applySettings()

	def buildWindow(self):
		settings = self.settings()
		self.verticalLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.verticalLayout)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok) # QtGui.QDialogButtonBox.Cancel|

		self.verticalLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		self.processWidget = process_dialog.ProcessWidget(self, None)
		if self.processWidget:
			self.processWidget.setMinimumWidth(380)
			self.verticalLayout.addWidget(self.processWidget)

		self.outputSettings = _OutputSettingsWidget(self, self.project)
		self.processWidget.verticalLayout.addWidget(self.outputSettings)

		title = QtGui.QLabel(self._label % len(self.shots))
		if title:
			title.setStyleSheet('font-size:12px;font-weight:bold')
			self.processWidget.verticalLayout.insertWidget(0, title)


		self.info = QtGui.QLabel('You can close this window. The process will continue running in the background')
		if self.info:
			self.processWidget.verticalLayout.addWidget(self.info)
			self.info.hide()

		self.processWidget.finished.connect(self.onProcessFinished)
		#self.setLayout(lay)

		self.controlPanel = QtGui.QWidget()
		if self.controlPanel:
			self.controlPanel.setFixedWidth(145)
			self.verticalLayout.addWidget(self.controlPanel)
			lay2 = QtGui.QVBoxLayout()
			self.controlPanel.setLayout(lay2)

			x = QtGui.QLabel('')
			if x:
				x.setStyleSheet('font-size:12px;font-weight:bold')
				lay2.addWidget(x)

				if lay2:
					self._addStepCheckBoxes(lay2)
					lay2.addWidget(Separator(self))
					self._addExportWhatCheckBoxes(lay2)


					lay2.addItem(QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Fixed,
						                           QtGui.QSizePolicy.Fixed))

			##		self.button = QtGui.QPushButton('Submit')
			##		self.button.setStyleSheet(process_dialog.ProcessWidget._buttonStyleSheet)
			##		self.button.clcked.connect(self.go)
					lay2.addWidget(self.buttonBox)
					lay2.addItem(QtGui.QSpacerItem(1, 1,
						                        QtGui.QSizePolicy.Fixed,
						                        QtGui.QSizePolicy.Expanding))

		self.addAction

	def _addExportWhatCheckBoxes(self, layout):
		for code, label, default in [('create', 'Create missing', True),
	                                 ('update', 'Update outdated', True),
	                                 ('overwrite', 'Overwrite unchanged', False)]:
##			                             ('latest', 'Latest Version Only', True)]:
			cb = QtGui.QCheckBox(label)
			cb.setChecked(default)
##				if code=='latest': # bah
##					cb.setDisabled(True)
##					lay2.addWidget(Separator(self))
			layout.addWidget(cb)
			self.checkBoxes[code] = cb

	def _addStepCheckBoxes(self, lay2):
			for step in self.steps:
				step = step['code']
				cb = QtGui.QCheckBox(step.capitalize())
				if step=='shoot':
					cb.setDisabled(True)
				else:
					cb.setChecked(True)
				lay2.addWidget(cb)
				self.checkBoxes[step] = cb

	def buildCommand(self):
		steps = []
		for step, widget in self.checkBoxes.items():
			if step not in ('create','update','overwrite')\
				and widget.isChecked():
					steps.append(step)
		pyscript = r'C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py'

		seqs  = [x['code'] for x in self.seqs]   if self.seqs  else None
		shots = [x['code'] for x in self.shots]  if self.shots else None

		self.args = {
		    'project':     self.project['code'],
		    'steps':       steps,
		    'seqs':        seqs,
		    'shots':       shots,
		    'output_dir':  self.outputSettings.path(),
		    'create_new':  self.checkBoxes['create'].isChecked(),
		    'update_changed': self.checkBoxes['update'].isChecked(),
		    'overwrite_unchanged': self.checkBoxes['overwrite'].isChecked()}
		commands = [[pyscript, str(self.args)]]
		return commands

	def accept(self):
		commands = self.buildCommand()
		if self.outputSettings.path().lower().startswith('c:'):
			reply = QtGui.QMessageBox.question(self, 'Warning',
			            ('Your output folder appears to be on your local C drive. '
			             'This will probably not work, as the movie conversion will '
			             'be run on the renderfarm.\nAre you sure you want to continue?'),
			            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			            QtGui.QMessageBox.No)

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
		       .value('export_shots_to_mov-'+self.project['code'], {})

	def saveSettings(self):
		values = dict((k, cb.isChecked()) for k,cb in self.checkBoxes.items())
		QtCore.QSettings(*self._app_id)\
		    .setValue('export_shots_to_mov-'+self.project['code'], values)

	def applySettings(self, settings=None):
		settings = settings or self.settings()
		if settings:
			for k, v in settings.items():
				if k in self.checkBoxes:
					self.checkBoxes[k].setChecked(v)


class _OutputSettingsWidget(QtGui.QGroupBox):
	def __init__(self, parent, project):
		super(_OutputSettingsWidget, self).__init__(parent)
		self.project = project
		vbox = QtGui.QVBoxLayout()
		self.setLayout(vbox)
		hbox = QtGui.QHBoxLayout()
		vbox.addLayout(hbox)

		lab = QtGui.QLabel("Output Folder:")
		lab.setStyleSheet('color:rgb(188,188,188)')
		self.outputEditorial = QtGui.QRadioButton('Editorial (default)', self)
		self.outputEditorial.setChecked(True)
		self.outputDailies   = QtGui.QRadioButton('Dailies', self)
		self.outputCustom    = QtGui.QRadioButton('Custom', self)
		hbox.addWidget(lab)
		for x in (self.outputEditorial, self.outputDailies, self.outputCustom):
			hbox.addWidget(x)
			x.clicked.connect(self._onChecked) # PySide OK
		hbox.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
	                                QtGui.QSizePolicy.Minimum))
		self.customPath = pathWidget.PathWidget(self)
		self.customPath.setEnabled(False)
		vbox.addWidget(self.customPath)

	def _onChecked(self):
		outType = self.outputType()
		self.customPath.setEnabled(True)
		if outType == 'editorial':
			self.customPath.setEnabled(False)
			self.customPath.setText(self.project['path_root']+'/editorial')
		elif outType == 'dailies':
			self.customPath.setText(self.project['path_root']+'/editorial/%s'\
			                        % dt.datetime.now().strftime('%Y-%m-%d'))
		else:
			self.customPath.setText('')

	def outputType(self):
		outType = 'editorial'
		if self.outputDailies.isChecked():
			outType = 'dailies'
			self.customPath
		elif self.outputCustom.isChecked():
			outType = 'custom'
		return outType

	def path(self):
		if self.outputType() != 'editorial':
			return self.customPath.text()
		return ''


class _OutputSettingsWidget(QtGui.QGroupBox):
	def __init__(self, parent, project):
		super(_OutputSettingsWidget, self).__init__(parent)
		self.project = project
		vbox = QtGui.QVBoxLayout()
		self.setLayout(vbox)
		hbox = QtGui.QHBoxLayout()
		vbox.addLayout(hbox)

		lab = QtGui.QLabel("Output Folder:")
		lab.setStyleSheet('color:rgb(188,188,188)')
		self.outputEditorial = QtGui.QRadioButton('Editorial (default)', self)
		self.outputEditorial.setChecked(True)
		self.outputDailies   = QtGui.QRadioButton('Dailies', self)
		self.outputCustom    = QtGui.QRadioButton('Custom', self)
		hbox.addWidget(lab)
		for x in (self.outputEditorial, self.outputDailies, self.outputCustom):
			hbox.addWidget(x)
			x.clicked.connect(self._onChecked) # PySide OK
		hbox.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
	                                QtGui.QSizePolicy.Minimum))
		self.customPath = pathWidget.PathWidget(self)
		vbox.addWidget(self.customPath)
		self._onChecked()


	def _onChecked(self, *x):
		outType = self.outputType()
		self.customPath.setText('')
		self.customPath.setEnabled(True)
		if outType == 'editorial':
			self.customPath.setEnabled(False)
			self.customPath.setText(self.project['path_root']+'/editorial')
		elif outType == 'dailies':
			self.customPath.setText(self.project['path_root']+'/dailies/%s'\
			                        % dt.datetime.now().strftime('%Y-%m-%d'))


	def outputType(self):
		outType = 'editorial'
		if self.outputDailies.isChecked():
			outType = 'dailies'
			self.customPath
		elif self.outputCustom.isChecked():
			outType = 'custom'
		return outType


	def path(self):
		if self.outputType() != 'editorial':
			return self.customPath.text()
		return ''


if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = QtGui.QPushButton('booger')
	layout.addWidget(widget)

	Form = Window(mainWidget,
	              shots = [{'code': 'q002.0_s001.5',
	                        'project': {'code': 'hakkebakke', 'id':3939, 'path_root': 'C:/piss'}},
	                       {'code': 'q002.0_s002.0'},
	                       {'code': 'q002.0_s003.0'},
	                       {'code': 'q002.0_s004.0'}])
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(Form)
	mainWidget.show()
	Form.show()
	sys.exit(qapp.exec_())
