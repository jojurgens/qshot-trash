from __future__ import print_function
from __future__ import division
from qshot.qsix import basestring, long, range2, map2, reduce

import time
import os
import datetime as dt
from datetime import date, timedelta, datetime

PRINT = False

#http://strfti.me/
##class TimeObject(object):
##	def __init__(self, value):
##		import time as _time
##		import datetime as dt
##		import calendar##
##		if isinstance(value, (int, float)):
##			self.epoch = epoch
##			#self.time = _time.localtime(epoch)
##			self.datetime = datetime.combine(
##			    datetime(*self.time[0:3]), dt.time(*self.time[3:7]))
##
##		elif isinstance(value, datetime):
##			d = self.datetime = datetime
##
##			# TODO: we loose microseconds when doing this
##			# http://stackoverflow.com/questions/6999726/python-getting-millis-since-epoch-from-datetime
##			self.epoch = time_.mktime(self.datetime.timetuple())
##			#self.time = _time.localtime(self.epoch)
##
##		else:
##			raise TypeError('exxpected epoch int/float or datetime. Got %s'%type(value))

##class DateString(object):
##	#def __new__(cls, dtm):
##	#	return datetime.__new__(dtm)
##	def __init__(self, d=None):
##		d = d or datetime.now()
##		self.Day = d.strftime('%A')
##		self.day = d.strftime('%a')
##		self.Month = d.strftime('%B')
##		self.month = d.strftime('%b')
##		self.Year = d.strftime('%Y')
##		self.year = d.strftime('%Y')



##def epoch_to_datetime(epoch):
##	local_time = time.localtime(epoch)
##	return datetime.combine(
##	    datetime(*self.time[0:3]), dt.time(*self.time[3:7]))

def datetime_to_epoch(datetime_):
	# TODO: we loose microseconds when doing this
	# http://stackoverflow.com/questions/6999726/python-getting-millis-since-epoch-from-datetime
	return time.mktime(datetime_.timetuple())


def epoch_to_datetime(epoch):
	"""::

      >>> epoch = 1366972117.4811699
      >>> struct = time.localtime(epoch)
      >>> struct
      time.struct_time(tm_year=2013, tm_mon=4, tm_mday=26, tm_hour=12, tm_min=28, tm_sec=37, tm_wday=4, tm_yday=116, tm_isdst=1)
      ...
      >>> dt.datetime.combine(dt.datetime(*struct[0:3]), dt.time(*struct[3:7]))
      datetime.datetime(2013, 4, 26, 12, 28, 37, 4)
      ...
      >>> dt.datetime.fromtimestamp(time.mktime(struct)) # throws away microseconds
      datetime.datetime(2013, 4, 26, 12, 28, 37)
      ...
      >>> epoch_to_datetime(epoch)
      datetime.datetime(2013, 4, 26, 12, 28, 37, 4)
	"""
	# doct tests fail, even though they appear to be correct
	struct = time.localtime(epoch)
	return dt.datetime.combine(dt.datetime(*struct[0:3]), dt.time(*struct[3:7]))


def get_dates(files=None, epochs=None):
	""" ::

      >> get_dates(['imseq.py', 'qpath.py'])
      {'age_difference': datetime.timedelta(1, 76427, 2),
       'datetimes': [datetime.datetime(2014, 5, 7, 16, 12, 25, 2),
                     datetime.datetime(2014, 5, 5, 18, 58, 38)],
       'days': {'2014-05-05': 1, '2014-05-07': 1},
       'first': datetime.datetime(2014, 5, 7, 16, 12, 25, 2),
       'last': datetime.datetime(2014, 5, 5, 18, 58, 38),
       'newest': datetime.datetime(2014, 5, 7, 16, 12, 25, 2),
       'oldest': datetime.datetime(2014, 5, 5, 18, 58, 38)}

	This fucntion either takes a list of file paths, or a list of epochs -
	as returned by ``os.path.getmtime``
    """
	# epochs = list of file's epochs, as returned by os.path.getmtime
	if not files and not epochs:
		raise ValueError('Neither files or epochs specified')
	elif files and epochs:
		raise ValueError("Cannot pass both 'files' and 'epochs' arguments")
	if files and not epochs and isinstance(files[0], (int, long)):
		epochs = files
		files = None

	datetimes = []
	epochs = epochs or []

	#f, d, t = None, None, None
	if files:
		for f in files:
			epochs.append(os.path.getmtime(f))
			#datetimes.append(dt.datetime.combine(dt.datetime(*tm[0:3]),
			#	                             dt.time(*tm[3:7])))
