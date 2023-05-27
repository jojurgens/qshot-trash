import json, pprint
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.formatters as frm
from qshot.entities.qclock.page.qclock_delegates import HoursDelegate
from qshot.gui.widgets import value_widgets
from qshot.apps.qclock.config import QCLOCK_DEV
from qshot.entities.taskwork.page import taskwork_cell

def getFuckadoodle(x):
	x

TASKWORK_QUERY = """
SELECT IF (LENGTH(TaskGroup.category) > 0,
		TaskGroup.category,
		TaskGroupDefault.category_label
	) AS "taskgroup.category",
	IF (LENGTH(TaskGroup.label) > 0,
		TaskGroup.label,
		TaskGroupDefault.label
	) AS "taskgroup.label",
	TaskGroupDefault.category AS "tdef.category",
	TaskGroupDefault.number AS "tdef.number",
	TaskGroup.id            AS "taskgroup.id"

	FROM TaskGroup
		LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

	WHERE TaskGroup.retired = 0
	AND TaskGroup.project_id=%i
"""


import qshot.qt.qthelpers as qth
from qshot.qt import QtGui
class ActivityMenu(value_widgets.SimpleCellValueMenu):

	def __init__(self, parent, column, entities, values, **swallow):
		QtGui.QMenu.__init__(self, parent)
		self._column = column
		self._entities = entities
		self._addNewLabel = False
		if callable(values):
			values = values(entities)
		for val in values:
			qth.makeAction(self, val['code'],
						   lambda x, v=val: self.emitSave(v))

	def emitSave(self, value):
		args = {
			'colname': 'taskgroup_id',
			'ids': [e['id'] for e in self._entities],
			'value': value['id']
		}
		self.signal_command.emit('save_multiple', args)

		args2 = {
			'colname': 'taskgroup_name',
			'ids': [e['id'] for e in self._entities],
			'value': value['code']
		}
		self.signal_command.emit('save_multiple', args2)

		args3 = {
			'colname': 'status',
			'ids': [e['id'] for e in self._entities],
			'value': 'taskgroupfix'
		}
		self.signal_command.emit('save_multiple', args2)

		from qshot.sql.model import TidsBiffen
		for e in self._entities:
			tb_args = dict(
				code='Change Activity on TaskWork %s' % e['id'],
				column='taskgroup_id',
				value=value.get('id'),
				taskwork_id=e['id'],
				user_id=e['user_id'],
			)
			tbrecord = TidsBiffen(**tb_args)
			tbrecord.add_to_session(commit=True)

	@classmethod
	def getTaskGroups(cls, taskworks):
		project_id = taskworks[0]['project_id']
		query = TASKWORK_QUERY % project_id
		from qshot.sql.helpers import execute_query
		taskgroups = execute_query(query)
		entries = {}
		for tg in taskgroups:
			taskgroup_name = (
				'%s %s / %s (%s)'
				% (tg['tdef.category'].split(' ')[0],
				   tg['taskgroup.category'],
				   tg['taskgroup.label'],
				   tg['tdef.number']))
			taskgroup_name = taskgroup_name.replace('\n', ' ').replace('\r', ' ')[:254]
			if taskgroup_name not in entries:
				entries[taskgroup_name] = {
					'id': tg['taskgroup.id'],
					'code': taskgroup_name
				}
		entries2 = sorted(entries.values(), key=lambda e: e['code'])
		return entries2


