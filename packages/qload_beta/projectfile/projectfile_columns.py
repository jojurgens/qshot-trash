import qshot
from qshot import loggers
from qshot import qgrid
from qload.projectfile import projectfile_formatting as formatting
from . import projectfile_cell

from qshot import loggers


class PublishFileSummaryColumn(qgrid.columns.Column):
	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		data = rowDataX.copy()
		siblings = itemX.DATA.gridRows18
		data, filedata = formatting._get_display_data(data, siblings)
		display = formatting._html(data, filedata, False)

		entry = {
			    'value':   data,
			    'filedata': data,
			    'display': display,
			    'edit':    None,
			    'group':   data['code'],
			    'sort':    data['code'],
			    'hello':   '2d3i9'
			}
		return entry


def toolTipSetter2019(item, colConfigX, rowDataX, cellDataX):
	entry = """

<b>{path}</b>
<br>Created: {created_str}
<br>Modfied: {modified_str}
<br>Size: {size_mb} mb
"""
	text = ''
	if colConfigX.code==' ':
		if rowDataX['dev']['exists']:
			text = entry.format(**rowDataX['dev'])
		elif rowDataX['pub']['exists']:
			text = entry.format(**rowDataX['pub'])
	else:
		if rowDataX['dev']['exists']:
			text = '<h4>Dev:</h4>' + entry.format(**rowDataX['dev'])
		if rowDataX['pub']['exists']:
			text += '<h4>Pub:</h4>' + entry.format(**rowDataX['pub'])
	return text


_SETTERS = {'toolTipSetter2019': toolTipSetter2019}
if hasattr(qgrid.columns, 'ColumnConfig2023'):
	baseClass = qgrid.columns.ColumnConfig2023
else:
	baseClass = qgrid.columns.ColumnConfig3

class ColumnConfig(baseClass):
	# Long story, don't ask
	_log = loggers.getLogger(__name__ + '.ColumnConfig')

	def getColumnsData(self):
		assetGroup    = {'columnGroup': 'Asset'}
		fileDataGroup = {'columnGroup': 'File Data'}
		devFileGroup  = {'columnGroup': 'Dev File'}
		pubFileGroup  = {'columnGroup': 'Pub File'}
		return [
			# code               name             datatype    editable  hidden  config
			(' ',                '.',             'str',      False,    False,  {'width': 15, 'private': True, 'setters': _SETTERS}),
			('id',               '',              'id',       False,    'dev' not in __file__, {'width': 15}),
			('thumbnail',        '',              'thumbnail',False,    False,  {'setters': _SETTERS, 'width': 128}),
			PublishFileSummaryColumn(
				width=350, html=True, wordwrap=True, editable=False, copyText=False
				),
			('full_path',        'Path',             'str',      False,    True,   {'width': 350, 'html': True, 'wordwrap': True}),
			('code',             '',                 'str',      False,    True,   {'private': not qshot.DEBUGMODE}),
			('published',        '',                 'bool',     False,    True,   {}),
			('name',             '',                 'str',      False,    True,   {}),
			('version',          '',                 'int',      False,    True,   {}),
			('file_name',        'File\nName',       'str',      False,    True,   {}),
			('category',         '',                 'str',      False,    True,   {}),
			('link_type',        'Link\nType',       'str',      False,    True,   {}),
			('link_code',        'Link',             'str',      False,    True,   {}),
			('step',             '',                 'str',      False,    True,   {}),
			('tagstr',           '',                 'str',      False,    True,   {}),
			('asset_id',         'Asset\nId',        'int',      False,    True,   assetGroup),
			('asset_name',       'Asset\nName',      'str',      False,    True,   assetGroup),
			('asset_type',       'Asset\nType',      'str',      False,    True,   assetGroup),
			('asset_path_root',  'AssetPath\nRoot',  'str',      False,    True,   assetGroup),
			('asset_path_ref',   'AssetPath\nRef',   'str',      False,    True,   assetGroup),
			('file_created',     'File\nCreated',    'date',     False,    True,   fileDataGroup),
			('file_modified',    'File\nModified',   'date',     False,    True,   fileDataGroup),
			('file_exists',      'File\nExists',     'bool',     False,    True,   fileDataGroup),
			('file_last_seen',   'File\nLast Seen',  'date',     False,    True,   fileDataGroup),
			('file_size_mb',     'File\nSize Mb',    'float',    False,    True,   fileDataGroup),
			('file_ext',         'File\nExt',        'str',      False,    True,   fileDataGroup),
			('dev_created',      'Dev\nCreated',     'date',     False,    False,  devFileGroup),
			('dev_modified',     'Dev\nModified',    'date',     False,    False,  devFileGroup),
			('dev_exists',       'Dev\nExists',      'bool',     False,    True,   devFileGroup),
			('dev_last_seen',    'Dev\nLast Seen',   'date',     False,    True,   devFileGroup),
			('dev_size_mb',      'Dev\nSize Mb',     'float',    False,    True,   devFileGroup),
			('dev_ext',          'Dev\nExt',         'str',      False,    True,   devFileGroup),
			('pub_created',      'Pub\nCreated',     'date',     False,    True,   pubFileGroup),
			('pub_modified',     'Pub\nModified',    'date',     False,    False,  pubFileGroup),
			('pub_exists',       'Pub\nExists',      'bool',     False,    True,   pubFileGroup),
			('pub_last_seen',    'Pub\nLast Seen',   'date',     False,    True,   pubFileGroup),
			('pub_size_mb',      'Pub\nSize Mb',     'float',    False,    True,   pubFileGroup),
			('pub_ext',          'Pub\nExists',      'bool',     False,    True,   pubFileGroup),
			('comments',         '',                 'str',      False,    True,   {}),
		]


	def getSettingsData(self):
		return{
			'defaultColumnWidths': {
				'category': 35,
				'code': 95,
				'comments': 72,
				'created_at': 93,
				'file_exists': 60,
				'file_ext': 45,
				'file_last_seen': 83,
				'file_name': 51,
				'full_path': 80,
				'id': 15,
				'link_code': 65,
				'link_type': 40,
				'name': 161,
				'pub_last_seen': 43,
				'step': 49,
				'thumbnail': 128,
				'updated_at': 91
				},
			#'gridConfig': {},
			'no_grouping': ['code']
		}