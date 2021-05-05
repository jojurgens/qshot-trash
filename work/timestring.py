from __future__ import division
from __future__ import print_function
from qsix import *

from datetime import date, datetime, timedelta
from timedate import days_in_month

NOW = datetime.now()
delta = NOW - (NOW - timedelta(days=390))


from dateutil.relativedelta import relativedelta
diff = relativedelta(date(2020, 12, 29), date(2020, 01, 29))


def _print_relativedelta(delta):
	values = (
	    'year:  %i' % delta.years,
	    'months:  %i' % delta.months,
	    'days:  %i' % delta.days,
	    'hours:  %i' % delta.hours,
	    'months:  %i' % delta.minutes,
	    'seconds:  %i' % delta.seconds,
	    'microseconds: %i' % delta.microseconds)
	print('\n'.join(values))

def _plural_str(value, word):
	if value == 1:
		return '%s %s' % (value, word)
	else:
		return '%s %ss' % (value, word)

def timestr(start, end=None, precision=2):
	if end is None:
		delta = relativedelta(datetime.now(), start)
	elif start > end:
		delta = relativedelta(start, end)
	else:
		delta = relativedelta(end, start)

	year = delta.years
	months = delta.months
	days = delta.days
	hours = delta.hours
	minutes = delta.minutes
	seconds = delta.seconds

	bananas = [(year, 'year'), (months, 'month'),  (days, 'day'),
	           (hours, 'hour'), (minutes, 'minute'), (seconds, 'second')]

	result = []
	if precision==1:
		for value, suffix in bananas:
			if value:
				if suffix=='year' and months > 5:
					result = [(value+0.5, suffix)]
					break
				elif suffix=='month' and days >= 14 and months < 3:
					result = [(value+0.5, suffix)]
					break
				elif suffix=='day' and hours >= 12 and days < 3:
					result = [(value+0.5, suffix)]
					break
				elif suffix=='hour' and minutes >= 30:
					result = [(value+0.5, suffix)]
					break
				elif suffix=='minute' and seconds >= 30:
					result = [(value+0.5, suffix)]
					break
				elif suffix=='second' and seconds < 1 and delta.microseconds>=1000:
					micro = delta.microseconds / 100000
					result = [(round(value + micro, 2), suffix)]
					break
				elif suffix=='second' and seconds < 11 and delta.microseconds>=10000:
					micro = delta.microseconds / 100000
					result = [(round(value + micro, 2), suffix)]
					break
				else:
					result = [(value, suffix)]
					break
	elif precision==2:
		count = 0
		for i, (value, suffix) in enumerate(bananas):
			if value:
				#if i<6 and bananas[i+1][0]: #  suffix!='microseconds' and
				#	result = [(vae3e3232elue, suffix), bananas[i+1]]
				#	break
				if suffix=='second' and delta.microseconds>=10000 and not result:
					micro = delta.microseconds / 100000
					result = [(round(value + micro, 2), suffix)]
					break
				else:
					result.append((value, suffix))
			if result:
				count += 1
				if count==2:
					break
	else:
		count = 0
		for i, (value, suffix) in enumerate(bananas):
			if value:
				if i > 3:
					return timestr(start, end, precision=2)
				if bananas[i+1][0] and bananas[i+2][0]:
					result = [(value, suffix), bananas[i+1], bananas[i+2]]
					break
				elif bananas[i+1][0]:
					result = [(value, suffix), bananas[i+1]]
					break
				else:
					result = [(value, suffix)]
					break


	words = [_plural_str(*x) for x in result]
	#print(', '.join(words))
	return(', '.join(words))


NOW = datetime(2021, 1, 1, 17, 29, 00)

def _delta(years=None, months=None, weeks=None, days=None,
           hours=None, minutes=None, seconds=None, microseconds=None):
	args = dict((k, v) for k, v in viewitems(locals().copy()) if v)
	return NOW - timedelta(**args)

timestr(datetime(2021, 1, 1, 12, 0, 0),
        datetime(2021, 1, 1, 11, 29, 25))

assert timestr(datetime(2021, 1, 2, 12, 0, 0),
               datetime(2021, 1, 1, 11, 29, 25),
               precision=2) == '1 day, 30 minutes'

assert '10 seconds'                == timestr(_delta(seconds=10, microseconds=100), NOW, precision=1)
assert '54 seconds'                == timestr(_delta(seconds=54, microseconds=10000), NOW, precision=1)
assert '54.1 seconds'              == timestr(_delta(seconds=54, microseconds=10000), NOW, precision=2)

minutes = _delta(minutes=1, seconds=23, microseconds=12000)
assert '1 minute'             == timestr(minutes, NOW, precision=1)
assert '1 minute, 23 seconds' == timestr(minutes, NOW, precision=2)
assert '1 minute, 23 seconds' == timestr(minutes, NOW, precision=3)
assert '1 hour, 1 minute, 23 seconds' == timestr(_delta(hours=1, minutes=1, seconds=23, microseconds=12000), NOW, precision=3)
assert '1 day, 1 hour, 23 minutes'    == timestr(_delta(days=1, hours=1, minutes=23), NOW, precision=3)
assert '1 day, 1 hour'                == timestr(_delta(days=1, hours=1, seconds=23), NOW, precision=3)


assert '13 hours'   == timestr(_delta(hours=13), NOW, precision=2)
assert '13.5 hours' == timestr(_delta(hours=13, minutes=33), NOW, precision=1)
assert '13 hours, 33 minutes' == timestr(_delta(hours=13, minutes=33), NOW, precision=2)
timestr(_delta(hours=13, minutes=33), NOW, precision=1)

assert timestr(_delta(days=415, hours=13, minutes=33), NOW, precision=2) == '1 year, 1 month, 19 days'

def days(d, h=None, m=None, s=None, ms=None):
	return NOW - timedelta(days=d)#, hours=h, seconds=s)

timestr(NOW - timedelta(days=1), NOW, precision=1)
timestr(NOW - timedelta(days=1, hours=13), NOW, precision=2)
timestr(NOW - timedelta(days=1, hours=13), NOW, precision=1)
timestr(NOW - timedelta(days=1, hours=33), NOW, precision=2)
timestr(days(30), NOW, precision=1)
timestr(days(31), NOW, precision=1)
timestr(days(32), NOW, precision=2)
timestr(days(45), NOW, precision=1)
timestr(days(365), NOW, precision=1)
timestr(days(365), NOW, precision=2)
timestr(days(366), NOW, precision=1)
timestr(days(366), NOW, precision=2)

print(timestr(datetime(2019, 5, 21), precision=2))
print(timestr(datetime(2019, 5, 21), precision=3))
print(timestr(datetime(2019, 10, 1)))

