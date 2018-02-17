# -*- coding: utf-8-*-

'''Bunch of general purpose tools.'''

import os, sys, time
from fnmatch import fnmatch

def __lists():pass

def list_unique(data, preserve_order=True, idfun=None):
	'''Remove duplicate entries from list.

	http://www.peterbe.com/plog/uniqifiers-benchmark'''

	if not preserve_order:
		unique = {}
		for d in data :
			unique[d] = 1
		return unique.keys()

	if idfun is None:
		def idfun(x): return x

	seen = {}
	result = []
	for item in data:
		marker = idfun(item)
		if marker in seen: continue
		seen[marker] = 1
		result.append(item)
	return result


def list_cleanup(data, unique=True, remove_none=True, sort=True):# sortNumeric
	'''Cleans a ``list`` of duplicates and items with value None or ''

    :param list data: The ``list`` to act upon.
    :param bool unique: Remove duplicate entries. Default True.
    :param bool remove_none: Remove items with value ``None`` or ``""``. Default True.
    :param bool sort: Sort list. Default True.
	'''

	if unique:
		data=list_unique(data)
	if remove_none:
		data = [item for item in data if item is not None and item is not '']
	if sort:
		data.sort()
	return data


def natural_sort( l ):
	"""
	Sort the given list alphanumerically, the way that humans expect. ::

	  >>> data = 'a01 A002 a3 a0004a a05 a05.5 a06a a7a'.split(' ')
	  >>> sorted(data)
	  ['a0004a', 'a002', 'a01', 'a05', 'a05.5', 'a06a', 'a3', 'a7a']
	  >>> natural_sort(data)
	  ['a01', 'a002', 'a3', 'a0004a', 'a05', 'a05.5', 'a06a', 'a7a']

	http://www.blog.pythonlibrary.org/2012/01/07/reportlab-converting-hundreds-of-images-into-pdfs/
	"""
	import re
	convert = lambda text: int(text) if text.isdigit() else text
	alphanum_key = lambda key: [ convert(c) for c in re.split('([0-9]+)', key.lower()) ]
	return sorted(l, key = alphanum_key)

# natural sort a dict:
##	nicesort = natural_sort([x['code'] for x in self.sequences])
##	seqs = dict((q['code'], q) for q in self.sequences)
##	self.sequences = [seqs[q] for q in nicesort]

def flatten(x):
	"""
    Flatten a list of lists recursively.

       >>> flatten([1, 2, [3, [3, 4, 5], 6], [[7]]])
       [1, 2, 3, 3, 4, 5, 6, 7]

    http://stackoverflow.com/questions/2158395/flatten-an-irregular-list-of-lists-in-python
    """
	result = []
	for el in x:
		if hasattr(el, "__iter__") and not isinstance(el, basestring):
			result.extend(flatten(el))
		else:
			result.append(el)
	return result


def group_ranges(numbers):
	"""
    Groups a series of numbers into ranges.::

      >>> group_ranges([1,2,3,6,7,8,11])
      [[1, 2, 3], [6, 7, 8], [11]]

	Use ``range_str`` instaed to get a string formatted like this: **1-3,6-8,11**
    """
	def _group(numbers):
		from itertools import groupby, count
		def as_range(iterable): # not sure how to do this part elegantly
			l = list(iterable)
			return l
		ranges = groupby(numbers,
			             key=lambda n, c=count(): n-next(c))
		return as_range, ranges

	as_range, ranges = _group(numbers)
	return [as_range(g) for _,g in ranges]


