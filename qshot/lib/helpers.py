# -*- coding: utf-8-*-
'''Bunch of general purpose tools.'''

from __future__ import division, absolute_import
from qshot.qsix import basestring, long, unicode, range2

import os, sys
import datetime as dt
#if sys.version_info.major==3:
from functools import reduce

from . timedate import sec2str, seconds_to_string, days_in_month # type: ignore

def __lists(): pass

def list_unique(data, preserve_order=True, idfun=None):
	'''Remove duplicate entries from list.

	http://www.peterbe.com/plog/uniqifiers-benchmark'''

	if not preserve_order:
		unique = {}
		for d in data :
			unique[d] = 1
		return list(unique.keys())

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
		data = [item for item in data if item not in (None, '')]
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

    Use ``range_str`` instead to get a string formatted like this: *1-3,6-8,11*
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
		if isinstance(r, (int, long, float)):
			r = [r]
		if len(r)==1:
			range_strs.append(str(r[0]))
		else:
			range_strs.append('{0}-{1}'.format(r[0], r[-1]))
	return ', '.join(range_strs)

def chunks(lst, n):
	"""Yield successive n-sized chunks from lst."""
	for i in range(0, len(lst), n):
		yield lst[i:i + n]

def __string():pass

def str_random(min_length=5, max_length=12, lowercase=False, prefix='', suffix=''):
	import string, random
	text = ''.join(random.choice(string.letters) \
		           for i in range2(random.randint(min_length,max_length)))
	if lowercase:
		text = text.lower()
	if prefix:
		text = '%s%s' % (prefix, text)
	if suffix:
		text = '%s%s' % (text, suffix)
	return text


