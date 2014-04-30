# -*- coding: utf-8-*-

'''Bunch of general purpose tools. Usually imported straight into the global namespace'''

import os, sys, time
#from q.decorators import decrepated, notImplemented

def decrepated(func):
	'''Decorator to print decrepation warnings.'''
	def wrapper(*args, **kw):
		name = args[0].__class__.__name__ + '.' + func.func_name

		print name+'() is decrepated.'

		res = func(*args, **kw)
		return res
	return wrapper

def notImplemented(func):
	'''Decorator to print warnings when method hasnt been implemented. Returns None.'''
	def wrapper(*args, **kw):
		name = args[0].__class__.__name__ + '.' + func.func_name
		print name+'() has not been implemented yet.'
		return None
	return wrapper

def importModule(name):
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
	for k, v in replaceStrings.iteritems():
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

	    >>> plural(2,'item')
	    '2 items'
	    >>> plural(1, 'entity') # hack: words ending with 'y' are automatically converted to 'ies' when multi
	    '1 entity'
	    >>> plural(2, 'entity', 'entities')
	    '2 entities'
	'''
	if word.endswith('s'):
		word = word[:-1]
	if word.endswith('y') and not plural and value>1 and not word.lower().endswith('day'):
		word = word[:-1] + 'ies'
	if value==1:
		return str(value)+' '+word
	else:
		if plural:
			return str(value)+' '+plural
		elif not word.endswith('s'):
			return str(value)+' '+word+'s'
plural = plural

def __make_kwargs(argDict, ignore=None):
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

	   >> from qrender._dependencies.qpath import Path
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

##from qrender._dependencies.qpath import Path
##titties = Path('c:/python26/python.exe').created()
##print titties.str
##pass