"""
Careful with the import order here, this module MUST be imported BEFORE the api is imported.
"""
import os
os.environ['QSHOT_SQLITE'] = 'True'
import qshot.sql.config as _config
from qshot.sql.model import *
import qshot.sql.events
import qshot.sql.session
import database_config


def set_sqlite_session(database = 'sqlite',
                       in_memory = True,
                       dbpath = database_config.SQLITE_PATH,
                       echo = True,
                       create = True,
                       test_db = False,
                       events = False):
	'''Creates a new SqlAlchemy session that will be used by all model classes.
	This is mainly for unit testing.'''
	SESSION = qshot.sql.session.setup_database(
		database, in_memory, dbpath, echo, create, test_db)

	if _config.PRINT_SESSION_ID:
		print 'session bf',qshot.sql.session.SESSION
	qshot.sql.session.SESSION = SESSION
	if _config.PRINT_SESSION_ID:
		print 'session init',qshot.sql.session.SESSION

	qshot.sql.session.EVENTLOG_SESSION = None
	qshot.sql.events.NO_EVENTS2 = True
	qshot.sql.events.EventLog._SESSION = SESSION

	for table in TABLES.values():
		table._SESSION = [SESSION]
	return SESSION