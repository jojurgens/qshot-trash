import sys

PY2 = sys.version_info.major==2
PY3 = not PY2

if PY3:
	from collections import UserList
	from importlib import reload
	import pickle as cPickle
	import pickle
	from functools import reduce

	long = int
	unicode = str
	basestring = str
	raw_input = input

	def map2(typ, values):
		return list(map(typ, values))

	def range2(*args):
		return list(range(*args))

	from urllib.parse import quote as urllib_quote

else:
	from UserList import UserList
	import cPickle
	import cPickle as pickle

	long = long
	unicode = unicode
	basestring = basestring
	reload = reload
	map2 = map
	range2 = range
	reduce = reduce
	raw_input = raw_input
	from urllib import quote as urllib_quote

def escape(s, quote=True):
	if PY3:
		from html import escape
	else:
		from cgi import escape
	return escape(s, quote=True)
