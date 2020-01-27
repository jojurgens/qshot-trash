import os, sys, imp
try:
	import qb
except ImportError:
	try:
		sys.path.insert(0, r'C:\Program Files\pfx\qube\api\python')
		import qb
	except ImportError:
		sys.path.pop(0)
		sys.path.append(os.path.dirname(__file__)+'/_qube_mock')
		import qb
	sys.path.pop(0)

def qshot_bootstrap():
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()


def get_syncpoint(group):
	import datetime as dt
	from qshot.programs.qube.util import date_args
	UPDATED_AFTER = date_args(default_minutes=None)

	if UPDATED_AFTER is None:
		import qshot.programs.qube.qube_db as qdb
		UPDATED_AFTER = qdb.get_syncpoint(group)['updated_at']
		UPDATED_AFTER = UPDATED_AFTER - dt.timedelta(minutes=1)
	return UPDATED_AFTER

def fuck_this_shit(SYNCPOINT_GROUP, DRY_RUN):
	PISS = get_syncpoint(SYNCPOINT_GROUP)
	#import qshot.startup as qsstartup
	#qsstartup.LoggedInUser.set_user(COCK)
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS2 = DRY_RUN
	qshot.sql.events._FUCKING_USERNAME_HACKSHIT = SYNCPOINT_GROUP

	import qshot.core.support
	errlogger = qshot.core.support.ErrorLogger()
	errlogger.attach_rollbar()

	#import datetime
	#return datetime.datetime(2019, 9, 1, 19, 40, 42)
	return PISS


