import datetime as dt
import qshot.config.debug2 as dbc
import qshot.lib.helpers as h
from qshot.qt.color import Color2
from qshot.apps.qclock.config import columnkeys as _, HOLIDAYS
from qshot.entities.qclock.page import hour_column as qclock_hour_column
from qshot.entities.qclock.page.hour_column import RowColors, _to_date

class DayColumn(qclock_hour_column.DayColumn):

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
			return {_.tw_date: None}
		return {
			'id':        rowData[_.tpiv_dates][datestr]['id'],
			'comment':   rowData[_.tpiv_dates][datestr]['comment'],
			'date':      rowData[_.tpiv_dates][datestr]['date'   ],
			'hours':     rowData[_.tpiv_dates][datestr]['hours'  ],
			'status':    rowData[_.tpiv_dates][datestr]['status' ],
			'ended':     rowData[_.qr_taskgroup]['ended'],
			'project':   rowData[_.qr_project],
			'taskgroup': rowData[_.qr_taskgroup],
			'task':      rowData[_.qr_task]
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
