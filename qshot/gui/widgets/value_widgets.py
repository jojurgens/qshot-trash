import qshot
from qshot import api
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.spyder.icon_manager as ima

class ValueWidgetBase(QtCore.QObject):

	def getValues(self):
		# TODO: Combine defaults and actual values in database, if allowed overrides blaaah
		entity = self.entities[0]
		defaults = api.GigaCache.get_column_defaults(entity['project_id'],
													 entity['entity_type'],
													 self.columnName)
		existing_values = api.GigaCache.get_columnvalues(entity['entity_type'],
														 self.columnName,
														 entity['project_id']) # bah. different argument order
		all_values = sorted(set(defaults or [] + existing_values))
		return all_values

	def emitSave(self, value):
		args = {
			'colname': self.columnName,
			'ids': [e['id'] for e in self.entities],
			'value': value}
		self.signal_command.emit('save_multiple', args)

	def addValue(self):
		ids = [x.sourcedata['id'] for x in self.parent().getSelected()]
		dlg = AddValueDialog(self)
		dlg.addedValue.connect(self.addedValue)
		dlg.exec_()

	def addedValue(self, value):
		self.signal_command.emit('save_multiple',
								 {'colname': self.columnName,
								  'ids': [e['id'] for e in self.entities],
								  'value': value})
		# Clear cache
		api.GigaCache.get_columnvalues(self.entities[0]['entity_type'],
									   self.columnName,
									   self.entities[0]['project_id'],
									   refresh=True)


class CellValueMenu(QtGui.QMenu, ValueWidgetBase):
	"""Builds a menu whose values are set to all values found on a specific
	column in the database. Takes its settings from the current selection in
	parent QGrid"""
	signal_command = QtCore.Signal(str, dict)

	def __init__(self, view, *args, **kwargs):
		QtGui.QMenu.__init__(self, view)
		selected = view.getSelected()
		self.entities = [x.sourcedata for x in selected]
		self.columnName = selected[0].kolumnConfig.code

		values = self.getValues()
		for value in values:
			callback = lambda x, v=value: self.emitSave(v)
			qth.makeAction(self, value, callback)
		self.addSeparator()
		qth.makeAction(self, 'Add New Value', self.addValue, ima.icon2('plus'))
		qth.makeAction(self, 'Clear', lambda x: self.emitSave(''), ima.icon2('minus'))


class AddValueDialog(QtGui.QDialog):
	addedValue = QtCore.Signal(str)

	def __init__(self, parent):
		super(AddValueDialog, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)
		self.setLayout(layout)
		self.inputField = QtGui.QLineEdit()

		self.butt = QtGui.QPushButton('Add')
		self.butt.clicked.connect(self.save)

		layout.addWidget(QtGui.QLabel('Add Value            '))
		layout.addWidget(self.inputField)
		layout.addWidget(self.butt)

	def save(self, *x):
		import qshot.qt.qthelpers as qth
		self.addedValue.emit(qth.getValue(self.inputField))
		self.close()


if __name__=='__main__':
	class _Mock(object):
		def __init__(self):
			self.columnConfig = self
			self.code = 'time_of_day'
		def getSelected(self):
			return [self]


	qapp = QtGui.QApplication([])
	butt = QtGui.QPushButton('Hey ho')
	menu = CellValueMenu('kardemommeby', 'Shot', 'time_of_day')
	butt.setMenu(menu)
	butt.show()
	qapp.exec_()