def range_str(*numbers):
	'''Given a list containing lists of numbers, returns a formatted string.::

	  >>> range_str(1,2,4,5)
	  '1-2, 4-5'
	  >>> range_str([1,7], 8, 11,12, [18,19,20])
	  '1, 7, 11-12, 18-20'
	  >>> range_str([1,2,3,4,10,11,12])
	  '1-4, 10-12'
	  >>> range_str(1,4, [2,3], [5, 11,10)
	  '1-5, 10-11'
	  >>> range_str(1,6, [2,3], [5, [11,10]])
	  '1-3, 5-6, 10-11'

	'''
	numbers = flatten(numbers)
	numbers = sorted(set(numbers))
	ranges = group_ranges(numbers)

	range_strs = []
	for r in ranges:
		if isinstance(r, (int,long,float)):
			r = [r]
		if len(r)==1:
			range_strs.append(str(r[0]))
		else:
			range_strs.append('{0}-{1}'.format(r[0], r[-1]))
	return ', '.join(range_strs)


def __string():pass

def str_random(min_length=5, max_length=12, lowercase=False, prefix='', suffix=''):
	import string, random
	text = ''.join(random.choice(string.letters) \
		           for i in xrange(random.randint(min_length,max_length)))
	if lowercase:
		text = text.lower()
	if prefix:
		text = '%s%s' % (prefix, text)
	if suffix:
		text = '%s%s' % (text, suffix)
	return text


def strip_silly(text, scandinavian=False):
	'''Return string with all none-English letters removed.'''
	replaceStrings = {
		u'à': 'a',
		u'á': 'a',
		u'â': 'a',
		u'ã': 'a',
		u'ä': scandinavian and 'ae' or 'e',
		u'å': scandinavian and 'aa' or 'a',
		u'æ': scandinavian and 'ae' or 'e',
		u'ç': 'c',
		u'è': 'e',
		u'é': 'e',
		u'ê': 'e',
		u'ë': 'e',
		u'ì': 'i',
		u'í': 'i',
		u'î': 'i',
		u'ï': 'i',
		u'ð': 'o',
		u'ñ': 'n',
		u'ò': 'o',
		u'ó': 'o',
		u'ô': 'o',
		u'ö': scandinavian and 'oe' or 'o',
		u'ø': scandinavian and 'oe' or 'o',
		u'ù': 'u',
		u'ú': 'u',
		u'û': 'u',
		u'ü': 'u',
		u'ý': 'y',
		u'þ': 'p',
		u'ÿ': 'y',
		u'ß': 'ss'
	}
	replaceStrings_upper = {}
	for k, v in replaceStrings.items():
		replaceStrings_upper[k.upper()] = v.upper()

	safeText = []
	for c in text:
		if c in replaceStrings.keys():
			safeText.append(replaceStrings[c])
		elif c in replaceStrings_upper.keys():
			safeText.append(replaceStrings_upper[c])
		else:
			safeText.append(c)

	return ''.join(safeText)


def str_safe(text, replace='_', allow='_.', scandinavian=False):
	'''Return string with all evil characters removed. Allows azAZ_.09'''
	import string
	safe_chars = string.ascii_letters + string.digits + allow

	for bof in (', ', ' - ', '. ', '; ', ': '):
		text = text.replace(bof, replace+replace)
	text = text.replace('  ', replace)
	#text = text = replace(' ', '_')

	text = strip_silly(text, scandinavian=scandinavian)
	safe_text = []
	for c in text:
		if c in safe_chars:
			safe_text.append(c)
		else:
			safe_text.append(replace)

	# py25 only?
	# text=''.join([char if char in safe_chars else replace for char in text])
	safe_text = ''.join(safe_text)
	safe_text = safe_text.replace('__','_')
	return safe_text

##assert str_safe('abc') == 'abc'
##assert str_safe('abc def') == 'abc_def'
##assert str_safe('abc, def') == 'abc_def'
##assert str_safe(u'Elkjøp') == 'Elkjop'
##assert str_safe(u'Elkjøp', scandinavian=True).lower() == 'elkjoep'

def unicode_hack(text, replace='#'):
	try:
		#text = str(text)
		return unicode(text)
	except:
		textx = []
		for x in text:
			try:
				textx.append(str(x))
			except:
				textx.append(replace)
		text = u''.join(textx)
	return text


