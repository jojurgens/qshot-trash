import time
import qshot
import qshot.gui.columns.icon_columns as icon_columns
import qshot.entities.prettydate as prdate
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.data as qgrid_data
import qshot.lib.qpath.pathstr as pathstr


def fileSize_dataSetter(itemX, rowObjectX, colConfigX, rowDataX):
	entry = {'value':   rowDataX['size_bytes'],
             'display': '',
             'group':   'Unknown',
             'sort':    rowDataX['size_bytes'] or 'zzzZZZzzz',
             'pixmap':  None, #status[0].icon.getQPixmap() if status[0].icon else None,
             'hello':   'dadasdgtqr39'}

	if rowDataX['size_bytes']:
		entry['display'] = entry['group'] = \
		    pathstr.size_pretty('', int(rowDataX['size_bytes']))
	return entry


class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname

		self._columns_config = [
			('hack',          '.',                 'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			FilmStripColumn(gridConfig=gridConfig, draggable=True, width=128),
			('id',            'id',                'id',       False,   {'hidden': True}),
		    icon_columns.StatusColumn(gridConfig=gridConfig,
		                              cellProgressBar=False),
		    ('step',           '',                 'str',      False,   {}),

			('code',          'Name',              'str',      False,   {'wordwrap': True,
		                                                                 'draggable': False}),

			('projectname',    'Project',          'str',      False,   {'hidden': True}),
		    ('seqname',        'Sequence',         'str',      False,   {}),
		    ('shotname',       'Shot',             'str',      False,   {}),
		    ('link_type',      '',                 'str',      False,   {}),
		    ('width',          '',                 'int',      False,   {'hidden': True}),
		    ('height',         '',                 'int',      False,   {'hidden': True}),
		    ('ratio',          'Aspect Ratio',     'str',      False,   {'hidden': True}),
		    ('khz',            'Audio Sampling',   'str',      False,   {'hidden': True,
		                                                                 'align': 'right'}),
		    ('size_pretty',    'Size',             'str',      False,   {'dataSetter': fileSize_dataSetter,
		                                                                 'align':'right'}),
		    ('size_bytes',     'Size Bytes',       'int',      False,   {'hidden': True}),
		    ('file_date',      'File Date',        'date',     False,   {}),
		    #('date_exact',     'Exact File Date',  'date',     False,   {'hidden': True}),
		    #('age',            '',                 '',         False,   {'hidden': True,
		    #                                                             'private': 'qshot-dev' not in __file__}),

		    ('created_by_str', 'Registered by',    'str',      False,   {'hidden': True,  'auditing':True}),
			('created_at',     'Registered Date',  'date',     False,   {'hidden': False, 'auditing':True}),
			('updated_by_str', 'Data Updated by',  'str',      False,   {'hidden': True,  'auditing':True}),
			('updated_at',     'Data Updated on',  'date',     False,   {'hidden': False, 'auditing':True}),

			#('file_exists',        '',            'bool',     False,   {'hidden': False}),
		    ('path_root',      'Root Folder',      'str',      False,   {'hidden': True}),
		    ('path_base',      'Path',             'str',      False,   {})
		]


		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'code': 185,
		                            'created_at': 115,
		                            'created_by_str': 50,
		                            'date_exact': 113,
		                            'date_friendly': 104,
		                            'hack': 0,
		                            'id': 35,
		                            'link_type': 50,
		                            'path_base': 43,
		                            'path_root': 69,
		                            'projectname': 0,
		                            'seqname': 50,
		                            'shotname': 85,
		                            'size_bytes': 62,
		                            'size_pretty': 63,
		                            'step': 50,
		                            'updated_at': 113,
		                            'updated_by_str': 50},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()