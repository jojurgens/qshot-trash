import qshot
from qshot import api
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons

class CellValueMenu(QtGui.QMenu):
	"""Builds a menu whose values are set to all values found on a specific column in the database. Takes its settings from the current selection in parent QGrid"""
	signal_command = QtCore.Signal(str, dict)
	def __init__(self, projectname, entity_type, column):
		self.projectname = projectname
		self.entity_type = entity_type
		self.column = column

	def __init__(self, view, *args, **kwargs):
		QtGui.QMenu.__init__(self, view)
		slected = view.getSelected()
		entity = slected[0].sourcedata
		column = slected[0].kolumnConfig.code

		# ToDO: Combine defaults and actual values in database, if allowed ovverides blaaah
		defaults = api.GigaCache.get_column_defaults(entity['project_id'], entity['entity_type'], column)
		existing_values = api.GigaCache.get_columnvalues(entity['entity_type'], column, entity['project_id'])
		all_values = sorted(set(defaults or [] + existing_values))
		for value in all_values:
			callback = lambda x, v=value: self.save_MULTI_SHITBANG(column, v)
			qth.makeAction(self, value, callback)

	def save_MULTI_SHITBANG(self, colname, value):
		ids = [x.sourcedata['id'] for x in self.parent().getSelected()]
		self.signal_command.emit('save_multiple', {'colname':colname,
													   'ids':ids,
													   'value':value})

