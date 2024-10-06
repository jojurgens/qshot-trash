from __future__ import division

import qshot
import qshot.config
from qshot import qgrid
from qshot import api, constants as c
import qshot.sql.helpers as sqh
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.config.tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
from qshot.gui.columns.status import StatusColumn
import qshot.gui.columns.entity_columns as entity_columns
import qshot.entities.task.page.task_menu as task_menu

class ColumnConfig(qgrid.columns.ColumnConfig2):
	entity_type = 'Task'
	def getColumnsData(self):
		gridConfig = self.gridConfig
		qclock = gridConfig.get('showingInQClock', False)
		sortColumn = 'defaultSortColumn' if qshot._QGRID_SORTING else 'SORT_FIELD'
		danger = qshot.LoggedInUser.data['login'] in qshot.config.LIVE_DANGEROUSLY

		columnConfig = [
			('hack',         '.',            'str',        False,   {'hidden':True, 'private':True}),
			(sortColumn,     '',             'int',        False,   {'hidden':True, 'private':True}),
			('thumbnail',    '',             'filmstrip',  False,   {}),
			('id',           '',             'id',         False,   {'columnGroup': 'Auditing', 'hidden': True}),
			('pj',           'Projectal uuid','str',       True,    {'columnGroup': 'Auditing', 'hidden': True}),
			TaskProjectColumn(),
			TaskStepColumn(gridConfig=gridConfig),
			TaskLinkColumn('link', ),
			('asset_type',   'Asset Type',   'str',        False,   {'hidden': True}),
			('asset_id',     '',             'int',        danger,  {'columnGroup':'Auditing', 'hidden': True}),
			('shot_id',      '',             'int',        danger,  {'columnGroup':'Auditing', 'hidden': True}),
			('_metadata',    'Data',         'str',        True,    {'columnGroup':'Auditing', 'hidden': True}),
			('sequence_id',  '',             'int',        danger,  {'columnGroup':'Auditing', 'hidden': True}),
			('project_id',   '',             'int',        danger,  {'columnGroup':'Auditing', 'hidden': True}),
			TaskCodeColumn('code', 'Name', gridConfig=gridConfig, textColor=(28, 197, 89), hidden=qclock),
			StatusColumn(cellContextMenu=task_menu.TaskStatusMenu),
			('usernames',    'Artist',       'str',        True,   {'cellContextMenu': task_menu.TaskUserMenu,
																	'showMenuOnDoubleClick': True,
																	'hidden': qclock}),
			('priority',     '',             'int',        True,   {'cellDelegateClass': entity_columns.PriorityDelegate,
																	'hidden': qclock}),
			('custom_task',  '',             'bool',       True,   {'hidden':True}),
			('start_date',  'Start Date',    'datetime',   True,   {'hidden': True, 'private': True,
																	'cellDelegateClass': icon_columns.IconTextDelegate,
																	'cellContextMenu': task_menu.TaskDateMenu
																   }),
			('due_date',    'Due Date',     'datetime',     True,  {'hidden': True, 'private': True,
																	'cellDelegateClass': icon_columns.IconTextDelegate,
																	'cellContextMenu': task_menu.TaskDateMenu
																   }),

			('bid_days',     'Bid',          'float',      True,   {'hidden': qclock, 'dataSetter': roundedFloatSetter}),
			('days_adjust',  'Adjust',       'float',      True,   {'hidden': True}),
			# Disabled until updated for QClock:

##			('worked1_days', 'Worked\n(Ttrptx)',  'float', True,   {'dataSetter': roundedFloatSetter, 'hidden': True, 'columnGroup': 'Hours debug'}),
##			('remain1_days', 'Remain\n(Ttrptx)',  'float', True,   {'dataSetter': roundedFloatSetter, 'hidden': True, 'columnGroup': 'Hours debug'}),
##
##			('worked2_days',  'Worked\n(Qore)',   'float', True,   {'dataSetter': roundedFloatSetter, 'hidden': True, 'columnGroup': 'Hours debug'}),
##			('remain2_days',  'Remain\n(Qore)',   'float', True,   {'dataSetter': roundedFloatSetter, 'hidden': True, 'columnGroup': 'Hours debug'}),

			(c.TASK_WORKED,   'Worked',           'float', True,   {'dataSetter': roundedFloatSetter}),
			(c.TASK_REMAIN,   'Remain',           'float', True,   {'dataSetter': roundedFloatSetter}),

			('status_changed_by', '',             'str',   False,  {'hidden':qclock}),
			('status_changed',    '',             'date',  False,  {'hidden':qclock, 'width':75}),
			('comment',           'Status Info',  'str',   False,  {'hidden':True}),

		]
		##('start_date', ...  {'cellDelegateClass': icon_columns.IconTextDelegate, 'cellContextMenu': task_menu.TaskDateMenu,
		return columnConfig

	def getSettingsData(self, *x):
		settings = {
			'no_grouping': ['code', 'thumbnail','id','hack',  'created_by_str',
							'created_at', 'updated_by_str', 'updated_at', 'sg'],
			'defaultColumnWidths':  {' ': 0,
									 'defaultSortColumn': 0,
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
									'projectname': 16,
									c.TASK_REMAIN: 49,
									'seq_asstype': 61,
									'sg': 71,
									'start_date': 111,
									'status': 27,
									'step': 74,
									'thumbnail': 39,
									'updated_at': 64,
									'updated_by_str': 75,
									'usernames': 65,
									c.TASK_WORKED: 36}}
		if self.gridConfig.get('showingInQClock', False):
			settings['defaultColumnWidths'].update({' ': 30,
													'bid_days': 31,
													'custom_task': 683,
													'link': 106,
													'projectname': 35,
													'status': 27,
													'step': 74,
													'thumbnail': 77,
													c.TASK_WORKED: 37})
		return settings


