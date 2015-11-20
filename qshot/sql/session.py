# @sx
import os, sys, time
import datetime as dt
import warnings # avoid annoying decrepation warning from MySqlDb in Python 2.6
warnings.filterwarnings('ignore', '.*the sets module is deprecated.*',
                        DeprecationWarning, 'MySQLdb')

# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

# ------------------------------------------------------------------------------

'''
Lost connection to MySQL server during query
Can't reconnect until invalid transaction is rolled back

This Session's transaction has been rolled back due to a previous exception
during flush. To begin a new transaction with this Session, first issue
Session.rollback(). Original exception was: (OperationalError) (1205, 'Lock
wait timeout exceeded; try restarting transaction'

InvalidRequestError: This Session's transaction has been
rolled back due to a previous exception during flush. To begin a new
transaction with this Session, first issue Session.rollback(). Original
exception was: (OperationalError) (1048, "Column 'start' cannot be null")

StatementError: Can't reconnect until invalid transaction is
rolled back (original cause: InvalidRequestError: Can't reconnect until
invalid transaction is rolled back) 'SELECT `Shot`.id AS `Shot_id`, `Shot`.sg...

OperationalError: (OperationalError) (1205, 'Lock wait timeout
exceeded; try restarting transaction') 'INSERT INTO `Shot` (id, sg, code,

OperationalError: (OperationalError) (2013, 'Lost connection to MySQL server during query')

ResourceClosedError: This transaction is closed

InvalidRequestError: This transaction is inactive
This session is in 'prepared' state; no further SQL can be emitted within this transaction."
'''
import sys
import qshot
import sqlalchemy
import sqlalchemy.orm
import qshot.sql.config as config
import database_config

DB_NUM = '3'
TEST_DB = False
CHARSET = '?charset=utf8'

USE_DEBUG_SESSION = True


# ------------------------------------------------------------------------------
"""
Hook into SqlAlchemy's standard ``do_execute`` method, in order to add
optional printing and tracking of all queries.

Note that doing this, instead of passing``echo=True``
...
huh, did he die? 2014-07-18

To enable printing: ::

  import qshot.sql.session
  qshot.sql.session.ECHO = True

To install a custom callback: ::

    import qshot.sql.session
	def on_execute(statement_str, statement, parameters, result):
        # do something
  qshot.sql.session.CALLBACK = on_execute

Yes, yes, I'm sure there's a better way


"""

if 0:# and 'qshot-dev' in __file__:
	from sqlalchemy.engine.default import DefaultDialect
	_DO_EXECUTE_ORIG = DefaultDialect.do_execute
	_DO_EXECUTE_MANY_ORIG = DefaultDialect.do_executemany
	ECHO = True
	QUERIES = (None, [])['qshot-dev' in __file__]
	QUERY_CALLBACK = None

	def do_execute(self, cursor, statement, parameters, context=None):
		boring_statement = any([q in statement
		                        for q in ('SHOW VARIABLES LIKE', 'SELECT DATABASE',
		                                  'SHOW VARIABLES LIKE', 'show collation where',
		                                  'SELECT CAST', 'SELECT CONNECTION_ID',
		                                  'SHOW PROCESSLIST', 'INSERT INTO sessions')])
		try:
			statement_str = (statement % parameters).replace('`','')
			if ECHO:
				if not boring_statement:
					print '\n', statement_str + ';'
					statement_str
		except:
			statement_str = 'TypeError: not all arguments converted during string formatting'

		result = cursor.execute(statement, parameters)

		if QUERY_CALLBACK is not None:
			QUERY_CALLBACK(statement_str, statement, parameters, result)

		if QUERIES is not None:
			QUERIES.append((statement_str, statement, parameters))

	# maybe dont need this?
	def do_executemany(self, cursor, statement, parameters, context=None):
		statement_str = statement % parameters

		if ECHO:
			try:
				print '\ndo_executemany', self, statement
			except:
				pass
		result = cursor.execute(statement, parameters)

		if QUERY_CALLBACK is not None:
			QUERY_CALLBACK(statement_str, statement, parameters, result)

		if QUERIES is not None:
			QUERIES.append((statement_str, statement, parameters, result))

	def override_queries(state):
		if state:
			DefaultDialect.do_execute = do_execute
			DefaultDialect.do_executemany = do_executemany
		else:
			DefaultDialect.do_execute = _DO_EXECUTE_ORIG
			DefaultDialect.do_executemany = _DO_EXECUTE_MANY_ORIG

	override_queries(True)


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


