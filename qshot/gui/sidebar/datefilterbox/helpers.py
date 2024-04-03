from __future__ import print_function, absolute_import
import datetime as dt
from fnmatch import fnmatch
import logging

from qshot.api import Keywords as kw
from qshot.qt import QtGui as Qtg, QtWidgets as Qtw, QtCore as Qtc

_TEST_STATE = {
	'before_after': u'On',
	'date_range_text': u'',
	'enabled': True,
	'end_date': dt.date(1945, 5, 8),
	'end_date_enable': True,
	'filter_column': 'date',
	'start_date': dt.date(1940, 4, 9)
}

'''
ChatGPT - the world's most annoying intern
DONT explain, only show code. Python 2. Only show NEW code, not entire class. Dont try to be friendly. Don't say 'certainly'
'''
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from dateutil.rrule import MO

if 0:
	from qshot.gui.sidebar.datefilterbox.gui import BoxState
LOG = logging.getLogger(__name__)

class DateRange(object):
	def __init__(
		    self,
		    start_date = None, # type: dt.date | None
		    end_date = None, # type: dt.date | None
			today = None, # type: dt.date | None
		    **swallow
		):
		self.what            = ''
		self.date_range_text = ''
		self.start_date      = start_date
		self.end_date        = end_date
		self.month           = ''
		self.week            = None
		self.day             = None
		self._override_today = today

		if not start_date:
			self.start_date = self._override_today or dt.date.today()
		if not end_date:
			self.end_date = self._override_today or dt.date.today()

		if not start_date:
			self.start_date = dt.date.today()
		if not end_date:
			self.end_date = dt.date.today()

	def __getitem__(self, key):
		return self.__dict__[key]

	def get(self, what):
		return get_daterange(self, what)

	def last_days(self, num):
		return self.get('last_%i_days')

	def last_weeks(self, num):
		return self.get('last_%i_days')

	def last_months(self, num):
		return self.get('last_%i_days')

	def month(self, name):
		return self.get('month:%s' % name)

	def week(self, num):
		return self.get('week:%i' % num)

	def day(self, num):
		return self.get('day:%i' % num)


	@property
	def today(self):
		return self.get('today')
	@property
	def yesterday(self):
		return self.get('yesterday')
	@property
	def today(self):
		return self.get('prev_day')
	@property
	def today(self):
		return self.get('next_day')
	@property
	def this_year(self):
		return self.get('this_year')
	@property
	def this_week(self):
		return self.get('this_week')
	@property
	def last_week(self):
		return self.get('last_week')
	@property
	def next_week(self):
		return self.get('next_week')
	@property
	def prev_week(self):
		return self.get('prev_week')
	@property
	def this_month(self):
		return self.get('this_month')
	@property
	def last_month(self):
		return self.get('last_month')
	@property
	def next_month(self):
		return self.get('next_month')
	@property
	def prev_month(self):
		return self.get('last_month')

