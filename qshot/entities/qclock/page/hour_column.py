from __future__ import division

import datetime as dt
import pprint
import datetime as dt

import qshot
from qshot import TYPE_CHECKING
from qshot import qgrid

import qshot
import qshot.gui.columns.status
from qshot.apps.qclock.config import columnkeys as _
from qshot.entities.qclock.page.qclock_delegates import DayDelegate
import qshot.apps.qclock.datatypes as dtyp

from qshot.qt.color import Color2

from qshot import loggers
LOG = loggers.getLogger(__name__)

if TYPE_CHECKING:
	from qshot.apps.qclock.datatypes import TaskWorkEntry, DayPlaceHolder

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


class DayColumn(qgrid.columns.Column):

	def __init__(self, code, **kwargs):
		super(DayColumn, self).__init__(
		    code, code.capitalize(),
		    datatype = 'float',
		    editable = True,
		    cellDelegateClass = DayDelegate,
		    singleClick = True,
		    columnGroup = 'Days'
		)


	def dataSetter(self, x, xx, columnConfig, rowDataX):
		# type: (TreeItem, dtyp.QClockRow, DayColumn, dtyp.QClockRow) -> dict
		suffix = ''
		today = dt.date.today()

		day = rowDataX.qr_days.get(columnConfig.code) # type: TaskWorkEntry
		foregroundColor = None
		if columnConfig.code in rowDataX.qr_days:

			day = rowDataX.qr_days[columnConfig.code] # type: TaskWorkEntry | DayPlaceHolder | dict
			if not isinstance(day, (dtyp.TaskWorkEntry, dtyp.DayPlaceHolder)):
				qshot.RAISE_HELL('day should be TaskWorkEntry, DayPlaceHolder')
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

	def toolTipSetter2019(self, x, colConfigX, rowDataX, cellDataX):
		try:
			rowData = rowDataX.__dict__ # type: ignore
		except:
			rowData = rowDataX # type: ignore

		today = dt.date.today()
		day = rowDataX[_.qr_days].get(colConfigX.code)  # type: TaskWorkEntry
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

def _to_date(date):
	if isinstance(date, dt.datetime):
		return date.date()
	return date