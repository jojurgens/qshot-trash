import sys
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.entities.qgrid as qgrid
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.entities.version.page.version_cell as version_cell
import qshot.qgrid.delegates

class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		shot_tip = 'This columns shows read-only data from the shot that each take is linked to. Go to the Shot page to edit it.'
		self._columns_config = [
		    FilmStripColumn(gridConfig=gridConfig, width=128),
		    ('id',            'id',         'id',          False, {'hidden': True}),
		    ('name',          '',           'str',         True, {}),
		    ('code',          '',           'str',         True, {}),

		    #qgrid.StatusColumn(gridConfig=gridConfig),
		    qgrid.TagColumn(),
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