def plural(value, word, plural=None):
	"""
    Prints number of something. Singular if just 1, plural if more.

    :param int value:
      The value to print
    :param str word:
      The word to print
    :param str plural: (optional).
      The plural form of the word. If None, an *s* is just added to the word.

    Example: ::

        >>> plural(1, 'entity') # hack: words ending with 'y' are automatically converted to 'ies' when multi
        '1 entity'
        >>> plural(2, 'entity')
        '2 entities'
        >>> plural(2, 'wordWithStrangePluralForm', 'wordWithStrangePluralFormyeses')
        '2 wordWithStrangePluralFormyeses'
    """
	if value==1:
		return str(value)+' '+word
	else:
		if plural: # plural form defined
			return str(value)+' '+plural
		else:
			return str(value)+' '+str_plural(word)
	return word
#re.findall('[A-Z][^A-Z]*', typ)

def str_plural(word):
	_word = word.lower()
	if _word.endswith('y') and word[-2].lower() in ('a','e','i','o','u','y'):
		return '%ss' % word # days monkeys

	#if _word.endswith('y'):
	#	return '%ses' % word

	if any([_word.endswith(x) for x in 'sxz']) or _word.endswith('ch'):
		return '%ses' % word

	if any([_word.endswith(x) for x in 'y']):
		return '%sies' % word[:-1]

	return '%ss' % word

def wordwrap(text, width=79, remove_existing_breaks=False):
	"""
    A word-wrap function that preserves existing line breaks and most spaces in
    the text. Expects that existing line breaks are posix newlines (\n).

    http://code.activestate.com/recipes/148061/
    """
	if remove_existing_breaks:
		text =  text.replace('\n\n','\r\r')
		text =  text.replace('\n',' ')
		text =  text.replace('\r\r','\n\n')
		text = ' '.join([x.strip() for x in text.split(' ') if x])
	return reduce(lambda line, word, width=width: '%s%s%s' %
		          (line,
		           ' \n'[(len(line)-line.rfind('\n')-1
		                  + len(word.split('\n',1)[0]
		                        ) >= width)],
		           word),
		          text.split(' ')
		          )


def dict_update(orig, new):
	"""Add data to dict, exluding keys that already exist"""
	for k, v in new.items():
		if k not in orig:
			orig[k] = v
	return orig

def dict_remove(dct, *keys):
	"""Remove given keys from dict"""
	for k in keys:
		if k in dct:
			dct.pop(k)
	return dct

def __date_time(): pass

class TimeFloat(float):
	"""
    Usage: ::

       >> from qshot.lib.qpath import Path
       >> p = Path('c:/Python25/python.exe')

       >> p.created()
       1176879088.0

       >> p.created().datetime
       datetime.datetime(2007, 4, 18, 8, 51, 28, 2)

       >> p.created().time
       (2007, 4, 18, 8, 51, 28, 2, 108, 1)

       >> p.created().str
       '2007-04-18 08:51:28'

       >> p.created().filename
       '2007-04-18_08.51.28' # strig that is safe to use in filename

       >> p.created().format('%A, %d %B, %Y')
       'Wednesday, 18 April, 2007'

       >> p.created().str('A, d B, Y')
       'Wednesday, 18 April, 2007'

    See http://docs.python.org/library/time.html#time.strftime for formatting options.
    """

	def __new__(self, value):
		return float.__new__(self, value)

	def __init__(self, value):
		self._str = self.str
		self._format = format

	def __str__(self):
		return self.str

	#def __add__(self, more):
	#	return self.__class__(self.datetime + more)

	@property
	def float(self):
		return float(self)

	@property
	def time(self):
		import time
		return time.localtime(self)

	@property
	def datetime(self):
		import datetime as dt
		tm = self.time
		return dt.datetime.combine(dt.datetime(*tm[0:3]), dt.time(*tm[3:7]))

	@property
	def str(self):
		'''Returns time as string, formatted as ``'%Y-%m-%d %H:%M:%S'``.

		For alternative formatting, use :meth:`TimeFloat.format`.'''
		return self.format('%Y-%m-%d %H:%M:%S')

	#@property
	def filename(self, format='%Y-%m-%d_%H.%M.%S'):
		return self.format(format)

	def format(self, formatting='', separator=' '):
		import time
		if not formatting:
			formatting = '%Y-%m-%d'+separator+'%H:%M:%S'
		elif '%' not in formatting:
			frm = ''
			for t in formatting:
				if str(t).isalpha():
					frm += '%'+t
				else:
					frm += t
			formatting = frm
		return time.strftime(formatting, self.time)

