ENABLE_QUBE = False

##from _qb_mock import *
##import _qb_mock as qb
##import _qb_mock as query

try:
	from qb import *
	import qb
	import _qb_query as qb
except ImportError:
	import sys as _sys
	import os as _os
	if '32 bit' in _sys.version:
		_sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	else:
		if _os.path.exists(r'C:\Program Files\pfx\qube\api\python'):
			_sys.path.insert(0, r'C:\Program Files\pfx\qube\api\python')
		else:
			_sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')

	try:
		from qb import *
		import qb
		import _qb_query as qb
		_sys.path.pop(0)
		del _os, _sys
	except ImportError:
		ENABLE_QUBE = False
		from _qb_mock import *
		import _qb_mock as qb
		import _qb_mock as query

		#QB_TIME_EPOCH_OFFSET = qb.QB_TIME_EPOCH_OFFSET # 946702800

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
	if agenda or subjobs:
		jobs = jobinfo(filters={'id': [j['id'] for j in jobs]},
		               agenda=agenda, subjobs=subjobs)
	return jobs



##class Qube6:
##	# Globals copied from Qube 6 query.py
##	MYSQL_DATE_FMT = '%Y-%m-%d %H:%M:%S'
##	QB_EPOCH = 946702800
##
##	qb_jobStatus_id = {
##		        'none'          : 0,
##		        'saved'          : 5,
##		        'complete'      : 16,
##		        'warning'       : 21,
##		        'failed'        : 32,
##		        'killed'        : 48,
##		        'dying'         : 261,
##		        'exiting'       : 262,
##		        'blocked'       : 272,
##		        'paused'        : 293,
##		        'suspended'     : 304,
##		        'pending'       : 320,
##		        'waiting'       : 323,
##		        'badlogin'      : 325,
##		        'running'       : 336,
##		}
##	qb_jobStatus_str = {
##		          0 : 'none',
##		          5 : 'saved',
##		         16 : 'complete',
##		         21 : 'warning',
##		         32 : 'failed',
##		         48 : 'killed',
##		        261 : 'dying',
##		        262 : 'exiting',
##		        272 : 'blocked',
##		        288 : 'waiting',
##		        293 : 'paused',
##		        304 : 'suspended',
##		        320 : 'pending',
##		        323 : 'waiting',
##		        325 : 'badlogin',
##		        336 : 'running',
##		}
##
##	qb_hostState_id = {
##		        'none' : 0,
##		        'active' : 1,
##		        'panic' : 2,
##		        'down' : 257,
##		}
##	qb_hostState_str = {
##		        0 : 'none',
##		        1 : 'active',
##		        2 : 'panic',
##		        257 : 'down',
##		}
##
##	qb_tallyOrder_id =  {
##		                  'running':1,
##		                  'blocked':2,
##		                  'complete':3,
##		                  'pending':4,
##		                  'suspended':5,
##		                  'failed':6,
##		                  'killed':7,
##		                  'waiting':8,
##		                  'unknown':9,
##		                  'warning':10,
##		                  'badlogin':11,
##		}
##
##	qb_tallyOrder_str =  {
##		                  1:'running',
##		                  2:'blocked',
##		                  3:'complete',
##		                  4:'pending',
##		                  5:'suspended',
##		                  6:'failed',
##		                  7:'killed',
##		                  8:'waiting',
##		                  9:'unknown',
##		                  10:'warning',
##		                  11:'badlogin'
##		}