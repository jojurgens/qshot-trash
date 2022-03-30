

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
from six import integer_types
from six import viewitems, viewkeys, viewvalues

PY2 = sys.version_info.major==2
PY3 = not PY2
if PY3:
	long = int
	unicode = str
	basestring = str

def MAP(typ, values):
	return list(map(typ, values))

def RANGE(*values):
	return list(range(*values))