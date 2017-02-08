import time
import datetime as dt
import qshot.icons2 as qicons
import qshot.qgrid2.data as qgrid_data
import qshot.lib.timedate as timedate

class MovieDateCell(qgrid_data.Cell): # based on TaskDateCell - from movie_columns - used by Movie.date_friendly
	_lazy = True

	def setCellData(self):
		tm = time.time()
		self.value = self._rowSourceData['file_date']
		self.value_sort = str(self.value)
		if self.value:
			self.value_display = self.value.strftime('%Y-%m-%d %H.%M.%S')
			self.value_grouping = self.value_display.split(' ')[0]
		else:
			self.value_display = ''
			self.value_grouping = 'No date'

		self._cellTime = time.time()-tm



class MovieDateFriendlyCell(qgrid_data.Cell): # based on TaskDateCell - from movie_columns - Movie.used by date_exact
	_lazy = True

	def setCellData(self):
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

		self._cellTime = time.time()-tm




class TaskDateCell(qgrid_data.Cell):

	def setCellData(self):
		tm = time.time()

		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		self.value_display, icon = task_cell_pretty_date1(self.value)
		self.value_grouping = self.value_display.split('\n')[0]
		if icon:
			self.pixmap = icon.getQPixmap()
		self._cellTime = time.time()-tm



class TaskDateCell2(qgrid_data.Cell): # used by Shot.sched_date
	_lazy = True

##	def setCellData(self):
##		tm = time.time()
##
##		self.value = self._rowSourceData.get(self._columnConfig.code)
##		self.value_sort = str(self.value)
##		if self.value:
##			self.value_display = '%s\n%s' % (self.value.strftime('%b %d'),
##			                                 NEW_DATE_FORMATTER_2016(self.value))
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
##		self._cellTime = time.time()-tm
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


def NEW_DATE_FORMATTER_2016(date, date_format='%b %d', today=None):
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
		datestring = datetimestr
		time_ago = 'Today'
	elif ddate == today - dt.timedelta(1):
		datestring = datetimestr
		time_ago = 'Yesterday'
	elif ddate == date.today() + dt.timedelta(1):
		time_ago = 'Tomorrow'
	elif timedate.is_this_week(date, today):
		time_ago = date.strftime('%A')
	elif timedate.is_last_week(date, today):
		time_ago = date.strftime('%A') + ' last week'
	elif timedate.is_next_week(date, today):
		time_ago = date.strftime('%A') + ' next week'
	else:
		time_ago = timedate.time_ago(date, h=False)
		time_ago
	return '%s\n%s' % (datestring, time_ago)


if __name__=='__main__':
	today = dt.date(2016, 9, 22)
	for goodtime in (
	    #dt.datetime(2016, 9, 22,  14, 8, 30),
	    dt.date(2016, 10, 21),
	    dt.datetime(2016, 10, 21,  14, 8, 30),
	    dt.datetime(2016, 10, 20,  14, 8, 30),
	    dt.datetime(2016, 10, 19,  14, 8, 30),
	    dt.datetime(2016, 10, 18,  14, 8, 30),
	    dt.datetime(2016, 10, 12,  14, 8, 30),
	    dt.datetime(2016, 10, 11,  14, 8, 30),
	    dt.datetime(2016, 10,  8,  14, 8, 30),
	    dt.datetime(2016, 10,  2,  14, 7, 30),
	    dt.datetime(2016, 10,  1,  14, 7, 30),
	    dt.datetime(2016,  9, 25,  14, 7, 30),
	    dt.datetime(2016,  9, 18,  14, 7, 30),
	    dt.datetime(2016,  9, 11,  14, 7, 30),
	    dt.datetime(2016,  9,  4,  14, 7, 30),
	    dt.datetime(2016,  8, 28,  14, 7, 30),
	    dt.datetime(2016,  8, 25,  14, 7, 30),
	    dt.datetime(2016,  8, 24,  14, 7, 30),
	    dt.datetime(2016,  8, 23,  14, 7, 30),
	    dt.datetime(2016,  8, 22,  14, 7, 30),
	    dt.datetime(2016,  8, 21,  14, 7, 30),
	    dt.datetime(2016,  8, 14,  14, 7, 30),
	    dt.datetime(2014,  5,  5,  14, 8, 30),
	    dt.datetime(2013,  7, 14,  14, 7, 30),
	    ):
		print NEW_DATE_FORMATTER_2016(goodtime, today).replace('\n', ' - ')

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