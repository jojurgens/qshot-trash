import json, pprint
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.formatters as frm
from qshot.entities.qclock.page.qclock_delegates import HoursDelegate
from qshot.gui.widgets import value_widgets
from qshot.apps.qclock.config import QCLOCK_DEV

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
def getFuckadoodle2(taskworks):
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
		self.setDisabled(not QCLOCK_DEV)
		for val in values:
			qth.makeAction(self, val['code'],
						   lambda x, v=val: self.emitSave(v))

	def emitSave(self, value):
		import qshot.entities.taskwork.page.taskwork_columns as piss
		piss.save_activity_fuck(self, value)


def save_activity_fuck(self, value):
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
			code = 'Change Activity on TaskWork %s' % e['id'],
		    column = 'taskgroup_id',
		    value = value.get('id'),
		    taskwork_id = e['id'],
		    user_id = e['user_id'],
		)
		tbrecord = TidsBiffen(**tb_args)
		tbrecord.add_to_session(commit=True)


class ColumnConfig(qgrid.columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		qclock = gridConfig.get('showingInQClock', False)
		self._columns_config = [
			# code           name    dtype       editable  hidden/config
			('thumbnail',    '',     'filmstrip',False,   {'width':32}),
			('id',           '',     'id',       False,   {'hidden': True}),
			task_columns.TaskProjectColumn(),
			task_columns.TaskStepColumn(gridConfig=gridConfig),
			#task_columns.TaskLinkColumn('link', ),
			('groupname','Group',    'str',      False,   {'columnGroup': 'Auditing', 'hidden': True}),
			('taskgroup_name','Activity',    'str',      False,   {


	            'listValues':         getFuckadoodle,
	            'cellContextMenu':    ActivityMenu,
	            'cellContextMenuArgs': {
	                'addNew': False,
	                'addNewLabel': 'Add new type...',
	                    'values':  getFuckadoodle2
	                    },



				}),
			('code',         '',     'str',      False,   {'wordwrap': True}),
			('name',         '',     'str',      False,   {'wordwrap': True, 'hidden': True}),
		    ('date',         '',     'date',     False,    {'dataSetter': self.date_dataSetter}),
		    ('year',         '',     'year',     False,    {'hidden': True}),
		    ('month',         '',     'year',    False,    {'hidden': True}),
		    ('week',         '',     'year',     False,    {}),
		    ('username',     '',     'str',      False,   qclock),
		    ('hours',        '',     'float',    True,    {'singleClick': True,
														   'cellDelegateClass': HoursDelegate}),
		    ('fm',           '',     'int',      False,   {'hidden': True}),
			('asset_type',   '',     'str',      False,   {'hidden': True}),
			('task_status',  '',     'str',      False,   {'hidden': True}),
		    ('status', 'Sync Status','str',      True,    qclock),
		    ('comment',      'Comment (optional)',
									 'str',      True,    {'singleClick': True}),
		    ('_metadata',    '',     'str',      False,   {'hidden': True,
														   'html': True,
														   'showCellTooltip': True, # broken?
														   'dataSetter': self.metadata_dataSetter}),
			('taskgroup_id',     '',     'int',      False,   {'columnGroup': 'Auditing', 'hidden': True}),
			('task_id',          '',     'int',      False,   {'columnGroup': 'Auditing', 'hidden': True}),
			('user_id',          '',     'int',      False,   {'columnGroup': 'Auditing', 'hidden': True}),
			('project_id',       '',     'int',      False,   {'columnGroup': 'Auditing', 'hidden': True}),
			('asset_id',         '',     'int',      False,   {'columnGroup': 'Auditing', 'hidden': True}),

		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'code': 150,
									'name': 150,
									'date': 89,
									'_thumbnail': 30,
									'hours': 57,
									'id': 50,
									'project_id': 52,
									'projectname': 35,
									'step': 71,
									'username': 50},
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