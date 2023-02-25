import qshot
from qshot import qgrid
from qshot.sql.schema import SCHEMA
from qshot.sql.model import TaskGroupDefault


from qshot.qt import QtGui
class CodeDelegate(qgrid.delegates.BaseDelegate):
	errorColor = QtGui.QColor('yellow')
	warnColor = QtGui.QColor('orange')

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):

		args = {k: v for k, v in locals().items() if k!='self'}
		fontColor, bgColor = super(CodeDelegate, self).getColors2019(**args)

		if not rowDataX['_fm_acstudio_label']:
			return self.warnColor, bgColor

		elif rowDataX['_fm_acstudio_label'] != rowDataX['code'] \
		   or rowDataX['_fm_acstudio_name'] != rowDataX['code']:
			return self.errorColor, bgColor
		else:
			return fontColor, bgColor

class ColumnConfig(qgrid.columns.ColumnConfig):
	table = TaskGroupDefault

	_default_columns_settings = {
	    'order': [
			'number', 'category', 'code',
	        'fm', '_fm_acstudio_label'
		],
	    'labels': {
	        '_fm_acstudio_label': 'Qore Label',
	        '_fm_acstudio_name': 'Qore Name',
	    },

	    'widths': {
	        '_fm_acstudio_label': 212,
	        '_fm_acstudio_name': 204,
	        'category': 157,
	        'code': 233,
	        'created_at': 67,
	        'created_by_id': 60,
	        'created_by_str': 60,
	        'fm': 60,
	        'id': 60,
	        'number': 60,
	        'retired': 60,
	        'updated_at': 83,
	        'updated_by_id': 60,
	        'updated_by_str': 183
	    },
		'delegates': {
			'code': CodeDelegate
		}
	}


	def __init__(self, project, gridConfig):
		self._columns_config = []
		self.schema = SCHEMA[self.table.__tablename__]

		docstrings = {}
		for colname, col in self.table.columns().items():
			docstrings[colname] = col.doc

		settings = self._default_columns_settings
		labels   = settings.get('labels', {})
		editable = settings.get('editable', {})
		order    = settings.get('order', [])[:]
		widths   = settings.get('widths', {})
		hidden = settings.get('hidden', [])

		# Add the rest of the columns
		for k in sorted(self.schema.keys()):
			if k not in order:
				order.append(k)
				hidden.append(k)

		#if not order:
		#	order = sorted(self.schema.keys())

		datatypes = {
	        'Boolean': 'bool',
	        'DateTime': 'datetime',
	        'Integer': 'int',
	        'String': 'str',
	        'Unicode': 'str'
	    }
		for colname in order:
			if colname not in self.schema:
				# The column has probably been deleted since last time prefs were saved
				continue
			colschema = self.schema[colname]
			if colschema['type']=='RelationshipProperty':
				continue
			label = labels.get(colname)
			if not label:
				label = self.get_nicename(colname)

			entry = self._create_column_entry(
				code = colname,
				name = label,
				hidden = colname in hidden,
				width = widths.get(colname, 60),
				datatype = datatypes[colschema['type']],
				editable = editable.get(colname),
				headerToolTip = docstrings.get(colname, ''),
				cellDelegateClass = settings.get('delegates', {}).get(colname)
			)
			self._columns_config.append(entry)
		self.args = {}
		self.do_that_thing()