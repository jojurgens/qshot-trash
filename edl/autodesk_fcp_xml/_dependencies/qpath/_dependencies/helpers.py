# -*- coding: utf-8-*-

'''Bunch of general purpose tools. Usually imported straight into the global namespace'''

__version__ = '2.0'

import os, sys, time

def decrepated(func):
	'''Decorator to print decrepation warnings. **Not in use**'''
	def wrapper(*args, **kw):
		name = args[0].__class__.__name__ + '.' + func.func_name

		print name+'() is decrepated.'

		res = func(*args, **kw)
		return res
	return wrapper

def notImplemented(func):
	'''Decorator to print warnings when method hasn't been implemented. Returns None.'''
	def wrapper(*args, **kw):
		name = args[0].__class__.__name__ + '.' + func.func_name
		print name+'() has not been implemented yet.'
		return None
	return wrapper

def import_module(name):
	'''Import module of given name.

	http://stackoverflow.com/questions/211100/pythons-import-doesnt-work-as-expected
	'''
	mod = __import__(name)
	components = name.split('.')
	for comp in components[1:]:
		mod = getattr(mod, comp)
	return mod


def list_unique(data, preserve_order=False, idfun=None):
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


def list_cleanup(data, unique=True, delNone=True, sort=True):# sortNumeric
	'''Cleans a ``list`` of duplicates and items with value None or ''

	:param list data: The ``list`` to act upon.
	:param bool unique: Remove duplicate entries. Default True.
	:param bool delNone: Remove items with value ``None`` or ``""``. Default True.
	:param bool sort: Sort list. Default True.
	'''

	if unique:
		data=list_unique(data)
	if delNone:
		data = [item for item in data if item is not None and item is not '']
	if sort:
		data.sort()
	return data


def numsort( l ):
	"""
	Sort the given list alphanumerically, the way that humans expect. ::

	  >>> data = 'a01 a002 a3 a0004a a05 a05.5 a06a a7a'.split(' ')
	  >>> sorted(data)
	  ['a0004a', 'a002', 'a01', 'a05', 'a05.5', 'a06a', 'a3', 'a7a']
	  >>> numsort(data)
	  ['a01', 'a002', 'a3', 'a0004a', 'a05', 'a05.5', 'a06a', 'a7a']

	http://www.blog.pythonlibrary.org/2012/01/07/reportlab-converting-hundreds-of-images-into-pdfs/
	"""
	import re
	convert = lambda text: int(text) if text.isdigit() else text
	alphanum_key = lambda key: [ convert(c) for c in re.split('([0-9]+)', key) ]
	return sorted(l, key = alphanum_key)

##data = 'a01 a002 a3 a0004a a05 a05.5 a06a a7a'.split(' ')
##print sorted(data)
##print numsort(data)


def str_safe(text, replace='_', allow='_.', scandinavian=False):
	'''Return string with all evil characters removed. Allows azAZ_.09'''
	import string
	safe_chars = string.ascii_letters + string.digits + allow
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

	for bof in (', ', ' - ', '. ', '; ', ': '):
		text = text.replace(bof, replace+replace)
	text = text.replace('  ', replace)
	#text = text = replace(' ', '_')

	safeText=''
	for c in text:
		if c in safe_chars:
			safeText+=c
		else:
			if c in replaceStrings.keys():
				safeText+=replaceStrings[c]
			elif c in replaceStrings_upper.keys():
				safeText+=replaceStrings_upper[c]
			else:
				safeText+=replace

	# py25 only?
	# text=''.join([char if char in safe_chars else replace for char in text])
	return safeText


assert str_safe('abc') == 'abc'
assert str_safe('abc def') == 'abc_def'
assert str_safe('abc, def') == 'abc__def'
assert str_safe(u'Elkjøp').lower() == 'elkjop'
assert str_safe(u'Elkjøp', scandinavian=True).lower() == 'elkjoep'


def plural(value, word, plural=None):
	'''Prints number of something. Singular if just 1, plural if more.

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
	'''
	if value==1:
		return str(value)+' '+word
	else:
		if plural: # plural form defined
			return str(value)+' '+plural
		else:
			return str(value)+' '+str_plural(word)
	return word

def str_plural(word):
	if word.endswith('s'):
		#print word, word + 'es'
		return word + 'es'
	elif word.endswith('y') and not word.lower().endswith('day'):
		return word[:-1] + 'ies'
	return word + 's'


def __make_kwargs(argDict, ignore=None):# decrepated
	kwargs = {}
	ignore = ignore and ignore or []
	for k, v in argDict.copy().iteritems():
		if k=='self' or k=='tm' or k in ignore:
			continue
		elif k=='kw' or k=='kwargs':
			for kk, ww in v.iteritems():
				kwargs[kk] = ww
		else:
			kwargs[k]=v
	return kwargs


class TimeFloat(float):
	'''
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
	'''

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

	@property
	def filename(self):
		'''Returns date in a format that is safe to use in file names:
		``'%Y-%m-%d_%H.%M.%S'``'''
		return self.format('%Y-%m-%d_%H.%M.%S')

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

def sec2str(t, pretty=True, shortname=False, microseconds=None):
	'''
	Convert a number representing floating point seconds to string.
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

	if pretty:
		text = ''
		if h:
			text = '%s %s, ' % (h, names[0])
		if text or m:
			text += '%s %s, ' % (m, names[1])
		if text or s or ms :
			if microseconds and ms or ms and s==0:
				text += '%s.%02d %s' % (s, ms, names[2])
			else:
				text += '%s %s' % (s, names[2])
		return text
	else:
		if microseconds:
			return "%02d:%02d:%02d.%02d" % (h,m,s,ms)
	return "%02d:%02d:%02d" % (h,m,s)

################################################################################

# third party

def wordwrap(text, width):
	"""
	A word-wrap function that preserves existing line breaks
	and most spaces in the text. Expects that existing line
	breaks are posix newlines (\n).

	http://code.activestate.com/recipes/148061/
	"""
	return reduce(lambda line, word, width=width: '%s%s%s' %
		          (line,
		           ' \n'[(len(line)-line.rfind('\n')-1
		                  + len(word.split('\n',1)[0]
		                        ) >= width)],
		           word),
		          text.split(' ')
		          )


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


