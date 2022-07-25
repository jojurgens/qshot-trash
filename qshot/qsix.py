import sys

PY2 = sys.version_info.major==2
PY3 = not PY2

if PY3:
	long = int
	unicode = str
	basestring = str
	from importlib import reload
	from collections import UserList

	def map(typ, values):
		return list(map(typ, values))

	def range(*values):
		return list(range(*values))

else:
	long = long
	unicode = unicode
	basestring = basestring
	reload = reload
	map = map
	range = range
	from UserList import UserList