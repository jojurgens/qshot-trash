import sys
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.entities.qgrid as qgrid
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.entities.version.page.version_cell as version_cell
from qshot.entities.shot.page.shot_columns import Seconds
import qshot.qgrid.delegates
import qshot.gui.tagEditor as tagEditor

class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		shot_tip = 'This columns shows read-only data from the shot that each take is linked to. Go to the Shot page to edit it.'
		self._columns_config = [
		    FilmStripColumn(gridConfig=gridConfig, width=128),
		    ('id',            'id',         'id',          False, {'hidden': True}),
		    ('name',          '',           'str',         True, {'wordwrap': True}),
		    ('code',          '',           'str',         True, {'hidden':True, 'wordwrap': True}),
		    #('description',   '',           'str',         True, {'wordwrap': True}),
		    tagEditor.TagColumn(),
		    ('link_type',     '',           'str',         True, {}),

		    ('length',        'Frames',    'int',      False,   {'align': 'right',
		                                                         'columnGroup': 'Editorial'}),
			('seconds',       'Seconds',   'str',      False,   {'hidden': True,
		                                                         'align': 'right',
		                                                         'cellClass': Seconds,
		                                                         'columnGroup': 'Editorial'}),
			('cut_in',        'Cut In',    'int',      True   , {'columnGroup': 'Editorial'}),
			('cut_out',       'Cut Out',   'int',      True   , {'columnGroup': 'Editorial'}),

			('edit_in',       'Edit In',   'int',      True   , {'columnGroup': 'Editorial'}),
			('edit_out',      'Edit Out',  'int',      True   , {'columnGroup': 'Editorial'}),
			('cut_order',     '',           'int',     True   , {'columnGroup': 'Editorial'}),

		    #qgrid.StatusColumn(gridConfig=gridConfig),
		    version_column.VersionColumn('version',  'Version',
		                                 gridConfig=gridConfig, hidden=False)
		    ]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()