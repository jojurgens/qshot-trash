import time
import datetime as dt
#http://strfti.me/
##class TimeObject(object):
##	def __init__(self, value):
##		import time as _time
##		import datetime as dt
##		import calendar##
##		if isinstance(value, (int, float)):
##			self.epoch = epoch
##			#self.time = _time.localtime(epoch)
##			self.datetime = dt.datetime.combine(
##			    dt.datetime(*self.time[0:3]), dt.time(*self.time[3:7]))
##
##		elif isinstance(value, dt.datetime):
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
##	#	return dt.datetime.__new__(dtm)
##	def __init__(self, d=None):
##		d = d or dt.datetime.now()
##		self.Day = d.strftime('%A')
##		self.day = d.strftime('%a')
##		self.Month = d.strftime('%B')
##		self.month = d.strftime('%b')
##		self.Year = d.strftime('%Y')
##		self.year = d.strftime('%Y')



def epoch_to_datetime(epoch):
	local_time = time.localtime(epoch)
	return dt.datetime.combine(
	    dt.datetime(*self.time[0:3]), dt.time(*self.time[3:7]))

def datetime_to_epoch(datetime_):
	# TODO: we loose microseconds when doing this
	# http://stackoverflow.com/questions/6999726/python-getting-millis-since-epoch-from-datetime
	return time.mktime(self.datetime.timetuple())

##import time as time_
##import datetime as dt
##a = TimeObject(epoch=time_.time())
##print a.epoch, a.datetime, a.time
##
##b = TimeObject(datetime=a.datetime)
##print b.epoch, b.datetime, b.time

##def time_ago(when, suffix='ago', shitFuck_on_one=True, now=None):
##	"""
##	Get a datetime object or a int() Epoch timestamp and return a
##	pretty string like 'an hour ago', 'Yesterday', '3 months ago',
##	'just now', etc
##
##	Adapted from http://stackoverflow.com/questions/1551382/python-user-friendly-time-format
##	"""
##	from datetime import datetime
##	from datetime import timedelta
##	import time
##	from qshot.lib.helpers import plural
##	now = now or datetime.now()
##
##	suffix = suffix and ' '+suffix.strip() or ''
##
##	if isinstance(when, basestring):
##		when = datetime.strptime(when, "%Y-%m-%d %H:%M:%S")
##		diff = now - when
##	elif type(when) is int:
##		diff = now - datetime.fromtimestamp(when)
##	elif isinstance(when,datetime):
##		diff = now - when
##	elif isinstance(when, timedelta):
##		diff = when
##	elif not when:
##		diff = now - now
##
##	second_diff = diff.seconds
##	day_diff = diff.days
##
##	if day_diff < 0:
##		return ''
##
##	if day_diff == 0:
##		if second_diff < 60:
##			return plural(second_diff, 'second') + suffix
##		if second_diff < 3600:
##			return plural(( second_diff / 60 ), 'minute') + suffix
##		if second_diff < 7200:
##			return plural(( second_diff / 3600 ), 'hour') + suffix
##
##	if day_diff == 1:
##		return "Yesterday"
##	if day_diff < [14,7][shitFuck_on_one]:
##		return str(day_diff) + " days " + suffix
##	if day_diff < [62,31][shitFuck_on_one]:
##		return plural((day_diff/7), 'week') + suffix
##	if day_diff < 365:
##		return plural((day_diff/30), 'month') + suffix
##	return plural((day_diff/365), 'year') + suffix



def time_ago(when, shortnames=False, h=True, m=True, s=True, now=None):
	'''Returns a ``datetime.timedelta`` as days, hours, minutes, seconds.'''
	# todo: days in the future
	import datetime as dt
	import qshot.lib.helpers as h
	now = now or dt.datetime.now()

	if isinstance(when, basestring):
		when = datetime.strptime(when, "%Y-%m-%d %H:%M:%S")
		delta = now - when
	elif type(when) is int:
		delta = now - datetime.fromtimestamp(when)
	elif isinstance(when,dt.datetime):
		delta = now - when
	elif isinstance(when, timedelta):
		delta = when
	elif not when:
		delta = now - now

	def plural(num, what):
		if shortnames:
			return what[0]
		return h.plural(num, what)

	second_diff = delta.seconds
	day_diff = delta.days

	if day_diff < 0:
		return ''

	days, hours, minutes = delta.days, delta.seconds//3600, (delta.seconds//60)%60
	seconds = delta.seconds - (minutes*60)

	str_days = plural(days, 'day')
	str_hours = plural(hours, 'hour')
	str_minutes = plural(minutes, 'minute')
	str_seconds = plural(seconds, 'second')

	if days:
		if h:
			return '%s, %s' % (str_days, str_hours)
		else:
			return str_days
	elif hours:
		if m:
			return '%s, %s' % (str_hours, str_minutes)
		else:
			return str_hours
	else:
		if s:
			return '%s, %s' % (str_minutes, str_seconds)
		else:
			return str_minutes


now = dt.datetime(2013,5,4, 23,18,42)
print time_ago(dt.datetime(2013,5,4,  22,17,41), now=now)
print time_ago(dt.datetime(2013,5,4,  21,10,42), now=now)
print time_ago(dt.datetime(2013,5,4,  12,10,42), now=now)
print time_ago(dt.datetime(2013,5,3,  12,10,42), now=now)
print time_ago(dt.datetime(2013,5,2,  12,10,42), now=now)
print time_ago(dt.datetime(2013,5,1,  12,10,42), now=now)
print time_ago(dt.datetime(2013,5,14,  12,10,42), now=now)

##def date_pretty(date):
##	now = dt.date.now()

'''
today = dt.date.today()

# this week
monday = today - dt.timedelta(days=today.weekday())
sunday = monday + dt.timedelta(days=6)
next_monday = today + dt.timedelta(days=-today.weekday(), weeks=1)

print 'MONDAY', monday.strftime('%a, %B %d, %Y')
print 'SUNDAY', sunday.strftime('%a, %B %d, %Y')
print 'MONDAY+', next_monday.strftime('%a, %B %d, %Y')
'''

def sec2str(t, pretty=True, shortname=False, microseconds=None, decimals=None):
	'''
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
	'''
	if isinstance(t, (int, long)):
		t = float(t)

	if t<10 and microseconds is None:
		microseconds = True

	if not shortname:
		names = ['hours', 'minutes', 'seconds', 'micro seconds']
	else:
		names = ['hr', 'min', 'sec', 'ms']

	if t<0.001 and t>0.0001:
		return pretty and '%s %s a' % (round(t, 4), names[2]) or '00:00:00'
	if t<0.0001:
		return pretty and '0.0 %s b' % names[2] or '00:00:00'
	#print t
	rediv = lambda ll,b : list(divmod(ll[0],b)) + ll[1:]
	vals = tuple(reduce(rediv,[[t*1000,],1000,60,60]))
	h,m,s,ms = [int(v) for v in vals]
	ms=round(ms,1)

	if decimals and not pretty:
		raise ValueError('decimals must be pretty')

	text = ''
	if pretty:
		if h:
			text = '%s %s, ' % (h, names[0])
		if text or m:
			text += '%s %s, ' % (m, names[1])
		if text or s or ms :
			if microseconds and ms or ms and s=='0':
				text += '%s.%02d %s' % (s, ms, names[2])
			else:
				text += '%s %s' % (s, names[2])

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

	return text