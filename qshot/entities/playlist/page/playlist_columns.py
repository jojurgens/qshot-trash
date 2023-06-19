import sys
import qshot
from qshot import constants as c
from qshot import qgrid
from qshot.qt.color import Color2
import qshot.entities.shot.page.shot_columns as shot_columns  # @import_error_wtf 2019-10-10
import qshot.gui.columns.path_columns as path_columns
import qshot.entities.version.page.version_cell as version_cell
import qshot.gui.columns.status as stepstatus
import qshot.entities.task.page.task_summary as task_summary
from qshot.config.tasks.step import STEPS3


class ColumnConfig(shot_columns.ColumnConfig):
	_insert_tasks_after_column = 'order'

	def getColumnsData(self):
		projectname, gridConfig = self.project['code'], self.gridConfig

		self._columns_config = [
		    ('thumbnail',      '',          'filmstrip',False,    {}),
		    ('id',             'id',        'id',          False, {'hidden': True}),
		    ('code',           'Order',     'int',         False, {'dataSetter': self._dataSetter_code}),
		    ('seqname',        'Sequence',  'str',         True,  {'hidden': True}),
		    ('shotname',       'Shot',      'str',         True,  {'hidden': True}),
		    ('link_type',      'Link\nType','str',         True,  {'hidden': True}),

			stepstatus.StepColumn(  code='Version.step',
									nicename='Step',
									cellDelegateArgs={'narrowColumnIconOnly': 60}),
			stepstatus.StatusColumn2(code='Version.status',
									 nicename = 'Version\nStatus',
									 cellContextMenu = stepstatus.StatusContextMenu2,
									 cellContextMenuArgs = {'entity_type': 'Version'},
									 cellDelegateArgs = {'narrowColumnIconOnly': 60}),
			stepstatus.StatusColumn2(code='Task.status',
									 nicename='Task\nStatus',
									 cellContextMenu = stepstatus.StatusContextMenu2,
									 cellContextMenuArgs = {'entity_type': 'Task'},
									 cellDelegateArgs = {'narrowColumnIconOnly': 60}),
			version_cell.VersionColumn(code = 'version',
									   nicename = 'Version',
									   hidden=False),

		    ('comment',                 '',                         'str'      , True,  {'singleClick': False}),

		    ('Version.layer',          'Version\nLayer',            'str'      , False, {'hidden': False, 'columnGroup': 'Version'}),
		    ('Version.length',         'Version\nLength',           'int'      , False, {'hidden': True,  'columnGroup': 'Version'}),
		    ('Version.master',         'Version\nMaster',           'bool'     , False, {'hidden': True,  'columnGroup': 'Version'}),
		    ('Version.newest',         'Version\nDate',             'datetime' , False, {'hidden': False, 'columnGroup': 'Version'}),

			('Version._metadata',      'Version\nData',             'str'      , False, {'hidden': True,
																						 'html': True,
																						 'dataSetter': version_cell.dataSetter_versionMetaData,
																						 'textColor': Color2('lightgrey')}),

		    ('Version.path_movie',     'Version\nMovie Path',       'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    ('Version.oldest',         'Version\nOldest',           'datetime' , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    ('Version.path_base',      'Version\nPath',             'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    ('Version.path_fullres',   'Version\nPath_fullres',     'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    ('Version.path_proxy',     'Version\npath_proxy',       'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
			('Version.path_root',      'Version\npath_root',        'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),

		    ('Version.source_in',      'Version\nSource In',        'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.source_out',     'Version\nSource Out',       'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),

		    ('Version.tagstr',         'Version\nTags',             'str'      , False, {'hidden': False, 'columnGroup': 'Version'}),

		    ('project_id',     '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('playlist_id',    '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('sequence_id',    '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('version_id',     '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('shot_id',        '',          'int',         True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('created_by_str', 'Added by',  'str',         False, {}),
		    ('created_on',     'Added om',  'str',         False, {}),

		    ]
		self._makePathColumns()
		return self._columns_config

	def insert_task_columns(self, insert_after):
		return
		#super(ColumnConfig, self).insert_task_columns(insert_after)
		#for col in self._columns_config:
		#	if isinstance(col, task_summary.TaskSummaryColumn):
		#		col.hidden = True

	def _makePathColumns(self):
		return
		for i, col in enumerate(self._columns_config):
			if isinstance(col, tuple) and col[-1].pop('pathColumn', None):
				self._columns_config[i] = \
				    path_columns.PathColumn(code = col[0],
				                            nicename = col[1],
				                            editable = False,
				                            hidden = True,
				                            columnGroup = col[-1].get('columnGroup'))

	def getSettingsData(self):
		settings = {
		    'defaultColumnWidths': {
				'Version.step': 20, 'comment': 304, 'code': 37, 'updated_at': 85, '_thumbnail': 10, 'Version.path_movie': 276,
				'Version.path_fullres': 206, 'Version.source_out': 84, 'Version.path_proxy': 195, 'updated_by_str': 66, 'version': 201,
				'Version.path_root': 84, 'Version.length': 46, 'project_id': 52, 'thumbnail': 144, 'link_type': 51, 'Version.tagstr': 80,
				'Version.status': 49, 'Version.path_base': 164, 'created_by_str': 45, 'shotname': 102, 'created_at': 93, 'Version.source_in': 66,
				'Version._metadata': 219, 'Version.oldest': 77, 'Version.newest': 102}
		}
		return settings

	def _dataSetter_code(self, x, xx, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code]
		num = int(value)
		data = {
			'value': num,
			'display': str(num),
			'hello': '2rfqedrq'
		}
		return data

	def dataSetter_versionMetaData(x, xx, colConfigX, rowDataX):
		version = rowDataX['version']
		return version_cell.dataSetter_versionMetaData(x, xx, colConfigX, version)