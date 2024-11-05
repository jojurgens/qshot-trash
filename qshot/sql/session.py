from __future__ import print_function

import time
import datetime as dt

from . import _sqlalchemy_imports as sq # This needs to be imported BEFORE any SqlAlchemy stuff because Maya

from qshot import loggers, TYPE_CHECKING
from . import base
from . import config
from ._sqlalchemy_imports import SQA_2

if TYPE_CHECKING:
	import sqlalchemy.engine.base
	import sqlalchemy.orm.session

import os, time
import datetime as dt
import sqlalchemy
import sqlalchemy.orm
import qshot
import qshot.config

if 0:
	"""
	Enable the call to ``_override_execute()`` in order to patch into
	SqlAlchemy so that all queries to the database are printed.
	There's probably a proper way to do this, but since this is only for
	testing, this kind of silly hack will do.
	"""
	from .helpers import _execute_query_with_print
	_execute_query_with_print()

CHARSET = '?charset=utf8'

_LOG = loggers.getLogger(__name__)

# ------------------------------------------------------------------------------
_dbconfig = qshot.database_config()
_dbconfig.init(caller='session')

def get_engine(
	    database = _dbconfig.database, # type: str
	    sqlite_in_memory = _dbconfig.sqlite_in_memory, # type: bool
	    sqlite_path = _dbconfig.sqlite_path, # type: str
	    sqlite_overwrite = False,
	    echo = False,
	    create = False,
	):
	if database == 'sqlite':
		if sqlite_path:
			if sqlite_in_memory:
				raise qshot.ArgumentError("sqlite_path and sqlite_in_memory can't both be True")
			url_sqlite = 'sqlite:///' + sqlite_path
			create = sqlite_overwrite or not os.path.exists(sqlite_path)
			engine = sqlalchemy.create_engine(url_sqlite, echo=echo)
		else:
			engine = sqlalchemy.create_engine('sqlite:///:memory:', echo=echo)
			create = True
	else:
		if config.CONNECTION_POOLING:
			# Impose a limit on the number of open connections
			from sqlalchemy.pool import QueuePool
			poolclass = QueuePool
		else:
			poolclass = None
		args = {
			'echo': echo,
			'poolclass': poolclass,
		}
		if not SQA_2:
			args['convert_unicode'] = True
		engine = sqlalchemy.create_engine(_dbconfig.database_url+CHARSET, **args)
	return engine # type: sqlalchemy.engine.base.Engine

import traceback
def init(
	    database = _dbconfig.database,
	    sqlite_in_memory = _dbconfig.sqlite_in_memory,
	    sqlite_path = _dbconfig.sqlite_path,
	    sqlite_overwrite = False,
	    echo = False,
	    create = False,
	    event_logging = True,
	    print_connect = False
	):
	if qshot._PY3 and 'dev' in __file__.lower():
		if database=='mysql' and not any([
			os.getenv('MYSQL_UNITTEST'),
			os.getenv('QSHOT_TEST_DB')
		]) and not any((
			getattr(qshot, '_RUNNING_QCLOCK', False),
			getattr(qshot, '_RUNNING_GUI', False)
		)):
			stack = traceback.extract_stack()
			for stackpath in [st.filename.split(os.sep) for st in stack]:
				if 'tests' in stackpath and 'test_pages' not in stackpath:
					raise RuntimeError('Running unittests with MySQl')

	sqlite = sqlite_in_memory or sqlite_path not in (None, '')
