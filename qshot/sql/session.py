# @sx
import os, sys, time
import datetime as dt
import warnings # avoid annoying decrepation warning from MySqlDb in Python 2.6
warnings.filterwarnings('ignore', '.*the sets module is deprecated.*',
                        DeprecationWarning, 'MySQLdb')
import sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

"""
CREATE TABLE `x_Note_Assetfile` (
	`Note_id` INTEGER,
	`Assetfile_id` INTEGER,
	FOREIGN KEY(`Note_id`) REFERENCES `Note` (id),
	FOREIGN KEY(`Assetfile_id`) REFERENCES `Assetfile` (id)
)

CREATE TABLE `x_Note_Movie` (
	`Note_id` INTEGER,
	`Movie_id` INTEGER,
	FOREIGN KEY(`Note_id`) REFERENCES `Note` (id),
	FOREIGN KEY(`Movie_id`) REFERENCES `Movie` (id)
)
"""
import sys
import qshot

# Make sure that *our* version of SqlALchemy is imported
if 'sqlalchemy' not in sys.path[0]:
	sys.path.insert(0, qshot.ROOT_EXTERNAL + '/sqlalchemy')

import sqlalchemy
import sqlalchemy.orm
import qshot.sql.config as config
import database_config

#Uncomment below in order to patch into SqlAlchemy so that all queries to the
#database are printed. Obviously, there must be a proper way to do this, but
#since this is only for testing, and kind of silly hack will do.
## import qshot.sql._session_trash
## qshot.sql._session_trash.print_do_execute()

CHARSET = '?charset=utf8'
# ------------------------------------------------------------------------------

def setup_database(database = config.DATABASE,
                   in_memory = config.IN_MEMORY,
                   dbpath = config.SQLITE_PATH,
                   echo = True,
                   create = True,
                   test_db = False):

	import qshot.sql.model
	session = init(database, in_memory, dbpath, echo,
	               create, test_db)
	return session



def init(database = config.DATABASE,
         in_memory = config.IN_MEMORY,
         dbpath = config.SQLITE_PATH,
         echo = False,
         create = False,
         test_db = False,
         event_logging = True):

	engine = None
	if database == 'sqlite':
		url_sqlite = 'sqlite:///'+dbpath
		if in_memory:
			# broken
			engine = sqlalchemy.create_engine('sqlite:///:memory:')
			create = True
		else:
			create = True#not os.path.exists(dbpath)
			engine = sqlalchemy.create_engine(url_sqlite, echo=echo)
			#if not os.path.exists(dbpath):
			#	create = True # create .db file with all tables if it doesnt exist

	else:
		mysql_url = database_config.mysql_url
		# +'?charset=utf8'

		import qshot.config
		if qshot.config.CONNECTION_POOLING:
			# Impose a limit on the number of open connections
			from sqlalchemy.pool import QueuePool
			poolclass = QueuePool
		else:
			poolclass = None

		engine = sqlalchemy.create_engine(mysql_url+CHARSET,
		                                  echo = echo,
		                                  poolclass = poolclass,
		                                  convert_unicode = True)

	if create:
		# todo: check if table exists
		tm = time.time()
		import qshot.sql.base as _base
		_base.DeclarativeBase.metadata.create_all(engine)
		print 'DeclarativeBase.metadata.create_all(engine)', time.time()-tm

	# scoped: http://stackoverflow.com/questions/9619789/sqlalchemy-proper-session-handling-in-multi-thread-applications
	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)#, class_=sqlalchemy.orm.Session)#, class_=qSession)()
	session = sessionmaker()
	session._ENGINE = engine # SESSION.connection().engine

	if event_logging:
		#sqlalchemy.event.listen(mapper, 'before_insert', before_insert)
		import qshot.sql.events
		sqlalchemy.event.listen(session, 'after_commit',
		                        qshot.sql.events.after_commit)

	try:
		session._CONNECTION_ID = session.execute('SELECT CONNECTION_ID()').fetchall()[0][0]
		session._OPENED = dt.datetime.now()
	except Exception as err:
		session._CONNECTION_ID = repr(err)
		session._OPENED = dt.datetime.now()

	return session

class SessionError(Exception):
	pass


def _init_events():
	import qshot.config
	if qshot.config.SESSION_EVENTS:
		from distutils.version import LooseVersion
		if LooseVersion(sqlalchemy.__version__) >= LooseVersion('0.9.7'):
			from sqlalchemy import event

			@event.listens_for(SESSION._ENGINE, 'handle_error')
			def handle_error(*args, **kwargs):
				"""
				http://docs.sqlalchemy.org/en/latest/core/events.html#sqlalchemy.events.ConnectionEvents.handle_error

				Intercept all exceptions processed by the Connection. This includes all
				exceptions emitted by the DBAPI as well as within SQLAlchemy's statement
				invocation process, including encoding errors and other statement
				validation errors. Other areas in which the event is invoked include
				transaction begin and end, result row fetching, cursor creation."""
				print 'SESSION invalidate'
				"OperationalError(1241, 'Operand should contain 1 column(s)')"
				if str(args[0].original_exception) == "OperationalError(2006, 'MySQL server has gone away')":
					print 'CONNECTION ERROR'

SESSION = init()
"""The main session"""

_init_events()


EVENTLOG_SESSION = init(event_logging=False)
""" The eventlog session. This is in a separate session, to avoid trashing
the main session if event commits (which are less critical) fail. This is
probably a horrible way of doing this - and it doesn't work with testing with
SqLite, so will be deprecated.
"""

if __name__=='__main__':
	setup_database()