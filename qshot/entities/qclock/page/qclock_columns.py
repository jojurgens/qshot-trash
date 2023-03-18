import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import qgrid
from qshot.entities.qclock.page.qclock_delegates import DayDelegate, IconDelegate
from qshot.entities.task.page.task_columns import TaskStepColumn
import qshot.gui.columns.status


if qshot.TYPE_CHECKING:
	from qclock.api.mega_shitball_query import TaskWorkEntry


_QCLOCK_3_QSHOT_TASK_TITLE = u"""
<b>
    <font color={headingColor}>
        {qr_task[code]}
    </font>
</b><br>
<font color={textColor}>
    {prname}
</font><br>
"""


_QCLOCK_3_QORE_TITLE = u"""
<b>
    <font color={headingColor}>
        {qr_taskgroup_label}
    </font>
</b><br>
<font color={textColor}>
    {prname}
</font><br>
"""
trw = 'qr_' if qshot._QCLOCK_VERSION==3 else ''

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		debug = {'columnGroup': 'Debug', 'hidden': 'dev' not in __file__}
		if qshot._QCLOCK_VERSION==3:
			self._columns_config = [
				IconColumn('qr_icon'),
				TaskStepColumn('qr_step', gridConfig=gridConfig),

				('title', 'Project/Activity',  'str', True,
				 {'html': True, 'dataSetter': self.titleDataSetter_qclock3, 'wordwrap': True}),
				StatusColumn('qr_status', gridConfig=gridConfig),


				DayColumn('mon', columnGroup='Days'),
				DayColumn('tue', columnGroup='Days'),
				DayColumn('wed', columnGroup='Days'),
				DayColumn('thu', columnGroup='Days'),
				DayColumn('fri', columnGroup='Days'),
				DayColumn('sat', columnGroup='Days'),
				DayColumn('sun', columnGroup='Days'),
				('total',              'Total',                'funkyfloat', False,  {'dataSetter': self._sumRow,
																					  'cellDelegateClass': DayDelegate}),
				#('empty_spacer_hack',  ' ',                    'float', True,   {'dataSetter': self._emptySpacerHack}),

				('id',                 '',                     'id',    False,  {'hidden': True}),
				('source',             ' ',                    'str',   False,  {'hidden': True}),
				('tw_project_name',    'Project',              'str',   False,  {'hidden': False}),
				('tw_taskgroup_category', 'Task\nCategory',    'str',  False,   {'hidden': True}),
				('tw_taskgroup_label',    'Task\nGroup',       'str',  False,   {'hidden': True}),


				('qr_taskwork_ids',    '',                    'int',   False,  debug),
				('qr_code',               'Code',                'str',   False,  debug),
				('qr_data_type',       'Type',                'str',   False,  {'columnGroup': 'Auditing', 'hidden': True}),

			]
			for boogie in ('asset', 'project', 'sequence', 'task', 'taskgroup', 'user'):
				self._columns_config.append(('qr_'+boogie,
											 boogie.capitalize() + '\nData',
											 'str',
											 False,
											 {'columnGroup': 'Debug',
											  'hidden': True,
											  'dataSetter': self._activityDataSetter,
											  'showCellTooltip': True}))

		else:
			self._columns_config = [
				IconColumn('icon'),
				('id',                 '',                     'id',    False,  {'hidden': True}),
				('source',             ' ',                    'str',   False,  {'hidden': True}),
				('projectname',        '',                     'str',   False,   {'hidden': False}),
				('activity_label', 'activity\nlabel',       'str',  False,  {}),

				('title',              'Project/Activity',     'str',   True,
				 {'html': True, 'dataSetter': self.titleDataSetter_qclock2, 'wordwrap': True}),

				DayColumn('mon', columnGroup='Days'),
				DayColumn('tue', columnGroup='Days'),
				DayColumn('wed', columnGroup='Days'),
				DayColumn('thu', columnGroup='Days'),
				DayColumn('fri', columnGroup='Days'),
				DayColumn('sat', columnGroup='Days'),
				DayColumn('sun', columnGroup='Days'),
				('total',              'Total',                'funkyfloat', False,  {'dataSetter': self._sumRow,
																					  'cellDelegateClass': DayDelegate}),
				('empty_spacer_hack',  ' ',                    'float', True,   {'dataSetter': self._emptySpacerHack}),

				('activity_name'     , 'Activity\nName',        'str',   False, {'wordwrap': True, 'html': True}),
				('activity_number'   , 'Activity\nNumber',      'int',   False, {}),
				('activity_type'     , 'Activity\nType',        'int',   False, {}),
				('hours'             , '',                     'float', False,  {}),
				('username',           'User',                 'str',   False,  {}),
				#('qa_hours_id',         '',                    'int',   False,  debug),
				('qs_taskwork_ids',    '',                    'int',   False,  debug),
				('task_id',             '',                    'int',   False,  debug),
				('ACTIVITY',         'Activity Data',          'str',   False,  {'columnGroup': 'Debug',
																				 'hidden': True,
																				 'dataSetter': self._activityDataSetter,
																				 'showCellTooltip': True}),
				('project_id',         'Prj Id',               'int',   False,  {'columnGroup': 'Auditing', 'hidden': True}),
			]

		for col in self._columns_config:
			if (isinstance(col, tuple)
			    and col[0] not in ('shittyRowHeightHack', 'title', 'total',
			                       'mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')):
				col[-1]['hidden'] = True

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'code': 137,
				'fm_activity_id': 60,
				'fm_category_label': 51,
				'hrs_activity_label': 67,
				'hrs_activity_name': 67,
				'title': 188},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()

	def _emptySpacerHack(self, x, xx, colConfigX, rowDataX):
		return {'value': '', 'display': ''}

	def _sumRow(self, x, xx, colConfigX, rowDataX):
		if qshot._QCLOCK_VERSION==3:
			total = sum([day.tw_hours for day in rowDataX.qr_days.values()])
		else:
			total = sum([(day.get('hours') or 0)
						 for day in rowDataX['days'].values()])
		return {
		    'value': total,
		    'display': _formatFloat(total, '0')
		}

	if qshot._QCLOCK_VERSION==3:
		def titleDataSetter_qclock3(self, x, xx, xxx, data):
			if data.qr_task['link_type'] == 'Qore':
				html_tpl = _QCLOCK_3_QORE_TITLE#\
			else:
				html_tpl = _QCLOCK_3_QSHOT_TASK_TITLE

			html = html_tpl.format(
				prname          = data.qr_project_name,
				taskgroup_label = data.qr_taskgroup_label,
				headingColor    = 'lightblue' if qshot._GUI_STYLE=='dark' else 'blue',
				textColor       = 'lightgrey' if qshot._GUI_STYLE=='dark' else 'grey',
				**data
			)
			return {
				'value': data.qr_taskgroup_label,
				'display': html,
				'sort': data.qr_code,
				'group': data.qr_project_name
			}
	else:
		def titleDataSetter_qclock2(self, x, xx, xxx, data):
			prname = (
				data['qshot_project'].get('name')
				or data['fm_project'].get('name')
			)

			html = (u'<b><font color={headingColor}>{activity_label}</font></b><br>'
					u'<font color={textColor}>{prname}</font><br>'
					.format(prname=prname,
							headingColor = 'lightblue' if qshot._GUI_STYLE=='dark' else 'blue',
							textColor = 'lightgrey' if qshot._GUI_STYLE=='dark' else 'grey',
							**data))
			return {
				'value': data['activity_label'],
				'display': html,
				'group': prname
			}


	def _activityDataSetter(self, x, xx, colConfigX, rowDataX):
		if qshot._QCLOCK_VERSION==3:
			import pprint
			text = pprint.pformat(rowDataX[colConfigX.code])
			text = text.replace(" u'",  " '")
		else:
			text = pprint.pformat(rowDataX['activity'])
		return {
		    'value': text,
		    'display': text
		}


