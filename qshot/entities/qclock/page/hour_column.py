from __future__ import division

"""
Fairly dentical, merge:
qshot.entities.taskworkpivot.page.taskworkpivot_columns_scratch
qshot.entities.qclock.page.qclock_columns_scratch
"""

import datetime as dt
import pprint

import qshot
from qshot import qgrid
from qshot import loggers
from qshot.qt.color import Color2
from qshot import TYPE_CHECKING
from qshot.apps.qclock.config import approval, columnkeys as _
import qshot.gui.columns.status
from qshot.entities.qclock.page.qclock_delegates import DayDelegate

LOG = loggers.getLogger(__name__)

if TYPE_CHECKING:
	from qshot._typing import TaskWorkEntry, DayPlaceHolder # type: ignore # noqa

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

def _to_date(date):
	# type: (dt.datetime|dt.date) -> dt.date
	if isinstance(date, dt.datetime):
		return date.date()
	return date

class RowColors:
	bgEnded = Color2('#383f45')
	bgEnded2 = Color2('#383f45')
	fgEndedToday = Color2('#6eaa86')
	fgEnded = Color2((127, 127, 127))
	bgToday = Color2('#3d7051')
	#bgToday = Color2('darkorange')
	bgFuture = Color2('#2e3e4e')
	bgPast = Color2('#405866')

	aprSubmit   = Color2(approval.submit[-1])
	aprReview   = Color2(approval.review[-1])
	aprRevoke   = Color2(approval.revoke[-1])
	aprReject   = Color2(approval.reject[-1])
	aprApproved = Color2(approval.approve[-1])
	modified    = Color2('orange')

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


	def _dayData(self, columnConfig, rowData):
		return {
			_.tw_comment: rowData[_.qr_days][columnConfig.code][_.tw_comment],
			_.tw_date:    rowData[_.qr_days][columnConfig.code][_.tw_date   ],
			_.tw_hours:   rowData[_.qr_days][columnConfig.code][_.tw_hours  ],
			_.tw_status:  rowData[_.qr_days][columnConfig.code][_.tw_status ],
		}


	def dataSetter(self, x, xx, columnConfig, rowData):
		NEW_COLORS = qshot.DEBUGMODE
		suffix = ''
		today = dt.date.today()

		#day = rowData.qr_days.get(columnConfig.code) # type: TaskWorkEntry
		#foregroundColor = None

		if columnConfig.code not in rowData.qr_days:
			#Color2('#3d5e70') if NEW_COLORS else Color2('#214365')
			return {
				'value': None,
				'display': '',
				'backgroundColor': Color2('#2b2b2b')
			}
##		else:
		day = rowData.qr_days[columnConfig.code] # type: TaskWorkEntry | DayPlaceHolder | dict
		day = self._dayData(columnConfig, rowData)
		date = _to_date(day[_.tw_date])
		daystr = date.strftime('%a')
		ended = rowData.qr_taskgroup['ended']
		foregroundColor = None

		#if 'ERROR' in getattr(day, 'tw_data_type', 'FITTE'):
		#	foregroundColor = Color2('black')
		#	bgColor = Color2((255, 1, 1))
		#else:

		if ended:
			bgColor             = RowColors.bgEnded      if NEW_COLORS else Color2('#383f45')
			if date == today:
				foregroundColor = RowColors.fgEndedToday if NEW_COLORS else Color2('#6eaa86')
			else:
				foregroundColor = RowColors.fgEnded      if NEW_COLORS else Color2((127, 127, 127))
		elif date == today:
			# today's column
			bgColor             = RowColors.bgToday      if NEW_COLORS else Color2('#3d7051')
		elif date > today and daystr not in ('Sat', 'Sun'):
			# the future
			bgColor             = RowColors.bgFuture     if NEW_COLORS else Color2('#2e3e4e')
		else:
			# the past
			bgColor             = RowColors.bgPast       if NEW_COLORS else Color2('#3a637c')

		if daystr in ('Sat', 'Sun'):
			if ended:
				bgColor = bgColor.hsvChange(0, -35, 10)
			else:
				bgColor = bgColor.hsvChange(0, -20, -20) if NEW_COLORS else bgColor.hsvChange(0, -70, -50)
		elif (date.month, date.day) in [(12, 25), (12, 26), (1, 1)]:
			bgColor = Color2('#2e3e4e').hsvChange(0, -70, -10)
		elif (date.month, date.day) in [ (12, 27), (12, 28), (12, 29), ]:
			bgColor = Color2('#2e3e4e').hsvChange(0, -20, -5)

		else:
			bgColor = Color2('#3d5e70') if NEW_COLORS else Color2('#214365')


		cellConfig = {
			'value': day[_.tw_hours],
			'display': _formatFloat(day[_.tw_hours]) + suffix,
			'backgroundColor': bgColor,
			'foregroundColor': foregroundColor,
			'hello': 'alle_hater_tidsbanken'
		}
		# Set text color depending on approval status
		if day[_.tw_status] == 'apr':
			cellConfig['foregroundColor'] = RowColors.aprApproved
		elif day[_.tw_status] == 'rev':
			cellConfig['foregroundColor']  = RowColors.aprSubmit
		elif day[_.tw_status] == 'chk':
			cellConfig['foregroundColor']  = RowColors.aprReview
		elif day[_.tw_status] == 'mod':
			cellConfig['foregroundColor']  = RowColors.modified
		elif day[_.tw_status] == 'rej':
			cellConfig['foregroundColor']  = RowColors.aprReject
		#elif not day:
		#	qshot.RAISE_HELL('what day is it?')
		#	display = '*' if qshot.DEBUGMODE else ''
		#	cellConfig['value'] = 				'value': 0,
		#		'display': display + suffix
		#	}
		elif day.get('placeholder'): # QClock only?
			display = ''#.' if qshot.DEBUGMODE else ''
			cellConfig['value'] = 0
			cellConfig['display'] = display + suffix

##		cellConfig['backgroundColor'] = bgColor
##		cellConfig['foregroundColor'] = foregroundColor
##		cellConfig['hello'] = 'alle_hater_tidsbanken'

		return cellConfig

	def toolTipSetter2019(self, item, colConfigX, rowData, cellDataX):
		try:
			rowData = rowData.__dict__ # type: ignore
		except:
			rowData = rowData # type: ignore

		today = dt.date.today()
		day = rowData[_.qr_days].get(colConfigX.code)  # type: TaskWorkEntry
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
		).format(day=daystr, commentstr=commentstr, **rowData)

		start_date = rowData[_.qr_taskgroup].get('start_date')
		ended = rowData[_.qr_taskgroup]['ended']

		if ended or rowData[_.qr_taskgroup]['id'] == 1172:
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