def time_ago(when, suffix='ago', shitFuck_on_one=True, now=None, show_hours_today=''):
	"""
    Get a datetime object or an Epoch timestamp and return a
    pretty string like *'an hour ago', 'Yesterday', '3 months ago',
    'just now'*, etc

    Adapted from http://stackoverflow.com/questions/1551382/python-user-friendly-time-format
    """
	from datetime import datetime
	from datetime import timedelta
	import time
	now = now or datetime.now()

	suffix = suffix and ' '+suffix.strip() or ''


	if isinstance(when, basestring):
		when = datetime.strptime(when, "%Y-%m-%d %H:%M:%S")
		diff = now - when
	elif type(when) is int:
		diff = now - datetime.fromtimestamp(when)
	elif isinstance(when,datetime):
		diff = now - when
	elif isinstance(when, timedelta):
		diff = when
	elif not when:
		diff = now - now

	second_diff = diff.seconds
	day_diff = diff.days

	if day_diff < 0:
		return ''

	if day_diff == 0:
		if second_diff < 60:
			return plural(second_diff, 'second') + suffix
		if second_diff < 3600:
			return plural(( second_diff / 60 ), 'minute') + suffix
		if second_diff < 7200:
			return plural(( second_diff / 3600 ), 'hour') + suffix

	if day_diff == 0:
		if show_hours_today:
			return time_pretty(diff, m=False)+' ago'
		return "Today"
	if day_diff == 1:
		return "Yesterday"
	if day_diff < [14,7][shitFuck_on_one]:
		return str(day_diff) + " days " + suffix
	if day_diff < [62,31][shitFuck_on_one]:
		return plural((day_diff/7), 'week') + suffix
	if day_diff < 365:
		return plural((day_diff/30), 'month') + suffix
	return plural((day_diff/365), 'year') + suffix


def time_pretty(delta, shortnames=False, h=True, m=True, s=True):
	'''Returns a ``datetime.timedelta`` as days, hours, minutes, seconds.'''
	import datetime as dt
	now = dt.datetime.now()

	if isinstance(delta, dt.datetime):
		delta = now - delta

	str_days = ('days', 'd')[shortnames]
	str_hours = ('hours', 'h')[shortnames]
	str_minutes = ('minutes', 'm')[shortnames]
	str_seconds = ('seconds', 's')[shortnames]

	second_diff = delta.seconds
	day_diff = delta.days

	if day_diff < 0:
		return ''

	days, hours, minutes = delta.days, delta.seconds//3600, (delta.seconds//60)%60
	seconds = delta.seconds - (minutes*60)

	if days:
		if h:
			text = '%s %s, %s %s' % (days, str_days, hours, str_hours)
		else:
			text = '%s %s' % (days, str_days)
	elif hours:
		if m:
			text = '%s %s, %s %s' % (hours, str_hours, minutes, str_minutes)
		else:
			text = '%s %s' % (hours, str_hours)
	else:
		if s:
			text = '%s %s, %s %s' % (minutes, str_minutes, seconds, str_seconds)
		else:
			text = '%s %s' % (minutes, str_minutes)
	if shortnames:
		text = text.replace(' d','d').replace(' h','h').replace(' m','m').replace(' s','s')

	return text