##	else:
##		epochs =
##		for d in dates:
##			localtimes.append(time.localtime(d))
##	#else:
##	#	raise ValueError('files and dates not spei')
	for t in epochs:
		datetimes.append(epoch_to_datetime(t))
	#del(f, d, t)

	datetimes_sorted = sorted(datetimes)
	dict_by_day = {}
	# number of frames rendered per day
	for d in datetimes:
		date = str(d).split(' ')[0]
		dict_by_day.setdefault(date, 0)
		dict_by_day[date] += 1

	yeah = {
        'oldest': datetimes_sorted[0],
        'newest': datetimes_sorted[-1],
        'first':  datetimes[0],
        'last':   datetimes[-1],
        'days':   dict_by_day,
	    #'checked':dt.datetime.now(),
        'age_difference': datetimes_sorted[-1]-datetimes_sorted[0],
	    'datetimes':  datetimes
    }
	return yeah


##def get_dates2(files):
##	"""Similar to ``get_dates``, but uses ``scandir.DirEntry`` instances, which already contain stats``"""
##
##	# epochs = list of file's epochs, as returned by os.path.getmtime
##	if not files and not epochs:
##		raise ValueError('Neither files or epochs specified')
##	elif files and epochs:
##		raise ValueError("Cannot pass both 'files' and 'epochs' arguments")
##
##	datetimes = []
##	epochs = epochs or []
##
##	#f, d, t = None, None, None
##	if files:
##		for f in files:
##			epochs.append(os.path.getmtime(f))
##			#datetimes.append(dt.datetime.combine(dt.datetime(*tm[0:3]),
##			#	                             dt.time(*tm[3:7])))
####	else:
####		epochs =
####		for d in dates:
####			localtimes.append(time.localtime(d))
####	#else:
####	#	raise ValueError('files and dates not spei')
##	for t in epochs:
##		datetimes.append(epoch_to_datetime(t))
##	#del(f, d, t)
##
##	datetimes_sorted = sorted(datetimes)
##	dict_by_day = {}
##	# number of frames rendered per day
##	for d in datetimes:
##		date = str(d).split(' ')[0]
##		dict_by_day.setdefault(date, 0)
##		dict_by_day[date] += 1
##
##	yeah = {
##        'oldest': datetimes_sorted[0],
##        'newest': datetimes_sorted[-1],
##        'first':  datetimes[0],
##        'last':   datetimes[-1],
##        'days':   dict_by_day,
##	    #'checked':dt.datetime.now(),
##        'age_difference': datetimes_sorted[-1]-datetimes_sorted[0],
##	    'datetimes':  datetimes
##    }
##	return yeah