class DayColumn(qgrid.columns.Column):
	def __init__(self, code, **kwargs):
		super(DayColumn, self).__init__(
			code, code.capitalize(),
			datatype = 'float',
			editable = True,
			cellDelegateClass = DayDelegate,
			singleClick = True,
			**kwargs)

	def dataSetter(self, x, xx, colConfigX, rowDataX):
		suffix = ''
		if qshot.DEBUGMODE and qshot._QCLOCK_VERSION==2:
			if not rowDataX['activity']:
				suffix = '!'
			elif rowDataX['activity']['ended_task']:
				suffix = '*'

			day = rowDataX['days'].get(colConfigX.code) # type: TaskWorkEntry
		else:
			day = rowDataX.qr_days.get(colConfigX.code) # type: TaskWorkEntry

		if not day:
			return {'value': 0, 'display': 'nd' if qshot.DEBUGMODE else ''+suffix}

		if day.get('placeholder'):
			display = ''#.' if qshot.DEBUGMODE else ''
			return {
			    'value': 0,
			    'display': display+suffix
			}
		if qshot._QCLOCK_VERSION==3:
			return {
				'value': day.tw_hours,
				'display': _formatFloat(day.tw_hours) + suffix
			}
		else:
			return {
				'value': day['hours'],
				'display': _formatFloat(day['hours']) + suffix
			}

	if qshot._QCLOCK_VERSION==3:
		def toolTipSetter2019_qclock3(self, item, colConfigX, rowDataX, cellDataX):
			day = rowDataX.qr_days.get(colConfigX.code) # type: TaskWorkEntry
			commentstr = id = daystr = 'na'
			if day:
				if day.get('placeholder'):
					daystr = '<font color=red><b>placeholder</font></b>'
					commentstr = ''
				else:
					prefix = 'tw_' if qshot._QCLOCK_VERSION==3 else ''
					daystr = day[prefix+'date'].strftime('%A, %B %d')
					commentstr = ('<br><i>%s</i><br>'
								  % (day[prefix + 'comment']
									 if rowDataX.get(prefix + 'comment') else ''))

			html = (u'<b>{qr_taskgroup_category} - {qr_taskgroup_label}</b><br>'
					u'{qr_project_name}<br>'
					u'{day}'
					u'{commentstr}'
					.format(day=daystr, commentstr=commentstr, **rowDataX))
			import pprint
			if day.get('placeholder'):
				html += '<pre>%s</pre>' % pprint.pformat(day)
			else:
				html += (
					u'<b>TaskWork:</b> {tw_name} ({tw_id})'
					u'<br><b>Task:</b> {tw_task[code]} ({tw_task[id]})'
					u'<br><b>TaskGroup:</b> {tw_taskgroup[label]} ({tw_taskgroup[id]})'
					u'<font color=grey> #k237s</font>'
				).format(**day)
			return html

	else:

		def toolTipSetter2019_qclock2(self, item, colConfigX, rowDataX, cellDataX):
			day = rowDataX['days'].get(colConfigX.code) # type: TaskWorkEntry
			commentstr = id = daystr = 'na'
			if day:
				if day.get('placeholder'):
					daystr = '<font color=red><b>placeholder</font></b>'
					commentstr = ''
				else:
					prefix = 'tw_' if qshot._QCLOCK_VERSION==3 else ''
					daystr = day[prefix+'date'].strftime('%A, %B %d')
					commentstr = ('<br><i>%s</i><br>'
								  % (day[prefix + 'comment']
									 if rowDataX.get(prefix + 'comment') else ''))
				html = (u'<b>{activity_label}</b><br>'
						u'{projectname}<br>'
						u'{day}'
						u'{commentstr}'
						.format(day=daystr, id=id, commentstr=commentstr,
								activity_label = rowDataX['activity_label'],
								projectname    = (rowDataX['qshot_project'].get('code')
												  or rowDataX['fm_project'].get('name'))
								))
			return html