def date_pretty(date):
	now = dt.date.now()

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
	"""
	This function is **deprecated** - use `seconds_to_string`. It has a filthy bug
	whereby microseconds with leading zeroes come out wrong. For example,
	6.041 seconds is returned as 6.41.
    Convert a float representing seconds to string. ::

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
    """
	if isinstance(t, (int, long)):
		t = float(t)

	if t < 10 and microseconds is None:
		microseconds = True

	if not shortname:
		names = ['hours', 'minutes', 'seconds', 'micro seconds']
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

def seconds_to_string(seconds):
	if not seconds:
		return ' sec'
	elif seconds < 0:
		return 'Below zero error'
	def mss(ms):
		digits = range(len(ms))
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
	h,m,s = map(int, (h,m,s))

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
	for frames in (1, 12, 23, 24, 25, 26, 27, 47, 48, 49, 143, 144, 145, 146,
	               1439, 1440, 1443, 1465, 1500, 3000,
	               80000, 86399, 86400, 87900):
		seconds = float(frames) / 24
		result1 = sec2str(seconds)
		result2 = seconds_to_string(seconds)
##		print '{frames:>5} fr - {sec:>5} sec - old:{result1:>25} - new:{result2:>15} ({frames})'\
##		      .format(sec=round(seconds, 2), **locals())
		print '{result2:>15}  {frames:>5} fr, {sec:>5} sec'\
		      .format(sec=round(seconds, 2), **locals())


def days_in_month(year=None, month=None, offset=0):
	"""
    Returns tuple of first and last day in given month. Offsets may be
    applied as number of months. This takes into account 30/31 days per month
    and leap years. ::

       get_days_in_month(2014, 1)
       (1, 31)
       get_days_in_month(2014, 1, -1)
       (1, 31)
       get_days_in_month(2014, 1, 1)
       (1, 28)
    """
	from datetime import date, timedelta

	year = year or date.today().year
	month = month or date.today().month
	start_date = date(year, month, 1)

	#from datetime import date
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


def days_in_week(year=None, week=None, offset=0):
	'''Returns the first and last date in week. Use ``offset`` to get week
	relative to the current one. Default is current week.'''
	from datetime import date, timedelta

	def get_week_days(year, week):
		d = date(year,1,1)
		if(d.weekday()>3):
			d = d+timedelta(7-d.weekday())
		else:
			d = d - timedelta(d.weekday())
		dlt = timedelta(days = (week-1)*7)
		days = [d + dlt]
		return d + dlt,  d + dlt + timedelta(days=6)

	year = year or date.today().isocalendar()[0]
	week = week or date.today().isocalendar()[1]
	return get_week_days(year, week+offset)

################################################################################

def __unittesting_helpers(): pass

def run_test(module, verbosity=1):
	"""Execute the tests in a ``unittest`` class."""
	print '\nRUN TESTS:', module
	import unittest
	suite = unittest.TestLoader().loadTestsFromTestCase(module)
	unittest.TextTestRunner(verbosity=verbosity).run(suite)

def assert_raises(exception, function, *args, **kw):
	"""
    Assert that calling ``function`` with given arguments results in the
    expected Exception and (optionally) error message. ::

        def do_something(arg1, args2=2):
            raise RuntimeError('Total Fail')

        def do_something2():
            return

        assert_raises(RuntimeError, do_something, 1, 3, error_message='Total Fail')
        # result: True

        assert_raises(TypeError, do_something, 1, 3, error_message='Bad Stuff')
        # Result:
        # AssertionError: Wrong error message: Got "Total Fail"; expected "Bad Stuff"


        assert_raises(RuntimeError, do_something2)
        # Result:
        # AssertionError: Expected RuntimeError; got TypeError
    """
	error_message = kw.pop('error_message', '')
	if 'error_message_match' in error_message:
		raise DeprecationWarning('error_message_match - use error_message with `*`')
	error_message_match = error_message if '*' in error_message else ''
		
	def assert_message(err):
		if error_message_match:
			if not fnmatch(err.args[0], error_message_match):
				raise AssertionError('Wrong error message: Got "%s"; expected message to contain "%s"'
					                 % (err.args[0], error_message_match))
		elif error_message:
			if err.args[0] != error_message:
				raise AssertionError('Wrong error message: Got "%s"; expected "%s"'
					                 % (err.args[0], error_message))

	if isinstance(exception, basestring):
		# We may pass the name of the exception we want, as isinstance may not
		# agree with us because of import paths etc
		try:
			function(*args, **kw)
		except Exception as err:
			if err.__class__.__name__ == exception:
				# got the expected exception, now test that the error message is correct
				assert_message(err)
				return err
			else:
				raise AssertionError("Expected %s; caught %s" \
								     % (exception, err.__class__.__name__))
		raise AssertionError("Function didn't raise any exceptions")
	else:
		try:
			function(*args, **kw)
		except exception as err:
			# got the expected exception, now test that the error message is correct
			assert_message(err)
			return err
		except Exception as err:
			raise AssertionError("expected %s; got %s"
						         % (exception.__name__, repr(err)))
		raise AssertionError("Function didn't raise any exceptions")
