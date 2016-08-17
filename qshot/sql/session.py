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
# ------------------------------------------------------------------------------

# remove test tables
"""
DROP TABLE `qshot4`.`x_asset_projectfile`;
DROP TABLE `qshot4`.`x_asset_publishevent`;
DROP TABLE `qshot4`.`x_publishevent_projectfile`;
DROP TABLE `qshot4`.`x_sequence_projectfile`;
DROP TABLE `qshot4`.`x_sequence_publishevent`;
DROP TABLE `qshot4`.`x_shot_projectfile`;
DROP TABLE `qshot4`.`x_shot_publishevent`;
DROP TABLE `qshot4`.`x_published_self`;
DROP TABLE `qshot4`.`projectfile`;
DROP TABLE `qshot4`.`publishevent`;

CREATE TABLE `ProjectFile` (
	code VARCHAR(256),
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL NOT NULL,
	projectname VARCHAR(64),
	id INTEGER NOT NULL AUTO_INCREMENT,
	name VARCHAR(256),
	path_base VARCHAR(256),
	master BOOL,
	link_type VARCHAR(32),
	link_code VARCHAR(256),
	published BOOL,
	version INTEGER,
	step VARCHAR(256),
	category VARCHAR(64),
	tagstr VARCHAR(2048),
	file_name VARCHAR(256),
	file_created DATETIME,
	file_modified DATETIME,
	file_exists BOOL,
	file_last_seen DATETIME,
	file_size_bytes BIGINT,
	file_size_mb FLOAT,
	file_ext VARCHAR(16),
	comments VARCHAR(9999),
	data BLOB,
	audit VARCHAR(256),
	_thumbnail VARCHAR(2048),
	updated_by_id INTEGER,
	created_by_id INTEGER,
	project_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1)),
	CHECK (master IN (0, 1)),
	CHECK (published IN (0, 1)),
	CHECK (file_exists IN (0, 1))
)
CREATE TABLE `PublishEvent` (
	id INTEGER NOT NULL AUTO_INCREMENT,
	code VARCHAR(256),
	created_by_str VARCHAR(64),
	updated_by_str VARCHAR(64),
	created_at DATETIME,
	updated_at DATETIME,
	retired BOOL NOT NULL,
	projectname VARCHAR(64),
	name VARCHAR(256),
	path_base VARCHAR(256),
	link_type VARCHAR(32),
	link_code VARCHAR(256),
	publish BOOL,
	master BOOL,
	`release` BOOL,
	public BOOL,
	snapshot BOOL,
	snapshot_file VARCHAR(256),
	step VARCHAR(256),
	tagstr VARCHAR(2048),
	message VARCHAR(9999),
	audit VARCHAR(256),
	data BLOB,
	_thumbnail VARCHAR(2048),
	updated_by_id INTEGER,
	created_by_id INTEGER,
	project_id INTEGER,
	PRIMARY KEY (id),
	CHECK (retired IN (0, 1)),
	CHECK (publish IN (0, 1)),
	CHECK (master IN (0, 1)),
	CHECK (`release` IN (0, 1)),
	CHECK (public IN (0, 1)),
	CHECK (snapshot IN (0, 1))
)
CREATE TABLE `x_Asset_PublishEvent` (
	`Asset_id` INTEGER,
	`PublishEvent_id` INTEGER,
	FOREIGN KEY(`Asset_id`) REFERENCES `Asset` (id),
	FOREIGN KEY(`PublishEvent_id`) REFERENCES `PublishEvent` (id)
)
CREATE TABLE `x_Sequence_ProjectFile` (
	`Sequence_id` INTEGER,
	`ProjectFile_id` INTEGER,
	FOREIGN KEY(`Sequence_id`) REFERENCES `Sequence` (id),
	FOREIGN KEY(`ProjectFile_id`) REFERENCES `ProjectFile` (id)
)
CREATE TABLE x_projectfile_self (
	parent_id INTEGER NOT NULL,
	child_id INTEGER NOT NULL,
	PRIMARY KEY (parent_id, child_id),
	FOREIGN KEY(parent_id) REFERENCES `ProjectFile` (id),
	FOREIGN KEY(child_id) REFERENCES `ProjectFile` (id)
)
CREATE TABLE `x_Asset_ProjectFile` (
	`Asset_id` INTEGER,
	`ProjectFile_id` INTEGER,
	FOREIGN KEY(`Asset_id`) REFERENCES `Asset` (id),
	FOREIGN KEY(`ProjectFile_id`) REFERENCES `ProjectFile` (id)
)
CREATE TABLE `x_Shot_PublishEvent` (
	`Shot_id` INTEGER,
	`PublishEvent_id` INTEGER,
	FOREIGN KEY(`Shot_id`) REFERENCES `Shot` (id),
	FOREIGN KEY(`PublishEvent_id`) REFERENCES `PublishEvent` (id)
)
CREATE TABLE `x_PublishEvent_ProjectFile` (
	`PublishEvent_id` INTEGER,
	`ProjectFile_id` INTEGER,
	FOREIGN KEY(`PublishEvent_id`) REFERENCES `PublishEvent` (id),
	FOREIGN KEY(`ProjectFile_id`) REFERENCES `ProjectFile` (id)
)
CREATE TABLE `x_Sequence_PublishEvent` (
	`Sequence_id` INTEGER,
	`PublishEvent_id` INTEGER,
	FOREIGN KEY(`Sequence_id`) REFERENCES `Sequence` (id),
	FOREIGN KEY(`PublishEvent_id`) REFERENCES `PublishEvent` (id)
)
CREATE TABLE `x_Shot_ProjectFile` (
	`Shot_id` INTEGER,
	`ProjectFile_id` INTEGER,
	FOREIGN KEY(`Shot_id`) REFERENCES `Shot` (id),
	FOREIGN KEY(`ProjectFile_id`) REFERENCES `ProjectFile` (id)
)
"""


