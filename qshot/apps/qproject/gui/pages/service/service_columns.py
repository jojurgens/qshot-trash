import qshot
from qshot import qgrid
from qshot.sql.schema import SCHEMA
from qshot.sql.model import Service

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
	table = Service

	_default_columns_settings = {}
##	    'order': [
##			'important',
##			#'version',
##			'category_number',
##			'category_label',
##			'label',
##			'number',
##			'qshot_type',
##			'asset_type',
##			'step',
##			'taskgroup_count',
##			'description',
##
##		],
##	    'labels': {
##			'important':       'Main',
##			'category_number': 'Category\nNumber',
##			'category_label':  'Category\nLabel',
##			'number':          'Nfi\nNumber',
##			'qshot_type':      'Qshot\nType',
##			'asset_type':      'Asset\nType',
##			'qvisten_custom':  'Qvisten\nCustom',
##			'taskgroup_count': 'Activity\nCount',
##	    },
##		#'hidden':
##
##	    'widths': {
##			'asset_type': 138,
##			'category': 156,
##			'category_label': 95,
##			'code': 233,
##			'created_at': 89,
##			u'created_by_id': 69,
##			'created_by_str': 81,
##			'description': 242,
##			u'fm': 60,
##			'id': 60,
##			'label': 233,
##			'number': 62,
##			'qshot_type': 100,
##			u'qvisten_custom': 94,
##			'step': 60,
##			'taskgroup_count': 60,
##			'updated_at': 83,
##			u'updated_by_id': 68,
##			'updated_by_str': 60,
##			'version': 60
##		},
##		#'delegates': {
##		#	'code': CodeDelegate
##		#},
##		'audit': ['id', 'fm'],
##		#'editable': ['description']
##	}


	def __init__(self, project, gridConfig):
		self._makeColumnsFromSchema(project, gridConfig)