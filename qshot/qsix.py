

# PY 3 HELL
# Avoid
#   bultins.str
# converting int/long
#   past.bultins.basestr
#   isisntstance int/long

# import types, use word types
# Avoid converting str and unicode, just use
# Check for occurences of bytes

# Maybe have a post fixer:
#foo.keys() > list(foo.keys()) > list(*.keys()) > viewkeys(foo)
# remove stupid list() from loops
#  for * in *.keys()
#  for * in *.values()
#  for * in *.items()

# FIX
#  projexui._qt_hack
#  from future.utils import raise_ - tab error


import sys

PY2 = sys.version_info.major==2
PY3 = not PY2
if PY3:
	long = int
	unicode = str
	basestring = str
	from importlib import reload
	from collections import UserList

	def MAP(typ, values):
		return list(map(typ, values))

	def RANGE(*values):
		return list(range(*values))

else:
	long = long
	unicode = unicode
	basestring = basestring
	reload = reload
	from UserList import UserList
	map = map


"""
dict.keys(), dict.values() and dict.items() all return iterators in py3

a = {'a':1, 'b': 2}
py2: a.keys() > ['a', 'b']
py3: a.keys() > dict_keys(['a', 'b'])

This does not need to be cahnged as long as the result is iterated. All of these are okay
for x in a: ...
[x for x in a]
sorted(a)
list(a)
set(a)

Other cases must be fixed, preferably using six.viewkeys(), six.viewvalues(), six.viewitems()

foo = a.keys() > foo = viewkeys(a)

It is NOT reccomended to run any auto conversion on this, as it will make the code very ugly
for x in a.keys():...
becomes
for x in list(a.keys())
"""