from __future__ import division

"""
Fairly identical, merge:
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
from qshot.entities.qclock.page.hour_column import RowColors, _formatFloat, _to_date

LOG = loggers.getLogger(__name__)

if TYPE_CHECKING:
	from qshot._typing import TaskWorkEntry, DayPlaceHolder # type: ignore # noqa
"""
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
	if isinstance(date, dt.datetime):
		return date.date()
	return date

class RowColors:
	bgEnded = Color2('#383f45')
	fgEndedToday = Color2('#6eaa86')
	fgEnded = Color2((127, 127, 127))
	bgToday = Color2('#3d7051')
	#bgToday = Color2('darkorange')
	bgFuture = Color2('#2e3e4e')
	bgPast = Color2('#405866')
"""

class DayColumn(qgrid.columns.Column):

	def __init__(self, code, **kwargs):
		super(DayColumn, self).__init__(
		    code = code,
		    datatype = 'float',
		    editable = True,
			align = 'right',
			singleClick = True,
			columnGroup = 'Dates',
			width = 32,
			saveWidthMinimum = 32,
		    multiEdit = False
		)


	def _dayData(self, columnConfig, rowData):
		try:
			datestr = dt.date(
				rowData[_.tpiv_year], rowData[_.tpiv_month], int(columnConfig.code)
			).strftime('%y-%m-%d')
		except ValueError: # ValueError: day is out of range for month
			return {
				_.tw_comment: '',
				_.tw_date: None,
				_.tw_hours: None,
				_.tw_status: '',
				'ended': rowData['taskgroup']['ended']
			}
		return {
			_.tw_comment: rowData[_.tpiv_dates][datestr]['comment'],
			_.tw_date:    rowData[_.tpiv_dates][datestr]['date'   ],
			_.tw_hours:   rowData[_.tpiv_dates][datestr]['hours'  ],
			_.tw_status:  rowData[_.tpiv_dates][datestr]['status' ],
			'ended': rowData['taskgroup']['ended']
		}


	def dataSetter(self, x, xx, columnConfig, rowData):
		NEW_COLORS = qshot.DEBUGMODE
		suffix = ''
		today = dt.date.today()

		day = self._dayData(columnConfig, rowData)
		date = day[_.tw_date]
		if not date:
			return {
				'value': None,
				'display': '',
				'backgroundColor': Color2('#2b2b2b')
			}

		daystr = date.strftime('%a')
		foregroundColor = None

		#if 'ERROR' in getattr(day, 'tw_data_type', 'FITTE'):
		#	foregroundColor = Color2('black')
		#	bgColor = Color2((255, 1, 1))
		#else:

		if day['ended']:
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
			if day['ended']:
				bgColor = bgColor.hsvChange(0, -35, 10)
			else:
				bgColor = bgColor.hsvChange(0, -20, -20) if NEW_COLORS else bgColor.hsvChange(0, -70, -50)
		elif (date.month, date.day) in [(12, 25), (12, 26), (1, 1)]:
			bgColor = Color2('#2e3e4e').hsvChange(0, -70, -10)
		elif (date.month, date.day) in [ (12, 27), (12, 28), (12, 29), ]:
			bgColor = Color2('#2e3e4e').hsvChange(0, -20, -5)

		else:
			bgColor =  Color2('#3d5e70')

		if day[_.tw_status]== 'apr':
			foregroundColor = Color2('lightgreen')
		elif day[_.tw_status]!= '':
			foregroundColor = Color2('pink')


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
		try:
			daystr = dt.date(
				rowData[_.tpiv_year], rowData[_.tpiv_month], int(columnConfig.code)
				).strftime('%A, %B %d')
		except ValueError:
			return 'Sorry, but this day does not exist'

		tip = '\n'.join([
			u'<font color=blue>{project[name]}</font>:',
			u'<br><b>{taskgroup[label]}</b> <font color=grey>({taskgroup[number]})</font>',
			u'<br>',
			u'<br>{datestr}:',
			u'<br>Total this month: {total} / {total_days}',
		]).format(
			datestr=daystr, **rowData
		).replace(', etc, Ferie, syk, etc', '')
		# , {taskgroup[category]}
		day = self._dayData(columnConfig, rowData)

		if day[_.tw_comment]:
			tip += '<hr>' + h.wordwrap(day['comment'].strip().replace('\n', '<br>').replace(' * ', '<br>* '))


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
			tip = '\n'.join([
				u'<table><tr>',
				u'   <td>{tip}</td>',
				u'<td><img src="{transparent}" width=5 height=5></td>',
				u'   <td align=top><img src="{thumb}" width=96 height=96></td>',
				u'</tr></table>',
			]).format(
				thumb = qicons.Icon(rowData['thumbnail']['thumbnail_path']).resource(96),
				transparent = qicons.gui.transparent.resource(),
				tip = tip
			)
		return tip
