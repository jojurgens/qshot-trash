from __future__ import print_function, absolute_import
import os as _os
import sys as _sys

# Qdebug is released as a separate package, but is also available
# as part of Qshot

_IN_QSHOT = 'lib/qdebug' in __file__
_USE_QSHOT4 = ('maya' in _sys.executable.lower()
               and not _os.getenv('QSHOT_DEV')
               and not _os.getenv('QSHOT_BETA'))

if _IN_QSHOT:
	from qshot import __version__
else:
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

from . refresh import refresh
from . reporter import *
from . error_handling import *
from . helpers import *
from . format_traceback import format_traceback
from . import testdata
from .config import set_error_levels

# Don't add widgets.py to main namespace, so that we can import qdebug
# without dragging all of Qt along
"""
try:
	from . import widgets
except:
	# Should print a warning here, but it gets pretty annoying after a while
	widgets = 'Failed to import qdebug.widgets - possibly because PyQt/PySide is missing'
"""

def _no_rollbar_fallback(x):
    from .reporter import _no_rollbar_fallback
    _no_rollbar_fallback(x)