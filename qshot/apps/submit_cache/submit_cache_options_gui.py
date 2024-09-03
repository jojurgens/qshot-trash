from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw

from . import config
from .ui import submit_cache_options_ui as ui


class SubmitOptionsForm(QtGui.QWidget):
	changedOptions = QtCore.Signal(dict)

	def __init__(self, parent): # type: (QtGui.QWidget) -> None
		super(SubmitOptionsForm, self).__init__(parent)
		self.ui = ui.Ui_Form()
		self.ui.setupUi(self)
		self.refreshGui()

		self.ui.preset_all.toggled.connect(self.refreshGui)
		self.ui.preset_anim.toggled.connect(self.refreshGui)
		self.ui.preset_cfx.toggled.connect(self.refreshGui)

		for w in self.findChildren(QtGui.QCheckBox):
			w.stateChanged.connect(lambda: self.changedOptions.emit(self.getValues()))

	def refreshGui(self):
		preset = 'all'
		if self.ui.preset_anim.isChecked():
			preset = 'anim'
		elif self.ui.preset_cfx.isChecked():
			preset = 'cfx'
		elif self.ui.preset_none.isChecked():
			preset = ''

		for k, w in self.ui.__dict__.items():
			if not preset and isinstance(w, QtGui.QCheckBox):
				w.setChecked(False)
			elif k=='cfx__runup':
				pass
			elif k.startswith('anim__'):
				w.setChecked(preset in ('all', 'anim'))
			elif k.startswith('cfx__'):
				w.setChecked(preset in ('all', 'cfx'))
		self.changedOptions.emit(self.getValues())

	def getValues(self):
		values = {
			'preset': (
				'all' if self.ui.preset_all.isChecked()
				else ('anim' if self.ui.preset_anim.isChecked() else 'cfx')
			),
		}
		for k, w in self.ui.__dict__.items():
			if k.startswith('anim__') or k.startswith('cfx__'):
				values[k.split('__')[1]] = w.isChecked()
		return values
