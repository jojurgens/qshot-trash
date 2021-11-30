from __future__ import print_function

import time
import logging
import datetime as dt

from . import _sqlalchemy_imports as sq # This needs to be imported BEFORE any SqlAlchemy stuff because Maya
import qshot.sql
import base

if qshot.sql.FLASK_SQA_HACK:
	SESSION = base.FLASK_SQA.session
	EVENTLOG_SESSION = base.FLASK_SQA.session
	SQLITE = False
else:
	import os, sys, time
	import datetime as dt
	import warnings
	import sys
	import sqlalchemy
	import sqlalchemy.orm
	import qshot
	import qshot.config

	"""
	Uncomment the call to ``_override_execute()`` in order to patch into
	SqlAlchemy so that all queries to the database are printed.
	There's probably a proper way to do this, but since this is only for
	testing, this kind of silly hack will do.
	"""
	#from helpers import _execute_query_with_print
	#_execute_query_with_print()

	CHARSET = '?charset=utf8'

_LOG = logging.getLogger(__name__)

# ------------------------------------------------------------------------------
_dbconfig = qshot.database_config
_dbconfig.init(caller='session')

def init(database  = _dbconfig.database,
         in_memory = _dbconfig.sqlite_in_memory,
         sqlite_path = _dbconfig.sqlite_path,
         echo      = False,
         create    = False,
         event_logging = True):

	if os.getenv('QSHOT_SQLITE','') in ('1','True') and database.lower()=='mysql':
		raise EnvironmentError('MySql specified, but QSHOT_SQLITE is True')

	if database == 'sqlite':
		if sqlite_path:
			if in_memory:
				raise qshot.ArgumentError("sqlite_path and sqlite_in_memory can't both be True")
			url_sqlite = 'sqlite:///' + sqlite_path
			create =  not os.path.exists(sqlite_path)
			engine = sqlalchemy.create_engine(url_sqlite, echo=echo)
		else:
			engine = sqlalchemy.create_engine('sqlite:///:memory:', echo=echo)
			create = True
	else:
		if qshot.sql.CONNECTION_POOLING:
			# Impose a limit on the number of open connections
			from sqlalchemy.pool import QueuePool
			poolclass = QueuePool
		else:
			poolclass = None

		engine = sqlalchemy.create_engine(_dbconfig.mysql_url+CHARSET,
		                                  echo = echo,
		                                  poolclass = poolclass,
		                                  convert_unicode = True)

	if create:
		# todo: check if table exists
		tm = time.time()
		import model
		base.DeclarativeBase.metadata.create_all(engine)
		##print('DeclarativeBase.metadata.create_all(engine) - {:.2f} sec'.format(time.time()-tm)

	# scoped: http://stackoverflow.com/questions/9619789/sqlalchemy-proper-session-handling-in-multi-thread-applications
	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)
	session = sessionmaker()
	session._ENGINE = engine

	if event_logging and not create:
		import qshot.sql.events as events
		events._install_event(session, 'after_commit', events.after_commit)
		events._install_event(session, 'before_flush', None)

	try:
		if qshot.sql._SESSION_TIMES_CONNECTED < 3:# or qshot._KARDEMOMME_FIXES:
			tm = time.time()
		if os.getenv('QSHOT_SQLITE'):
			session._CONNECTION_ID = 1234567890
		else:
			session._CONNECTION_ID = session.execute('SELECT CONNECTION_ID()').fetchall()[0][0]
		session._OPENED = dt.datetime.now()

		if qshot.sql._SESSION_TIMES_CONNECTED < 3:# or qshot._LOCATION=='kristiansand':
			# Only log the first couple of connects, as the initial connect is often
			# slower than subsequent connects.
			# FIXME: Should log slow connects later on as well
			msg = ('SQA: Connect in {:.2f} seconds {}'
			       .format(time.time()-tm, qshot.sql._SESSION_TIMES_CONNECTED))
			_LOG.nag(msg)

	except Exception as err:
		qshot.RAISE_HELL(repr(err))
		session._CONNECTION_ID = repr(err)
		session._OPENED = dt.datetime.now()
	qshot.sql._SESSION_TIMES_CONNECTED += 1
	return session


def _init_events(): # huh?
	if qshot.database_config.sqlite:
		raise qshot.exc.DatabaseError('sqlite')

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
		print('SESSION invalidate')
		if str(args[0].original_exception) == "OperationalError(2006, 'MySQL server has gone away')":
			print('CONNECTION ERROR')


def _make_things_fail():
	"""Purposely do something that will invalidate the session.
	This is to test Qshot's automatic reconnect functionality."""
	import model
	shot = model.Shot(code=[1,2,3])
	shot.add_to_session()
	shot.commit(auto_reconnect=False)

def setup_session():
	global SESSION, EVENTLOG_SESSION
	if not qshot.sql.FLASK_SQA_HACK and not os.getenv('CREATING_DB', None):
		# The main session
		SESSION = init()
		if qshot.database_config.sqlite:
			if qshot.database_config._sqlite_events:
				_init_events()
				EVENTLOG_SESSION = SESSION
			else:
				EVENTLOG_SESSION = None
		else:
			_init_events()
			# The eventlog session. This is in a separate session so that main session
			# commits are faster. Probably completely pointless.
			EVENTLOG_SESSION = init(event_logging=False)

		if EVENTLOG_SESSION is None:
			# Just to be on the safe side
			import events
			events.NO_EVENTS2 = True

if __name__=='__main__':
	init(create=True, echo=False)
else:
	setup_session()