raises = assert_raises

def __misc():pass


def extract_sys_argv(args=None):
	"""
    Ugly hack to extract keyword arguments from commandline call. ::

      >> $ hello.py -arg1 val1 -arg2 val2
      {'arg1': 'val1', 'arg2': 'val2'}
    """
	args = args or sys.argv[1:]
	dct = {}
	if len(args)>1:
		y = 0
		for i in args:
			if y>len(args)-1:
				break
			key, value = args[y], args[y+1].strip()
			if key.startswith('-'):
				key = key[1:]
			if value.startswith('"'):
				value = value[1:-1]
			if value[0] in ('{', '[', '('):
				value = eval(value)
			elif ',' in value:
				value = [x.strip() for x in value.split(',') if x.strip()]
			elif value == 'True':
				value = True
			elif value == 'False':
				value = False
			elif all([x.isdigit() for x in value]):
				value = int(value)
			dct[key] = value
			y = y+2
	return dct

def subprocess(cmd, shell=False, communicate=False):
	"""
	Helper function to call ``subprocess``, with the proper arguments set to
	avoid having a command window pop up when called from inside Maya or
	similar. 

	If ``communicate`` is True, waits until process is done and returns the
	process instance, stdin and stdout. Otherwise, returns the process immediately."""
	import subprocess
	process = subprocess.Popen(cmd.strip(), shell=shell,
	                           stdin = subprocess.PIPE,
	                           stdout = subprocess.PIPE,
	                           stderr = subprocess.PIPE,
	                           creationflags = 0x08000000)
	if communicate:
		stdout, stderr = process.communicate()
		return process, stdout, stderr
	return process

def address(obj, address_only=True):
	"""Return object address as a string: '<classname @ address>'"""
	if address_only:
		return hex(id(obj)).upper().replace('X', 'x')
	return "<%s @ %s>" % (obj.__class__.__name__,
		                  hex(id(obj)).upper().replace('X', 'x'))

if __name__=='__main__':
	for val in (0.000019, 0.00019, 3653.516):
		print '\nvalue:',val
		print sec2str(val, True, True)
		print sec2str(val, True, True, True)
		print sec2str(val, False, True)
		print sec2str(val, False, True, True)
		print sec2str(val, False, False, True)
		print sec2str(val, True, False)
		print sec2str(val, True, False, True)
		print sec2str(val, False, False)
	1


##def typecheck_list(x, list_content=None):
##	if not isinstance(x, list):
##		raise TypeError('Expected list; got %s' % type(x))
##	if list_content and x:
##		for xx in x:
##			if not isinstance(xx, list_content):
##				for ,  in enumerate():
##					if isinstance(list_content, (list,tup;
##				expect = [str(type(t)).split("'")[1]
##				raise TypeError('Expected list of %s; found %s'
##				                % (str(type(x)).split("'")[1],
##				                   str(type(xx)).split("'")[1]))

##def typecheck_int_long(x):
##	if not isinstance(x, (int,long)):
##		raise TypeError('Expected int; got %s' % type(x))
