import sys
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.entities.version.page.version_cell as version_cell
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.gui.tagEditor as tagEditor
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		shot_tip = 'This columns shows read-only data from the shot that each take is linked to. Go to the Shot page to edit it.'
		self._columns_config = [
		    FilmStripColumn(gridConfig=gridConfig, width=128),
		    ('id',            'id',         'id',          False, {'hidden': True}),
		    ('name',          '',           'str',         True, {'wordwrap': True}),
		    ('code',          '',           'str',         True, {'hidden':True, 'wordwrap': True}),
		    #('description',   '',           'str',         True, {'wordwrap': True}),
		    tagEditor.Column(),
		    ('link_type',     '',           'str',         True, {}),

		    ('length',        'Frames',    'int',      False,   {'align': 'right',
		                                                         'columnGroup': 'Editorial'}),
			('seconds',       'Seconds',   'str',      False,   {'hidden': True,
		                                                         'align': 'right',
		                                                         'cellClass': qgrid_entities.SecondsCell,
		                                                         'columnGroup': 'Editorial'}),
			('cut_in',        'Cut In',    'int',      True   , {'columnGroup': 'Editorial'}),
			('cut_out',       'Cut Out',   'int',      True   , {'columnGroup': 'Editorial'}),

			('edit_in',       'Edit In',   'int',      True   , {'columnGroup': 'Editorial'}),
			('edit_out',      'Edit Out',  'int',      True   , {'columnGroup': 'Editorial'}),
			('cut_order',     '',           'int',     True   , {'columnGroup': 'Editorial'}),

		    #qgrid.StatusColumn(gridConfig=gridConfig),
		    version_cell.VersionColumn('version',  'Version',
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