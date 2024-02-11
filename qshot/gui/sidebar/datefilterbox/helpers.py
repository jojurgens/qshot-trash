from __future__ import print_function, absolute_import
import calendar
import datetime as dt
import pprint

import qshot
from qshot.lib.helpers import days_in_week
from qshot.api import Keywords as kw
from qshot.qt import QtGui as Qtg, QtWidgets as Qtw, QtCore as Qtc
import qshot.qt.qthelpers as qth
from qshot import loggers
from qshot.gui.sidebar  import sidebar_box2
from qshot.gui.sidebar.datefilterbox.ui import sidebar_date3_ui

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
DONT explain, only show code. Python 2. Only show NEW code, not entire class. Dont try to be friendly. Don't say 'certainly'






Update the stepRange() method according to the instrcutions in comments inside method
'''
from datetime import date, timedelta
import calendar

def setDateRange(self, what, today=None):
	self.date_range_text = what
	self.enabled = True
	today = today or dt.date.today()

	if what in ('Today', 'Yesterday'):
		self.before_after = 'On'
		self.end_date_enable = False
	else:
		self.before_after = 'On/After'
	self.end_date_enable = what in ['Last Week', 'Last Month'] + self._months

	self.what = what

	if what=='Today':
		self.before_after = 'On'
		self.start_date = self.end_date = getQDate(today)
	elif what=='Yesterday':
		self.before_after = 'On'
		self.start_date = self.end_date = getQDate(today-dt.timedelta(days=1))
	elif what=='This Week':
		days = days_in_week()
		self.start_date = days[0]
		self.end_date = today
	elif what=='Last Week':
		days = days_in_week(offset=-1)
		self.start_date = days[0]
		self.end_date = days[1]
		self.end_date_enable = True
	elif what=='This Month':
		self.start_date = dt.date(today.year, today.month, 1)
		self.end_date = today
	elif what=='Last Month':
		if today.month==1:
			self.start_date = dt.date(today.year - 1, 12, 1)
			last_in_month = calendar.monthrange(self.start_date.year, 12)[-1] # 28/29, 30, 31
			self.end_date = dt.date(self.start_date.year, 12, last_in_month)
		else:
			last_month = today.month-1 or 12
			self.start_date = dt.date(today.year, last_month, 1)
			last_in_month = calendar.monthrange(today.year, last_month)[-1]
			self.end_date = dt.date(today.year, last_month, last_in_month)
	elif what=='This Year':
		self.start_date = dt.date(today.year, 1, 1)
		self.end_date = today
	else:
		items = (
			'January', 'February', 'March', 'April', 'May', 'June', 'July',
			'August', 'September', 'October', 'November', 'December'
		)
		month = items.index(what)+1
		self.start_date = dt.date(today.year, month, 1)
		last_in_month = calendar.monthrange(today.year, month)[-1]
		self.end_date = dt.date(today.year, month, last_in_month)

from dateutil.relativedelta import relativedelta
def stepRange2(self, what):
	self.date_range_text = ''
	today = date.today()
	one_day = timedelta(days=1)
	start_this_week = today - timedelta(days=today.weekday())
	start_this_month = date(today.year, today.month, 1)
	self.end_date_enable = True
	self.what = what
	self.month = ''
	self.week = ''
	self.day
	current_start, current_end = self.start_date, self.end_date
	new_start, new_end = None, None

	if what in ('today', 'yesterday', 'tomorrow', 'prev_day', 'next_day'):
		if what == 'today':
			self.start_date = today
		elif what == 'yesterday':
			self.start_date = today - one_day
		elif what == 'tomorrow':
			self.start_date = today + one_day
		elif what == 'prev_day':
			self.start_date = self.start_date - one_day
		elif what == 'next_day':
			self.start_date = self.start_date + one_day
		self.end_date = self.start_date
	else:
		if what == 'this_week':
			self.start_date = start_this_week
			self.end_date = start_this_week + timedelta(days=6)
		elif what == 'last_week':
			self.start_date = start_this_week - timedelta(days=7)
			self.end_date   = start_this_week - timedelta(days=1)
		elif what == 'this_month':
			self.start_date = start_this_month
			self.end_date   = self.start_date + timedelta(
				days = calendar.monthrange(today.year, today.month)[1] - 1
			)
		elif what == 'last_month':
			self.start_date = start_this_month - relativedelta(months=1)
			self.end_date = self.start_date + relativedelta(day=31)

		elif what in ('prev_month', 'next_month'):
			month_delta = -1 if what == 'prev_month' else 1
			year, month = self.start_date.year, self.start_date.month + month_delta
			if month < 1:
				year -= 1
				month = 12
			elif month > 12:
				year += 1
				month = 1
			self.start_date = date(year, month, 1)
			self.end_date = self.start_date + timedelta(
				days=calendar.monthrange(year, month)[1] - 1
			)
		elif what == 'prev_week': #what in ('prev_week', 'next_week'):
			# Fixme: If currently showing a month, maybe start at first week of monbth
			#start, end = self.start_date, self.end_date
			#reference_date = (
			#	self.start_date - timedelta(days=7)
			#	if what == 'prev_week'
			#	else self.end_date + timedelta(days=1)
			#)
			#self.start_date = reference_date - timedelta(days=reference_date.weekday())
			#self.end_date = self.start_date + timedelta(days=6)
			##self
			##current_date = date.today()
			self.start_date = self.start_date - relativedelta(weeks=1, weekday=0)
			self.end_date = self.start_date + relativedelta(days=6)

		elif what == 'next_week':
			current_range_is_one_month = (
				current_start.day == 1
				and (current_end + relativedelta(days=1)).month != current_end.month
			)
			if current_range_is_one_month:
				# Adjust to the start of the last week if the month changes in the middle of the last week
				last_week_start = self.end_date - relativedelta(days=self.end_date.weekday())  # Monday of the last week
				self.start_date = last_week_start
			else:
				# Move to the next week directly
				self.start_date = self.end_date + relativedelta(days=1)

			self.start_date = self.start_date - relativedelta(weekday=0)  # Ensure it's Monday of the week
			self.end_date = self.start_date + relativedelta(days=6)



##		elif what == 'next_week':
##			# First check if current date range represents an entire month, AND the
##			# month changes in the middle of the last week. If so, set week to last week.
##			# Otherwise, just step ahead to next month
##			if what == 'next_week':
##				current_range_is_one_month = (
##					current_start.day == 1
##					and (current_end + relativedelta(days=1)).month != current_end.month
##					)
##				if current_range_is_one_month:
##					# If the month changes in the last week, start selection on monday in last week of current month
##					new_start = current_end - relativedelta(weeks=self.end_date.day % 7)
##				else:
##					new_start = current_end + relativedelta(days=1)
##				new_end = self.start_date + relativedelta(days=1)
##				self.start_date, self.end_date = new_start, new_end
##



##			"""
##			reference_date = (
##			   self.start_date - relativedelta(weeks=1)
##			   if what == 'prev_week'
##			   else self.end_date + relativedelta(days=1)
##			)
##			self.start_date = reference_date - relativedelta(weekday=0)
##			self.end_date = self.start_date + relativedelta(days=6)
####		"""
##		else:
##			self

	self.before_after = 'On/After'

	self.date_range_text, self.month, self.week, self.day = decide_daterange_strings(self)

def decide_daterange_strings(self):
	today = date.today()
	this_week_start    = today - timedelta(days=today.weekday())
	this_week_end      = this_week_start + timedelta(days=6)
	start_of_last_week = this_week_start - timedelta(days=7)
	end_of_last_week   = start_of_last_week + timedelta(days=6)

	start_of_month = date(today.year, today.month, 1)
	last_day_of_month = calendar.monthrange(today.year, today.month)[1]
	end_of_month = date(today.year, today.month, last_day_of_month)

	day = week = month = range_name = ''
	start, end = self.start_date, self.end_date

	if start == end:
		# start and end represents one specific day
		day = str(start.day)

	if start.year == today.year or end.year:
		if start.weekday() == 0 and end.weekday() == 6 and (end - start).days == 6:
			week = str(start.isocalendar()[1])

	if start.year == today.year or end.year == today.year:
		if (
			start.day == 1
			and end.day == calendar.monthrange(end.year, end.month)[1]
			and start.month == end.month
		):
			month = start.strftime("%B")
	else:
		month = ''

	if start == end == today:
		range_name = 'Today'
	elif start == end == today - timedelta(days=1):
		range_name = 'Yesterday'
	elif (start, end) == (this_week_start, this_week_end):
		range_name = 'This Week'
	elif (start, end) == (start_of_last_week, end_of_last_week):
		range_name = 'Last Week'
	elif start == start_of_month and end in (today, end_of_month):
		range_name = 'This Month'
	elif start.month == (today.month - 1) or (today.month == 1 and start.month == 12):
		prev_month = today.month - 1 if today.month > 1 else 12
		year = today.year if today.month > 1 else today.year - 1
		if start == date(year, prev_month, 1) and end == date(year, prev_month, calendar.monthrange(year, prev_month)[1]):
			range_name = 'Last Month'
	return range_name, month, week, day


@classmethod
def _test(cls):
	values = {
		'before_after': u'On/After',
		'start_date': dt.date(1940, 4, 9),
		'end_date': dt.date(1945, 5, 8),
		'date_range_text': u'',
		'enabled': True,
		'end_date_enable': True,
		'filter_column': 'date',
	}
	return cls(**values) # type: BoxState

def getQDate(date):
	# fixme: Just return datetime.date if no QApplicatiom running
	from qshot.qt.QtCore import QDate
	return QDate(date.year, date.month, date.day)

def date_clause(column, operator, date, end_date=None):
	if operator=='is':
		clauses = [[column, kw.on_date,  date]]
	elif operator==kw.larger_or_equal:
		clauses = [[column, kw.larger_or_equal,  str(date)+' 00:00:00']]
		if end_date:
			clauses.append([column, kw.smaller_or_equal,  str(end_date)+' 23:59:59'])
	else:
		clauses = [[column, kw.smaller_or_equal, str(date)+' 23:59:59']]
	return clauses