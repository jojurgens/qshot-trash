import qshot
from qshot import qgrid
from qshot.sql.schema import SCHEMA
from qshot.sql.model import TaskGroup

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		self._columns_config = []
		self.schema = SCHEMA['TaskGroup']

		docstrings = {}
		for colname, col in TaskGroup.columns().items():
			docstrings[colname] = col.doc

		column_gui_settings = TaskGroup._column_gui_settings
		labels   = column_gui_settings.get('labels', {})
		editable = column_gui_settings.get('editable', {})
		order    = column_gui_settings.get('order', {})
		widths   = column_gui_settings.get('widths', {})
		if not order:
			order = sorted(self.schema.keys())

		datatypes = {
	        'Boolean': 'bool',
	        'DateTime': 'datetime',
	        'Integer': 'int',
	        'String': 'str',
	        'Unicode': 'str'
	    }
		for colname in order:
			colschema = self.schema[colname]
			label = labels.get('labels', {}).get(colname)
			if not label:
				label = self.get_nicename(colname)
			entry = self._create_column_entry(code = colname,
			                                  name = label,
											  width = widths.get(colname, 60),
			                                  datatype = datatypes[colschema['type']],
			                                  editable = editable.get(colname),
											  headerToolTip = docstrings[colname])
			self._columns_config.append(entry)
		self.args = {}
		self.do_that_thing()