def get_daterange(self, what):
	# type: (DateRange, str) -> tuple[dt.date, dt.date]

	self.what = what
	today = self._override_today or dt.date.today()

	current_start, current_end = self.start_date, self.end_date
	new_start, new_end = None, None

	if what in ('today', 'yesterday', 'tomorrow', 'prev_day', 'next_day'):
		one_day = timedelta(days=1)
		dates = {
			'today': today,
			'yesterday': today - one_day,
			'tomorrow': today + one_day,
			'prev_day': current_start - one_day,
			'next_day': current_start + one_day
		}
		new_start2 = new_end = dates[what]
		if what == 'today':
			new_start = today
		elif what == 'yesterday':
			new_start = today - one_day
		elif what == 'tomorrow':
			new_start = today + one_day
		elif what == 'prev_day':
			new_start = current_start - one_day
		elif what == 'next_day':
			new_start = current_start + one_day
		assert new_start == new_start2
		new_end = new_start
	else:
		if any([
			fnmatch(what, x) for x in ('last_*_days', 'last_*_weeks', 'last_*_months')
			]):
			number = int(what.split('_')[1])
			new_end = today
			if 'days' in what:
				new_start = today - relativedelta(days=number-1)
			elif 'weeks' in what:
				new_start = today - relativedelta(weeks=number-1)
			elif 'months' in what:
				new_start = today - relativedelta(months=number-1)
				new_end = today

		elif what == 'this_year':
			new_start = date(today.year, 1, 1)
			new_end = date(today.year, 12, 31)

		elif what in ('this_week', 'last_week'):
			start_this_week = today - timedelta(days=today.weekday())
			if what=='this_week':
				new_start = start_this_week
				new_end   = start_this_week + timedelta(days=6)
			else:
				new_start = start_this_week - timedelta(days=7)
				new_end   = start_this_week - timedelta(days=1)

		elif what in ('this_month', 'next_mont'):
			start_this_month = date(today.year, today.month, 1)
			if what=='this_month':
				new_start = start_this_month
				new_end   = start_this_month + relativedelta(months=1) - relativedelta(days=1)
			else:
				new_start = start_this_month - relativedelta(months=1)
				new_end = new_start + relativedelta(day=31)

		elif what in ('last_month', 'prev_month', 'next_month'):
			if what  in ('prev_month', 'last_month'):
				new_start = current_start - relativedelta(months=1)
				new_start = date(new_start.year, new_start.month, 1)
			else:
				new_start  = current_start + relativedelta(months=1)
				new_start  = date(new_start.year, new_start.month, 1)
			new_end = new_start + relativedelta(months=1) - relativedelta(days=1)

		elif what in ('last_week', 'prev_week'):
			new_start = current_start - relativedelta(weeks=1, weekday=0)
			new_end = new_start + relativedelta(days=6)

		elif what == 'next_week':
			current_range_is_one_month = (
				current_start.day == 1
				and (current_end + relativedelta(days=1)).month != current_end.month
			)
			if current_range_is_one_month:
				# Adjust to the start of the last week if the month changes in the middle of the last week
				last_week_start = (
					current_end - relativedelta(days=current_end.weekday())
					)  # Monday of the last week
				new_start = last_week_start
			else:
				# Move to the next week directly
				new_start = current_end + relativedelta(days=1)
			new_end = new_start + relativedelta(days=6)

		elif what in ('month:', 'week:', 'day:'):
			# User probably set combo to first empty selection. Just shift it one
			# day to avoid hassle witgh date range string (see below). Deal with
			# this later...)
			new_start, new_end = current_start, current_end + relativedelta(days=1)

		elif what.startswith('month:'):
			month_name = what.split(':')[1]
			new_start = dt.datetime.strptime(
				"1 %s %s" % (month_name, current_start.year), "%d %B %Y"
			).date()
			new_end = new_start + relativedelta(months=1, days=-1)

		elif what.startswith('week:'):
			week_number = what.split(':')[1]
			new_start = dt.datetime.strptime(
				"%s-W%s" % (current_start.year, week_number) + '-1',
				"%Y-W%W-%w"
			).date()
			new_end = new_start + timedelta(days=6)

		elif what.startswith('day:'):
			value = what.split(':')[1]
			new_start = dt.date(current_start.year, current_start.month, int(value))
			new_end = new_start

		elif what.startswith('start_date:'):
			new_start = dt.datetime.strptime(what.split(':')[1], '%Y-%m-%d').date()
			if current_end < new_start:
				new_end = new_start
			else:
				new_end = current_end

		elif what.startswith('end_date:'):
			new_end = dt.datetime.strptime(what.split(':')[1], '%Y-%m-%d').date()
			if current_start > new_end:
				new_start = new_end
			else:
				new_start = current_start
		else:
			raise Exception('Unknown argument: %s' % what)

	if not new_start or not new_end:
		raise Exception('Date not set')

	self.start_date = new_start
	self.end_date = new_end
	self.end_date_enable = True
	# new_start.strftime('%a %d %b'), new_end.strftime('%a %d %b')

	strings = get_daterange_strings(self)
	self.date_range_text, self.month, self.week, self.day = strings

	if what in what in (
		'last_2_days', 'last_3_days', 'last_2_weeks', 'last_3_weeks',
		'last_2_months', 'last_3_months'
		):
		self.date_range_text = ' '.join([x.capitalize() for x in what.split('_')])

	LOG.debug(
		"get_daterange('{what}'): range:'{date_range_text}',"
		" month:'{month}', week:{week}, day:{day}"
		.format(**self.__dict__)
	)

def get_daterange_strings(self):
	today = date.today()
	this_week_start    = today              - relativedelta(weekday=MO(-1))
	this_week_end      = this_week_start    + relativedelta(days=6)
	start_of_last_week = this_week_start    - relativedelta(weeks=1)
	end_of_last_week   = start_of_last_week + relativedelta(days=6)

	start_of_month = today.replace(day=1)
	end_of_month = today.replace(day=1) + relativedelta(months=1, days=-1)

	day = week = month = range_name = ''
	start, end = self.start_date, self.end_date

	if start == end:
		day = str(start.day)

	if start.weekday() == 0 and end.weekday() == 6 and (end - start).days == 6:
		week = str(start.isocalendar()[1])

	if start.day == 1 and end == start + relativedelta(months=1, days=-1):
		month = start.strftime("%B")

	if start == end == today:
		range_name = 'Today'
	elif start == end == today - relativedelta(days=1):
		range_name = 'Yesterday'
	elif start == end == today + relativedelta(days=1):
		range_name = 'Tomorrow'
	elif (start, end) == (this_week_start, this_week_end):
		range_name = 'This Week'
	elif (start, end) == (start_of_last_week, end_of_last_week):
		range_name = 'Last Week'
	elif start == start_of_month and end in (today, end_of_month):
		range_name = 'This Month'
	elif (
		start == start_of_month - relativedelta(months=1)
		and end == start + relativedelta(months=1, days=-1)
		):
		range_name = 'Last Month'
	elif start == today - relativedelta(days=1) and end == today:
		range_name = 'Last 2 Days'
	elif start == today - relativedelta(days=2) and end == today:
		range_name = 'Last 3 Days'
	elif start == start_of_last_week and end == this_week_start - relativedelta(days=1):
		range_name = 'Last 2 Weeks'
	elif start == start_of_last_week - relativedelta(weeks=1) and end == start_of_last_week - relativedelta(days=1):
		range_name = 'Last 3 Weeks'
	elif start == start_of_month - relativedelta(months=1) and end == start_of_month - relativedelta(days=1):
		range_name = 'Last 2 Months'
	elif start == start_of_month - relativedelta(months=2) and end == start_of_month - relativedelta(months=1, days=-1):
		range_name = 'Last 3 Months'

	return range_name, month, week, day
