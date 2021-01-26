from __future__ import print_function as _print_function
import sys
from qshot import api, Path
import qshot.api.sm_setup as sm_setup
from qshot.qt import QtGui, QtCore
import qshot.qt.qtwidgets2 as qtw



class CreateLightSetupDialog(QtGui.QDialog):
	setupCreated = QtCore.Signal(object)

	def __init__(self, parent):
		super(CreateLightSetupDialog, self).__init__(parent)
		self.setWindowTitle('Create')

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)
			with qtw.HBoxLayout():
				qtw.Label('Set', width=100)
				self.setCombo = qtw.Combo(self)
				self.setCombo.currentIndexChanged.connect(self.update)
				self.setCombo.view().setMinimumHeight(300)

			with qtw.HBoxLayout():
				qtw.Label("Time'o Day", width=100)
				self.timeCombo = qtw.Combo(self)
				self.timeCombo.currentIndexChanged.connect(self.update)
				self.timeCombo.view().setMinimumHeight(200)

			##with qtw.HBoxLayout():
			##	qtw.Label('Version', width=100)
			##	self.versionSpinBox = qtw.SpinBox(self, value=1)
			##	self.versionSpinBox.valueChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Unit', width=100)
				self.unitSpinBox = qtw.SpinBox(self)
				self.unitSpinBox.valueChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Setup name', width=100)
				self.codeLineEdit = qtw.LineEdit(self)
			qtw.PushButton("Hey ho, let's go", clicked=self.accept)

		assets = api.execute_query("SELECT code from Asset"
								   " WHERE projectname='kardemommeby'"
								   " AND type='set' AND code NOT LIKE 'cg_%'"
								   " AND code NOT LIKE 'tte_%'") # momme hack
		assets = sorted(set([ass['code'] for ass in assets]))
		for ass in assets:
			self.setCombo.addItem(ass)

		tods = api.GigaCache.get_columnvalues('Shot', 'time_of_day', 1008)
		for tod in tods:
			self.timeCombo.addItem(tod)

	def update(self):
		version = sm_setup.get_next_available_version(self.setCombo.currentText(),
													  self.timeCombo.currentText())
		code = sm_setup.get_lightsetup_code(self.setCombo.currentText(),
											self.timeCombo.currentText(),
											version)
		self.codeLineEdit.setText(code)

	def accept(self):
		code = self.codeLineEdit.text()
		try:
			setup = sm_setup.create_light_setup('kardemommeby',
												code = code,
												location=self.setCombo.currentText(),
												time_of_day=self.timeCombo.currentText(),
												#version=self.versionSpinBox.value(),
												unit=self.unitSpinBox.value())
			self.close()
			self.setupCreated.emit(setup)
			Path(setup['hdri_path']).mkdir().startfile()

		except Exception as err:
			QtGui.QMessageBox.critical(self, err.__class__.__name__,
									   str(err), QtGui.QMessageBox.Ok)
			if 'already exists' not in str(err):
				raise type(err), err, sys.exc_info()[2]