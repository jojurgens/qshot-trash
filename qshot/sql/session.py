# @sx
import os, sys, time
import datetime as dt
import warnings
import sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------+

import database_config
import qshot
import qshot.config
import qshot.sql.config as config
import sqlalchemy
import sqlalchemy.orm

#Uncomment below in order to patch into SqlAlchemy so that all queries to the
#database are printed. Obviously, there must be a proper way to do this, but
#since this is only for testing, and kind of silly hack will do.
## import qshot.sql._session_trash
## qshot.sql._session_trash.print_do_execute()

CHARSET = '?charset=utf8'

CONNECTION_POOLING = True
"""Impose a limit on the number of open connections"""

# ------------------------------------------------------------------------------

def init(database  = database_config.DATABASE,
         in_memory = database_config.IN_MEMORY,
         sqlite_path = database_config.SQLITE_PATH,
         echo      = False,
         create    = False,
         event_logging = True):
	if os.getenv('QSHOT_SQLITE','') in ('1','True') and database.lower()=='mysql':
		raise EnvironmentError('MySql specified, but QSHOT_SQLITE is True')

	if database == 'sqlite':
		if in_memory:
			engine = sqlalchemy.create_engine('sqlite:///:memory:')
			create = True
		else:
			url_sqlite = 'sqlite:///' + sqlite_path
			create = not os.path.exists(sqlite_path)
			engine = sqlalchemy.create_engine(url_sqlite, echo=echo)
	else:
		mysql_url = database_config.mysql_url # +'?charset=utf8'

		if CONNECTION_POOLING:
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
		import qshot.sql.model
		_base.DeclarativeBase.metadata.create_all(engine)
		##print 'DeclarativeBase.metadata.create_all(engine)', time.time()-tm

	# scoped: http://stackoverflow.com/questions/9619789/sqlalchemy-proper-session-handling-in-multi-thread-applications
	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)#, class_=sqlalchemy.orm.Session)#, class_=qSession)()
	session = sessionmaker()
	session._ENGINE = engine # SESSION.connection().engine

	if event_logging:
		#sqlalchemy.event.listen(mapper, 'before_insert', before_insert)
		import qshot.sql.events as events
		events._install_event(session, 'after_commit', events.after_commit)
		events._install_event(session, 'before_flush', None)

	try:
		session._CONNECTION_ID = session.execute('SELECT CONNECTION_ID()').fetchall()[0][0]
		session._OPENED = dt.datetime.now()
	except Exception as err:
		session._CONNECTION_ID = repr(err)
		session._OPENED = dt.datetime.now()

	return session


def _init_events(): # huh?
	import qshot.config
	if qshot._SQLITE or os.getenv('QSHOT_SQLITE'):
		raise qshot.FUCK_THIS_SHIT('sqlite')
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
				# OperationalError(1241, 'Operand should contain 1 column(s)')
				# OperationalError('(OperationalError) (1054, "Unknown column \'asset_id\' in \'field list\'
				if str(args[0].original_exception) == "OperationalError(2006, 'MySQL server has gone away')":
					print 'CONNECTION ERROR'



def _save_session_info():
	"""Saves connection_id, time connection was established, etc.
	Not terribly useful any longer, since we're deprecating long running connections."""
	import time
	import qshot
	tm = time.time()
	env = get_environment()
	import qshot.api.db as db
	import qshot.sql.session as sess
	data = [('code', 'qshot'),
	            ('version', qshot.__detailed_version__),
	            ('hostname', _SESSION['hostname']),
	            ('username', qshot.USERNAME),
	            ('started', str(_SESSION['started'])),
	            ('connection_id', sess.SESSION._CONNECTION_ID),
	            ('connection_opened', str(sess.SESSION._OPENED)),
	            ('eventlog_connection_id', sess.EVENTLOG_SESSION._CONNECTION_ID),
	            ('path', qshot.ROOT),
	            ('result', '')]
	cols, values = [],[]
	for col, value in data:
		cols.append(col)
		if isinstance(value, basestring):
			values.append("'%s'" % value)
		else:
			values.append(str(value))
	statement = 'INSERT INTO sessions (%s) VALUES (%s)' \
	    % (','.join(cols), ','.join(values))
	try:
		result = db.execute(statement, query_name = 'q::_save_session_info')
	except Exception as err:
		print 'Save db session error:',repr(err)
		print '   '+statement
		return
##	print '_save_session_info', round(time.time()-tm, 3)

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
	init(create=True, echo=True)
else:
	# The main session
	SESSION = init()
	if qshot._SQLITE:
		EVENTLOG_SESSION = None
	else:
		try:
			_init_events()
			# The eventlog session. This is in a separate session so that main session
			# commits are faster. Probably completely pointless.
			EVENTLOG_SESSION = init(event_logging=False)
		except:
			print 'SQL SESSION INIT EVENTS FAILED'
			EVENTLOG_SESSION = None


	if EVENTLOG_SESSION is None:
		# Just to be on the safe side
		import events
		events.NO_EVENTS2 = True
##if SQLITE:
##	import events
##	events.NO_EVENTS2 = True
##	SQLITE_FILE = os.getenv('QSHOT_SQLITE_FILE',
##	                        os.path.splitext(__file__)[0]+'.sqlite')
##
##if __name__=='__main__':
##	if SQLITE:
##		init(database = 'sqlite',
##		     in_memory = not SQLITE_FILE,
##		     sqlite_path = SQLITE_FILE,
##		     create = True, echo=True)
##	else:
##		init(create=True, echo=True)
##
##elif SQLITE:
##	SESSION = init(database='sqlite',
##	               in_memory = not SQLITE_FILE,
##	               sqlite_path = SQLITE_FILE,
##	               event_logging = False)
##	EVENTLOG_SESSION = None
##else:
##	# The main session
##	SESSION = init()
##	try:
##		_init_events()
##	except:
##		print 'SQL SESSION INIT EVENTS FAILED'
##
##	# The eventlog session. This is in a separate session so that main session
##	# commits are faster. Probably completely pointless.
##	EVENTLOG_SESSION = init(event_logging=False)
##
##SESSION.SQLITE = SQLITE