# Various session error messages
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
import database_config
import qshot
import qshot.config
import qshot.sql.config as config
import sqlalchemy
import sqlalchemy.orm

TEST_DB = False
CHARSET = '?charset=utf8'

USE_DEBUG_SESSION = True
CONNECTION_POOLING = True


# ------------------------------------------------------------------------------

if 0:# and 'qshot-dev' in __file__:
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
	  qshot.sql.session.QUERY_CALLBACK = on_execute

	Yes, yes, I'm sure there's a better way
	"""
	if os.getenv('QSHOT_SQLITE','') == 'True':
		raise Exception('This wont work with SqLite')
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

	def __override_queries(state):
		if state:
			DefaultDialect.do_execute = do_execute
			DefaultDialect.do_executemany = do_executemany
		else:
			DefaultDialect.do_execute = _DO_EXECUTE_ORIG
			DefaultDialect.do_executemany = _DO_EXECUTE_MANY_ORIG

	__override_queries(True)


# ------------------------------------------------------------------------------

def init(database  = database_config.DATABASE,
         in_memory = database_config.IN_MEMORY,
         dbpath    = database_config.SQLITE_PATH,
         echo      = False,
         create    = False,
         event_logging = True):

	engine = None
	if database == 'sqlite':
		if in_memory:
			engine = sqlalchemy.create_engine('sqlite:///:memory:')
			create = True
		else:
			url_sqlite = 'sqlite:///' + dbpath
			create = True
			engine = sqlalchemy.create_engine(url_sqlite, echo=echo)
	else:
		mysql_url = database_config.mysql_url # +'?charset=utf8'

		if CONNECTION_POOLING:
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

##def fetch_all(query): # NOT IN USE
##	try:
##		result = query.all()
##	except Exception as err:
##		print 'ERROR 9882: '+str(err)
##		query.session.rollback()
##		query.session.close()
##		try:
##			result = query.all()
##		except Exception as err:
##			print 'ERROR 3912: '+str(err)
##			from qshot import DatabaseError
##			raise DatabaseError(err)
##	return result


def _init_events(): # huh?
	import qshot.config
	if qshot.config.SESSION_EVENTS\
	   and not os.getenv('QSHOT_SQLITE'):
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
	try:
		_init_events()
	except:
		print 'SQL SESSION INIT EVENTS FAILED'

	# The eventlog session. This is in a separate session so that main session
	# commits are faster. Probably completely pointless.
	if os.getenv('QSHOT_SQLITE'):
		EVENTLOG_SESSION = None
	else:
		EVENTLOG_SESSION = init(event_logging=False)