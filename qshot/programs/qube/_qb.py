ENABLE_QUBE = False

try:
	from qb import *
	import qb
	import _qb_query as qb
except ImportError:
	import sys as _sys
	import os as _os
	_sys.path.insert(0, r'C:\Program Files\pfx\qube\api\python')

	try:
		from qb import *
		import qb
	except ImportError:
		from _qb_mock import *
		import _qb_mock as qb
		ENABLE_QUBE = False
	_sys.path.pop(0)
	del _os, _sys

# C:\Program Files\pfx\qube\api\python\qb\__init__.py
def jobinfo2(agenda=False, subjobs=False, *args, **kwargs):
	"""
	Alternative to jobinfo, which allows fetching jobs with agendas/subjobs
	in one go.

	Note that unless the *only* filter argument is `id`, this will send the same query *twice* to the
	database - first to get the jobs, then another query to fetch the
	agendas/subjobs. This is because silly Qube requires explicit job ids as
	argument when getting those.
	"""
	if not ENABLE_QUBE:
		return []
	if args:
		import qshot
		raise qshot.ArgumentError('jobinfo2 can only take keyword arguments')

	# The basicFields argument is unsupported in Qube 7, but leave it in original
	# code for a while in case we find an alternative solution
	kwargs.pop('basicFields', None)

	jobs = jobinfo(**kwargs)
	if jobs and (agenda or subjobs):
		jobs = jobinfo(filters={'id': [j['id'] for j in jobs]},
		               agenda=agenda, subjobs=subjobs)
	return jobs