class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		self._columns_config = [
            # code                  name                    dtype     editable  config
            ('thumbnail',           '',                     'filmstrip',False,  {'width':32}),
            ('id',                  '',                     'id',       False,  {'hidden': True}),
            task_columns.TaskProjectColumn(wordwrap=True),
            ('code',               'Activity',             'str',      False,  {'wordwrap': True,
		                                                                        'listValues': taskwork_cell.getFuckadoodle,
		                                                                        'cellContextMenu': taskwork_cell.ActivityMenu,
		                                                                        'dataSetter': taskwork_cell.activityCellData,
		                                                                        'html': True,
		                                                                        'cellContextMenuArgs': {
		                                                                            'addNew': False,
		                                                                            'addNewLabel': 'Add new type...',
		                                                                            'values':  []
		                                                                        }}),
            ('task',                'Seq/Asset',            'str',      False,  {'wordwrap': True,
		                                                                         'dataSetter': taskwork_cell.taskCellData,
		                                                                         'html': True
		                                                                         }),
            #('code',                '',                     'str',      False,  {'wordwrap': True}),
            #('name',                '',                     'str',      False,  {'wordwrap': True, 'hidden': True}),
            #('date',                '',                     'date',     False,  {'html': True,
		    #                                                                     'dataSetter': taskwork_cell.dateCellData}),
            #('year',                '',                     'year',     False,  {'hidden': True}),
            #('month',                '',                     'year',    False,  {'hidden': True}),
            #('week',                '',                     'year',     False,  {}),
            ('username',            '',                     'str',      False,  {}),
            #('hours',               '',                     'float',    True,   {'singleClick': True,
            #                                                                     'cellDelegateClass': HoursDelegate}),
            #('fm',                  '',                     'int',      False,  {'hidden': True}),
            task_columns.TaskStepColumn(gridConfig=gridConfig),
            #('asset.type',          '',                     'str',      False,  {'hidden': False, 'alwaysVisible': True}),
            #('task.status',         '',                     'str',      False,  {'hidden': False}),
            ('status',              'Sync Status',          'str',      True,   {'hidden': True}),
            #('_metadata',           '',                     'str',      False,  {'hidden': True,
            #                                                                     'html': True,
            #                                                                     'showCellTooltip': True, # broken?
            #                                                                     'dataSetter': self.metadata_dataSetter}),
            ( '1','', 'float',     False,  {}),
            ( '2','', 'float',     False,  {}),
            ( '3','', 'float',     False,  {}),
            ( '4','', 'float',     False,  {}),
            ( '5','', 'float',     False,  {}),
            ( '6','', 'float',     False,  {}),
            ( '7','', 'float',     False,  {}),
            ( '8','', 'float',     False,  {}),
            ( '9','', 'float',     False,  {}),
            ('10','', 'float',     False,  {}),
            ('11','', 'float',     False,  {}),
            ('12','', 'float',     False,  {}),
            ('13','', 'float',     False,  {}),
            ('14','', 'float',     False,  {}),
            ('15','', 'float',     False,  {}),
            ('16','', 'float',     False,  {}),
            ('17','', 'float',     False,  {}),
            ('18','', 'float',     False,  {}),
            ('19','', 'float',     False,  {}),
            ('20','', 'float',     False,  {}),
            ('21','', 'float',     False,  {}),
            ('22','', 'float',     False,  {}),
            ('23','', 'float',     False,  {}),
            ('24','', 'float',     False,  {}),
            ('25','', 'float',     False,  {}),
            ('26','', 'float',     False,  {}),
            ('27','', 'float',     False,  {}),
            ('28','', 'float',     False,  {}),
            ('29','', 'float',     False,  {}),
            ('30','', 'float',     False,  {}),
            ('31','', 'float',     False,  {}),


            ('taskgroup.category',  'Activity\nCategory',   'str',      False,  {'columnGroup': 'Activity', 'wordwrap': True,  'hidden': True}),
            ('taskgroup.label',     'Activity\nLabel',      'str',      False,  {'columnGroup': 'Activity', 'wordwrap': True,  'hidden': True}),
            #('taskgroup.code',      'Activity\nName',       'str',      False,  {'columnGroup': 'Activity', 'wordwrap': True,  'hidden': True}),
            ('taskgroup_id',        'Activity\nid',         'int',      False,  {'columnGroup': 'Activity', 'wordwrap': False, 'hidden': True}), # hacky use of old column names - taskgroup_id, not taskgroup.id
            ('taskgroup.ended',     'Activity\nEnded',      'bool',     False,  {'columnGroup': 'Activity', 'wordwrap': True,  'hidden': True}),
            ('taskgroup.number',    'Nfi\nNumber',          'int',      False,  {'columnGroup': 'Activity', 'wordwrap': False, 'hidden': True}),
            ('taskgroup.category_number','Category\nNumber', 'int',     False,  {'columnGroup': 'Activity', 'wordwrap': False, 'hidden': True}),

            ('asset.code',          'Asset\nName',          'str',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.id',            'Asset\nid',            'int',      False,  {'columnGroup': 'Asset', 'hidden': True}),
            ('asset.type',          'Asset\nType',          'str',      False,  {'columnGroup': 'Asset', 'hidden': False, 'alwaysVisible': True}),

            ('sequence.code',       'Sequence\nName',       'str',      False,  {'columnGroup': 'Sequence', 'hidden': True}),
            ('sequence.id',         'Sequence\nid',         'int',      False,  {'columnGroup': 'Sequence', 'hidden': True}),
            ('sequence.title',      'Sequence\nTitle',      'str',      False,  {'columnGroup': 'Sequence', 'hidden': True, 'wordwrap': True}),

            ('project.code',        'Project\nCode',        'str',      False,  {'columnGroup': 'Project', 'hidden': True}),
            ('project.id',          'Project\nid',          'int',      False,  {'columnGroup': 'Project', 'hidden': True}),
            ('project.name',        'Project\nName',        'str',      False,  {'columnGroup': 'Project', 'hidden': True}),
            ('project.type',        'Project\nType',        'str',      False,  {'columnGroup': 'Project', 'hidden': True}),
            ('project.brand',       'Project\nBrand',       'str',      False,  {'columnGroup': 'Project', 'hidden': True}),

            ('task.code',          'Task\nCode',            'str',      False,  {'columnGroup': 'Task', 'hidden': True}),
            ('task.id',            'Task\nid',              'int',      False,  {'columnGroup': 'Task', 'hidden': True}),
            ('task.status',        'Task\nStatus',          'str',      False,  {'columnGroup': 'Task', 'hidden': False, 'alwaysVisible': True}),
            ('task.usernames',     'Task\nUsers',           'str',      False,  {'columnGroup': 'Task', 'hidden': True}),
            ('comment',             '',                     'str',      True,   {'singleClick': False, 'alwaysVisible': True}),
        ]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'1': 35,
				'10': 35,
				'11': 35,
				'12': 35,
				'13': 36,
				'14': 35,
				'15': 35,
				'16': 35,
				'17': 35,
				'18': 35,
				'19': 35,
				'2': 35,
				'20': 35,
				'21': 35,
				'22': 35,
				'23': 35,
				'24': 35,
				'25': 35,
				'26': 35,
				'27': 35,
				'28': 35,
				'29': 35,
				'3': 35,
				'30': 35,
				'31': 35,
				'4': 35,
				'5': 35,
				'6': 35,
				'7': 35,
				'8': 35,
				'9': 35,
				'asset.code': 85,
				'code': 164,
				'comment': 105,
				'project.code': 112,
				'project.id': 53,
				'project.type': 85,
				'projectname': 141,
				'sequence.title': 146,
				'step': 71,
				'task': 131,
				'task.code': 121,
				'taskgroup.category': 114,
				'taskgroup.category_number': 59,
				'taskgroup.label': 99,
				'taskgroup.number': 56,
				'thumbnail': 35
				},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

	def date_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		cellData = frm.date_dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
		cellData['display'] = cellData['display'].replace(', 00:00', '')
		cellData['group'] = cellData['display'].split('\n')[0]
		return cellData

	def metadata_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		if rowDataX['_metadata']: # TaskWork._metadata
			meta = json.loads(rowDataX['_metadata'])  # TaskWork._metadata
			text = '<pre>%s</pre>' % pprint.pformat(meta) # TaskWork._metadata
			return {
			     'value': text,
			     'display': text
		}
		else:
			return qgrid.columns.EMPTY_CELL
