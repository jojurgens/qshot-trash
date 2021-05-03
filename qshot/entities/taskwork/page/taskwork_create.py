from qsix import *

from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtwidgets2 as qtw
import qshot.qt.style.config.color as colorconf
import qshot.config.tasks as config_tasks
from qshot.config import tasks as config_tasks
from qshot.qt.omnibar.entitybar import buildEntityBar
from qshot.gui.widgets.projectmenu import ProjectMenuButton2
from qshot.gui.widgets.loginWidget import SelectUserButton

LABELS_ABOVE = True
class MegaNiceWidget(QtGui.QWidget):
	createEntrySignal = QtCore.Signal(dict)
	def __init__(self, parent):
		super(MegaNiceWidget, self).__init__(parent)
		with qtw.HBoxLayout(self) as layout:
			with qtw.VBoxLayout() as lay:
				if LABELS_ABOVE:
					qtw.Label('User', styleSheet='color:lightgrey')
				w = self.userWidget = SelectUserButton(self)
				w.setup()
				lay.addWidget(w)

			with qtw.VBoxLayout() as lay:
				if LABELS_ABOVE:
					qtw.Label('Project', styleSheet='color:lightgrey')
				w = self.projectWidget = ProjectMenuButton2(self)
				w.setProject({'code': 'kardemommeby',
											   'id': 1008,
											   'name': 'Kardemommeby'})
				lay.addWidget(w)

			with qtw.VBoxLayout() as lay:
				if LABELS_ABOVE:
					qtw.Label('Asset', styleSheet='color:lightgrey')
				w = self.assetWidget = buildEntityBar(self, 'Asset', 'kardemommeby',
													  showSearchIcon=False)
				lay.addWidget(w)

			with qtw.VBoxLayout() as lay:
				if LABELS_ABOVE:
					qtw.Label('Status', styleSheet='color:lightgrey')
				w = self.stepWidget = StepCombo(self)
				w.setup('Asset', 'Kardemommeby')
				lay.addWidget(w)

			with qtw.VBoxLayout() as lay:
				if LABELS_ABOVE:
					qtw.Label('')
				self.addButton = qtw.PushButton('Add Task',
												styleSheet = colorconf.BUTTON_CSS['blue'],
												clicked=self._addTaskClicked)

	def guiValues(self):
		data = {
			'user': self.userWidget.user(),
			'project': self.projectWidget.project(),
			'asset': self.assetWidget.text(),
			'step': self.stepWidget.currentText()
		}
		return data

	def validate(self, showDialog=True):
		value = self.guiValues()
		missing = []
		for k, v in viewitems(value):
			if not v:
				missing.append(k.capitalize())
		if missing:
			if showDialog:
				QtGui.QMessageBox.warning(self, 'Missing Data',
										  'Please select %s' % ', '.join(missing))
			return False
		return True

	def _addTaskClicked(self):
		values = self.guiValues()
		import pprint
		pprint.pprint(values)
		if self.validate():
			self.createEntrySignal.emit(values)


class StepCombo(QtGui.QComboBox):
	def setup(self, entity_type, projectname):
		steps = config_tasks.get_steps(entity_type, projectname)

		item = QtGui.QStandardItem('')
		self.model().appendRow(item)
		for step in steps:
			item = QtGui.QStandardItem(step['name'])
			item.setIcon(step['icon'].getQIcon())
			self.model().appendRow(item)

def _demo(exec_=True):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	widget = MegaNiceWidget(None)
	from qshot.qt.style import applyStyle
	applyStyle()
	if exec_:
		widget.show()
		qapp.exec_()
	return widget

if __name__=='__main__':
	_demo()