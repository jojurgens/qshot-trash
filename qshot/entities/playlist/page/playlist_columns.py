import sys
import qshot
from qshot import constants as c
from qshot.qt.color import Color2
import qshot.entities.shot.page.shot_columns as shot_columns  # @import_error_wtf 2019-10-10
import qshot.gui.columns.path_columns as path_columns
import qshot.entities.version.page.version_cell as version_cell
import qshot.entities.version.page.version_metadata as versionmeta
import qshot.gui.columns.status as stepstatus
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.columns.path_columns as path_columns


class ColumnConfig(shot_columns.ColumnConfig):
	_insert_tasks_after_column = 'order'

	def getColumnsData(self):
		self._columns_config = [
		    ('thumbnail',      '',          'filmstrip',   False,    {}),
		    ('id',             'id',        'id',          False, {'hidden': True}),
		    ('code',           'Order',     'int',         False, {'dataSetter': self._dataSetter_code}),
		    ('seqname',        'Sequence',  'str',         True,  {'hidden': True}),
		    ('shotname',       'Shot',      'str',         True,  {'hidden': True}),
		    ('link_type',      'Link\nType','str',         True,  {'hidden': True}),

		    stepstatus.StepColumn(   code='Version.step',
		                             nicename='Step',
		                             cellDelegateArgs={'narrowColumnIconOnly': 60}),
		    #stepstatus.StatusColumn2(code='Version.status',
		    #                         nicename = 'Version\nStatus',
		    #                         cellContextMenu = stepstatus.StatusContextMenu2,
		    #                         cellContextMenuArgs = {'entity_type': 'Version'},
		    #                         cellDelegateArgs = {'narrowColumnIconOnly': 60}),
		    stepstatus.StatusColumn2(
				code='Task.status',
				nicename='Task\nStatus',
				cellContextMenu = stepstatus.StatusContextMenu2,
				cellContextMenuArgs = {'entity_type': 'Task'},
				cellDelegateArgs = {'narrowColumnIconOnly': 60}
			),
		    version_cell.VersionColumn(
				code = 'version',
				nicename = 'Version',
				hidden=False
			),

		    ('name',                    '',                               'str'      , False, {'hidden': True, 'private': True}),
		    ('comment',                 '',                               'str'      , True,  {'singleClick': False}),

		    #('Version.layer',          'Version\nLayer',                  'str'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.length',         'Version\nLength',                 'int'      , False, {'hidden': True,  'columnGroup': 'Version'}),
		    ('Version.master',         'Version\nMaster',                 'bool'     , False, {'hidden': True,  'columnGroup': 'Version'}),
		    ('Version.newest',         'Version\nDate',                   'datetime' , False, {'hidden': False, 'columnGroup': 'Version'}),
		    ('Version._metadata',      'Version\nData',                   'str'      , False, {'hidden': True,
		                                                                                       'html': True,
		                                                                                       'dataSetter': versionmeta.dataSetter_versionMetaData,
		                                                                                       'textColor': Color2('lightgrey')}),
		    #('Version.path_movie',     'Version\nMovie Path',             'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    #path_columns.PathColumn('Version.path_movie', 'Version\nMovie Path', datatype='str', columnGroup='Version', editable=False),
		    #path_columns.PathColumn('Version.path_base',  'Version\nPath', datatype='str', columnGroup='Version', editable=False),

		    #('Version.path_base',      'Version\nPath',                   'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    #('Version.path_fullres',   'Version\nPath_fullres',           'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    #('Version.path_proxy',     'Version\npath_proxy',             'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),
		    #('Version.path_root',      'Version\npath_root',              'str'      , False, {'hidden': True, 'columnGroup': 'Version', 'wordwrap': True}),

		    ('Version.source_in',      'Version\nSource In',              'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),
		    ('Version.source_out',     'Version\nSource Out',             'int'      , False, {'hidden': True, 'columnGroup': 'Version'}),

		    #('Version.tagstr',         'Version\nTags',                   'str'      , False, {'hidden': False, 'columnGroup': 'Version'}),

		    task_summary.TaskSummaryColumn('layout', hidden=True),
		    task_summary.TaskSummaryColumn('block', hidden=True),
		    task_summary.TaskSummaryColumn('anim', hidden=True),
		    task_summary.TaskSummaryColumn('cache_anim', hidden=True),
		    task_summary.TaskSummaryColumn('cfxsim', hidden=True),
		    task_summary.TaskSummaryColumn('slaprender', hidden=True),
		    task_summary.TaskSummaryColumn('vfx', hidden=True),
		    task_summary.TaskSummaryColumn('light', hidden=False),
		    task_summary.TaskSummaryColumn('preview', hidden=True),
		    task_summary.TaskSummaryColumn('render', hidden=True),
		    task_summary.TaskSummaryColumn('comp', hidden=False),

		    ('Task.code',              'Current Task\nName',              'str'      , False, {'hidden': True, 'columnGroup': 'Current Task'}),
		    ('Task.id',                'Current Task\nId',                'int'      , False, {'hidden': True, 'columnGroup': 'Current Task'}),
		    ('Task.usernames',         'Current Task\nUser',              'str'      , False, {'hidden': True, 'columnGroup': 'Current Task'}),
		    ('Task.bid_days',          'Current Task\nBid Days',          'float'    , False, {'hidden': True, 'columnGroup': 'Current Task'}),
		    ('Task.'+c.TASK_WORKED,    'Current Task\nWorked',            'float'    , False, {'hidden': True, 'columnGroup': 'Current Task'}),
		    ('Task.'+c.TASK_REMAIN,    'Current Task\nRemain',            'float'    , False, {'hidden': True, 'columnGroup': 'Current Task'}),
		    ('Task.status_changed',    'Current Task\nStatus Changed',    'datetime' , False, {'hidden': False, 'columnGroup': 'Current Task'}),
		    ('Task.status_changed_by', 'Current Task\nStatus Changed By', 'str'      , False, {'hidden': False, 'columnGroup': 'Current Task'}),


		    ('project_id',              'Project\nId',                    'int'      , True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('playlist_id',             'PlayList\nId',                   'int'      , True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('sequence_id',             'Sequence\nId',                   'int'      , True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('version_id',              'Version\nId',                    'int'      , True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('shot_id',                 'Shot\nId',                       'int'      , True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		    ('created_by_str',          'Added\nBy',                      'str'      , False, {}),
		    ('created_on',              'Added\nOn',                      'datetime' , False, {}),

		]
		return self._columns_config

	def getSettingsData(self):
		settings = {
		    'defaultColumnWidths': {
		        'Version.step': 35, 'comment': 304, 'task:layout': 60, 'Task.status_changed': 79, 'created_by_str': 61, 'task:anim': 60,
		        'Task.remain_total_days': 76, 'Version.tagstr': 80, 'Version.path_movie': 166, 'Version.length': 46, 'Version.source_out': 84,
		        'code': 37, 'Version.path_proxy': 195, 'Version.status': 49, 'task:light': 60, 'Version.path_base': 164, 'task:cache_anim': 60,
		        'sequence_id': 46, 'task:comp': 61, 'Task.code': 132, 'Task.status_changed_by': 87, 'Version.path_fullres': 206, 'shotname': 88,
		        'Task.status': 25, 'Task.id': 54, 'task:render': 60, 'created_on': 69, 'Version.source_in': 66, 'Version._metadata': 171,
		        'link_type': 51, 'version': 201, 'Version.path_root': 84, 'Task.worked_total_days': 75, 'task:block': 60, 'project_id': 38,
		        'thumbnail': 144, 'Version.newest': 102, 'Task.bid_days': 77
		    }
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
		return versionmeta.dataSetter_versionMetaData(x, xx, colConfigX, version)

	def insert_task_columns(self, insert_after):
		return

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