import sys
import qshot
from qshot import qgrid
import qshot.config.tasks as config_tasks
import qshot.gui.columns.current_step as current_step
import qshot.gui.columns.entity_columns as entity_columns
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.columns.status
import qshot.gui.widgets.tagEditor as tagEditor


class ColumnConfig(qgrid.columns.ColumnConfig2):
	_insert_tasks_after_column = 'location'
	_insertCustomColumnsAfter = 'tagstr'

	def getColumnsData(self):
		projectname, gridConfig = self.project['code'], self.gridConfig
		EDIT = qshot.DEBUGMODE # enables editing on some columns
		toolTips = {
		    'location': (
		        'Summary of all set assets assigned to shots in sequence.'
		        ' Not editable - you must assign assets to the shots'
			),
			'char_names': (
				'Summary of all character assets assigned to shots in sequence.'
				' Not editable - you must assign assets to the shots.'
				)
			}
		columns = [
			('hack',            '.',             'str',       False, {'width': 15, 'hidden': True, 'private': True}),
			('thumbnail',       '',              'filmstrip', False, {'hidden': False}),
			('id',              '',              'id',        False, {'hidden': True}),
			('pj',              'Projectal uuid', 'str',      True,  {'hidden': True, 'columnGroup': 'Auditing'}),

			qshot.gui.columns.status.StatusColumn(width=20, gridConfig=gridConfig),
			('code',            'Name',          'str',       True,  {'wordwrap': False}),
			('title',           '',              'str',       True,  {}),

			current_step.CurrentStepColumn(width=100, gridConfig=gridConfig),
			('production_order','Priority',      'int',       True,  {'cellDelegateClass': entity_columns.PriorityDelegate}),
			('sequence_type',   'Type',          'str',       True,  {}),

			tagEditor.TagColumn1(),
			('cut_duration',    'Frames',        'int',       EDIT,  {}),
			('seconds',         '',              'int',       EDIT,  {'dataSetter': self.dataSetter_seconds}),
			('audio',           '',              'str',       True,  {'wordwrap': True, 'hidden': True}),
			('shot_count',      '',              'int',       EDIT,  {}),

			entity_columns.NoteCountColumn('_note_count'),
			('location',        'Sets',          'str',       True,  {'wordwrap': True, 'headerToolTip': toolTips['location']}),
			('time_of_day',     '',              'str',       True,  {}),
			('char_names',      'Chars',         'str',       False, {'headerToolTip': toolTips['char_names']}),
		    ('screenplay',     'CFX Settings',  'str', True,  {'hidden': True,
															   'private': projectname!='fullgass',
		                                                       'wordwrap':  True,
		                                                       'multiEdit': False}),
			('description',     '',              'str',       True,  {'wordwrap': True, 'lineBreaks': True, 'showCellTooltip': True})
		]
		return columns

	def getSettingsData(self):
		settings = {
		    'defaultColumnWidths': {
				' ': 0,
				'char_names': 228,
				'code': 68,
				'cut_duration': 48,
				'description': 222,
				'hack': 0,
				'id': 31,
				'location': 123,
				'seconds': 36,
				'shot_count': 49,
				'status': 30,
				'task:cleanup': 27,
				'task:comp': 27,
				'task:shoot': 27,
				'task:vfx': 27,
				'thumbnail': 50,
				'time_of_day': 75,
				'title': 173
			}
		}
		return settings

	def insert_task_columns(self, insert_after): # move to super- same as shotcols
		steps = config_tasks.get_steps('Sequence', self.project['code'])
		#i = len(_columns_config)
		# insert after, INDCEX
		# find index of column after which we'll insert the task columns
		i = [i for i,x in enumerate(self._columns_config) \
		    if isinstance(x, (list, tuple)) and x[0]=='location'][0]

		for y, step in enumerate(steps):
			headerIcon = config_tasks.get_step_icon(step)
			#if headerIcon:
			#	headerIcon = headerIcon.getQPixmap()
			task_column = task_summary.TaskSummaryColumn(
				step,
				hidden = step in ['Setup', 'Editorial', 'Render', 'Vfx', 'Comp'],
				#headerIcon = headerIcon.QPixmap,
				width = 66,
				headerToolTip = (
					'Task statuses on sequences are automatically calculated based'
					' on the combined task values on all shots in the sequence.'
					' Do not edit statuses here'
				),
				editable = False
			)
			self._columns_config.insert(i+y, task_column)

	def dataSetter_seconds(self, x, xx, colConfig, rowData):
		# the seconds column is kind'a redundant, since we can just calculate based on cut_duration
		# And it's varchar in database or some bizarre reason...
		seconds = rowData['seconds']
		seconds = int(float(seconds)) if seconds else 0
		return {
		    'value': seconds,
		    'display': str(seconds)
		}