class IconColumn(qgrid.columns.Column):
	_pixmaps = {}
	iconSize  = 20

	def __init__(self, *args, **kwargs):
		self._defaults = {
			'nicename':    'basj',
		    'width': 30,
			'cellDelegateClass': IconDelegate, #icon_columns.IconTextDelegate_scaleIcon
		}
		super(IconColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, x, xx, colConfigX, rowDataX):
		icon = rowDataX[colConfigX.code]
		if icon:
			if icon not in self._pixmaps:
				pixmap = icon.QPixmap.scaled(self.iconSize , self.iconSize ,
					                         Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
				self._pixmaps[icon] = pixmap
			else:
				pixmap = self._pixmaps[icon]
		else:
			pixmap = None

		entry = {
		    'value':   '',
		    'display':  '',
			'sort': rowDataX[trw+'code'],
		    'pixmap':  pixmap,
		    'hello':   '1s2qs2eed'
		}
		return entry

def _formatFloat(value, zero=''):
	if not value:
		return zero
	else:
		decimal = str(value).split('.')[1]
		if len(decimal)==1 and decimal=='0':
			valuestr = str(int(value))
		else:
			valuestr = str(value)
	return valuestr

import qshot.gui.columns.status as status_columns
class StatusColumn(status_columns.StatusColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()
		self._statuses = {}
		super(StatusColumn, self).__init__(*args, **kwargs)

	def statusStepThingsDefaults(self):
		defaults = super(StatusColumn, self).statusStepThingsDefaults()
		defaults['cellContextMenu'] = StatusContextMenu
		return defaults

	def dataSetter(self, x, xx, col, row):
		dataType = row[trw+'data_type'].split(' ')[0]
		if dataType in clockconfig.TASK_TYPES['qshot']:
			return super(StatusColumn, self).dataSetter(x, xx, col, row)
		else:
			return self._empty

	def statusStepThings(self, rowObjectX):
		key = (rowObjectX['entity_type'], rowObjectX[trw+'project_name'])
		if key not in self._statuses:
			self._statuses[key] = config_tasks.get_statuses(*key)
		return self._statuses[key]

import qshot.config.tasks as config_tasks
import qshot.apps.qclock.config as clockconfig

class StatusContextMenu(status_columns.StatusContextMenu):
	def statusStepThings(self):
		dataType = self.firstEntity[trw+'data_type'].split(' ')[0]
		if dataType in clockconfig.TASK_TYPES['qshot']:
			return config_tasks.get_statuses(
				'Task',
				self.firstEntity[trw+'project_name']
			)
		else:
			#config_tasks.get_statuses('Qore', '')
			return []

	def _emit(self, status_code):
		self._log.debug('Emit status: %s' % status_code)
		args = {
			'taskworks': self.selectedEntities(),
			'status': status_code
		}
		app = qshot.get_app(self)
		app.message_from_child(clockconfig.constants.SET_TASK_STATUS, args)

