# @sx
import os, sys, time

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
This Session's transaction has been rolled back due to a previous exception
during flush. To begin a new transaction with this Session, first issue
Session.rollback(). Original exception was: (OperationalError) (1205, 'Lock
wait timeout exceeded; try restarting transaction'

sqlalchemy.exc.InvalidRequestError: This Session's transaction has been
rolled back due to a previous exception during flush. To begin a new
transaction with this Session, first issue Session.rollback(). Original
exception was: (OperationalError) (1048, "Column 'start' cannot be null")

sqlalchemy.exc.StatementError: Can't reconnect until invalid transaction is
rolled back (original cause: InvalidRequestError: Can't reconnect until
invalid transaction is rolled back) 'SELECT `Shot`.id AS `Shot_id`, `Shot`.sg...

sqlalchemy.exc.OperationalError: (OperationalError) (1205, 'Lock wait timeout
exceeded; try restarting transaction') 'INSERT INTO `Shot` (id, sg, code,

sqlalchemy.exc.InvalidRequestError: This transaction is inactive

ONLY SEEN ONCE: movieDrop card view
sqlalchemy.orm.exc.DetachedInstanceError: Instance <Asset at 0x8b9c050> is not bound to a Session; attribute refresh operation cannot proceed

'''

import sqlalchemy
import sqlalchemy.orm
import qshot.sql.config as config
import qscripts_config as qsconfig

DB_NUM = '3'
TEST_DB = False
CHARSET = '?charset=utf8'

USE_DEBUG_SESSION = True


# ------------------------------------------------------------------------------
"""
Hook into SqlAlchemy's standard ``do_execute`` method, in order to add
optional printing and tracking of all queries.

Note that doing this, instead of passing``echo=True``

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

from sqlalchemy.engine.default import DefaultDialect
_DO_EXECUTE_ORIG = DefaultDialect.do_execute
_DO_EXECUTE_MANY_ORIG = DefaultDialect.do_executemany

ECHO = False#'jj' in __file__
QUERIES = (None, [])['jj' in __file__]
QUERY_CALLBACK = None
from qshot.lib.error_handling import ERROR

"""
Mommmy, I broke something. Reverted to 2.0


	if ECHO:
		try:
			print '\n', statement_str
		except:
			pass
	result = cursor.execute(statement, parameters)
	"" "
			try:
			result = cursor.execute(statement, parameters)
		except Exception as err:
			if config.HANDLE_ERRORS:
				ERROR(err, message='Sql query error:\n'+statement_str)
			else:
				raise(err)
	" ""

	if QUERY_CALLBACK is not None:
		QUERY_CALLBACK(statement_str, statement, parameters, result)

	if QUERIES is not None:
		QUERIES.append((statement_str, statement, parameters))

"""
# reverted to 2.0
def do_execute(self, cursor, statement, parameters, context=None):
	try:
		statement_str = statement % parameters
		if ECHO:
			print '\n', statement_str
	except:
		statement_str = 'TypeError: not all arguments converted during string formatting'

	# 2.0
	result = cursor.execute(statement, parameters)

	# 2.2
	"""
	try:
		result = cursor.execute(statement, parameters)
	except Exception as err:
		if config.HANDLE_ERRORS:
			ERROR(err, message='Sql query error:\n'+statement_str)
		else:
			raise(err)
	"""

	if QUERY_CALLBACK is not None:
		QUERY_CALLBACK(statement_str, statement, parameters, result)

	if QUERIES is not None:
		QUERIES.append((statement_str, statement, parameters, result))


def do_executemany(self, cursor, statement, parameters, context=None):
	try:
		statement_str = statement % parameters
	except Exception as err:
		statement_str = err

	if ECHO:
		try:
			print '\ndo_executemany', self, statement
		except:
			pass
	# 2.0
	result = cursor.execute(statement, parameters)
	# 2.2
	"""
	try:
		result = cursor.execute(statement, parameters)
	except Exception as err:
		if config.HANDLE_ERRORS:
			ERROR(err, message='Sql query error:\n'+statement_str)
		else:
			raise(err)
	"""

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
"""
if 'jj' in __file__:
	override_queries(True)
"""

# ------------------------------------------------------------------------------

##class qSession(sqlalchemy.orm.Session):
##	'''Subclass of standard sqlalchemy session. Simply adds the ability to count
##	the number of queries made, to make it easier to notice clumsy code that
##	makes too many database requests - and to set a breakpoint for checking all queries.'''
##	_queries = []
##
##	def query(self, *entities, **kwargs):
##		"""Return a new ``Query`` object corresponding to this ``Session``."""
##		self._queries.append((entities, kwargs))
##		return self._query_cls(entities, self, **kwargs)


def setup_database(database = config.DATABASE,
                   in_memory = config.IN_MEMORY,
                   dbpath = config.SQLITE_PATH,
                   echo = True,
                   create_all = True,
                   test_db = False):

	import qshot.sql.model
	session = init(database, in_memory, dbpath, echo,
	               create_all, test_db)
	return session



def init(database = config.DATABASE,
         in_memory = config.IN_MEMORY,
         dbpath = config.SQLITE_PATH,
         scoped = False,
         echo = False,
         create_all = False,
         test_db = False,
         event_logging = True):

	engine = None
	if database == 'sqlite':
		url_sqlite = 'sqlite:///'+dbpath
		if in_memory:
			# broken
			engine = sqlalchemy.create_engine('sqlite:///:memory:')
			create_all = True
		else:
			engine = sqlalchemy.create_engine(url_sqlite, echo=echo)
			create_all = True #not os.path.exists(dbpath)
			#if not os.path.exists(dbpath):
			#	create = True # create .db file with all tables if it doesnt exist

	else:
		mysql_url = qsconfig.mysql_url
		if test_db:
			mysql_url = mysql_url.replace('qshot', 'testdb')
		elif 'qshot%s'%DB_NUM not in mysql_url:
			mysql_url = mysql_url.replace('qshot', 'qshot%s'%DB_NUM)
		# +'?charset=utf8'
		#pool_recycle = None#[25200, 60]['jj' in __file__]
		engine = sqlalchemy.create_engine(mysql_url+CHARSET,
		                                  echo=echo,
		                                  convert_unicode=True)
		#                                 pool_recycle=pool_recycle)

	if create_all:
		# todo: check if table exists
		tm = time.time()
		import qshot.sql.base as _base
		_base.DeclarativeBase.metadata.create_all(engine)
		print 'DeclarativeBase.metadata.create_all(engine)', time.time()-tm

	# 2.0
	sessionmaker = sqlalchemy.orm.sessionmaker(bind=engine)#, class_=sqlalchemy.orm.Session)#, class_=qSession)()
	session = sessionmaker()

	# 2.2
	"""
	# scoped: http://stackoverflow.com/questions/9619789/sqlalchemy-proper-session-handling-in-multi-thread-applications
	session_factory = sqlalchemy.orm.sessionmaker(bind=engine)#, class_=sqlalchemy.orm.Session)#, class_=qSession)()
	if scoped:
		#session_factory = sessionmaker(bind=some_engine)
		session = sqlalchemy.orm.scoped_session(session_factory)
	else:
		#session_factory = sqlalchemy.orm.sessionmaker(bind=engine)#, class_=sqlalchemy.orm.Session)#, class_=qSession)()
		session = session_factory()
	"""

	if event_logging:
		#sqlalchemy.event.listen(mapper, 'before_insert', before_insert)
		import qshot.sql.events
		sqlalchemy.event.listen(session, 'after_commit',
		                        qshot.sql.events.after_commit)

	return session


class SessionError(BaseException):
	pass

def fetch_all(query):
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
			from qshot.config import DatabaseError
			raise DatabaseError(err)
	return result

# the main session
SESSION = init()

'''
The eventlog session. This is in a separate session so that main session commits
are faster.

This should be changed to adding the events to the main session *after*
the main commit has finished. Having a separate session and confusing, and
difficultier to uinuit test.
'''
EVENTLOG_SESSION = init(event_logging=False)

##"""
##Separate session used for executing random sql statements here and there,
##without running the risk of rollback'y errors sneaking into the main session.
##Probably decrepate.
##"""
##SILLY_SESSION = init(event_logging=False)

if __name__=='__main__':
	setup_database()
	#import qshot.sql._unittests.test_timetracking as test_timetracking
	#test_timetracking.test1()
	#test_main.test2()
	import qshot.sql.model as m
	query = m.Project.query().filter(m.Project.id==324)
	query = query.options(m.sq.orm.joinedload('users'))
	entity = query.one()
	entity