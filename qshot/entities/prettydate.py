import time
import datetime as dt
import warnings
import qshot.icons2 as qicons
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns
import qshot.lib.timedate as timedate


def dataSetter(itemX, rowObjectX, colConfigX, rowDataX):
	if colConfigX.code not in rowDataX:
		warnings.warn('rowdata missing key %s' % colConfigX.code)
		return ''
	date = rowDataX[colConfigX.code]
	if not date:
		return qgrid_columns.Column._empty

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
	show_time = colConfigX.code in ('started','finished','oldest_frame')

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
		if show_time:
			time_ago = date.strftime('%A last week, %H:%M')
		else:
			time_ago = date.strftime('%A last week')

	elif timedate.is_next_week(date, today):
		time_ago = date.strftime('%A') + ' next week'

	elif date.year == today.year:
		if show_time:
			datestring = date.strftime('%b %d, %H:%M')
		else:
			datestring = date.strftime('%b %d')
		time_ago = timedate.time_ago(date, h=False)

	else:
		datestring = date.strftime('%b %d, %Y')
		time_ago = timedate.time_ago(date, h=False)

	return '%s\n%s' % (datestring, time_ago)



def task_summary_pretty_date(date, date_format='%B %d'):
	if not date:
		return '', None
	# TASK DATETIME SCHEMA
	try:
		date_display = '%s\n%s' %\
			(date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.date.today():
			icon = qicons.icons.calendar12
		elif date < dt.date.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8
	except:
		date_display = '%s\n%s' %\
			(date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.datetime.today():
			icon = qicons.icons.calendar12
		elif date < dt.datetime.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8

	return date_display, icon
"""
def task_cell_pretty_date2(date, date_format='%b %d'):
	if not date:
		return ''
	pretty = ''
	datestr = date.strftime('%b %d')
	if date.date() == dt.datetime.now().date(): # ha ha cheap
		return 'Today'
	elif date.date() == date.today() - dt.timedelta(1):
		return 'Yesterday'
	elif date.date() == date.today() + dt.timedelta(1):
		return 'Tomorrow'
	if timedate.is_this_week(date):
		return date.strftime('%A')
	elif timedate.is_last_week(date):
		return date.strftime('%A') + ' previous week'
	elif timedate.is_next_week(date):
		return date.strftime('%A') + ' next week'
	else:
		return timedate.time_ago(date, h=False)

	# TASK DATETIME SCHEMA
##	try:
	pretty = timedate.pretty_day(date)
	date_display = '%s\n%s' %\
            (date.strftime('%a, %b %d'), timedate.pretty_day(date))
"""
##		if date == dt.date.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.date.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8
##	except:
##		date_display = '%s\n%s' %\
##			    (date.strftime(date_format), timedate.pretty_day(date))
##		if date == dt.datetime.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.datetime.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8

##	return date_display


def nicestDateSetterEver(cell):
	tm = time.time()
	# 2.6.6
	##colNameStupidHack = cell._columnConfig.code
	##if 'Version>' not in cell._columnConfig.code:
	##	cell.value = cell._rowSourceData.get(colNameStupidHack)
	cell.value = cell._rowSourceData.get(cell._columnConfig.code)
	cell.value_sort = str(cell.value)
	if cell.value:
		cell.value_display  = NEW_DATE_FORMATTER_2016(cell.value)
		cell.value_group_sort = cell.value_display.split('\n')[0]
		cell.value_grouping   = cell.value_display.split('\n')[0]
	else:
		cell.value_display = ''
		cell.value_grouping = 'No date'
		cell.value_group_sort = 'zzzzzz'

	cell._time = time.time()-tm
	return cell.value_display


def NEW_DATE_FORMATTER_2016(date, date_format='%b %d', today=None, RENDERPAGE_REFACTOR=False):
	"""This is gonna be the one and only, man!"""
	if not date:
		return ''
	if isinstance(date, dt.datetime):
		ddate = date.date()
	elif isinstance(date, dt.date):
		ddate = date
		date = dt.datetime.combine(date, dt.datetime.min.time())
	else:
		raise TypeError('date must be instance of datetime.date or datetime.datetime - got %s' \
		                % str(type(date)).split("'")[1])

##	if isinstance(date, dt.datetime):
##		ddate = date.date()
##	elif isinstance(date, dt.date):
##		ddate = date
##	else:
##		warnings.warn('date must be instance of datetime.date or datetime.datetime - got %s' \
##		              % str(type(date)).split("'")[1])
##		if isinstance(date, basestring):
##			return date
##		else:
##			raise TypeError('date')

	#return date.strftime('%b %d')
	pretty = ''
	datestring = date.strftime('%Y-%m-%d')
	datetimestr = date.strftime('%Y-%m-%d %H.%M.%S')
	today = today or dt.datetime.now().date()

	time_ago = ''
	if ddate == today:
		if RENDERPAGE_REFACTOR:
			return 'Today, %s' % date.strftime('%H:%M')
		datestring = datetimestr
		time_ago = 'Today'

	elif ddate == today - dt.timedelta(1):
		if RENDERPAGE_REFACTOR:
			return 'Yesterday, %s' % date.strftime('%H:%M')
		datestring = datetimestr
		time_ago = 'Yesterday'

	elif ddate == date.today() + dt.timedelta(1):
		time_ago = 'Tomorrow'
	elif timedate.is_this_week(date, today):
		if RENDERPAGE_REFACTOR:
			return 'Yesterday, %s' % date.strftime('%A')
		time_ago = date.strftime('%a')

	elif timedate.is_last_week(date, today):
		if RENDERPAGE_REFACTOR:
			return date.strftime('%b %d (%a last week)')
		time_ago = date.strftime('%a') + ' last week'

	elif timedate.is_next_week(date, today):
		time_ago = date.strftime('%a') + ' next week'
	else:
		if RENDERPAGE_REFACTOR:
			if date.year == 2016:
				return date.strftime('%b %d, %Y')
			else:
				return date.strftime('%b %d')
		time_ago = timedate.time_ago(date, h=False)
		time_ago
	return '%s\n%s' % (datestring, time_ago)


if __name__=='__main__':
	today = dt.date(2016, 10, 19)
	for goodtime in (
	    #dt.datetime(2016, 9, 22,  14, 8, 30),
	    dt.date(2016, 10, 21),
	    dt.datetime(2017, 4, 27,  14, 7, 30),
	    dt.datetime(2017, 4, 28,  14, 7, 30),
	    dt.datetime(2017, 4, 25,  14, 7, 30),
	    dt.datetime(2017, 4, 24,  14, 7, 30),
	    dt.datetime(2017, 4, 23,  14, 7, 30),
	    dt.datetime(2017, 4, 22,  14, 7, 30),
	    dt.datetime(2017, 4, 21,  14, 7, 30),
	    dt.datetime(2017, 4, 14,  14, 7, 30),
	    dt.datetime(2017, 4,  5,  14, 8, 30),
	    dt.datetime(2017, 4, 14,  14, 7, 30),
	    ):
		print NEW_DATE_FORMATTER_2016(goodtime, today=today).replace('\n', ' - ')

##count_weeks = {}
##for i in range(10):
##	for d in range(i*7, (i+1)*7):
##		count_weeks[d] = i
##print count_weeks
##	pretty = timedate.pretty_day(date)
####	date_display = '%s\n%s' %\
####            (date.strftime('%a, %b %d'), timedate.pretty_day(date))
##
##	ymd = '%Y-%m-%d'
##	datestring = '%s\n%s\n%s'
##	date_display = date.strftime('%b %d, %Y')

#         (date.strftime('%b %d, %Y'), timedate.pretty_day(date), time_ago)
##		if date == dt.date.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.date.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8
##	except:
##		date_display = '%s\n%s' %\
##			    (date.strftime(date_format), timedate.pretty_day(date))
##		if date == dt.datetime.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.datetime.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8

##	return date_display