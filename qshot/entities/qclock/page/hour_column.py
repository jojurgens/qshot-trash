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
import qshot.lib.helpers as h
from qshot.qt.color import Color2
from qshot import TYPE_CHECKING
import qshot.gui.columns.status
from qshot.apps.qclock.config import columnkeys as _, approval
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
			'project':    rowData[_.qr_project],
			'taskgroup':  rowData[_.qr_taskgroup]
		}


	def dataSetter(self, x, xx, columnConfig, rowData):
		NEW_COLORS = qshot.DEBUGMODE
		suffix = ''
		today = dt.date.today()

		#day = rowData[_.qr_days].get(columnConfig.code) # type: TaskWorkEntry
		#foregroundColor, bgColor = None
		bgColor = Color2('#3d5e70')
		foregroundColor = None

		if columnConfig.code not in rowData[_.qr_days]:
			#Color2('#3d5e70') if NEW_COLORS else Color2('#214365')
			return {
				'value': None,
				'display': '',
				'backgroundColor': Color2('#2b2b2b')
			}
##		else:
		day = rowData[_.qr_days][columnConfig.code] # type: TaskWorkEntry | DayPlaceHolder | dict
		day = self._dayData(columnConfig, rowData)
		date = _to_date(day[_.tw_date])
		daystr = date.strftime('%a')
		ended = rowData[_.qr_taskgroup]['ended']

		#if 'ERROR' in getattr(day, 'tw_data_type', 'FITTE'):
		#	if 'ERROR' in day[_.tw_tasktype_whatev]:# getattr(day, 'tw_data_type', ''):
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

##		else:
##			bgColor =  Color2('#3d5e70')

##		if day[_.tw_status]== 'apr':
##			foregroundColor = Color2('lightgreen')
##		elif day[_.tw_status]!= '':
##			foregroundColor = Color2('pink')


		cellConfig = {
			'value': 0,
			'display': '',
			'foregroundColor': foregroundColor,
			'backgroundColor': bgColor
		}

		if day[_.tw_hours]:
			cellConfig.update({
				'value': day[_.tw_hours],
				'display': _formatFloat(day[_.tw_hours])
			})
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


	def toolTipSetter2019(self, item, columnConfig, rowData, cellDataX):
		day = self._dayData(columnConfig, rowData)
		date = _to_date(day[_.tw_date])
		day = rowData[_.qr_days].get(columnConfig.code)  # type: TaskWorkEntry
		daystr = date.strftime('%a')

		#try:
		#	daystr = dt.date(
		#		rowData[_.tpiv_year], rowData[_.tpiv_month], int(columnConfig.code)
		#		).strftime('%A, %B %d')
		#except ValueError:
		#	return 'Sorry, but this day does not exist'

		tip = '\n'.join([
			u'<font color=blue>{project[name]}</font>:',
			u'<br><b>{taskgroup[label]}</b> <font color=grey>({taskgroup[number]})</font>',
			u'<br>',
			u'<br>{datestr}:',
			#u'<br>Total this month: {total} / {total_days}',
		]).format(
			#project = day[_.tw_project],
			#taskgroup = day[_.tw_taskgroup],
			datestr=date.strftime('%A<br>%b %d, %Y'),
			**day
		).replace(', etc, Ferie, syk, etc', '')

		day = self._dayData(columnConfig, rowData)

		if day[_.tw_comment]:
			tip += '<hr>' + h.wordwrap(day[_.tw_comment].strip().replace('\n', '<br>').replace(' * ', '<br>* '))


		if 0:# qshot.DEBUGMODE:
			tip += '\n'.join([
				u'<hr>',
				u'<b>TaskWork.id</b>: {day_id}',
				u'<br><b>Task:</b> {task[code]} ({task[id]})',
				u'<br><b>TaskGroup:</b> {taskgroup[label]} ({taskgroup[id]})',
				u'<font color=grey> #k237s</font>',
			]).format(day_id=day['id'], **rowData)


		if rowData['thumbnail'] not in (None, '', 'not_extracted'):
			from qshot import icons2 as qicons
			thumb_path = rowData['thumbnail']['thumbnail_path']
			if '%' in thumb_path:
				thumb_path = thumb_path % 320
			thumbWidth = 180 if rowData[_.qr_data_type]=='Sequence Tasks' else 96
			tip = '\n'.join([
				u'<table><tr>',
				u'   <td>{tip}</td>',
				u'<td><img src="{transparent}" width=5 height=5></td>',
				u'   <td align=top><img src="{thumb}" width={width} height=96></td>',
				u'</tr></table>',
			]).format(
				thumb = qicons.Icon(thumb_path).resource(thumbWidth),
				transparent = qicons.gui.transparent.resource(),
				width = thumbWidth,
				tip = tip
			)
		return tip
