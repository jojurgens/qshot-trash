import qshot
from qshot import api
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.spyder.icon_manager as ima
from qshot import loggers
LOG = loggers.getLogger(__name__)

class ValueWidgetBase(QtCore.QObject):
	dataFormat = 'entity' # data is list o entity dicts
	displayKey = None # if data is list or dict, which list index/dict key to use for gui display
	saveKey = None # if data is list or dict, which list index/dict key to use when saving

	def fetchData(self):
		# TODO: Combine defaults and actual values in database, if allowed overrides blaaah
		entity = self._entities[0]
		gig = api.GigaCache
		defaults = gig.get_column_defaults(entity.get('project_id'),
										   entity['entity_type'],
										   self._columnName)
		existing_values = gig.get_columnvalues(entity['entity_type'],
											   self._columnName,
											   entity.get('project_id')) # bah. different argument order
		all_values = sorted(set(defaults or [] + existing_values))
		return all_values

	def emitSave(self, value):
		LOG.debug(self.__class__.__name__ + '.emitSave()')
		args = {
			'colname': self._columnName,
			'ids': [e['id'] for e in self._entities],
			'value': value}
		self.signal_command.emit('save_multiple', args)

	def addValue(self):
		dlg = AddValueDialog(self)
		dlg.addedValue.connect(self.addedValue)
		dlg.exec_()

	def addedValue(self, value):
		self.signal_command.emit('save_multiple',
								 {'colname': self._columnName,
								  'ids': [e['id'] for e in self._entities],
								  'value': value})
		# Clear cache
		api.GigaCache.get_columnvalues(self._entities[0]['entity_type'],
									   self._columnName,
									   self._entities[0]['project_id'],
									   refresh=True)


class CellValueMenu(QtGui.QMenu, ValueWidgetBase):
	"""Builds a menu whose values are set to all values found on a specific
	column in the database. Takes its settings from the current selection in
	parent QGrid"""
	signal_command = QtCore.Signal(str, dict)

	def __init__(self, view, dataFormat='entity', displayKey=None, saveKey=None,
				 columnName='', data=None, showAddAction=True):
		"""
		* ``dataFormat``: Format of each data entry. Default is `entity`
		* ``displayKey``: if data is list or dict, which list index/dict key to use for gui display
		* ``saveKey``: if data is list or dict, which list index/dict key to use when saving
		"""
		QtGui.QMenu.__init__(self, view)
		LOG.debug(self.__class__.__name__)
		if qshot.DEBUGMODE: self.DICT = self.__dict__

		selected = view.getSelected()
		self._entities = [x.sourcedata for x in selected]
		self._columnName = columnName or selected[0].kolumnConfig.code
		self._data = data
		self._showAddAction = showAddAction
		self._dataFormat = dataFormat
		self._displayKey = displayKey
		self._saveKey = saveKey
		self.populate()

		if qshot.LoggedInUser._userdata['code']=='unknown_user':
			self.setDisabled()

	def populate(self):
		self.clear()
		data = self._data or self.fetchData()
		for value in data:
			if self._dataFormat=='entity':
				callback = lambda x, v=value: self.emitSave(v)
				qth.makeAction(self, value, callback)
			else:
				# assuming it's dict or list
				callback = lambda x, v=value[self._saveKey]: self.emitSave(v)
				qth.makeAction(self, value[self._displayKey], callback, value.get('icon'))

		if self._showAddAction:
			self.addSeparator()
			qth.makeAction(self, 'Add New Value', self.addValue, ima.icon2('plus'))
			qth.makeAction(self, 'Clear', lambda x: self.emitSave(''), ima.icon2('minus'))

import qshot.qt.qthelpers as qth
class SimpleCellValueMenu(QtGui.QMenu):
	# Similar to the above, but only display values passed to it.
	# Will eventually be merged with CellValueMenu
	REFACTOR_MENUS_2022 = True
	signal_command = QtCore.pyqtSignal(str, dict)

	def __init__(self, parent, column, entities, values,
	             addNew=False, addNewLabel='Add...', **kwargs):
		super(SimpleCellValueMenu, self).__init__(parent)
		self._column = column
		self._entities = entities
		self._addNewLabel = addNewLabel

		if callable(values):
			values = values(entities)

		if values:
			for val in values:
				qth.makeAction(self, val['code'],
							   lambda x, v=val['code']: self.emitSave(v),
							   icon = val.get('icon'))

		self.addSeparator()
		if addNew:
			qth.makeAction(self, addNewLabel, self.addValue)

		if qshot.LoggedInUser._userdata['code']=='unknown_user':
			self.setDisabled(True)

	def addValue(self):
		text, ok = QtGui.QInputDialog.getText(self, self._addNewLabel,
											  'Enter text:')
		if ok:
			self.emitSave(text)

	def emitSave(self, value):
		args = {
			'colname': self._column.code,
			'ids': [e['id'] for e in self._entities],
			'value': value
		}
		self.signal_command.emit('save_multiple', args)

class AddValueDialog(QtGui.QDialog):
	addedValue = QtCore.Signal(str)

	def __init__(self, parent):
		super(AddValueDialog, self).__init__(parent)
		LOG.debug(self.__class__.__name__)
		layout = QtGui.QVBoxLayout(self)
		self.setLayout(layout)
		self.inputField = QtGui.QLineEdit()

		self.butt = QtGui.QPushButton('Add')
		self.butt.clicked.connect(self.save)

		layout.addWidget(QtGui.QLabel('Add Value            '))
		layout.addWidget(self.inputField)
		layout.addWidget(self.butt)

	def save(self, *x):
		LOG.debug(self.__class__.__name__ + '.save()')
		import qshot.qt.qthelpers as qth
		self.addedValue.emit(qth.getValue(self.inputField))
		self.close()



class CustomListMenu(QtGui.QMenu):
	# Trying out a slightly different way of doing the above
	REFACTOR_MENUS_2022 = True

	signal_command = QtCore.Signal(str, dict)

	def __init__(self, parent, columnConfig, entities, **kwargs):
		super(CustomListMenu, self).__init__(parent)
		LOG.debug(self.__class__.__name__)
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		self._columnConfig = columnConfig
		self._entities = entities
		self.populate()

	def populate(self):
		schema = self._columnConfig.customColumnSchema
		values = schema['list_values'].split(',')

		for value in values:
			if value=='-':
				self.addSeparator()
			else:
				qth.makeAction(self, value,
							   callback=lambda x, v=value: self.emitSave(v))
		self.addSeparator()
		qth.makeAction(self, 'Clear', lambda x, v=value: self.emitSave(''))# ima.icon2('skill'))

	def emitSave(self, value):
		args = {
			'colname': self._columnConfig.code,
			'ids': [e['id'] for e in self._entities],
			'value': value}
		self.signal_command.emit('save_multiple', args)



##if __name__=='__main__':
##	class _Mock(QtGui.QPushButton):
##		def __init__(self):
##			super(_Mock, self).__init__()
##			self.columnConfig = self
##			self.code = 'time_of_day'
##			self.setText('Hey Ho')
##		def getSelected(self):
##			return [self]
##
##
##	qapp = QtGui.QApplication([])
##	butt = _Mock()
##	menu = CellValueMenu(butt,
##						 displayKey=1,
##						 saveKey=0,
##						 dataFormat='list',
##						 data=[('a', 'A'), ('b', 'B'), ('c', 'C')])
##	butt.setMenu(menu)
##	butt.show()
##	qapp.exec_()