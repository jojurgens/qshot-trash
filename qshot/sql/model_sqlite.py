"""
Careful with the import order here, this module MUST be imported BEFORE the api is imported.
"""
from __future__ import print_function as _print_function

import os
if not os.getenv('QSHOT_SQLITE',''):
	os.environ['QSHOT_SQLITE'] = 'True'
import qshot
import qshot.sql
from qshot.sql.model import *
import qshot.sql.events
import qshot.sql.session as session

##session.SESSION = session.init(create=True, echo=False, database='sqlite')
print('sqlite session:', str(session.SESSION).split(' ')[-1][:-1])


def set_sqlite_session(database = 'sqlite',
                       in_memory = True,
                       dbpath = qshot.database_config._sqlite_path,
                       echo = True,
                       create = True,
                       test_db = False,
                       events = False):
	'''Creates a new SqlAlchemy session that will be used by all model classes.
	This is mainly for unit testing.'''
	SESSION = qshot.sql.session.init(database='sqlite')

	if qshot.sql.PRINT_SESSION_ID:
		print('session bf: %s' % qshot.sql.session.SESSION)

	qshot.sql.session.SESSION = SESSION

	if qshot.sql.PRINT_SESSION_ID:
		print('session init %s' % qshot.sql.session.SESSION)

	qshot.sql.session.EVENTLOG_SESSION = None
	qshot.sql.events.NO_EVENTS2 = True
	qshot.sql.events.EventLog._SESSION = SESSION

	for table in TABLES.values():
		if qshot.sql.SESSION_AS_LIST:
			table._SESSION = [SESSION]
		else:
			table._SESSION = SESSION
	return SESSION

if __name__=='__main__':
	from qshot.application import QshotGuiApp
	app = QshotGuiApp(clear_settings=True)
	app.exec_()