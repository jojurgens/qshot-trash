import json, pprint
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
import qshot.qgrid.formatters as frm
from qshot.gui.widgets import value_widgets
from qshot.entities.taskworkpivot.page import taskworkpivot_cell
from  qshot.qt.color import Color2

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

import qshot.entities.project.page.project_columns as projcol

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):

		self._columns_config = [
            # code                  name                    dtype     editable  config
            task_columns.TaskProjectColumn(code='project.name', nicename='Project\nName',
                                           wordwrap=True, editable=False),

            ('project.code',        'Project\nCode',     'str',         False,  {'wordwrap': False,  'hidden': True}),
            ('project.department',  'Project\nDepartment','int',        False,  {'hidden': True,
                                                                                 'dataSetter': projcol.departmentDataSetter,
                                                                                 'showMenuOnDoubleClick': True,}),

			('project.brand',       'Project\nBrand',       'str',      False,  {'wordwrap': False,  'hidden': True}),

			projcol.ProjectTypeColumn(code='project.type',
									  nicename='Project\nType',
									  editable=False, hidden=True),
			projcol.ProjectStatusColumn(code='project.status',
										nicename='Project\nStatus',
                                        editable=False, hidden=True),

            {
				'code': 'code',
				'name': 'Activity',
				'datatype': 'str',
				'editable': False,
				'wordwrap': True,
				'listValues': taskworkpivot_cell.getFuckadoodle,
				'cellContextMenu': taskworkpivot_cell.ActivityMenu,
				'dataSetter': taskworkpivot_cell.activityCellData,
				'html': True,
				'cellContextMenuArgs': {
					'addNew': False,
					'addNewLabel': 'Add new type...',
					'values':  []
		        }
			},
            ('username',           '',                      'str',      False,  {}),
            ('total',             'Total\nHours',                 'str',      False,  {'align': 'right',
																				 'textColor': Color2('lightblue')}),
            ('status',             'Sync Status',           'str',      True,   {'hidden': True}),
            ('total_days',             'Total\nDays',                 'str',      False,  {'align': 'right',
																				 'textColor': Color2('lightblue')}),
            ( '1',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '2',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '3',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '4',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '5',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '6',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '7',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '8',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ( '9',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('10',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('11',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('12',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('13',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('14',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('15',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('16',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('17',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('18',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('19',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('20',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('21',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('22',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('23',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('24',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('25',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('26',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('27',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('28',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('29',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('30',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),
            ('31',                 '',                      'str',      False,  {'align': 'right', 'columnGroup': 'Dates'}),


            ('taskgroup.category',  'Activity\nCategory',   'str',      False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.label',     'Activity\nLabel',      'str',      False,  {'wordwrap': True,  'hidden': True}),
            #('taskgroup.code',      'Activity\nName',       'str',      False, {'wordwrap': True,  'hidden': True}),
            ('taskgroup.ended',     'Activity\nEnded',      'bool',     False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.number',    'Nfi\nNumber',          'int',      False,  {'wordwrap': False, 'hidden': True}),
            ('taskgroup.category_number','Activity Category\nNumber', 'int',     False,  {'wordwrap': False, 'hidden': True}),
            ('id',                  'Activity\nid',         'int',      False,  {'columnGroup': 'Auditing', 'hidden': True}), # hacky use of old column names - taskgroup_id, not taskgroup.id
            ('user_id',             'User\nid',             'int',      False,  {'columnGroup': 'Auditing', 'hidden': True}), # hacky use of old column names - taskgroup_id, not taskgroup.id

            task_columns.TaskStepColumn(gridConfig=gridConfig),
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'1':  30,
				'2':  30,
				'3':  30,
				'4':  30,
				'5':  30,
				'6':  30,
				'7':  30,
				'8':  30,
				'9':  30,
				'10': 30,
				'11': 30,
				'12': 30,
				'13': 30,
				'14': 30,
				'15': 30,
				'16': 30,
				'17': 30,
				'18': 30,
				'19': 30,
				'20': 30,
				'21': 30,
				'22': 30,
				'23': 30,
				'24': 30,
				'25': 30,
				'26': 30,
				'27': 30,
				'28': 30,
				'29': 30,
				'30': 30,
				'31': 30,

				'code': 164,
				'comment': 105,
				'project.code': 100,
				'project.brand': 86,
				'project.department': 73,
				'project.name': 126,
				'project.status': 69,
				'project.type': 117,

				'sequence.title': 146,
				'step': 71,
				'taskgroup.category': 114,
				'taskgroup.category_number': 59,
				'taskgroup.label': 99,
				'taskgroup.number': 56,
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
