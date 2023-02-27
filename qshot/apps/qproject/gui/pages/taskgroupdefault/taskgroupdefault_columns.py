import qshot
from qshot import qgrid
from qshot.sql.schema import SCHEMA
from qshot.sql.model import TaskGroupDefault

"""
from qshot.qt import QtGui
class CodeDelegate(qgrid.delegates.BaseDelegate):
	errorColor = QtGui.QColor('yellow')
	warnColor = QtGui.QColor('orange')
	greyColor = QtGui.QColor('lightgrey')

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):

		args = {k: v for k, v in locals().items() if k!='self'}
		fontColor, bgColor = super(CodeDelegate, self).getColors2019(**args)

		if rowDataX['version']==1:
			retur
		return fontColor, bgColor
"""
class ColumnConfig(qgrid.columns.ColumnConfig):
	table = TaskGroupDefault

	_default_columns_settings = {
	    'order': [
			'version', 'category', 'category_label',
			'code', 'label', 'number',
			'description', 'qshot_type', 'asset_type', 'step'
		],
	    'labels': {
	    },

	    'widths': {
			'asset_type': 138,
			'category': 156,
			'category_label': 156,
			'code': 233,
			'description': 242,
			'label': 233,
			'number': 60,
			'qshot_type': 100,
			'step': 60,
			},
		#'delegates': {
		#	'code': CodeDelegate
		#},
		'audit': ['id', 'fm']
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
		hidden   = settings.get('hidden', [])

		# Add the rest of the columns
		for k in sorted(self.schema.keys()):
			if k not in order:
				order.append(k)
				hidden.append(k)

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
			if colname=='retired':
				continue
			colschema = self.schema[colname]
			if colschema['type']=='RelationshipProperty':
				continue
			label = labels.get(colname)
			if not label:
				label = self.get_nicename(colname)
			audit = colname in settings.get('audit', {}) \
				or colname in  ('created_by_str', 'updated_by_str',
								'created_by_id', 'updated_by_id',
								'created_at', 'updated_at')
			entry = self._create_column_entry(
				code = colname,
				name = label,
				hidden = colname in hidden or audit,
				width = widths.get(colname, 60),
				datatype = datatypes[colschema['type']],
				editable = editable.get(colname),
				headerToolTip = docstrings.get(colname, ''),
				columnGroup = 'Auditing' if audit else None,
				cellDelegateClass = settings.get('delegates', {}).get(colname)
			)
			self._columns_config.append(entry)
		self.args = {}
		self.do_that_thing()