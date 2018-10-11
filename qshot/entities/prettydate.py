import time
import datetime as dt
import calendar
import qshot.icons2 as qicons
import qshot.qgrid.data
import qshot.lib.timedate as timedate




class MovieDateCell(qshot.qgrid.data.Cell): # based on TaskDateCell - from movie_columns - used by Movie.date_friendly
	_lazy = True

	def set_data(self):
		tm = time.time()
		self.value = self._rowSourceData['file_date']
		self.value_sort = str(self.value)
		if self.value:
			self.value_display = self.value.strftime('%Y-%m-%d %H.%M.%S')
			self.value_grouping = self.value_display.split(' ')[0]
		else:
			self.value_display = ''
			self.value_grouping = 'No date'

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class MovieDateFriendlyCell(qshot.qgrid.data.Cell): # based on TaskDateCell - from movie_columns - Movie.used by date_exact
	_lazy = True

	def set_data(self):
		tm = time.time()
		code = self._columnConfig.code
		if code=='date_friendly':
			code = 'file_date'

		self.value = self._rowSourceData[code]
		if self.value:
			self.value_sort = str(self.value)
		else:
			self.value_sort = 'zzzzzz'

		if self.value:
			pretty_day = timedate.pretty_day(self.value)
			datestr = self.value.strftime('%Y-%m-%d %H.%M.%S')
			self.value_display = pretty_day + '\n' + datestr

			self.value_grouping = '%s (%s)' % (self.value.strftime('%B %m, %Y'),
						                       pretty_day)
		else:
			self.value_display = ''
			self.value_grouping = 'No date'

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data




class TaskDateCell(qshot.qgrid.data.Cell):
	_lazy = True

	def set_data(self):
		tm = time.time()

		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		self.value_display, icon = task_summary_pretty_date(self.value)
		self.value_grouping = self.value_display.split('\n')[0]
		if icon:
			self.pixmap = icon.getQPixmap()

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data



class TaskDateCell2(qshot.qgrid.data.Cell): # used by Shot.sched_date
	_lazy = True

##	def set_data(self):
##		tm = time.time()
##
##		self.value = self._rowSourceData.get(self._columnConfig.code)
##		self.value_sort = str(self.value)
##		if self.value:
##			self.value_display = '%s\n%s' % (self.value.strftime('%b %d'),
##			                                 NEW_DATE_FORMATTER_2016(x, self.value))
##			self.value_grouping = str(self.value.date())
##
####			if self.value.date() == dt.datetime.today().date():
####				self.pixmap = qicons.icons.calendar12.getQPixmap()
####			elif self.value.date() < dt.datetime.today().date():
####				self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
####			else:
####				self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##		else:
##			self.value_display = ''
##			self.value_grouping = 'none'
####			self.pixmap = None
##
##
##		self._time = time.time()-tm
##		return self.value_display
##	setGridDatax = set_data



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




def task_cell_pretty_date1(date, date_format='%B %d'):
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


def nicestDateSetterEver(cell):
	tm = time.time()
	colNameStupidHack = cell._columnConfig.code
	if 'Version>' not in cell._columnConfig.code:
		cell.value = cell._rowSourceData.get(colNameStupidHack)
	cell.value_sort = str(cell.value)
	if cell.value:
		cell.value_display  = THE_FINAL_DATEFORMATTER_EVER_2017(cell._columnConfig.code, cell.value)
		cell.value_sort = cell.value.strftime('%Y-%m-%d %H.%M.%S')

		# Hack: We want to sort date groups so newest goes first
		timestamp = calendar.timegm(cell.value.timetuple())
		cell.value_group_sort = timestamp * -1
		#if (dt.datetime.now() -  cell.value).days < 14:
		if '\n' in cell.value_display:
			tokens = cell.value_display.split('\n')
			tokens[0] = tokens[0].split(',')[0]
			if 'days' in tokens[1]:
				cell.value_grouping = '{0} ({1})'.format(*tokens)
			else:
				cell.value_grouping = tokens[1]
		else:
			cell.value_grouping = cell.value_display.split(',')[0]
	else:
		cell.value_display = ''
		cell.value_grouping = 'No date'
		cell.value_sort = 'zzzzzz'
		cell.value_group_sort = 'zzzzzz'

	cell._time = time.time()-tm
	return cell.value_display


def THE_FINAL_DATEFORMATTER_EVER_2017(colname, date, date_format='%b %d', today=None, RENDERPAGE_REFACTOR=True):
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