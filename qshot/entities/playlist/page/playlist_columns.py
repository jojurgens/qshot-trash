import sys
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.entities.shot.page.shot_columns as shot_columns
import qshot.gui.columns.path_columns as path_columns
import qshot.gui.columns.editorial_columns as editorial_columns
import qshot.entities.version.page.version_cell as version_cell
import qshot.qgrid2.columns as qgrid_columns
import qshot.entities.version.page.version_cell as version_cell

class ColumnConfig(shot_columns.ColumnConfig):
	_insert_tasks_after_column = 'order'

	def getColumnsData(self):
		projectname, gridConfig = self.PROJECTNAME_SERIOUSLY, self.gridConfig

		shot_tip = 'This columns shows read-only data from the shot that each take is linked to. Go to the Shot page to edit it.'
		self._columns_config = [
		    ('thumbnail',      '',          'filmstrip',False,    {}),
		    ('id',            'id',         'id',          False, {'hidden': True}),
		    ('code',          '',           'str',         True,  {'hidden': False, 'pathColumn': True}),
		    ('seqname',        'Sequence',  'str',         True,  {'hidden': True}),
		    ('shotname',       'Shot',      'str',         True,  {'hidden': True}),
		    ('link_type',      '',          'str',         True,  {}),
		    version_cell.VersionColumn('version',  'Version', gridConfig=gridConfig, hidden=False),
		    ('order',          '',          'int',         True,  {}),

		    ('Cutlist.audio',          'Cutlist\naudio',            'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.audio_date',     'Cutlist\naudio_date',       'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.edl',            'Cutlist\nedl',              'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.edl_date',       'Cutlist\nedl_date',         'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.movie',          'Cutlist\nmovie',            'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.movie_date',     'Cutlist\nmovie_date',       'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.revision_number','Cutlist\nrevision_number',  'int',       False, {'hidden': True, 'columnGroup': 'CutList'}),
		    ('Cutlist.xml',            'Cutlist\nxml',              'str',       False, {'hidden': True, 'columnGroup': 'CutList',
		                                                                                 'pathColumn': True}),
		    ('Cutlist.xml_date',       'Cutlist\nxml_date',         'datetime',  False, {'hidden': True, 'columnGroup': 'CutList'}),

		    #('Version.audio',          'Version\naudio',            'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		    #                                                                             'pathColumn': True}),
		    #('Version.audio_offset',   'Version\naudio_offset',     'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.code',           'Version\ncode',             'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		                                                                                 'pathColumn': True}),
		    ('Version.layer',          'Version\nlayer',            'str'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.length',         'Version\nlength',           'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.master',         'Version\nmaster',           'bool'     , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.movie_path',     'Version\nmovie_path',       'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		                                                                                 'pathColumn': True}),
		    ('Version.name',           'Version\nname',             'str'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.newest',         'Version\nnewest',           'datetime' , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.oldest',         'Version\noldest',           'datetime' , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.path_base',      'Version\npath_base',        'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		                                                                                 'pathColumn': True}),
		    ('Version.path_fullres',   'Version\npath_fullres',     'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		                                                                                 'pathColumn': True}),
		    ('Version.path_proxy',     'Version\npath_proxy',       'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		                                                                                 'pathColumn': True}),
		    ('Version.path_root',      'Version\npath_root',        'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		                                                                                 'pathColumn': True}),
		    ('Version.rotate',         'Version\nrotate',           'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.size',           'Version\nsize',             'str'      , False, {'hidden': True, 'columnGroup': 'Version',
		                                                                                 'dataSetter': version_cell._dataGetter_versionSize}),
		    ('Version.source_in',      'Version\nsource_in',        'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.source_out',     'Version\nsource_out',       'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.status',         'Version\nstatus',           'str'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.step',           'Version\nstep',             'str'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.tagstr',         'Version\ntagstr',           'str'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    #qgrid.StatusColumn(gridConfig=gridConfig),             'str'      , False, {'hidden': True, 'columnGroup': 'Version'}),

		    ('project_id',     '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('playlist_id',    '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('sequence_id',    '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('version_id',     '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('shot_id',        '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('shotname',       '',          'str',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),

		    ]
		#self.insert_task_columns(insert_after='version')
		self._addEditorialColumns(insertAfter='link_type',
		                          cut=True, edit=True, source=True, audio=True,
		                          visible=[])

		for i, col in enumerate(self._columns_config):
			if isinstance(col, tuple) and col[-1].get('pathColumn'):
				self._columns_config[i] = \
				    path_columns.PathColumn(code = col[0],
				                            nicename = col[1],
				                            editable = False,
				                            hidden = True,
				                            columnGroup = col[-1].get('columnGroup'))
		return self._columns_config

	def getSettingsData(self):
		settings = {
		    'defaultColumnWidths': {
		        'edit_in': 42, 'code': 128, 'source_out_tc': 100, 'Cutlist.audio': 175, 'Version.tagstr': 50, 'Version.path_fullres': 206, 'Version.layer': 50, 'Cutlist.movie': 205,
		        'updated_by_str': 66, 'Version.size': 66, 'Version.movie_path': 72, 'Version.length': 46, 'cut_in_tc': 71, 'cut_out_tc': 73, 'edit_in_tc': 72, 'cut_in': 41, 'source_in_tc': 100,
		        'Version.status': 50, 'Version.path_base': 164, 'Cutlist.movie_date': 77, 'created_by_str': 45, 'edit_out': 50, 'Version.oldest': 77, 'Cutlist.xml': 184, 'thumbnail': 77,
		        'Version.source_in': 66, 'Cutlist.audio_date': 86, 'Version.rotate': 50, 'cut_out': 50, 'Version.step': 50, 'updated_at': 10, 'Version.source_out': 71, 'Version.path_proxy': 195,
		        'Cutlist.edl_date': 86, 'source_out': 50, 'id': 0, 'audio_offset': 27, 'edit_out_tc': 70, 'Version.master': 50, 'Version.name': 68, 'source_in': 50, 'version': 200,
		        'Version.path_root': 84, 'edit_summary': 84, 'Cutlist.xml_date': 83, 'Version.audio': 50, 'link_type': 51, 'seconds': 51, 'shotname': 0, 'seqname': 0, 'Cutlist.edl': 177,
		        'Version.code': 114, 'audio': 125, 'Cutlist.revision_number': 50, 'created_at': 93, 'Version.audio_offset': 50, 'cut_duration': 46, 'Version.newest': 74
		    }
		}
		return settings