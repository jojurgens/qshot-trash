import json, pprint
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
import qshot.qgrid.formatters as frm
from qshot.gui.widgets import value_widgets
from qshot.entities.taskworkpivot.page import taskworkpivot_cell
from qshot.entities.taskworkpivot.page import taskworkpivot_columns_scratch
from qshot.qgrid2.delegates.delegates import FunkyFloatDelegate
from  qshot.qt.color import Color2
from qshot.entities.qclock.page import qclock_columns

import qshot.qt.qthelpers as qth
from qshot.qt import QtGui

import qshot.entities.project.page.project_columns as projcol

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		if gridConfig:
			hoursPage = gridConfig.get('yippeti-yappeti-boom-boom-boom') is None
		else:
			hoursPage = False

		self._columns_config = [
            # code                  name                    dtype     editable  config
             ('thumbnail',      '',  'filmstrip', False,  {'width':40}),
            task_columns.TaskProjectColumn(
				code='project.name', nicename='Project\nName',
				wordwrap=True, editable=False
			),

            ('project.code',        'Project\nCode',     'str',         False,  {'wordwrap': False,  'hidden': True}),
            ('project.department',  'Project\nDepartment','int',        False,  {'hidden': True,
                                                                                 'dataSetter': projcol.departmentDataSetter,
                                                                                 'showMenuOnDoubleClick': True,}),

			('project.brand',       'Project\nBrand',       'str',      False,  {'wordwrap': False,  'hidden': True}),

			projcol.ProjectTypeColumn(
				code='project.type', nicename='Project\nType', editable=False, hidden=True
			),
			projcol.ProjectStatusColumn(
				code='project.status', nicename='Project\nStatus', editable=False, hidden=True
			),

            {
				'code': 'code',
				'nicename': 'Activity',
				'datatype': 'str',
				'editable': False,
				'wordwrap': True,
				'listValues': taskworkpivot_cell.getFuckadoodle,
				'cellContextMenu': taskworkpivot_cell.ActivityMenu,
				'dataSetter': taskworkpivot_cell.activityDataSetter,
				'html': True,
				'cellContextMenuArgs': {
					'addNew': False,
					'addNewLabel': 'Add new type...',
					'values':  []
		        }
			},
			StatusColumn(code='task.status', nicename='Task\nStatus', columnGroup='Task'),
            task_columns.TaskStepColumn(gridConfig=gridConfig, hidden=True),

            ('username',           'User',                  'str',      False, {'hidden': hoursPage}),
            ('total',              'Total\nHours',          'str',      False, {'align': 'right',
																				'textColor': Color2('lightblue')}),
            #('status',             'Sync Status',           'str',      True,  {'hidden': True}),
            ('total_days',         'Total\nDays',           'str',      False, {'align': 'right',
																				'textColor': Color2('lightblue')}),
			'DAY_COLUMNS_GO_HERE',

            ('task.code',  'Task',   'str',      False,  {'columnGroup': 'Task', 'hidden': True}),
            ('task.id',    'Task',   'int',      False,  {'columnGroup': 'Task', 'hidden': True}),
##            ('task.status','Task',   'str',      False,  {'columnGroup': 'Task', 'hidden': True}),

            ('taskgroup.category',  'Activity\nCategory',   'str',      False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.label',     'Activity\nLabel',      'str',      False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.ended',     'Activity\nEnded',      'bool',     False,  {'wordwrap': True,  'hidden': True}),
            ('taskgroup.number',    'Nfi\nNumber',          'int',      False,  {'wordwrap': False, 'hidden': True}),
            ('taskgroup.category_number','Activity Category\nNumber',
			                                                'int',     False,   {'wordwrap': False, 'hidden': True}),

            ('id',                  'Activity\nid',         'int',      False,  {'columnGroup': 'Auditing', 'hidden': True}), # hacky use of old column names - taskgroup_id, not taskgroup.id
            ('user_id',             'User\nid',             'int',      False,  {'columnGroup': 'Auditing', 'hidden': True}), # hacky use of old column names - taskgroup_id, not taskgroup.id

		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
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
		idx = self._columns_config.index('DAY_COLUMNS_GO_HERE')
		self._columns_config.pop(idx)
		for i in range(1, 32):
			self._columns_config.insert(idx, DayColumn(str(i)))
##				'code': str(i),
##				'datatype': 'float',
##				'editable': True,
##				'align': 'right',
##				'singleClick': True,
##				'columnGroup': 'Dates',
##				'width': 34,
##				'dataSetter': taskworkpivot_cell.dayCellData,
##				'multiEdit': False
##			})
			idx += 1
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



import qshot.gui.columns.status as status_columns
import qshot.apps.qclock.config as clockconfig
import qshot.config.tasks as config_tasks

class DayColumn(qgrid.columns.Column):
	# ToDo: Merge overlapping functionality
	if 0:
		from qshot.entities.qclock.page.qclock_columns import DayColumn
		from qshot.entities.taskworkpivot.page.taskworkpivot_columns import DayColumn
		from qshot.entities.qclock.page.qclock_columns_scratch import dayColumn_dataSetter, toolTipSetter
		from qshot.entities.taskworkpivot.page.taskworkpivot_columns_scratch import dayColumn_dataSetter


	def __init__(self, code, **kwargs):
		super(DayColumn, self).__init__(
		    code = code,
			#nicename = code.capitalize(),
		    datatype = 'float',
		    editable = True,
			align = 'right',
			singleClick = True,
			columnGroup = 'Dates',
			width = 34,
			#dataSetter = taskworkpivot_cell.dayCellData,
		    #cellDelegateClass = DayDelegate,
		    multiEdit = False
		)

	def dataSetter(self, x, xx, colConfigX, rowDataX):
		return taskworkpivot_cell.dayCellData(x, xx, colConfigX, rowDataX)

	def toolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):
		return taskworkpivot_columns_scratch.toolTipSetter(item, colConfigX, rowDataX, cellDataX)



class StatusColumn(status_columns.StatusColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()
		self._statuses = {}
		super(StatusColumn, self).__init__(*args, **kwargs)

	def statusStepThingsDefaults(self):
		defaults = super(StatusColumn, self).statusStepThingsDefaults()
		defaults['cellContextMenu'] = StatusContextMenu
		return defaults

	def dataSetter(self, x, xx, col, rowData):
		linkType = rowData['task.link_type']
		if linkType in clockconfig.TASK_TYPES['qshot']:
			return super(StatusColumn, self).dataSetter(x, xx, col, rowData)
		else:
			return self._empty

	def statusStepThings(self, clockrow):
		key = (clockrow.entity_type, clockrow.qr_project_name)
		if key not in self._statuses:
			self._statuses[key] = config_tasks.get_statuses(*key)
		return self._statuses[key]

	def toolTipSetter2019(self, _, colConfigX, rowDataX, cellDataX):
		pass
		#if clockconfig.QCLOCK_DEV:
		#	return qclock_columns_scratch.toolTipSetter(
		#		self, _, colConfigX, rowDataX, cellDataX
		#	)

class StatusContextMenu(status_columns.StatusContextMenu):
	def statusStepThings(self):
		linkType = self.firstEntity['task.link_type']
		if linkType in clockconfig.TASK_TYPES['qshot']:
			return config_tasks.get_statuses(
			    'Task',
			    self.firstEntity['project.code']
			)
		return []

	def _emit(self, status_code):
		self._log.debug('Emit status: %s' % status_code)
		args = {
		    'taskworks': self.selectedEntities(),
		    'status': status_code
		}
		app = qshot.get_app(self)
		app.message_from_child(clockconfig.constants.SET_TASK_STATUS, args)