from __future__ import division

import datetime as dt
import qshot
import qshot.thumbnail
from qshot import icons2 as qicons
from qshot import qgrid
from qshot import loggers
import qshot.config.debug2 as dbc
import qshot.lib.helpers as h
from qshot.qt.color import Color2
from qshot.apps.qclock.config import approval, columnkeys as _, HOLIDAYS
import qshot.gui.columns.status
from qshot.entities.qclock.page.qclock_delegates import DayDelegate

LOG = loggers.getLogger(__name__)

if qshot.TYPE_CHECKING:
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
	fgEndedToday = Color2('#6eaa86')
	fgEnded = Color2((127, 127, 127))
	bgToday = Color2('#3d7051')
	bgFuture = Color2('#2e3e4e')
	bgPast = Color2('#3a637c') # less saturated: #405866
	fgNoDay = Color2('grey')
	yellow = Color2('yellow')
	red = Color2('red')


	aprSubmit   = Color2(approval.submit[-1])
	aprReview   = Color2(approval.review[-1])
	aprRevoke   = Color2(approval.revoke[-1])
	aprReject   = Color2(approval.reject[-1])
	aprApproved = Color2(approval.approve[-1])
	modified    = Color2('orange')

class DayColumn(qgrid.columns.Column):

	def __init__(self, code, **kwargs):
		args = {
			'code': code,
			'nicename': code.capitalize(),
			'datatype': 'float',
			'editable': True,
			'cellDelegateClass': DayDelegate,
			'singleClick': True,
			'columnGroup': 'Days'
		}
		args.update(kwargs)

		super(DayColumn, self).__init__(**args)
		self._emptyCell ={
			'value': None,
			'display': 'n/a' if dbc.DEBUGTIPS.taskwork_emptycolumns else '',
			'backgroundColor': Color2('#2b2b2b'),
			'foregroundColor': RowColors.fgNoDay
		}


	def _dayData(self, columnConfig, rowData):
		# Fairly identical:
		if 0:
			from qshot.entities import _all as ents
			ents.taskworkpivot_hour_column.DayColumn._dayData
			ents.qclock_hour_column.DayColumn._dayData
		day = rowData[_.qr_days][columnConfig.code]
		return {
			_.tw_comment_missing:      day.get(_.tw_comment_missing),
			_.tw_comment_missing_auto: day.get(_.tw_comment_missing_auto),
			_.tw_comment_required:     day.get(_.tw_comment_required),
			'id':         day[_.tw_id],
			_.tw_comment: day[_.tw_comment],
			'comment':    day[_.tw_comment],
			_.tw_date:    day[_.tw_date   ],
			_.tw_hours:   day[_.tw_hours  ],
			_.tw_status:  day[_.tw_status ],
			'project':    rowData[_.qr_project],
			'taskgroup':  rowData[_.qr_taskgroup],
			'task':       rowData[_.qr_task],
			'ended':      rowData[_.qr_taskgroup]['ended'],
			'hello':      'qclock.page.hour_column._dayData #943738'
		}


	def _noData(self, columnConfig, rowData):
		if columnConfig.code not in rowData.qr_days:
			return self._emptyCell

	def dataSetter(self, x, xx, columnConfig, rowData):
		noData = self._noData(columnConfig, rowData)
		if noData:
			return noData

		day = self._dayData(columnConfig, rowData)
		return self._getDisplayData(day)

	def _getDisplayData(self, day):
		date = _to_date(day[_.tw_date])
		daystr = date.strftime('%a')

		fgColor = None
		hello = []
		today = dt.date.today()

		if day.get(_.tw_comment_missing_auto):
			bgColor = RowColors.red
			fgColor = RowColors.yellow
			hello.append('tw_comment_missing_auto')
		else:
			if day['ended']:
				bgColor = RowColors.bgEnded
				hello.append('bg:ended')
				if date == today:
					fgColor = RowColors.fgEndedToday
					hello.append('fg:ended')
				else:
					fgColor = RowColors.fgEnded
					hello.append('today')
			elif date == today:
				# today's column
				bgColor = RowColors.bgToday
				hello.append('bg:today')
			elif date > today and daystr not in ('Sat', 'Sun'):
				# the future
				bgColor = RowColors.bgFuture
				hello.append('bg:future')
			else:
				# the past
				bgColor = RowColors.bgPast
				hello.append('bg:past')

			if daystr in ('Sat', 'Sun'):
				if day['ended']:
					bgColor = bgColor.hsvChange(0, -35, 10)
					hello.append('bg:weekend/ended')
				else:
					bgColor = (
						bgColor.hsvChange(0, -20, -20) # if NEW_COLORS else bgColor.hsvChange(0, -70, -50)
					)
					hello.append('bg:weekend')
			elif date in HOLIDAYS:
				bgColor = Color2('#2e3e4e').hsvChange(0, -70, -10)
				hello.append('bg:holiday')

		# Set text color depending on approval status
		if not day['id']: # QClock only?
			cellConfig = {
				'display': '.' if dbc.DEBUGTIPS.taskwork_emptycolumns else '',
				'value': 0,
				'foregroundColor': RowColors.fgNoDay,
				'backgroundColor': bgColor
			}
		else:# day[_.tw_hours]:
			hours = day[_.tw_hours] or 0
			if not hours:
				if dbc.DEBUGTIPS.taskwork_emptycolumns:
					hours_str = '[0]'
					fgColor = RowColors.fgNoDay
				else:
					hours_str = ''
			else:
				hours_str = _formatFloat(hours)

				if day[_.tw_status] == 'apr':
					fgColor = RowColors.aprApproved
					hello.append('fg:approved')
				elif day[_.tw_status] == 'rev':
					fgColor  = RowColors.aprSubmit
					hello.append('fg:submitted')
				elif day[_.tw_status] == 'chk':
					fgColor  = RowColors.aprReview
					hello.append('fg:review')
				elif day[_.tw_status] == 'mod':
					fgColor = RowColors.modified
					hello.append('fg:modified')
				elif day[_.tw_status] == 'rej':
					fgColor = RowColors.aprReject
					hello.append('fg:rejected')

			if day.get(_.tw_comment_missing_auto):
				hours_str += ' *'

			cellConfig = {
				'value': hours,
				'display': hours_str,
				'foregroundColor': fgColor,
				'backgroundColor': bgColor
			}

		cellConfig['hello'] = ', '.join(hello)
		return cellConfig

	def toolTipSetter2019(self, item, columnConfig, rowData, cellDataX):
		day = self._dayData(columnConfig, rowData)
		date = _to_date(day[_.tw_date])

		try:
			date_str = date.strftime('%A<br>%b %d, %Y')
			#date_str = dt.date(
			#	rowData[_.tpiv_year], rowData[_.tpiv_month], int(columnConfig.code)
			#	).strftime('%A<br>%b %d, %Y')
		except ValueError:
			# Showing days outside of month range. This only occurs on TaskWorkPivot, never QClock
			return 'Sorry, but this day does not exist'

		tip = '\n'.join([
			u'<font color=blue>{project[name]}</font>:',
			u'<br><b>{taskgroup[label]}</b> <font color=grey>({taskgroup[number]})</font>',
			u'<br>',
			u'<br>{date_str}{colon}{holiday}'
		]).format(
			date_str = date_str,
			holiday = u'<br><font color=red>%s</font>' % HOLIDAYS[date] if date in HOLIDAYS else '',
			colon = ':' if day[_.tw_comment] else '',
			**day
		).replace(', etc, Ferie, syk, etc', '')

		if 'total' in rowData:
			tip += (
				u'\n<br>Total this month: {total} / {total_days}'.format(**rowData)
			)
		if day[_.tw_comment]:
			tip += '\n<hr>' + h.wordwrap(day[_.tw_comment].strip().replace('\n', '<br>').replace(' * ', '<br>* '))

		if dbc.DEBUGTIPS.taskwork_tooltip:
			tip += '\n'.join([
				u'\n<hr>',
				u'<b>TaskWork.id</b>: {taskwork_id}',
				u'<br><b>Task:</b> {task[code]} ({task[id]:,})',
				u'<br><b>TaskGroup:</b> {taskgroup[label]} ({taskgroup[id]:,})',
				u'<br><font color=grey> {hello} #k237s</font>',
			]).format(
				hello = cellDataX['hello'],
				taskwork_id = '{:,}'.format(day['id']) if day['id'] else 'none',
				**day
			)

		if 'thumbnail' not in rowData:
			rowData['thumbnail'] = qshot.thumbnail.extract_thumbnail(rowData)

		if rowData['thumbnail'] not in (None, '', 'not_extracted'):
			thumb_path = rowData['thumbnail']['thumbnail_path']
			if '%' in thumb_path:
				thumb_path = thumb_path % 320
			if 'qr_data_type' in rowData:
				thumbWidth = 180 if rowData['qr_data_type']=='Sequence Tasks' else 96
			else:
				thumbWidth = 180 if day['task']['sequence_id'] else 96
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
		if day[_.tw_comment_missing_auto]:
			tip += (
				'\n<hr><b><font color=red>Comments are required on hour entries on this'
				' activity. Please include the support ticket id!</font></b>'
			)
		return tip
