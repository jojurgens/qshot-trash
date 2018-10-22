import sys
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.entities.shot.page.shot_columns as shot_columns
import qshot.entities.version.page.version_cell as version_cell
import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(shot_columns.ColumnConfig):
	_insert_tasks_after_column = None

	def getColumnsData(self):
		projectname, gridConfig = self.PROJECTNAME_SERIOUSLY, self.gridConfig

		shot_tip = 'This columns shows read-only data from the shot that each take is linked to. Go to the Shot page to edit it.'
		self._columns_config = [
		    ('thumbnail',      '',          'filmstrip',False,    {}),
		    ('id',            'id',         'id',          False, {'hidden': True}),
		    ('code',          '',           'str',         True, {'hidden':False, 'wordwrap': True}),
		    ('seqname',        'Sequence',  'str',         True, {'hidden':True}),
		    ('shotname',       'Shot',      'str',         True, {'hidden':True}),
		    ('link_type',     '',           'str',         True, {}),
		    #qgrid.StatusColumn(gridConfig=gridConfig),
		    version_cell.VersionColumn('version',  'Version',
		                               gridConfig=gridConfig, hidden=False)
		    ]
		self._addEditorialColumns(insertAfter='link_type',
		                          cut=True, edit=True, source=True, audio=True,
		                          visible=['audio', 'audio_offset'])
		return self._columns_config