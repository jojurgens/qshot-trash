import qshot
from qshot.qsix import unicode
from qshot import api
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.spyder.icon_manager as ima
from qshot.gui.form import form_widgets
from qshot import loggers
from qshot import icons2 as qicons
from . import value_widget_getters
LOG = loggers.getLogger(__name__)

SAVE_ROLE = Qt.UserRole + 1
if qshot.TYPE_CHECKING:
	from qshot.qgrid import TreeView, ListView, Column

class ValueWidgetBase(object):

	def __init__(self, parent=None, displayKey='', valueKey=''):
		super(ValueWidgetBase, self).__init__(parent)
		#self._dataFormat = 'entity
		self._displayKey = displayKey
		self._valueKey = valueKey
		self._entities = None
		self._shown = False
		if qshot.DEBUGMODE: self.DICT = self.__dict__

	def __repr__(self):
		text = super(ValueWidgetBase, self).__repr__()
		return text.replace(' object ', ' "%s" object ' % self.objectName())

	def _finishBuild(self):
		# Set various configs that may have been set as custom properties
		# in the ui file.
		# Note that we can only do this AFTER the widget has been built rather
		# than in the constructor, as setProperty() gets called AFTER the
		# object has been created
		self._entity_type      = self.getProperty('entity_type', '')         # type: str
		self._column           = self.getProperty('column', '')              # type: str
		self._populateCallable = self.getProperty('populateCallable', '')    # type: str
		#self._populateDefaults = self.getProperty('populateDefaults', None) # type: bool
		self._showCompleter    = self.getProperty('showCompleter', None)     # type: bool
		self._firstEmpty       = self.getProperty('firstEmpty', True)        # type: bool
		self._defaultValue     = self.getProperty('defaultValue', None)      # type: bool | str

		if self.getProperty('displayKey') and not self._displayKey:
			self._displayKey = self.getProperty('displayKey')
		if self.getProperty('valueKey') and not self._valueKey:
			self._valueKey = self.getProperty('valueKey')

	def getProperty(self, name, default=None):
		if isinstance(self, QtGui.QWidget):
			return self.property(name) # type: ignore
		return default

	def _settersAndGettersFactory(self):
		"""
		Some funky hacking to expose dynamic properties on widgets in ui
		files as Qt setter and getter methods.

		For example, if the widget has a custom attr named _foo,
		we add the setter foo() and the getter setFoo().

 		"""
		def magicGetAttr(name):
			return getattr(self, name)

		def magicSetAttr(name, value):
			setattr(self, name, value)

		magicAttrs = [
			k for k in self.__dict__.keys()
			if k.startswith('_') and k not in ('_displayKey', '_valueKey')
		]
		for attr in magicAttrs:
			# setter
			setattr(self,
				'set%s%s' % (attr[1].upper(), attr[2:]),
				lambda value, atr=attr: magicSetAttr(atr, value),
			)

			# getter
			setattr(
				self, attr[1:],
				lambda atr=attr: magicGetAttr(atr)
			)


	def _getVoodooProperties(self):
		"""Looks for a `pupulateCallable` attr on the widget (this is usually set
		as a custom property on widgets in ui files). It can be a callable, the
		name of a function in `value_widget_getters` (for example `years()`,
		`project_fps()`), or the import path to a custom function"""
		values, default = None, None
		if self._populateCallable:
			if '.' in self._populateCallable:
				importfile = '.'.join(self._populateCallable.split('.')[:-1])
				module = __import__(importfile, fromlist=[''])
				funcname = self._populateCallable.split('.')[-1]
			else:
				module = value_widget_getters
				funcname = self._populateCallable

			func = getattr(module, funcname)
			values = func()

			if isinstance(values, dict):
				default = values.get('default')
				values = values['values']
			else:
				default = None

		return values, default # type: list, int

	def showEvent(self, e):
		if not self._shown:
			try:
				self.populate(firstEmpty=True) # fix this
			except:
				self.populate()
		self._shown = True
		super(ValueWidgetBase, self).showEvent(e)

	def populate(self):
		self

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


class SmartLineEdit(ValueWidgetBase, form_widgets.FormLineEdit):
	pass

class CellValueMenu(QtGui.QMenu, ValueWidgetBase):
	"""Builds a menu whose values are set to all values found on a specific
	column in the database. Takes its settings from the current selection in
	parent QGrid"""
	signal_command = QtCore.Signal(str, dict)

	def __init__(self, view, dataFormat='entity', displayKey=None, valueKey=None,
				 columnName='', data=None, showAddAction=True):
		"""
		* ``dataFormat``: Format of each data entry. Default is `entity`
		* ``displayKey``: if data is list or dict, which list index/dict key to use for gui display
		* ``valueKey``: if data is list or dict, which list index/dict key to use when saving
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
		self._valueKey = valueKey
		self.populate()

	def populate(self):
		self.clear()
		data = self._data or self.fetchData()
		for value in data:
			if self._dataFormat=='entity':
				callback = lambda x, v=value: self.emitSave(v)
				qth.makeAction(self, value, callback)
			else:
				# assuming it's dict or list
				callback = lambda x, v=value[self._valueKey]: self.emitSave(v)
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

	def __init__(self,
				 parent, # type: TreeView | ListView | QtGui.QWidget
				 columnConfig, # type: Column
				 entities, # type: list[dict]
				 values, # type: list # callable
				 addNew = False,
				 addNewLabel = 'Add...',
				 **swallow
				 ):
		super(SimpleCellValueMenu, self).__init__(parent)
		self._columnConfig = columnConfig
		self._entities = entities
		self._addNewLabel = addNewLabel

		for val in values:
			if isinstance(val, dict):
				val = val['code']
				icon = val.get('icon')
			else:
				icon = None
			qth.makeAction(
				self, unicode(val),
				lambda x, v=val: self.emitSave(v),
				icon = icon
			)

		self.addSeparator()
		if addNew:
			qth.makeAction(self, addNewLabel, self.addValue)

	def addValue(self):
		text, ok = QtGui.QInputDialog.getText(
			self, self._addNewLabel, 'Enter text:'
		)
		if ok:
			self.emitSave(text)

	def emitSave(self, value):
		args = {
			'colname': self._columnConfig.code,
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
##						 valueKey=0,
##						 dataFormat='list',
##						 data=[('a', 'A'), ('b', 'B'), ('c', 'C')])
##	butt.setMenu(menu)
##	butt.show()
##	qapp.exec_()