class TaskStepColumn(qgrid.columns.Column):
	_defaults = {
		'datatype': 'str',
		'name': 'step',
		'editable': qshot.DEBUGMODE,
		'hidden': False,
		'nicename': 'Step',
		'cellDelegateClass': icon_columns.IconTextDelegate,
	}
	_steps_by_entity_type = {}
	_steps = {}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		col = colConfigX.code
		step = rowDataX[colConfigX.code]
		if step not in self._steps:
			# This is a bit of a pain when dealing with steps with the
			# SAME name on different entity types
			self._getStep(rowDataX.get('link_type', rowDataX['entity_type']), step)
		return self._steps[step]

	def _getStep(self, entity_type, step):
		if entity_type not in self._steps_by_entity_type:
			steps = config_tasks.get_steps(entity_type)
			self._steps_by_entity_type[entity_type] = dict((st.code, st) for st in steps)
		steps = self._steps_by_entity_type[entity_type]

		if step not in steps:
			self._steps[step] = {
				'value': step,
				'display': step.capitalize() if step else '',
				'sort': 'zzzZZZzzz',
				'groupSort': 'zzzZZZzzz',
				'pixmap': None,
				'hello': '0fale1'
			}
		else:
			cnf = steps[step]
			self._steps[step] = {
				'value': cnf.code,
				'display': cnf.name,
				'sort': '%06d' % cnf.weight,
				#'groupSort': '%06d' % cnf.weight,
				'pixmap': cnf.icon.QPixmap,
				'hello': 'k93ued'
			}
		return self._steps[step]


class TaskCodeDelegate(icon_columns.IconTextDelegate):
	def paint(self, painter, option, index):
		super(TaskCodeDelegate, self).paint(painter, option, index) # PySide2 error?
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			# Only seen this with PySide2
			print('PySide2: TaskCodeDelegate called with grouping row')
			qshot._PY3_ERRORS.append('TaskCodeDelegate')
			return
		if cellDataX['note_icon']:
			painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
							   option.rect.y()+3,  cellDataX['note_icon'])


class TaskCodeColumn(TaskStepColumn):
	_defaults = {
		'editable': True,
		'cellDelegateClass': TaskCodeDelegate}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		taskcode = rowDataX['code']
		entcode = rowDataX['code'].split(':')[0].split('_')
		if ':' in entcode[-1]:
			entcode[-1] = entcode[-1]
		entcode = '_'.join(entcode[:-1])

		step = rowDataX['step']
		if step not in self._steps:
			stepconf = self._getStep(rowDataX['link_type'], step)
		else:
			stepconf = self._steps[step]

		entry = {
			'value':   taskcode,#.replace('_',' '),
			'display': taskcode,
			'sort':   '%s-%s' % (entcode, stepconf['sort']),
			'pixmap': stepconf['pixmap'],
			'note_icon': self._getNoteCountIcon(rowDataX),
			'hello':   '35e5d'}
		return entry

	def _getNoteCountIcon(self, rowDataX):
		if rowDataX['_note_count']:
			noteCount = sqh.json_decode(rowDataX['_note_count'], force_json=True)
			if noteCount.get('open'):
				if noteCount['open_todo']:
					return qicons.qshot.note_yellow_10.getQPixmap()
				else:
					return qicons.qshot.note_10.getQPixmap()

	def validateColumn(self, widget, rowData, value):
		import qshot.api.task as api_task
		task_entity = api_task.linked_entity(rowData)
		expected = '%s_%s' % (task_entity['code'], rowData['step'])
		if value != expected:
			question = ((
				"Are you sure that you want to rename this task to '%s'?\n"
				" The correct name would normally be '%s'"
				) % (value, expected))

			qmsg = QtGui.QMessageBox
			reply = qmsg.question(widget, 'Edit name', question,
								  qmsg.Ok | qmsg.Cancel, qmsg.Ok)
			if reply==qmsg.Cancel:
				return False, None, ''
		return True, value, ''


