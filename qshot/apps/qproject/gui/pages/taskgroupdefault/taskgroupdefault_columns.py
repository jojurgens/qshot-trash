import qshot
from qshot import qgrid
from qshot.sql.schema import SCHEMA
from qshot.sql.model import TaskGroupDefault
from qshot.gui.widgets import value_widgets2
from qshot.qt import QtGui



class TgDefaultDelegate(qgrid.delegates.BaseDelegate):
	errorColor = QtGui.QColor('yellow')
	warnColor = QtGui.QColor('orange')
	greyColor = QtGui.QColor('grey')

	def getColors2019(
		    self, painter, option, index, columnConfig,
			itemX=None, colConfigX=None, rowDataX=None, cellDataX=None
		):
		args = {k: v for k, v in locals().copy().items() if k not in ('self', '__class__')}
		fontColor, bgColor = super(TgDefaultDelegate, self).getColors2019(**args)

		if rowDataX['hidden']:
			return self.greyColor, bgColor
		else:
			return fontColor, bgColor

class ColumnConfig(qgrid.columns.ColumnConfig):
	table = TaskGroupDefault

	_default_columns_settings = {
	    'order': [
			'_thumbnail',
			'hidden',
			'version',
			'category_number',
			'category_label',
			'label',
			'number',
			'qshot_type',
			'asset_type',
			'step',
			'taskgroup_count',
			'description',
			'comment_required',

		],
	    'labels': {
			'_thumbnail':      'Thumbnail',
			'category_number': 'Category\nNumber',
			'category_label':  'Category\nLabel',
			'number':          'Nfi\nNumber',
			'qshot_type':      'Qshot\nType',
			'asset_type':      'Asset\nType',
			'qvisten_custom':  'Qvisten\nCustom',
			'taskgroup_count': 'Activity\nCount',
			'hidden':          'Hide',
	    },
		'hidden': ['main'],

	    'widths': {
			'asset_type': 138,
			'category': 156,
			'category_label': 95,
			'code': 233,
			'created_at': 89,
			'created_by_id': 69,
			'created_by_str': 81,
			'description': 242,
			'fm': 60,
			'id': 60,
			'label': 233,
			'number': 62,
			'hidden': 30,
			'qshot_type': 100,
			'qvisten_custom': 94,
			'step': 60,
			'taskgroup_count': 60,
			'updated_at': 83,
			'updated_by_id': 68,
			'updated_by_str': 60,
			'version': 60
		},
		'defaultDelegate': TgDefaultDelegate,
		'audit': ['id', 'fm'],
		#'editable': ['description']
	}
	if 'dev' in __file__:
		_default_columns_settings['order'].append('comment_required')

	def __init__(self, project, gridConfig):
		self._columns_config = []
		self.schema = SCHEMA[self.table.__tablename__]

		docstrings = {}
		for colname, col in self.table.columns().items():
			docstrings[colname] = col.doc

		settings = self._default_columns_settings
		labels   = settings.get('labels', {})
		editable = settings.get('editable', [])
		order    = settings.get('order', [])[:]
		widths   = settings.get('widths', {})
		hidden   = settings.get('hidden', [])

		# Add the rest of the columns
		for k in sorted(self.schema.keys()):
			if k not in order:
				order.append(k)
				hidden.append(k)

		datatypes = {
	        'Boolean':  'bool',
	        'DateTime': 'datetime',
	        'Date': 'datetime',
	        'Integer':  'int',
	        'Float':  'int',
	        'String':   'str',
	        'Unicode':  'str',
			'VARCHAR':  'str'
	    }
		for colname in order:
			# ToDO: Merg this with ColumnConfig._makeColumnsFromSchema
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

			audit = colname in settings.get('audit', {}) or colname in (
				'created_by_str', 'updated_by_str', 'created_by_id',
				'updated_by_id', 'created_at', 'updated_at',
			)

			datatype = 'thumbnail' if colname=='_thumbnail' else datatypes[colschema['type']]
			entry = self._create_column_entry(
				code          = colname,
				name          = label,
				hidden        = colname in hidden or audit,
				width         = widths.get(colname, 60),
				datatype      = datatype,
				editable      = editable==[] or colname in editable, # stupid
				headerToolTip = docstrings.get(colname, ''),
				columnGroup   = 'Auditing' if audit else None,
			)
			if datatype != 'thumbnail':
				if colname in settings.get('delegates', {}):
					entry['cellDelegateClass'] = settings['delegates'][colname]
				elif settings.get('defaultDelegate') and entry['datatype'] != 'bool':
					entry['cellDelegateClass'] = settings['defaultDelegate']

			if colname=='version':
				entry.update({
					'showMenuOnSingleClick': True,
					'showMenuOnSingleClickWhenMultipleSelected': True,
					'cellContextMenu': value_widgets2.SimpleCellValueMenu,
					'cellContextMenuArgs': {'values':  [0, 1, 2, 3]}
				})
			self._columns_config.append(entry)

		self.args = {}
		self.do_that_thing()
