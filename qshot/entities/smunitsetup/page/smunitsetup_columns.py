import time
import qshot
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.status
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.data as qgrid_data
from qshot.lib.qpath import pathstr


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

	def __init__(self, project, gridConfig):
		self._columns_config = [
			('hack',          '.',                 'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',     '',                  'filmstrip',False, {}),
			('id',            'id',                'id',       False,   {'hidden': True}),
		    qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig),
			('code',          'Name',              'str',      True,   {'wordwrap': True,
		                                                                 'draggable': False}),
		    ('location', '',     'str',      True,   {}),
		    ('time_of_day', '',  'str',      True,   {}),
		    ('version', '',      'int',      True,   {}),
		    ('unit', '',         'int',      True,   {}),
		    ('seqnames', 'Sequences',         'str',      False,   {}),
		    ('slatenames', 'Slates',         'str',      False,   {}),

		    ('created_by_str', 'Created by',    'str',      False,   {'hidden': True, }),
			('created_at',     'Created',  'date',     False,   {'hidden': False,}),
			('updated_by_str', 'Updated by',  'str',      False,   {'hidden': True, }),
			('updated_at',     'Updated',  'date',     False,   {'hidden': False,}),
		    ('hdri_path', '',    'str',      False,   {}),
		    ('comments', '',    'str',      True,   {}),
		]


		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()
