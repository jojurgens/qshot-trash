from __future__ import print_function, absolute_import

import time
import datetime as dt
import calendar
import warnings

import qshot
import qshot.icons2 as qicons
import qshot.lib.timedate as timedate
from qshot.qsix import basestring


def date_dataSetter(itemX, rowObjectX, colConfigX, rowDataX):
	# qgrid.formatters.date_dataSetter
	if colConfigX.code not in rowDataX:
		warnings.warn('rowdata missing key %s' % colConfigX.code)
		return ''
	date = rowDataX[colConfigX.code]
	if not date:
		date = dt.datetime(1900, 1, 1, 0, 0, 0)
	elif qshot.database_config().sqlite:
		date = dt.datetime.strptime(date.split('.')[0], '%Y-%m-%d %H:%M:%S')

	try:
		dateStr = prettyDate(colConfigX.code, date, show_days=True)
		dateSort = date.strftime('%Y-%m-%d %H:%M:%S')
	except:
		dateStr = str(date)
		dateSort = str(date)
	cellData = {
	    'value': date,
	    'display': dateStr,
	    'cellData-hello':   'weo3e1',
	    'sort': dateSort
	    }

	# Hack: We want to sort date groups so that newest goes first
	timestamp = calendar.timegm(date.timetuple())
	cellData['groupSort'] = timestamp * -1
	#if (dt.datetime.now() -  date).days < 14:

	if '\n' in cellData['display']:
		tokens = cellData['display'].split('\n')
		tokens[0] = tokens[0].split(',')[0]
		if 'days' in tokens[1]:
			cellData['group'] = '{0} ({1})'.format(*tokens)
		else:
			cellData['group'] = tokens[1]
	else:
		cellData['group'] = cellData['display'].split(',')[0]
	return cellData

def week_dataSetter(itemX, rowObjectX, colConfigX, rowDataX):
	v = rowDataX[colConfigX.code]
	if v[0] and v[1]:
		entry = {
		    'value': v,
		    'display': '%02d' % v[1],
		    'sort': '%s / %02d' % (v[0], v[1]),
		    'groupSort': '%s / %02d' % (v[0], v[1])
		}
	else:
		entry = {
		    'value': v,
		    'display':'',
		    'sort': 'zzzZZZzzz'
		}
	return entry

def prettyDate(colname, date, today=None, RENDERPAGE_REFACTOR=True, show_days=False):
	"""This is gonna be the one and only, man!"""
	# @timeago-mess
	if not date:
		return ''
	if isinstance(date, dt.datetime):
		ddate = date.date()
	elif isinstance(date, dt.date):
		ddate = date
		date = dt.datetime.combine(date, dt.datetime.min.time())
	else:
		if qshot.database_config().sqlite:
			date = dt.datetime.strptime(date.split('.')[0], '%Y-%m-%d %H:%M:%S')
		else:
			raise TypeError('date must be instance of datetime.date or datetime.datetime - got %s' \
			                % str(type(date)).split("'")[1])

	if isinstance(date, dt.datetime):
		ddate = date.date()
	elif isinstance(date, dt.date):
		ddate = date
		date = dt.datetime.combine(date, dt.datetime.min.time())
	elif isinstance(date, basestring):
		if ' ' in date:
			if ':' in date:
				date = dt.datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
			else:
				date = dt.datetime.strptime(date, '%Y-%m-%d %H.%M.%S')
			ddate = date.date()
		else:
			date = dt.datetime.strptime(date, '%Y-%m-%d')
			ddate = date.date()
	else:
		warnings.warn('date must be instance of datetime.date or datetime.datetime - got %s' \
		              % str(type(date)).split("'")[1])

	pretty = ''
	datestring = date.strftime('%Y-%m-%d')
	datetimestr = date.strftime('%Y-%m-%d %H.%M.%S')
	now = dt.datetime.now()
	today = now.date()

	# We want to show time on some columns, even on old dates.
	# Only on takes for now, but make this configgable
	show_time = colname in ('started','finished','oldest_frame')

	time_ago = ''
	if ddate == today:
		#datestring = datetimestr
		#time_ago = 'Today'
		datestring = date.strftime('Today, %H:%M')
	elif ddate == today - dt.timedelta(1):
		datestring = datetimestr
		#time_ago = 'Yesterday'
		datestring = date.strftime('Yesterday, %H:%M')

	elif ddate == date.today() + dt.timedelta(1):
		datestring = date.strftime('Tomorrow, %H:%M') # show_future_clock
		time_ago = ''

	elif timedate.is_this_week(date, today):
		return date.strftime('%A')

	elif timedate.is_last_week(date, today):
		datestring = date.strftime('%b %d, %H:%M')
		#time_ago = 'Prev week (%s)' % timedate.time_ago(date, h=False)
		time_ago = '%s, %s' % (date.strftime('%A'), timedate.time_ago(date, h=False))

	elif timedate.is_next_week(date, today):
		time_ago = date.strftime('%A') + ' next week'

	elif date.year == today.year:
		if show_time:
			datestring = date.strftime('%b %d, %H:%M')
		else:
			datestring = date.strftime('%b %d')
		time_ago = timedate.time_ago(date, h=False, show_days=show_days)

	else:
		datestring = date.strftime('%b %d, %Y')
		time_ago = timedate.time_ago(date, h=False, show_days=show_days)

	if time_ago:
		return '%s\n%s' % (datestring, time_ago)
	else:
		return datestring

"""


class HideZeroCell(qgrid.Cell):
	""Dont't display anything if value is zero or less""
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value in (666, -1, -1, -3, 0, '', None):
			self.value_display = ''
			self.value_grouping = 'None'
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data
"""

if __name__=='__main__':
	today = dt.datetime.now()
	for delta in (-2000,
	               -450,
	               -365,
	                -60,
	                -21,
	                -20,
	                -14,
	                -10,
	                 -7,
	                 -3,
	                 -1,
	                  0,
	                  1,
	                  7,
	                 32):
		goodtime = today + dt.timedelta(delta)
		print('{0:>5} days diff:'.format(delta), prettyDate('', goodtime, today=today).replace('\n', ' - '))


# Deleted task_summary_pretty_date, task_cell_pretty_date2, nicestDateSetterEverfrom 2016