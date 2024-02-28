from __future__ import division

import datetime as dt
import pprint

import qshot
from qshot import TYPE_CHECKING
import datetime as dt

import qshot
import qshot.icons2 as qicons
from qshot import qgrid
import qshot.gui.columns.status
from qshot.apps.qclock.config import columnkeys as ck

from qshot import loggers
LOG = loggers.getLogger(__name__)

if TYPE_CHECKING:
	from qshot._typing import TaskWorkEntry, DayPlaceHolder # type: ignore # noqa



def _to_date(date):
	if isinstance(date, dt.datetime):
		return date.date()
	return date


_TABLE_TEMPLATE = u"""
<table>
   <tr>
      <td valign=top><img src="{icon}" width={iconSize} height={iconSize}></td>
      <td><img src="{transparent}" width=5 height=5></td>
      <td>%s
      </td>
   </tr>
</table>
"""
_QSHOT_TASK_HTML = _TABLE_TEMPLATE % (u"""
         <b> <font color={headingColor}>
		  {qr_task[code]}
		 </font> </b>
         <br>{messages}
         <font color={textColor}>
		   {prname}
		 </font><br>
""")

_NOT_QSHOT_TASK_HTML = _TABLE_TEMPLATE % (u"""
         <b> <font color={headingColor}>
           {qr_taskgroup_label}
         </font> </b>
           <br>{messages}
         <font color={textColor}>
           {prname}
         </font><br>
""")

import qshot.api.project.icons as picons


class ProjectActivityColumn(qgrid.columns.Column):
	def __init__(self, **kwargs):
		super(ProjectActivityColumn, self).__init__(
		    code = 'title',
			nicename = 'Project/Activity',
		    datatype = 'str',
		    editable = False,
			#saveWidthMinimum = 211,
		    wordwrap = True,
			html = True
		)

	def dataSetter(self, x, xx, xxx, data):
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

