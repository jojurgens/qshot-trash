import sys
from six import binary_type as Str
from six import text_type as Unicode
from six import string_types as Basestring
from six import integer_types
from six import viewitems, viewkeys, viewvalues
from qshot.qsix import long
from qshot.qsix import map
from qshot.qsix import range

if sys.version_info.major==2:
	Long = long
	PY3 = False
	PY2 = True
else:
	Long = int
	PY3 = True
	PY2 = False
RUN_PY2_TESTS = PY2

def Map(typ, values):
	return list(map(typ, values))

def Range(*values):
	return list(range(*values))