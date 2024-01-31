from __future__ import division

import datetime as dt
import pprint

import qshot
from qshot import TYPE_CHECKING
"""
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.lineEdit2 import FunkyFloatEdit
import qshot.gui.columns.icon_columns as icon_columns

from qshot.apps.qclock.config import SHOW_COMMENT_POPUP
"""
import datetime as dt

import qshot
import qshot.icons2 as qicons
"""
from qshot.entities.task.page.task_columns import TaskStepColumn
import qshot.config.tasks as config_tasks
import qshot.apps.qclock.config as clockconfig
"""
import qshot.gui.columns.status

from qshot import loggers
LOG = loggers.getLogger(__name__)

if TYPE_CHECKING:
	from qshot.apps.qclock.datatypes import TaskWorkEntry, DayPlaceHolder

if 1:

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

	from qshot.qt.color import Color2

	def dayColumn_dataSetter(self, x, xx, columnConfig, rowDataX):
		suffix = ''
		today = dt.date.today()

		day = rowDataX.qr_days.get(columnConfig.code) # type: TaskWorkEntry
		foregroundColor = None
		if columnConfig.code in rowDataX.qr_days:

			day = rowDataX.qr_days[columnConfig.code] # type: TaskWorkEntry | DayPlaceHolder | dict
			date = _to_date(day.tw_date)
			daystr = date.strftime('%a')
			ended = rowDataX.qr_taskgroup['ended']

			if 'ERROR' in getattr(day, 'tw_data_type', 'FITTE'):
				foregroundColor = Color2('black')
				bgColor = Color2((255, 1, 1))
			else:

				if ended:
					bgColor = Color2('#383f45')
					if date == today:
						foregroundColor = Color2('#6eaa86')
					else:
						foregroundColor = Color2((127, 127, 127))
				elif date == today:
					# today's column
					bgColor = Color2('#3d7051')
				elif date > today and daystr not in ('Sat', 'Sun'):
					# the future
					bgColor = Color2('#2e3e4e')
				else:
					# the past
					bgColor = Color2('#3a637c')

			if daystr in ('Sat', 'Sun'):
				if ended:
					bgColor = bgColor.hsvChange(0, -35, 10)
				else:
					bgColor = bgColor.hsvChange(0, -70, -50)
			elif (date.month, date.day) in [(12, 25), (12, 26), (1, 1)]:
				bgColor = Color2('#2e3e4e').hsvChange(0, -70, -10)
			elif (date.month, date.day) in [ (12, 27), (12, 28), (12, 29), ]:
				bgColor = Color2('#2e3e4e').hsvChange(0, -20, -5)

		else:
			bgColor = Color2('#214365')

		if not day:
			display = 'nd' if qshot.DEBUGMODE else ''
			cellConfig = {
				'value': 0,
				'display': display + suffix
			}

		elif day.get('placeholder'):
			display = ''#.' if qshot.DEBUGMODE else ''
			cellConfig = {
			    'value': 0,
			    'display': display + suffix
			}
		else:
			cellConfig = {
				'value': day.tw_hours,
				'display': _formatFloat(day.tw_hours) + suffix
			}
		cellConfig['backgroundColor'] = bgColor
		cellConfig['foregroundColor'] = foregroundColor
		cellConfig['hello'] = 'd0ehd0'

		return cellConfig

def _to_date(date):
	if isinstance(date, dt.datetime):
		return date.date()
	return date


_TABLE_TEMPLATE = """
<table>
   <tr>
      <td valign=top><img src={icon} width={iconSize} height={iconSize}></td>
      <td><img src={transparent} width=5 height=5></td>
      <td>%s
      </td>
   </tr>
</table>
"""
_QSHOT_TASK_HTML = _TABLE_TEMPLATE % ("""
         <b> <font color={headingColor}>
		  {qr_task[code]}
		 </font> </b>
         <br>{messages}
         <font color={textColor}>
		   {prname}
		 </font><br>
""")

_NOT_QSHOT_TASK_HTML = _TABLE_TEMPLATE % ("""
         <b> <font color={headingColor}>
           {qr_taskgroup_label}
         </font> </b>
           <br>{messages}
         <font color={textColor}>
           {prname}
         </font><br>
""")
##import qshot.gui.icons
import qshot.api.project.icons as picons

if 1:
	def activityProjectSetter(self, x, xx, xxx, data):
		# type (ColumnConfig, TreeItem, QClockRow, Column('title'), QClockRow) -> dict
		if data.qr_task['link_type'] == 'Qore':
			html_tpl = _NOT_QSHOT_TASK_HTML
		else:
			html_tpl = _QSHOT_TASK_HTML

		if (
		    not qshot.REST
		    and not (
		        data.qr_task_project_id
		        == data.qr_taskgroup_project_id
		        == data.qr_project['id']
		        )):
			messages = '<font color=yellow>ERROR - please tell pipe!</font>'
		else:
			messages = ''

		icon = picons.get_project_logo(data.qr_project['code'])
		if not icon:
			icon = picons.get_project_icon(data.qr_project)
		if icon:
			icon = icon.resource()
		else:
			icon = qicons.gui.transparent.resource()
		html = html_tpl.format(
			icon = icon,
			transparent = qicons.gui.transparent.resource(),
			iconSize = 16,
		    prname = data.qr_project_name,
		    taskgroup_label = data.qr_taskgroup_label,
		    messages = messages,
		    headingColor = 'lightblue' if qshot._GUI_STYLE=='dark' else 'blue',
		    textColor = 'lightgrey' if qshot._GUI_STYLE=='dark' else 'grey',
		    **data
		)

		return {
		    'value': data.qr_taskgroup_label,
		    'display': html,
		    'sort': data.code, # qr_code
		    'group': data.qr_project_name
		}

if 1:
	from qshot.apps.qclock.config import columnkeys as ck
	def toolTipSetter(self, item, colConfigX, rowDataX, cellDataX):
		try:
			rowData = rowDataX.__dict__ # type: ignore
		except:
			rowData = rowDataX # type: ignore

		today = dt.date.today()
		day = rowDataX[ck.qr_days].get(colConfigX.code)  # type: TaskWorkEntry
		commentstr = id = daystr = 'na'
		if day:
			daystr = day.tw_date.strftime('%A, %B %d')
			if day.get('placeholder'):
				commentstr = ''
			elif day.tw_comment:
				commentstr = '<br><i>%s</i><br>' % day.tw_comment
			else:
				commentstr = ''

		html = (
			u'<b>{qr_taskgroup_category} - {qr_taskgroup_label}</b><br>'
			u'{qr_project_name}<br>'
			u'{day}'
			u'{commentstr}'
		).format(day=daystr, commentstr=commentstr, **rowDataX)

		start_date = rowDataX.qr_taskgroup.get('start_date')
		ended = rowDataX.qr_taskgroup['ended']

		if ended or rowDataX.qr_taskgroup['id'] == 1172:
			html += '<br><b>Activity ended</b>'
		elif qshot.DEBUGMODE and start_date and _to_date(start_date) > today:
			html += '<br><b>Activity not started</b>'

		if day and 'dev' in __file__.lower():
			if day.get('placeholder'):
				html += '<pre>%s</pre>' % pprint.pformat(day)
			else:
				html += (
					u'<br><b>TaskWork:</b> {tw_name} ({tw_id})'
					u'<br><b>Task:</b> {tw_task[code]} ({tw_task[id]})'
					u'<br><b>TaskGroup:</b> {tw_taskgroup[label]} ({tw_taskgroup[id]})'
					u'<font color=grey> #k237s</font>'
				).format(**day)
		return html
