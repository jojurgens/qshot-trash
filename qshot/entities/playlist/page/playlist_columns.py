import sys
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.entities.version.page.version_cell as version_cell
import qshot.gui.columns.editorial_columns as editorial_columns
import qshot.gui.tagEditor as tagEditor
import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig2):

	def getColumnsData(self):
		shot_tip = 'This columns shows read-only data from the shot that each take is linked to. Go to the Shot page to edit it.'
		columns = [
		    ('thumbnail',      '',          'filmstrip',False,    {}),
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
		                                                         'dataSetter': editorial_columns.dataSetter_seconds,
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