try:
	from qb import *
	import qb
	import _qb_query as qb
except ImportError:
	import sys as _sys
	import os as _os
	_sys.path.insert(0, r'S:\pipeline\qscripts\vendor3\python')

	try:
		from qb import *
		import qb
	except ImportError:
		ENABLE_QUBE = False
	_sys.path.pop(0)
	del _os, _sys