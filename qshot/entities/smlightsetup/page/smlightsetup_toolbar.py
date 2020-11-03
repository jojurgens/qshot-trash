import sys
from qshot import api
import qshot.api.sm_setup as sm_setup
from qshot.qt import QtGui, QtCore
import qshot.gui.toolbar3 as tb3
import qshot.icons2 as qicons
import qshot.loggers2
import qshot.qt.qtwidgets2 as qtw

class ToolBar(tb3.ToolBar):
	page_type = 'SmLightSetup'

	__debug = qshot.loggers2.getLogger(__name__+'.ToolBar').debug

	def _addToolBarItems(self):
		butt = QtGui.QPushButton('Create Light Setup')
		butt.setIcon(qicons.tasks.light_12.getQIcon())
		butt.clicked.connect(self.showCreateDialog)
		butt.setToolTip(qshot.ROOT + '/api/movie.py ' + self.config_page['projectname'])
		self.addWidget(butt)

	def showCreateDialog(self):
		dlg = CreateLightSetupDialog(self)
		dlg.exec_()
		self.signal_reload_grid.emit()

class CreateLightSetupDialog(QtGui.QDialog):
	setupCreated = QtCore.Signal(object)

	def __init__(self, parent):
		super(CreateLightSetupDialog, self).__init__(parent)

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)
			with qtw.HBoxLayout():
				qtw.Label('Set', width=100)
				self.setCombo = qtw.Combo(self)
				self.setCombo.currentIndexChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label("Time'o Day", width=100)
				self.timeCombo = qtw.Combo(self)
				self.timeCombo.currentIndexChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Version', width=100)
				self.versionSpinBox = qtw.SpinBox(self, value=1)
				self.versionSpinBox.valueChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Unit', width=100)
				self.unitSpinBox = qtw.SpinBox(self)
				self.unitSpinBox.valueChanged.connect(self.update)

			with qtw.HBoxLayout():
				qtw.Label('Setup name', width=100)
				self.codeLineEdit = qtw.LineEdit(self)
			qtw.PushButton("Hey ho, let's go", clicked=self.doIt)

		assets = api.execute_query("SELECT code from Asset WHERE projectname='kardemommeby' AND type='set'")
		assets = sorted(set([ass['code'] for ass in assets]))
		for ass in assets:
			self.setCombo.addItem(ass)

		tods = api.GigaCache.get_columnvalues('Shot', 'time_of_day', 1008)
		for tod in tods:
			self.timeCombo.addItem(tod)

	def update(self):
		code = sm_setup.get_lightsetup_code(self.setCombo.currentText(),
											self.timeCombo.currentText(),
											self.versionSpinBox.value())
		self.codeLineEdit.setText(code)

	def doIt(self):
		code = self.codeLineEdit.text()
		try:
			setup = sm_setup.create_light_setup('kardemommeby', code,
												[self.setCombo.currentText()],
												self.timeCombo.currentText(),
												self.versionSpinBox.value(),
												self.unitSpinBox.value())
		except Exception as err:
			QtGui.QMessageBox.critical(self, err.__class__.__name__,
									   str(err), QtGui.QMessageBox.Ok)
			if 'already exists' not in str(err):
				raise type(err), err, sys.exc_info()[2]
		self.setupCreated.emit(setup)



def create_light_setup(name, asset, time_of_day, unit, version):
	from qshot.sql.model import Asset, SmLightSetup
	asset = Asset.find_by(projectname='kardemomme', code=asset)
	code = 'light_%04d' % len(SmLightSetup.find_by(projectname='kardemommeby'))






