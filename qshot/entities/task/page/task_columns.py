import sys
edit = True
import qshot.config_tasks as config_tasks
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.entities.prettydate as prdate
import qshot.entities.task.page.task_cell as task_cell
import qshot.entities.task.page.task_menu as task_menu
import qshot.entities.task.page.task_summary as task_summary
from qshot.gui.datatypes.thumbnail import ThumbnailColumn, FilmStripCell
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.datatypes.thumbnail
from qshot.entities.version.page.version_cell import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.configg.gui as QCONFIG2
import qshot.icons2 as qicons
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.delegates as qgrid_delegates


TIP = """<hr><b>Default Days:</b>
The default estimate of how long each step on each sequence
should take. This is calculated automatically by Qshot based
on various mathematical rules.

<b>Worked Days:</b>
The number of days that has been spent on a task step on <i>all</i>
 shots in a sequence. These numbers are extracted from Tripletex,
and so may not be available on older tasks.

<b>Remaining Days:</b>
The number of days that remain on a task step on <i>all</i> shots in a
sequence. This is calculated by subtracting the number of <i>Worked</i>
days from the <i>Default</i> Days.
"""

##<b>Estimated Days:</b>
##The actual amount of time a sequence step has been given by the
##scheduling monkey (usually done in Microsoft Project). This will
##decrease as less and less time remains. The number is updated
##irregularly, so the column is hidden by default.

class ColumnConfig(qgrid_columns.ColumnConfig2):

	def getColumnsData(self):
		gridConfig = self.gridConfig
		isSubTab = self.gridConfig['config_page'].is_subtab

		columnConfig = [
			('hack',          '.',         'str',      False,  {'hidden':True, 'private':True}),
		    ('SORT_FIELD',   '',          'int',      False,   {'hidden':True, 'private':True}),
			TaskThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',       False,   {'hidden': True}),
		    ('projectname',   'Project',   'str',      False  , {'hidden': isSubTab, 'private': isSubTab}),

		    icon_columns.TaskLinkColumn(),

		    ('asset_type',   'Asset Type',   'str',      False  , {'hidden': True}),

			('asset_id',            '',          'id',       False,   {'hidden': True}),
			('shot_id',            '',          'id',       False,   {'hidden': True}),
			#('sequence_id',            '',          'id',       False,   {'hidden': True}),

		    ('seq_asstype',    'Sequence',          'str',        False,
		            {'cellClass':task_cell.TaskLinkSeqAssTypeCell, 'hidden':True}),

		    TaskStepColumn(gridConfig=gridConfig),
		    TaskCodeColumn(gridConfig=gridConfig),
		    TaskNoteCountColumn(gridConfig=gridConfig),
		    #TaskStatusColumn(gridConfig=gridConfig),
		    ('status',   'Status',   'str',      True  , {}),
		    TaskUserColumn(gridConfig=gridConfig),

		    ('priority',     '',                'int',     True  , {}),
		    ('custom_task',  '',                'bool',    True  , {'hidden':True}),

		    ('bid_days',     'Bid Days',        'float',   True  , {'headerTooltip': TIP}),
		    ('bid_days2',    'Bid2',            'float',   True  , {'hidden':True,
		                                                            'headerTooltip': 'The Bid Days value for each individual shot'}),
		    ('days_adjust',  'Days Adjust',     'float',   True  , {'headerTooltip': TIP}),
		    ('days_adjust2',  'Days Adjust 2',  'float',   True  , {'hidden':True,
		                                                            'headerTooltip': 'The Days Adjust value for each individual shot'}),

##		    ('duration',   'Estimated Days',   'float',      True,
##		     {'cellContextMenu': task_menu.TaskDateMenu,
##		      'showMenuOnDoubleClick': False,
##		      'hidden': True,
##		      'tooltip': TIP}),

##		    ('duration_str',   'Assigned Time',   'str',      False,
##		     {'cellContextMenu': task_menu.TaskDateMenu,
##		      'showMenuOnDoubleClick': True,
##		      'align': 'right'}),

		    #('progress',   '',   'int',      True  , {}),
		    ('worked',      'Worked Days',     'float',   True  , {'headerTooltip': TIP}),
		    ('worked2',     'Worked 2',        'float',   True  , {'hidden':True,
		                                                           'headerTooltip': 'The Worked value for each individual shot'}),
		    ('remaining',   'Remaining Days',  'float',   True  , {'headerTooltip': TIP}),
		    ('remaining2',  'Remaining 2',     'float',   True  , {'hidden':True,
		                                                           'headerTooltip': 'The Remaining value for each individual shot'}),

		    ('status_changed_by', '',   'str',       False  , {'hidden':False}),
		    ('status_changed',   '',    'date',      False  , {'hidden':False, 'width':75}),

			('start_date',    '',       'datetime',        False,
		            {'wordwrap': True,
		             'hidden': True,
		             'cellDelegateClass': qgrid_entities.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True,
		             }),

			('due_date',      'Deadline',          'datetime', False,
		            {'wordwrap': True,
		             'cellDelegateClass': qgrid_entities.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True}),
		]
		return columnConfig

	def getSettingsData(self, *x):
		settings = {
		    'no_grouping': ['code', 'thumbnail','id','hack',  'created_by_str',
		                    'created_at', 'updated_by_str', 'updated_at', 'sg'],
		    'defaultColumnWidths': {' ': 0,
		                            'SORT_FIELD': 0,
		                            'bid_days': 31,
		                            'code': 163,
		                            'created_at': 65,
		                            'created_by_str': 52,
		                            'due_date': 74,
		                            'hack': 0,
		                            'id': 38,
		                            'priority': 29,
		                            'link': 116,
		                            'note_count': 20,
		                            'projectname': 48,
		                            'remaining': 49,
		                            'seq_asstype': 61,
		                            'sg': 71,
		                            'start_date': 111,
		                            'status': 27,
		                            'step': 74,
		                            'thumbnail': 39,
		                            'updated_at': 64,
		                            'updated_by_str': 75,
		                            'usernames': 65,
		                            'worked': 36}}
		return settings




class TaskCodeColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'name': 'code',
        'editable': True,
	    'hidden': True,
        'nicename': 'Name',
        'cellClass': task_cell.TaskCodeCell,
	    #'cellDelegateClass': task_cell.TaskCodeDelegate,
	    'html': True,
	    'wordwrap': True,
        'cellContextMenu': None
    }

class TaskNoteCountDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		self._icon_grey   = qicons.qshot.note_10.getQPixmap()
		self._icon_yellow = qicons.qshot.note_yellow_10.getQPixmap()
		super(TaskNoteCountDelegate, self).__init__(*args, **kwargs)

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			self.paintGroupRow(painter, option, index)
			return None

		note_count = rowDataX.get('note_count')
		if note_count:
			if note_count['open']:
				if note_count['open_todo']:
					noteIcon = self._icon_grey
				else:
					noteIcon = self._icon_yellow

				pos = (option.rect.x() + option.rect.width() / 2) - 6
				painter.drawPixmap(pos, option.rect.y()+3,  noteIcon)
		else:
			self.paintBackground(painter, option, index, colConfigX)


class TaskNoteCountColumn(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):

		self._defaults = {
			'datatype': 'str',
			'code': 'note_count',
			'name': 'Notesx',
			'editable': False,
			'hidden': False,
			'nicename': 'Notes',
			'cellDelegateClass': TaskNoteCountDelegate,
			'html': True,
			'wordwrap': True,
			'cellContextMenu': None
		}
		super(TaskNoteCountColumn, self).__init__(*args, **kwargs)


class TaskThumbnailColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'filmstrip',
        'name': 'thumbnail',
        'code': 'thumbnail',
        'editable': False,
        'nicename': 'Thumbnail',
        'cellClass': FilmStripCell,
        'cellContextMenu': None,
        'showMenuOnDoubleClick': False
    }

# merge this w ProjectStatus and shit
class TaskStepColumn(qgrid_columns.Column):
	_statuses = config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StepCell3,
        'cellDelegateClass': qgrid_entities.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step',
	    'editable': True
    }
	def __init__(self, *args, **kwargs):
		super(TaskStepColumn, self).__init__(*args, **kwargs)


class TaskStepColumn3(qgrid_columns.Column):
	'''only used by TaskStatus. Doing refactory to replace steps1 w steps3'''
	_statuses = config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StepCell3,
        'cellDelegateClass': qgrid_entities.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step',
    }

##	def __init__(self, *args, **kwargs):
##		super(TaskStepColumn, self).__init__(*args, **kwargs)


# merge this w ProjectStatus and shit
class TaskStatusColumn(qgrid_columns.Column):
	_statuses = config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'status',
        'width': 69,
        'name': 'status',
        'nicename': 'Status',
        'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StatusCell,
        'cellDelegateClass': qgrid_entities.IconTextDelegate,
        'cellContextMenu': task_menu.TaskStatusMenu,
        'showMenuOnDoubleClick': True
        #'cellContextMenu': TaskStatusMenu
    }
##	def __init__(self, *args, **kwargs):
##		super(TaskStatusColumn,  self).__init__(*args, **kwargs)
##		#if self.editable is False:
##		self.cellContextMenu =  None


# merge this w ProjectStatus and shit
class TaskUserColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'code': 'usernames',
        'width': 69,
        'name': 'usernames',
        'nicename': 'Artist',
        #'listValues': [st.name for st in _statuses],
        #'cellClass': StatusCell,
        #'cellDelegateClass': IconTextDelegate,
        'cellContextMenu': task_menu.TaskUserMenu,
        'showMenuOnDoubleClick': True
        #'cellContextMenu': TaskStatusMenu
    }