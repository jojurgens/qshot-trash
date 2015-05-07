import qshot.sql.config as _config
import qshot.sql.events as _events
import qshot.api.db
_config.DATABASE = 'sqlite'
_config.IN_MEMORY = True

from qshot.sql.model import *

# hack to start the session
#Project.find()


def set_sqlite_session(database = 'sqlite',
                       in_memory = True,
                       dbpath = _config.SQLITE_PATH,
                       echo = True,
                       create = True,
                       test_db = False,
                       events = False):
	'''Creates a new SqlAlchemy session that will be used by all model classes.
	This is mainly for unit testing.'''

	if _config.PRINT_SESSION_ID:
		print 'current', str(Project._SESSION).split(' ')[-1][:-1]

	import qshot.sql.session
	SESSION = qshot.sql.session.setup_database(
		database, in_memory, dbpath, echo, create, test_db)

	if _config.PRINT_SESSION_ID:
		print '\n\nset', str(SESSION).split(' ')[-1][:-1]

	for table in TABLES.values():
		table._SESSION = [SESSION]

	# EventLog usually has its own session, but use same session when testing with sqlite
	# TODOTODOTODO: Events MUST work with sqlite unittesting
	_events.NO_EVENTS2 = events

	qshot.api.db._UNITTEST_SQLITE_SESSION = SESSION
	return SESSION