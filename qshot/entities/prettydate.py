import time
import datetime as dt
import calendar
import warnings
import qshot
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
		date = dt.datetime(1900, 1, 1, 0, 0, 0)

	cellData = {
	    'value': date,
	    'display': THE_FINAL_DATEFORMATTER_EVER_2017(colConfigX.code, date),
	    'cellData-hello':   'weo3e1',
	    'sort': date.strftime('%Y-%m-%d %H.%M.%S')
	    }

	# Hack: We want to sort date groups so that newest goes first
	timestamp = calendar.timegm(date.timetuple())
	cellData['groupSort'] = timestamp * -1
	#if (dt.datetime.now() -  date).days < 14:

	tokens = cellData['display'].split('\n')
	tokens[0] = tokens[0].split(',')[0]
	if 'days' in tokens[1]:
		cellData['group'] = '{0} ({1})'.format(*tokens)
	else:
		cellData['group'] = tokens[1]
	return cellData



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
		cell.value_display  = THE_FINAL_DATEFORMATTER_EVER_2017(cell._columnConfig.code, cell.value)
		cell.value_sort = cell.value.strftime('%Y-%m-%d %H.%M.%S')

		# Hack: We want to sort date groups so newest goes first
		timestamp = calendar.timegm(cell.value.timetuple())
		cell.value_group_sort = timestamp * -1
		#if (dt.datetime.now() -  cell.value).days < 14:
		tokens = cell.value_display.split('\n')
		tokens[0] = tokens[0].split(',')[0]
		if 'days' in tokens[1]:
			cell.value_grouping = '{0} ({1})'.format(*tokens)
		else:
			cell.value_grouping = tokens[1]
	else:
		cell.value_display = ''
		cell.value_grouping = 'No date'
		cell.value_sort = 'zzzzzz'
		cell.value_group_sort = 'zzzzzz'

	cell._time = time.time()-tm
	return cell.value_display


def THE_FINAL_DATEFORMATTER_EVER_2017(colname, date, today=None, RENDERPAGE_REFACTOR=True):
	"""This is gonna be the one and only, man!"""
	if not date:
		return ''
	if isinstance(date, dt.datetime):
		ddate = date.date()
	elif isinstance(date, dt.date):
		ddate = date
		date = dt.datetime.combine(date, dt.datetime.min.time())
	else:
		if qshot.database_config.sqlite:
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
		time_ago = timedate.time_ago(date, h=False)

	else:
		datestring = date.strftime('%b %d, %Y')
		time_ago = timedate.time_ago(date, h=False)

	if time_ago:
		return '%s\n%s' % (datestring, time_ago)
	else:
		return datestring


if __name__=='__main__':
	today = dt.datetime.now()
	for goodtime in (
	    today,
	    today + dt.timedelta(days=-2000),
	    today + dt.timedelta(days=-450),
	    today + dt.timedelta(days=-365),
	    today + dt.timedelta(days=-60),
	    today + dt.timedelta(days=-27),
	    today + dt.timedelta(days=-14),
	    today + dt.timedelta(days=-7),
	    today + dt.timedelta(days=-3),
	    today + dt.timedelta(days=-1),
	    today + dt.timedelta(days=1),
	    today + dt.timedelta(days=7),
	    today + dt.timedelta(days=32)
	    ):
		print THE_FINAL_DATEFORMATTER_EVER_2017('', goodtime, today=today).replace('\n', ' - ')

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