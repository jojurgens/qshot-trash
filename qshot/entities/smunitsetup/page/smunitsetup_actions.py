from qshot import api, Path
import qshot.api.sm_setup as sm_setup
from qshot.qt import QtGui, QtCore
import qshot.qt.qtwidgets2 as qtw



class CreateUnitSetupDialog(QtGui.QDialog):
	setupCreated = QtCore.Signal(object)

	def __init__(self, parent):
		super(CreateUnitSetupDialog, self).__init__(parent)
		self.setWindowTitle('Create')

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)
			with qtw.HBoxLayout():
				qtw.Label('Set', width=100)
				self.setCombo = qtw.Combo(self)
				self.setCombo.currentIndexChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Unit', width=100)
				self.unitSpinBox = qtw.SpinBox(self)
				self.unitSpinBox.valueChanged.connect(self.update)

##			with qtw.HBoxLayout():
##				qtw.Label("Time'o Day", width=100)
##				self.timeCombo = qtw.Combo(self)
##				self.timeCombo.currentIndexChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Version', width=100)
				self.versionSpinBox = qtw.SpinBox(self, value=1)
				self.versionSpinBox.valueChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Setup name', width=100)
				self.codeLineEdit = qtw.LineEdit(self)
			qtw.PushButton("Party Time!", clicked=self.accept)

		assets = api.execute_query("SELECT code from Asset"
								   " WHERE projectname='kardemommeby'"
								   " AND type='set' AND code NOT LIKE 'cg_%'") # momme hack
		assets = sorted(set([ass['code'] for ass in assets]))
		for ass in assets:
			self.setCombo.addItem(ass)

	def update(self):
		code = sm_setup.get_unitsetup_code(self.setCombo.currentText(),
										   self.unitSpinBox.value(),
										   self.versionSpinBox.value())
		self.codeLineEdit.setText(code)

	def accept(self):
		if self.unitSpinBox.value()==0:
			QtGui.QMessageBox.warning(self, 'Unit missing',
									  'Please set unit number',
									  QtGui.QMessageBox.Ok)
			return

		code = self.codeLineEdit.text()
		try:
			setup = sm_setup.create_unit_setup('kardemommeby',
												code = code,
												location=self.setCombo.currentText(),
												version=self.versionSpinBox.value(),
												unit=self.unitSpinBox.value())
			self.close()
			self.setupCreated.emit(setup)
			Path(setup['path']).mkdir().startfile()

		except Exception as err:
			QtGui.QMessageBox.critical(self, err.__class__.__name__,
									   str(err), QtGui.QMessageBox.Ok)
			if 'already exists' not in str(err):
				raise type(err), err, sys.exc_info()[2]