class TaskProjectColumn(qgrid.columns.Column):
	_projectIcons = {}
	_projectIcons_notScaled = {}
	_iconScale = 14
	_iconScaleBig = 18

	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': '  str',
			'name':        'projectname',
			'nicename':    'Project',
			'copyable':    True,
			'editable':    qshot.LoggedInUser.data['login'] in qshot.config.LIVE_DANGEROUSLY,
			'cellDelegateClass': icon_columns.IconTextDelegate_scaleIcon
		}
		super(TaskProjectColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, _, __, ___, rowDataX):
		projectname = rowDataX['project']['code']
		if projectname not in self._projectIcons:
			if projectname:
				icon = api.project.get_project_icon(rowDataX['project'])
			else:
				icon = None
				projectname = ''

			if icon:
				icon = icon.QPixmap
				self._projectIcons_notScaled[projectname] \
					= icon.scaled(self._iconScaleBig, self._iconScaleBig,
								  Qt.IgnoreAspectRatio,Qt.SmoothTransformation)

				self._projectIcons[projectname] \
					= icon.scaled(self._iconScale, self._iconScale,
								  Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
			else:
				self._projectIcons[projectname] = None
				self._projectIcons_notScaled[projectname] = None

		entry = {'value':   projectname,
				 'display': projectname.capitalize().replace('_',' '),
				 'group':   projectname,
				 'sort':    projectname,
				 'pixmap':  self._projectIcons[projectname],
				 'pixmap_big':  self._projectIcons_notScaled[projectname],
				 'hello':   'e0ejf0e'}
		return entry

class TaskLinkColumn(entity_columns.EntityTypeColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			#'copyable':    False,
			'cellDelegateClass': icon_columns.IconTextDelegate
		}
		super(TaskLinkColumn, self).__init__(*args, **kwargs)
		self._iconCache = {
			'Asset': qicons.shotgun.Asset.QPixmap,
			'Shot': qicons.shotgun.Shot.QPixmap,
			'Sequence': qicons.qshot.Sequence.QPixmap
		}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = rowDataX['code'].split('_')
		if ':' in code[-1]:
			code[-1] = code[-1]
		if rowDataX['link_type'] in ('Sequence', 'Shot') and 'cache' in rowDataX['step']:
			code = '_'.join(code[:2])
		else:
			code = '_'.join(code[:-1])

		if not code:
			entry = self._empty
		else:
			entry = {
				'value':   code,
				'display': code,
				'group':   code,
				'sort':    code.lower(),
				'pixmap':  self._iconCache.get(rowDataX['link_type']),
				'hello':   '34y5yg15er2y4'}
		return entry


class TaskNoteCountDelegate(qgrid.delegates.BaseDelegate):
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

				pos = (option.rect.x() + option.rect.width() // 2) - 6
				painter.drawPixmap(pos, option.rect.y()+3,  noteIcon)
		else:
			self.paintBackground(painter, option, index, colConfigX)


# merge this w ProjectStatus and shit
class TaskUserColumn(qgrid.columns.Column):
	_defaults = {
		'datatype': 'str',
		'code': 'usernames',
		'width': 69,
		'name': 'usernames',
		'nicename': 'Artist',
		'cellContextMenu': task_menu.TaskUserMenu,
		'showMenuOnDoubleClick': True
	}

def roundedFloatSetter(itemX, rowObjectX, colConfigX, rowDataX):
	col = colConfigX.code
	if col in rowDataX:
		value = rowDataX[col]
		value_display = '' if value in ('', None, 0) else '{:.2f}'.format(value)
		entry = {
			'value':   value,
			'display': value_display,
			'group':   value_display,
			'sort':    value or -666,
			'hello':   '233kdid'
		}
		return entry
	else:
		return {
			'value':   666,
			'display': '666',
			'hello':   'roundedFloatSetter'
		}