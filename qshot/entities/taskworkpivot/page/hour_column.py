import datetime as dt
from qshot.apps.qclock.config import columnkeys as _
from qshot.entities.qclock.page import hour_column as qclock_hour_column

class DayColumn(qclock_hour_column.DayColumn):

	def __init__(self, code, **kwargs):
		super(DayColumn, self).__init__(
		    code = code,
			align = 'right',
			columnGroup = 'Dates',
			width = 40,
			saveWidthMinimum = 40,
			forceWidth = 40,
		    multiEdit = False
		)

	def _dayData(self, columnConfig, rowData):
		# Fairly identical:
		if 0:
			from qshot.entities import _all as ents
			ents.taskworkpivot_hour_column.DayColumn._dayData
			ents.qclock_hour_column.DayColumn._dayData
		try:
			datestr = dt.date(
				rowData[_.tpiv_year], rowData[_.tpiv_month], int(columnConfig.code)
			).strftime('%y-%m-%d')
		except ValueError: # ValueError: day is out of range for month
			return {_.tw_date: None}
		day = rowData[_.tpiv_dates][datestr]
		return {
			_.tw_comment_missing:      day.get(_.tw_comment_missing),
			_.tw_comment_missing_auto: day.get(_.tw_comment_missing_auto),
			_.tw_comment_required:     day.get(_.tw_comment_required),

			'id':         day['id'],
			_.tw_comment: day['comment'],
			_.tw_date:    day['date'],
			_.tw_hours:   day['hours'],
			_.tw_status:  day['status'],
			'project':    rowData['project'],
			'taskgroup':  rowData['taskgroup'],
			'task':       rowData['task'],
			'ended':      rowData['taskgroup']['ended'],
			'hello':      'qclock.taskworkpivot.hour_column._dayData #e1e3es'
		}

	def _noData(self, day):
		if not day[_.tw_date]:
			return self._emptyCell

	def dataSetter(self, x, xx, columnConfig, rowData):
		day = self._dayData(columnConfig, rowData)

		noData = self._noData(day)
		if noData:
			return noData
		return self._getDisplayData(day)
