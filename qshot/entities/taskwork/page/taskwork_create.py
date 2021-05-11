from qsix import *
import qshot
from qshot import api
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
					self.userLabel = qtw.Label('User', styleSheet='color:lightgrey')
				w = self.userWidget = SelectUserButton(self)
				w.setup(qshot.LoggedInUser.name.lower())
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
					qtw.Label('Step', styleSheet='color:lightgrey')
				w = self.stepWidget = StepCombo(self)
				w.setup('Asset', 'Kardemommeby')
				lay.addWidget(w)

			with qtw.VBoxLayout() as lay:
				if LABELS_ABOVE:
					qtw.Label('')
				self.addButton = qtw.PushButton('Register Hours',
												styleSheet = colorconf.BUTTON_CSS['blue'],
												clicked=self._addTaskClicked)
			#if 'dev' in __file__:
			#	from qshot.lib.qdebug.widgets import build_reload_button
			#	build_reload_button(self, layout)

	def guiValues(self):
		data = {
			'user': self.userWidget.user(),
			'project': self.projectWidget.project(),
			'entity': self.assetWidget.currentSelection(),
			'step': self.stepWidget.currentText().lower()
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
			# Create the TaskWork entry - as well ascorresponding task if it's missing
			work, new = create_taskwork_entry(values['user'],
											   values['entity'],
											   values['step'])

			# Inject new entry into grid. This is usually passed on from
			# ToolBar.signal_command('created_taskwork', {}) to TaskWorkPage._command_delegator
			self.createEntrySignal.emit({'user': values['user'],
										 'entity': values['entity'],
										 'step': values['step'],
										 'work': work, 'new': new})


class StepCombo(QtGui.QComboBox):
	def setup(self, entity_type, projectname):
		steps = config_tasks.get_steps(entity_type, projectname)

		item = QtGui.QStandardItem('')
		self.model().appendRow(item)
		for step in steps:
			item = QtGui.QStandardItem(step['name'])
			item.setIcon(step['icon'].getQIcon())
			self.model().appendRow(item)


def create_taskwork_entry(user, entity, step):
	import qshot.api.taskwork
	reload(qshot.api.taskwork)
	args = {
		'user': user['id'],
		'entity': {
			'entity_type': entity['entity_type'],
			'id': entity['id']},
		'step': step
	}
	print("qshot.api.taskwork.create_taskwork(user={user},"
		  " entity={entity}, step='{step}')".format(**args))
	#return qshot.api.taskwork.create_taskwork(**args)
	work, new = api.taskwork.find_or_create(return_type='entdict',
											debug={'return_new': True}, **args)
	return work, new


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