CONNECTION = {}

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
		#mysql_url = 'mysql://DONT_CONNECT_HACK:hahaha@80.241.87.189:3306/qshot'
		if test_db:
			mysql_url = mysql_url.replace('qshot', 'testdb')
		elif 'qshot%s'%DB_NUM not in mysql_url:
			mysql_url = mysql_url.replace('qshot', 'qshot%s'%DB_NUM)
		# +'?charset=utf8'

		import qshot.config
		if qshot.config.CONNECTION_POOLING:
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

##	if database == 'sqlite' and event_logging:
##		# store the main session (not the EventLog session),
##		# so that all queries go to the same session
##		import qshot.api.db
##		qshot.api.db._UNITTEST_SQLITE_SESSION = session

	return session

class SessionError(BaseException):
	pass

def fetch_all(query): # NOT IN USE
	try:
		result = query.all()
	except Exception as err:
		print 'ERROR 9882: '+str(err)
		query.session.rollback()
		query.session.close()
		try:
			result = query.all()
		except Exception as err:
			print 'ERROR 3912: '+str(err)
			from qshot import DatabaseError
			raise DatabaseError(err)
	return result

"""
The main session
"""
SESSION = init()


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
try:
	_init_events()
except:
	print 'SQL SESSION INIT EVENTS FAILED'



"""
The eventlog session. This is in a separate session so that main session commits
are faster.
"""
EVENTLOG_SESSION = init(event_logging=False)

def _save_session_info():
	"""Saves connection_id, time connection was established, etc.
	Not terribly useful any longer, since we're deprecating long running connections."""
	import time
	import qshot
	tm = time.time()
	env = get_environment()
	import qshot.api.db as db
	import qshot.sql.session as sess
	shitbang = [('code', 'qshot'),
	            ('version', qshot.__detailed_version__),
	            #('error_log', ERROR_LOG),
	            ('hostname', _SESSION['hostname']),
	            ('username', os.getenv('USERNAME', os.getenv('USER'))),
	            ('started', str(_SESSION['started'])),
	            ('connection_id', sess.SESSION._CONNECTION_ID),
	            ('connection_opened', str(sess.SESSION._OPENED)),
	            ('eventlog_connection_id', sess.EVENTLOG_SESSION._CONNECTION_ID),
	            ('path', qshot.ROOT),
	            ('result', '')]
	cols, values = [],[]
	for col, value in shitbang:
		cols.append(col)
		if isinstance(value, basestring):
			values.append("'%s'" % value)
		else:
			values.append(str(value))
	statement = 'INSERT INTO sessions (%s) VALUES (%s)' \
	    % (','.join(cols), ','.join(values))
	try:
		result = db.execute(statement, query_name = '_save_session_info')
	except Exception as err:
		print 'Save db session error:',repr(err)
		print '   '+statement
		return
	#print round(time.time()-tm, 3), result.lastrowid, statement

	_SESSION['id'] = result
	return result

def _update_session_info(column, value):
	try:
		import qshot.api.db as db
		closed = ''
		if value in ('closed','restart'):
			closed = ", closed='%s'" % dt.datetime.now()
			statement = "UPDATE sessions set %s='%s'%s WHERE id=%i" \
			    % (column, value, closed, _SESSION['id'])
		print statement
		db.execute(statement)
	except:
		pass

if __name__=='__main__':
	setup_database()

	import 	qshot.sql.model as m
	pr = m.Project('test')
	s = m.Shot('test', project=pr)
	a = m.Asset('test', project=pr)
	s.assets = [a]
	s.add_to_session()
	s.commit()
	s