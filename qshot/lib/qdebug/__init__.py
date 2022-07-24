# Qdebug is released as a separate package, but is also available
# as part of Qshot
from __future__ import print_function

_IN_QSHOT = 'lib/qdebug' in __file__
if _IN_QSHOT:
	from qshot import __version__
else:
	import os as _os
	import sys as _sys
	_opd = _os.path.dirname
	_version = _opd(_opd(__file__)) + '/README.md'
	try:
		_file = open(_version, 'r')
		_text = _file.read().split('\n')
		_file.close()
		__version__	 = _text[0].strip().split(' ')[-1]
		del _file, _text, _opd, _sys
	except:
		__version__ = '0.0'

from . reporter import *
from . error_handling import *
from . helpers import *
from . format_traceback import format_traceback
from . import testdata

try:
	from . import widgets
except:
	# Should print a warning here, but it gets pretty annoying after a while
	widgets = 'Failed to import qdebug.widgets - possibly because PyQt/PySide is missing'

try:
	from . refresh import refresh
except ImportError as err:
	# This fails in Maya 2022
	def refresh():
		print('Failed to import refresh.py')
		print('Original error was: %s' % repr(err))

def _no_rollbar_fallback(x):
    from .reporter import _no_rollbar_fallback
    _no_rollbar_fallback(x)