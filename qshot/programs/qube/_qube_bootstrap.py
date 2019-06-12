import os, sys
try:
	import qb
except ImportError:
	try:
		sys.path.append(r'C:\qvisten_pipeline\python\qube_api')
		import qb
	except ImportError:		
		sys.path.pop(-1)
		sys.path.append(os.path.dirname(__file__)+'/_qube_mock')
		import qb
	
def get_syncpoint(group):
	import datetime as dt
	from qshot.programs.qube.util import date_args
	UPDATED_AFTER = date_args(default_minutes=None)

	if UPDATED_AFTER is None:
		import qshot.programs.qube.qube_db as qdb
		UPDATED_AFTER = qdb.get_syncpoint(group)['updated_at']
		UPDATED_AFTER = UPDATED_AFTER - dt.timedelta(minutes=1)
	return UPDATED_AFTER
