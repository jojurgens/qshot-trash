ENABLE_QUBE = False

from _qb_mock import *
import _qb_mock as qb
import _qb_mock as query

##try:
##	from qb import *
##	import qb
##	from qb import query
##except ImportError:
##	import sys as _sys
##	import os as _os
##	if '32 bit' in _sys.version:
##		_sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
##	else:
##		if _os.path.exists(r'C:\Program Files\pfx\qube\api\python'):
##			_sys.path.insert(0, r'C:\Program Files\pfx\qube\api\python')
##		else:
##			_sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
##
##	try:
##		from qb import *
##		import qb
##		from qb import query
##		_sys.path.pop(0)
##		del _os, _sys
##	except ImportError:
##		ENABLE_QUBE = False
##		from _qb_mock import *
##		import _qb_mock as qb
##		import _qb_mock as query

# C:\qvisten_pipeline\python\qube_api\qb\__init__.py
# C:\Program Files\pfx\qube\api\python\qb\__init__.py
def jobinfo2(agenda=False, subjobs=False, *args, **kwargs):
	if args:
		import qshot
		raise qshot.ArgumentError('jobinfo2 can only take keyword arguments')

	if agenda or subjobs:
		# Stupid Qube can only fetch agenda and subjobs when ids are specified
		jobs = jobinfo(filters={'id': [j['id'] for j in jobs]},
		               agenda=agenda, subjobs=subjobs)
	else:
		jobs = jobinfo(*args, **kwargs)
	return jobs