##	if not sqlite:
##		raise Exception("SQLITE")
	if qshot.REST_NO_SQLA and not sqlite:
		qshot.RAISE_HELL('rest')

	if sqlite and database.lower()=='mysql':
		raise EnvironmentError('MySql specified, but supposed to use SqLite')

	engine = get_engine(database, sqlite_in_memory, sqlite_path,
						sqlite_overwrite, echo, create)

	if create:
		# todo: check if table exists
		tm = time.time()
		from . import model
		base.DeclarativeBase.metadata.create_all(engine)
		##print('DeclarativeBase.metadata.create_all(engine) - {:.2f} sec'.format(time.time()-tm)

	# scoped: http://stackoverflow.com/questions/9619789/sqlalchemy-proper-session-handling-in-multi-thread-applications
	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)
	session = sessionmaker()
	session._ENGINE = engine

	if event_logging and not create:
		from . import events
		events._install_event(session, 'after_commit', events.after_commit)
		events._install_event(session, 'before_flush', None)

	if 1:
		if config._SESSION_TIMES_CONNECTED < 3:
			tm = time.time()
		#if os.getenv('QSHOT_SQLITE'):
		#	session._CONNECTION_ID = 1234567890
		#else:
		#	session._CONNECTION_ID = session.execute('SELECT CONNECTION_ID()').fetchall()[0][0]
		session._OPENED = dt.datetime.now()

		if config._SESSION_TIMES_CONNECTED < 3:# or qshot._LOCATION=='kristiansand':
			# Only log the first couple of connects, as the initial connect is often
			# slower than subsequent connects.
			# FIXME: Should log slow connects later on as well
			msg = ('SQA: Connect in {:.2f} seconds {}'
			       .format(time.time()-tm, config._SESSION_TIMES_CONNECTED))
			_LOG.nag(msg)

	"""except Exception as err:
		qshot.RAISE_HELL(repr(err))
		session._CONNECTION_ID = repr(err)
		session._OPENED = dt.datetime.now()
	"""
	config._SESSION_TIMES_CONNECTED += 1
	if print_connect:
		print(
			'Inited session %i: %s'
			% (
				config._SESSION_TIMES_CONNECTED,
				str(session).split(' at')[-1].split('>')[0],
			)
		)
	return session


def _init_events(): # huh?
	if qshot.database_config().sqlite:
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

SESSION, EVENTLOG_SESSION = None, None # type: sqlalchemy.orm.session.Session, sqlalchemy.orm.session.Session
def setup_session(print_connect=False):
	global SESSION, EVENTLOG_SESSION
	if qshot.REST_NO_SQLA and not _dbconfig.sqlite:
		return
	if _dbconfig.sqlite:
		SESSION = init(
			database = 'sqlite',
			sqlite_path = _dbconfig.sqlite_path,
			sqlite_in_memory = _dbconfig.sqlite_in_memory,
			create = True,
			echo = False
		)
	elif not os.getenv('CREATING_DB', None):
		# The main session
		SESSION = init(print_connect=print_connect)
		if qshot.database_config().sqlite:
			if qshot.database_config().sqlite_events:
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
			from . import events
			events.NO_EVENTS2 = True

# FixMe: Tis ought to be redundant, but unittests need it
# ONLY Used by api2/qshot4
def setup_sqlite_session(in_memory = True,
                         dbpath = qshot.database_config().sqlite_path,
                         echo = False,
                         create = True,
                         test_db = False,
                         events = False):
	if os.getenv('LIVE_UNITTESTS'):
		raise EnvironmentError('Not supposed to use SqLite now')
	import qshot.sql.events as events
	import qshot.sql.model as m
	global SESSION
	os.environ['QSHOT_SQLITE'] = '1'
	session = init(database='sqlite',
	               sqlite_path=os.getenv('SQLITE_PATH'),
	               sqlite_in_memory=not os.getenv('SQLITE_PATH'),
	               create=True, echo=False)
	SESSION = session
	events.NO_EVENTS2 = True
	#events.EventLog._session = session
	qshot.startup.LoggedInUser._USER = None

	for table in m.TABLES.values():
		table._session = session
	if echo:
		print('setup_sqlite_session > %s' % SESSION)
		print('sqlite session:', str(session).split(' ')[-1][:-1])
	return session
_setup_sqlite_session = setup_sqlite_session

if __name__=='__main__':
	init(create=True, echo=False)
else:
	setup_session(print_connect=config.PRINT_SESSION_ID)
