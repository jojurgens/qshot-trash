"""
When deprecating Python 2 support, just rename every occuirence of ``unicode`` to ``str``,
amd ``long`` to ``int``.

We replace Python 2 ``map`` and ``range`` with ``map2`` and ``range2``.
"""

# Better to use these to make it clear that we're dealing with the py2
# versions of things, so that it gets easier to remove once we're
# deprecating py2 support


import sys

PY2 = sys.version_info.major==2
PY3 = not PY2

if PY3:
	from collections import UserList
	from importlib import reload
	import pickle as cPickle
	from functools import reduce

	long = int
	unicode = str
	basestring = str
	raw_input = input

	def map2(typ, values):
		return list(map(typ, values))

	def range2(*args):
		return list(range(*args))

else:
	from UserList import UserList
	import cPickle

	long = long
	unicode = unicode
	basestring = basestring
	reload = reload
	map2 = map
	range2 = range
	reduce = reduce
	raw_input = raw_input

"""
from builtins import zip
from builtins import chr
from builtins import range2
from builtins import object
"""