def time_ago(when, shortnames=False, h=True, m=True, s=True, now=None,
             suffix_past='ago', suffix_future='from now', show_days=False):
	'''Returns a ``datetime.timedelta`` as days, hours, minutes, seconds.'''
	# todo: days in the future
	import qshot.lib.helpers as hlp
	now = now or dt.datetime.now()

	if isinstance(when, basestring):
		when = dt.datetime.strptime(when, "%Y-%m-%d %H:%M:%S")
		delta = now - when

	elif type(when) is int:
		delta = now - dt.datetime.fromtimestamp(when)

	elif isinstance(when, dt.date):
		when = dt.datetime.fromordinal(when.toordinal())
		delta = now - when

	elif isinstance(when, dt.datetime):
		delta = now - when

	elif isinstance(when, dt.timedelta):
		delta = when

	elif not when:
		delta = now - now

	def plural(num, what):
		if shortnames:
			return what[0]
		return hlp.plural(num, what)

	second_diff = delta.seconds
	day_diff = delta.days
	#prinxt 'day_diff',day_diff
	"""WHY THE HELL!
	if day_diff == 0:
		return ''
	"""

	days, hours, minutes = delta.days, delta.seconds//3600, (delta.seconds//60)%60
	seconds = delta.seconds - (minutes*60)

	if days < 0:
		days = days * -1

	str_days = plural(days, 'day')
	str_hours = plural(hours, 'hour')
	str_minutes = plural(minutes, 'minute')
	str_seconds = plural(seconds, 'second')

	text = ''
	if days:
		what = ''
		count_weeks = {}
		for i in range2(10):
			for d in range2(i*7, (i+1)*7):
				count_weeks[d] = i

		if days < 21:
			text = str_days
		#elif days >= 14 and days < 21:
		#	text = '2 weeks'
		elif days >= 21 and days < 62:
			text = '%i weeks' % count_weeks[days]
			what = 'weeks'
		elif days >= 62:
			years = (days / 31) / 12
			if years >= 2:
				text = '%s years' % round(years, 1)
				if years <= 1:
					what = '1_year'
				else:
					what = 'years'
			else:
				text = '%i months' % (days // 31)
				what = 'months'
		elif h:
			text = '%s, %s' % (str_days, str_hours)
		else:
			text = str_days
	elif hours:
		if m:
			text = '%s, %s' % (str_hours, str_minutes)
		else:
			text = str_hours
	else:
		if s:
			text = '%s, %s' % (str_minutes, str_seconds)
		else:
			text = str_minutes

	if day_diff > 0:
		if show_days and what in ('weeks', 'months', '1_year'):
			return text + ' ' + suffix_past + ' (%i d)' % days
		else:
			return text + ' ' + suffix_past

	return text + ' ' + suffix_future

if __name__=='__main__':
	print('TIME AGO')
	print('TIME AGO')
	# miserable failure: @timeago-mess
	print(time_ago(dt.datetime(2019, 6, 16, 14, 32, 30),
	               dt.datetime(2019, 6, 16, 15, 9, 4)))

	now = dt.datetime(2013,5,4, 23,18,42)
	print(time_ago(dt.datetime(2013,5,4,  22,17,41), now=now))
	print(time_ago(dt.datetime(2013,5,4,  21,10,42), now=now))
	print(time_ago(dt.datetime(2013,5,4,  12,10,42), now=now))
	print(time_ago(dt.datetime(2013,5,3,  12,10,42), now=now))
	print(time_ago(dt.datetime(2013,5,2,  12,10,42), now=now))
	print(time_ago(dt.datetime(2013,5,1,  12,10,42), now=now))
	print(time_ago(dt.datetime(2013,5,14,  12,10,42), now=now))
	print()
	import qshot.lib.helpers as h
	print(h.time_ago(dt.datetime(2013,5,4,  22,17,41), now=now))
	print(h.time_ago(dt.datetime(2013,5,4,  21,10,42), now=now))
	print(h.time_ago(dt.datetime(2013,5,4,  12,10,42), now=now))
	print(h.time_ago(dt.datetime(2013,5,3,  12,10,42), now=now))
	print(h.time_ago(dt.datetime(2013,5,2,  12,10,42), now=now))
	print(h.time_ago(dt.datetime(2013,5,1,  12,10,42), now=now))
	print(h.time_ago(dt.datetime(2013,5,14,  12,10,42), now=now))


#def _return_date_or_datetime(dt.date,

def get_days_in_week(year=None, week=None, offset=0):
	'''Returns the first and last dt.date in week. Use ``offset`` to get week
	relative to the current one. Default is current week.'''
	def get_week_days(year, week):
		d = dt.datetime(year,1,1)
		if(d.weekday()>3):
			d = d+dt.timedelta(7-d.weekday())
		else:
			d = d - dt.timedelta(d.weekday())
		dlt = dt.timedelta(days = (week-1)*7)
		days = [d + dlt]
		return d + dlt,  d + dlt + dt.timedelta(days=6)

	year = year or dt.date.today().isocalendar()[0]
	week = week or dt.date.today().isocalendar()[1]
	return get_week_days(year, week+offset)

if __name__=='__main__':
	print('previous week %s' % get_days_in_week(offset=-1))
	print('this week %s' % get_days_in_week())
	print('next week %s' % get_days_in_week(offset=1))


##def days_in_month(year=None, month=None, offset=0):
##	import calendar
##	year = year or dt.date.today().year
##	month = month or dt.date.today().month
##	if offset>0 and month==12:
##		# fix this in december
##		print 'month offset error'
##	days = calendar.monthrange(year,month+offset)
##	return dt.datetime(year, month+offset, days[0]), dt.date(year, month+offset, days[1])

def days_in_month(year=None, month=None, offset=0):
	"""
    Returns tuple of first and last day in given month. Offsets may be
    applied as number of months. This takes into account 30/31 days per month
    and leap years. ::

	    >>> days_in_month(2020, 2)
	    (1, 29)
	    >>> days_in_month(2021, 2)
	    (1, 28)
    """
	from datetime import date, timedelta

	##year = year or date.today().year
	##month = month or date.today().month
	start_date = date(year, month, 1)

	if offset != 0:
		from dateutil.relativedelta import relativedelta
		offset_date = start_date + relativedelta(months=offset)
	else:
		offset_date = start_date

	# http://www.gossamer-threads.com/lists/python/python/712101#712101
	days_in_months = (None, 31, None, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

	def _leap(y):
		if y % 4: return 0
		if y % 100: return 1
		if y % 400: return 0
		return 1

	if offset_date.month==2:
		last_day = 28 + _leap(offset_date.year)
	else:
		last_day = days_in_months[offset_date.month]

	return (1, last_day)

def _not_at_all(day, max_diff, today):
	today = today or dt.datetime.now()
	time_diff = (dt.datetime.now() - day).days
	return (time_diff > max_diff or time_diff < max_diff)

def is_this_week(day, today=None):
	today = today or dt.datetime.now()
	if _not_at_all(day, 7, today):
		return False
	return day.isocalendar()[1] == dt.date.today().isocalendar()[1]

def is_last_week(day, today=None):
	today = today or dt.datetime.now()
	#if _not_at_all(day, 14, today):
	#	return False
	#return day.isocalendar()[1] == dt.date.today().isocalendar()[1]-1
	prev_week = day.isocalendar()[1]
	this_week = today.isocalendar()[1]
	return prev_week == this_week-1

def is_next_week(day, today=None):
	today = today or dt.datetime.now()
	if _not_at_all(day, 14, today):
		return False
	return day.isocalendar()[1] == dt.date.today().isocalendar()[1]+1



def pretty_day(day, h=False, **kwargs):
	if str(day).split(' ')[0] == str(dt.datetime.now()).split(' ')[0]: # ha ha cheap
		return 'Today'
	if is_this_week(day):
		return day.strftime('%A')
	elif is_last_week(day):
		return day.strftime('%A') + ' last week'
	elif is_next_week(day):
		return day.strftime('%A') + ' next week'
	else:
		return time_ago(day, h=h, **kwargs)

if __name__=='__main__':
	print('\npretty_day()')
	for day in [dt.date(2013, 8, 1),
	            dt.date(2013, 9, 1),
	            dt.date(2013, 9, 28),
	            dt.date(2013, 10, 1),
	            dt.date(2013, 10, 7),
	            dt.date(2013, 10, 13),
	            dt.date(2013, 10, 14),
	            dt.date(2013, 10, 23),
	            dt.date(2013, 11, 21)]:
			print('%s %s' % (day, pretty_day(day, h=False)))

'''
today = dt.date.today()

# this week
monday = today - dt.dt.timedelta(days=today.weekday())
sunday = monday + dt.dt.timedelta(days=6)
next_monday = today + dt.dt.timedelta(days=-today.weekday(), weeks=1)

print 'MONDAY', monday.strftime('%a, %B %d, %Y')
print 'SUNDAY', sunday.strftime('%a, %B %d, %Y')
print 'MONDAY+', next_monday.strftime('%a, %B %d, %Y')
'''

def sec2str(t, pretty=True, shortname=False, microseconds=None, decimals=None, strip_seconds=0):
	"""
	**This function is  deprecated - use `seconds_to_string`. It has a filthy bug
	whereby microseconds with leading zeroes come out wrong. For example,
	6.041 seconds is returned as 6.41.**

    Convert a float representing seconds to string.
    For example ``'1 hr, 2 min, 3 sec'`` or ``'01:02:03'``. ::

      >>> sec2str(5000)
      '1 hours, 23 minutes, 20 seconds'
      >>> sec2str(5000, shortname=True)
      '1 hr, 23 min, 20 sec'
      >>> sec2str(5000, pretty=False)
      '01:23:20'

    This is the same as: ::

      >>> t1, t2 = time.time(), time.time() + 1
      >>> time.strftime("%H:%M:%S", time.gmtime(t2-t1))+(".%03d" % (((t2-t1)-int(t2-t1))*1000))
      '00:00:05.653'

      http://code.activestate.com/recipes/511486-sec2str-hmmsssss-formatting-of-floating-point/

	If ``strip_seconds`` is 1 or larger, strip seconds if minutes has same or larger value. ::

	  >>> sec2str(61)
	  '1 minute, 1 second'
	  >>> sec2str(61, strip_seconds=1)
	  '1 minute'
    """
	if t==0:
		return '0 seconds'
	if isinstance(t, (int, long)):
		t = float(t)

	if t < 10 and microseconds is None:
		microseconds = True

	if not shortname:
		names = ['hour', 'minute', 'second', 'micro second']
	else:
		names = ['hr', 'min', 'sec', 'ms']

	if t < 0.001 and t > 0.0001:
		return pretty and '%s %s a' % (round(t, 4), names[2]) or '00:00:00'
	if t < 0.0001:
		return pretty and '0.0 %s b' % names[2] or '00:00:00'
	#prinxt t
	rediv = lambda ll,b : list(divmod(ll[0],b)) + ll[1:]
	vals = tuple(reduce(rediv,[[t*1000,],1000,60,60]))
	h,m,s,ms = [int(v) for v in vals]
	ms=round(ms,1)

	if decimals and not pretty:
		raise ValueError('decimals must be pretty')

	def plural(number, word):
		if not shortname:
			return word if number==1 else word+'s'
		return word

	text = ''
	if pretty:
		if h:
			text = '%s %s, ' % (h, plural(h, names[0]))
		if text or m:
			text += '%s %s, ' % (m, plural(m, names[1]))

		# seconds
		if s and not (strip_seconds and (m >= strip_seconds)):
			if text or s or ms :
				if microseconds and ms or ms and s=='0':
					text += '%s.%02d %s' % (s, ms, plural(s, names[2]))
				elif s:
					text += '%s %s' % (s, plural(s, names[2]))
		# screw this
		if not text and ms:
			text += '%s.%02d %s' % (s, ms, plural(s, names[2]))

		if decimals:
			if ',' in text:
				# screw this - ie '7 min, 51 sec'
				pass
			else:
				duration, suffix = text.split(' ')
				if '.' in duration:
					splat = duration.split('.')
					text = '%s.%s %s' % (splat[0], splat[1][0:decimals], suffix)
				else:
					text = '%s.0 %s' % (duration, suffix)

	elif microseconds:
		text = "%02d:%02d:%02d.%02d" % (h,m,s,ms)
	else:
		text = "%02d:%02d:%02d" % (h,m,s)
	text = text.strip()

	for basj in (', 0 minutes, ',', 0 minutes,', ', 0 seconds, ',', 0 seconds,',
	             ', 0 min, ',', 0 min,', ', 0 sec, ',', 0 sec,'):
		text = text.replace(basj, '')
	if text.endswith(','):
		text = text[:-1]
	return text

if __name__=='__main__':
	print('     0 - ' + sec2str(0))
	print('     1 - ' + sec2str(1))
	print('     2 - ' + sec2str(2))
	print('    59 - ' + sec2str(59))
	print('    60 - ' + sec2str(60))
	print('    61 - ' + sec2str(61))
	print('    61 - ' + sec2str(61, strip_seconds=1))
	print('    61 - ' + sec2str(61, strip_seconds=2))
	print('   120 - ' + sec2str(120))
	print('   121 - ' + sec2str(121))
	print('  3599 - ' + sec2str(3599))
	print('  3600 - ' + sec2str(3600))
	print(' 23600 - ' + sec2str(23600))
	print('999999 - ' + sec2str(999999))

#_TODAY = dt.date.today()

def seconds_to_string(seconds):
	if not seconds:
		return ' sec'
	elif seconds < 0:
		return 'Below zero error'
	def mss(ms):
		digits = range2(len(ms))
		digits.reverse()
		for i in digits:
			if ms[:i]=='0'*i:
				return ms[:i+1]
	import datetime as dt
	delta = dt.timedelta(seconds=seconds)
	h, m, s = str(delta).split(':')
	if '.' in s:
		s, ms = s.split('.')
	else:
		ms = 0
	h, m, s = map2(int, (h,m,s))

	if not h and not m and int(s) < 60 and ms:
		if not s:
			return '0.%s sec' % mss(ms)
		elif ms[0] != '0': # ignore less that :01 microseconds
			return '%i.%s sec' % (s, mss(ms))
		else:
			return '%i sec' % s
	if not h:
		if m and s:
			return '%i min, %i sec' % (m,s)
		elif m:
			return '%i min' % m
		elif s:
			return '%i sec' % s
		else:
			return 'error #934849'
	if h:
		hr_text = 'hours' if h>1 else 'hour'
		if m:
			return '%i %s, %i min' % (h, hr_text, m)
		else:
			return '%i %s' % (h, hr_text)
	return '0 sec'


if __name__=='__main__':
	print('-'*50)
	print('seconds_to_string')
	print('     0 - ' + seconds_to_string(0))
	print('     1 - ' + seconds_to_string(1))
	print('     2 - ' + seconds_to_string(2))
	print('    59 - ' + seconds_to_string(59))
	print('    60 - ' + seconds_to_string(60))
	print('    61 - ' + seconds_to_string(61))
	#print '    61  ' +, seconds_to_string(61, strip_seconds=1)
	#print '    61  ' +, seconds_to_string(61, strip_seconds=2)
	print('   120 - ' + seconds_to_string(120))
	print('   121 - ' + seconds_to_string(121))
	print('  3599 - ' + seconds_to_string(3599))
	print('  3600 - ' + seconds_to_string(3600))
	print(' 23600 - ' + seconds_to_string(23600))
	#FAILS: print ' ' +9999 -', seconds_to_string(999999)

if __name__=='__main__':
	print('seconds_to_string - test 2')
	for frames in (1, 12, 23, 24, 25, 26, 27, 47, 48, 49, 143, 144, 145, 146,
	               1439, 1440, 1443, 1465, 1500, 3000,
	               80000, 86399, 86400, 87900):
		seconds = float(frames) / 24
		result1 = sec2str(seconds)
		result2 = seconds_to_string(seconds)
##		print '{frames:>5} fr - {sec:>5} sec - old:{result1:>25} - new:{result2:>15} ({frames})'\
##		      .format(sec=round(seconds, 2), **locals())
		print('{result2:>15}  {frames:>5} fr, {sec:>5} sec'\
		      .format(sec=round(seconds, 2), **locals()))


def nice_day_lalala2(day):
	import datetime as dt
	from qshot.lib.helpers import time_ago
	def is_yesterday(day):
		return day.isocalendar()[1] == (_TODAY - dt.timedelta(days=1)).isocalendar()[1]
	def is_this_week(day):
		return day.isocalendar()[1] == _TODAY.isocalendar()[1]
	def is_last_week(day):
		return day.isocalendar()[1] == _TODAY.isocalendar()[1]-1
	def is_this_year(day):
		return day.isocalendar()[0] == _TODAY.isocalendar()[0]

	date = '%i' % int(day.strftime('%d'))
	ago = time_ago(day)
	timeofday = day.strftime('%H:%M')

	if str(day).split(' ')[0] == str(dt.datetime.now()).split(' ')[0]: # ha ha cheap
		return 'Today, %s' % timeofday,  ago
	elif is_yesterday(day):
		return day.strftime('%b {0}, %H:%M').format(date), 'Yesterday'
	elif is_this_week(day):
		return day.strftime('%b {0}, %H:%M').format(date), day.strftime('%A')
	elif is_last_week(day):
		return day.strftime('%b {0}').format(date), day.strftime('%A last week')
	elif is_this_year(day):
		return day.strftime('%b {0}').format(date), time_ago(day)
	else:
		return day.strftime('%b {0} %Y').format(date), time_ago(day)