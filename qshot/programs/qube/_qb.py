try:
	from qb import *
except ImportError:
	import sys as _sys
	try:
		_sys.path.append(r'C:\Program Files\pfx\qube\api\python')
		from qb import *
		sys.path.pop(-1)
	except ImportError:
		if 'qube' in _sys.path[-1]:
			_sys.path.pop(-1)
		_sys.path.append(r'C:\qvisten_pipeline\python\qube_api')
		from qb import *
		sys.path.pop(-1)

# C:\qvisten_pipeline\python\qube_api\qb\__init__.py
# C:\Program Files\pfx\qube\api\python\qb\__init__.py
def jobinfo2(agenda=False, subjobs=False, *args, **kwargs):
	if args:
		import qshot
		raise qshot.ArgumentError('jobinfo2 can only take keyword arguments')
	jobs = jobinfo(*args, **kwargs)
	if agenda or subjobs:
		jobs = qb.jobinfo2(filters={'id': [j['id'] for j in jobs]},
		                   agenda=agenda, subjobs=subjobs)
	return jobs