def lorem_ipsum(count=None, capitalize=False, start='Lorem ipsum'):
	"""
	https://raw.githubusercontent.com/TheAbhijeet/lorem_text/master/lorem_text/lorem.py
	"""
	import random
	if count is None:
		count = random.randint(1, 5)

	WORDS = (
		'exercitationem perferendis perspiciatis laborum eveniet sunt iure nam nobis '
		'eum cum officiis excepturi odio consectetur quasi aut quisquam vel eligendi '
		'itaque non odit tempore quaerat dignissimos facilis neque nihil expedita '
		'vitae vero ipsum nisi animi cumque pariatur velit modi natus iusto eaque '
		'sequi illo sed ex et voluptatibus tempora veritatis ratione assumenda '
		'incidunt nostrum placeat aliquid fuga provident praesentium rem '
		'necessitatibus suscipit adipisci quidem possimus voluptas debitis sint '
		'accusantium unde sapiente voluptate qui aspernatur laudantium soluta amet '
		'quo aliquam saepe culpa libero ipsa dicta reiciendis nesciunt doloribus '
		'autem impedit minima maiores repudiandae ipsam obcaecati ullam enim totam '
		'delectus ducimus quis voluptates dolores molestiae harum dolorem quia '
		'voluptatem molestias magni distinctio omnis illum dolorum voluptatum ea quas '
		'quam corporis quae blanditiis atque deserunt laboriosam earum consequuntur '
		'hic cupiditate quibusdam accusamus ut rerum error minus eius ab ad nemo '
		'fugit officia at in id quos reprehenderit numquam iste fugiat sit inventore '
		'beatae repellendus magnam recusandae quod explicabo doloremque aperiam '
		'consequatur asperiores commodi optio dolor labore temporibus repellat veniam '
		'architecto est esse mollitia nulla a similique eos alias dolore tenetur '
		'deleniti porro facere maxime corrupti').split(' ')

	def words(count, capitalize=True):
		word_list = []
		c = len(word_list)
		if count > c:
			count -= c
			while count > 0:
				c = min(count, len(WORDS))
				count -= c
				word_list += random.sample(WORDS, c)
		else:
			word_list = word_list[:count]
		if capitalize:
			result = " ".join([x.capitalize() for x in word_list])
		else:
			result = " ".join(word_list)
		if start:
			return start + ' ' + result
		else:
			return result

	return words(count, capitalize)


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
	text = text.strip().replace('  ', replace)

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
	"""Prints number of something. Singular if just 1, plural if more.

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
	if isinstance(value, (list, tuple, dict)):
		value = len(value)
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
	"""
    Very basic pluralization of words. Don't expect too much

      >>> str_plural('monkey')
      'monkeys'
      >>> str_plural('entity')
      'entities'
      >>> str_plural('launch')
      'launches'
      >>> str_plural('knife')
      'knifes' # told you not to expect too much!
	"""
	# https://web2.uvcs.uvic.ca/elc/studyzone/330/grammar/irrplu.htm
	# https://www.clips.uantwerpen.be/pages/pattern-en#pluralization
	_word = word.lower()
	if _word.endswith('y'):
		if word[-2].lower() in ('a','e','i','o','u','y'):
			return '%ss' % word
		else:
			return '%sies' % word[:-1]

	if any([_word.endswith(x) for x in ('s','x','z')]) or _word.endswith('ch'):
		return '%ses' % word

	return '%ss' % word

def capitalize_sentence(sentence):
	exceptions = {
	    'and', 'or', 'but', 'nor', 'so', 'yet', 'for', 'a', 'an', 'the',
	    'as', 'at', 'by', 'for', 'in', 'of', 'on', 'to', 'with', 'is'
	}
	words = [x.strip() for x in sentence.split() if x.strip()]
	capitalized_words = [
	    word.capitalize() if word.lower() not in exceptions else word.lower()
	    for word in words
	]
	return ' '.join(capitalized_words)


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


	return reduce(
		lambda line, word, width=width: '%s%s%s' % (
			line,
			' \n'[(
				len(line) - line.rfind('\n') - 1 + len(word.split('\n', 1)[0]) >= width
			)],
			word
		),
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

       >> from qshot import Path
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

def time_ago(when, suffix='ago', on_one=True, now=None, show_hours_today=''):
	""" Get a datetime object or an Epoch timestamp and return a pretty string
	like *'an hour ago', 'Yesterday', '3 months ago', 'just now'*, etc

    Adapted from http://stackoverflow.com/questions/1551382/python-user-friendly-time-format
    """
	from datetime import datetime
	from datetime import timedelta
	import time
	now = now or datetime.now()

	suffix = suffix and ' '+suffix.strip() or ''


	if isinstance(when, basestring):
		when = datetime.strptime(when.split('.')[-0], "%Y-%m-%d %H:%M:%S")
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
			return plural(( second_diff // 60 ), 'minute') + suffix
		if second_diff < 7200:
			return plural(( second_diff // 3600 ), 'hour') + suffix

	if day_diff == 0:
		if show_hours_today:
			return time_pretty(diff, m=False)+' ago'
		return "Today"
	if day_diff == 1:
		return "Yesterday"
	if day_diff < [14,7][on_one]:
		return str(day_diff) + " days " + suffix
	if day_diff < [62,31][on_one]:
		return plural((day_diff // 7), 'week') + suffix
	if day_diff < 365:
		return plural((day_diff // 30), 'month') + suffix
	return plural((day_diff // 365), 'year') + suffix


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


def days_in_week(year=None, week=None, offset=0):
	'''Returns the first and last date in week.
	Use ``offset`` to get week relative to the current one.
	Default is current week.'''
	from datetime import date, timedelta

	def get_week_days(year, week):
		d = date(year, 1, 1)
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


def to_date(date):
	if isinstance(date, dt.datetime):
		return date.date()
	return date

################################################################################

def __unittesting_helpers(): pass

def run_test(module, verbosity=1):
	"""Execute the tests in a ``unittest`` class."""
	print('\nRUN TESTS: %s' % module)
	import unittest
	suite = unittest.TestLoader().loadTestsFromTestCase(module)
	unittest.TextTestRunner(verbosity=verbosity).run(suite)


def assert_ids(first, second):
	if not sorted([x['id'] for x in first]) == sorted([x['id'] for x in second]):
		raise AssertionError('Unequal results')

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
			key = args[y]
			value = args[y+1].strip() # type str
			if key.startswith('-'):
				key = key[1:]
			if value.startswith('"'):
				value = value[1:-1]
			if value[0] in ('{', '[', '('):
				raise RuntimeError('eval')
				#value = eval(value)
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

def subprocess(cmd, shell=False, communicate=False, **kwargs):
	"""
    Helper function to call ````subprocess````, with the proper arguments set to
    avoid having a command window pop up when called from inside Maya or
    similar.

    If ````communicate```` is True, waits until process is done and returns the
    process instance, stdin and stdout. Otherwise, returns the process immediately."""
	import subprocess
	process = subprocess.Popen(cmd.strip(), shell=shell,
	                           stdin = subprocess.PIPE,
	                           stdout = subprocess.PIPE,
	                           stderr = subprocess.PIPE,
	                           creationflags = 0x08000000,
	                           **kwargs)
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


def import_file(module_name, path):
	if not os.path.exists(path):
		raise ImportError("Cannot import '%s' as module '%s'. File does not exist."
						  % (path, module_name))
	if sys.version_info.major==2:
		import imp
		foo = imp.load_source(module_name, path)
	else:
		import importlib.util
		spec = importlib.util.spec_from_file_location(module_name, path)
		foo = importlib.util.module_from_spec(spec)
		sys.modules[module_name] = foo
		spec.loader.exec_module(foo)
	return foo

if __name__=='__main__':
	for val in (0.000019, 0.00019, 3653.516):
		print('\nvalue: %s' % val)
		print(sec2str(val, True, True))
		print(sec2str(val, True, True, True))
		print(sec2str(val, False, True))
		print(sec2str(val, False, True, True))
		print(sec2str(val, False, False, True))
		print(sec2str(val, True, False))
		print(sec2str(val, True, False, True))
		print(sec2str(val, False, False))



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
