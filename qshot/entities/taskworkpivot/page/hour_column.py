from __future__ import division

"""
Fairly dentical, merge:
qshot.entities.taskworkpivot.page.taskworkpivot_columns_scratch
qshot.entities.qclock.page.qclock_columns_scratch
"""

import datetime as dt

import qshot
from qshot.qt.color import Color2
from qshot import TYPE_CHECKING
from qshot.apps.qclock.config import columnkeys as ck
from qshot import qgrid
import qshot.gui.columns.status

import qshot.lib.helpers as h
from qshot.qt.color import Color2

from qshot import loggers
LOG = loggers.getLogger(__name__)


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



class DayColumn(qgrid.columns.Column):

	def __init__(self, code, **kwargs):
		super(DayColumn, self).__init__(
		    code = code,
		    datatype = 'float',
		    editable = True,
			align = 'right',
			singleClick = True,
			columnGroup = 'Dates',
			width = 34,
			saveWidthMinimum = 30,
		    multiEdit = False
		)

	def dataSetter(self, x, xx, columnConfig, rowData):
		today = dt.date.today()
		day = self._dayData(columnConfig, rowData)
		date = day['date']
		if not date:
			return {
				'value': None,
				'display': '',
				'backgroundColor': Color2('#2b2b2b')
			}

		daystr = date.strftime('%a')
		foregroundColor = None
		ended = rowData['taskgroup.ended']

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
			bgColor = Color2('#405866')

		if daystr in ('Sat', 'Sun'):
			if ended:
				bgColor = bgColor.hsvChange(0, -35, 10)
			else:
				bgColor = bgColor.hsvChange(0, -20, -20)
		elif (date.month, date.day) in [(12, 25), (12, 26), (1, 1)]:
			bgColor = Color2('#2e3e4e').hsvChange(0, -70, -10)
		elif (date.month, date.day) in [ (12, 27), (12, 28), (12, 29), ]:
			bgColor = Color2('#2e3e4e').hsvChange(0, -20, -5)

		else:
			bgColor =  Color2('#3d5e70')

		if day['status'] == 'apr':
			foregroundColor = Color2('lightgreen')
		elif day['status'] != '':
			foregroundColor = Color2('pink')

		if not day['hours']:
			cellConfig = {'value': 0, 'display': ''}
		else:
			cellConfig = {
				'value': day['hours'],
				'display': _formatFloat(day['hours'])
			}
		cellConfig['backgroundColor'] = bgColor
		cellConfig['foregroundColor'] = foregroundColor
		cellConfig['hello'] = 'tawopic-d0ehd0'

		return cellConfig

	def oldTtoolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):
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


	def toolTipSetter2019(self, item, columnConfig, rowData, cellDataX):
		try:
			daystr = dt.date(
				rowData[ck.tpiv_year], rowData[ck.tpiv_month], int(columnConfig.code)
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

		if day['comment']:
			tip += '<hr>' + h.wordwrap(day['comment'].strip().replace('\n', '<br>').replace(' * ', '<br>* '))


		if qshot.DEBUGMODE:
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

	def _dayData(self, columnConfig, rowData):
		try:
			datestr = dt.date(
				rowData[ck.tpiv_year], rowData[ck.tpiv_month], int(columnConfig.code)
			).strftime('%y-%m-%d')
		except ValueError: # ValueError: day is out of range for month
			return {
				'comment': '',
				'date': None,
				'hours': None,
				'status': ''
			}
		return rowData[ck.tpiv_dates][datestr]
