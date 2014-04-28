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
sqlalchemy.exc.InvalidRequestError: This Session's transaction has been
rolled back due to a previous exception during flush. To begin a new
transaction with this Session, first issue Session.rollback(). Original
exception was: (OperationalError) (1048, "Column 'start' cannot be null")

sqlalchemy.exc.StatementError: Can't reconnect until invalid transaction is
rolled back (original cause: InvalidRequestError: Can't reconnect until
invalid transaction is rolled back) 'SELECT `Shot`.id AS `Shot_id`, `Shot`.sg...

sqlalchemy.exc.OperationalError: (OperationalError) (1205, 'Lock wait timeout
exceeded; try restarting transaction') 'INSERT INTO `Shot` (id, sg, code,
'''

import sqlalchemy
import sqlalchemy.orm
import qshot.sql.config as config
import qscripts_config as qsconfig

DB_NUM = 3
TEST_DB = False
ECHO = False

USE_DEBUG_SESSION = True

class qSession(sqlalchemy.orm.Session):
	'''Subclass of standard sqlalchemy session. Simply adds the ability to count
	the number of queries made, to make it easier to notice clumsy code that
	makes too many database requests - and to set a breakpoint for checking all queries.'''
	_queries = []

	def query(self, *entities, **kwargs):
		"""Return a new ``Query`` object corresponding to this ``Session``."""
		self._queries.append((entities, kwargs))
		return self._query_cls(entities, self, **kwargs)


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
         echo = ECHO,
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
		mysql_url = qsconfig.mysql_url
		if test_db:
			mysql_url = mysql_url.replace('qshot', 'testdb')
		elif 'qshot%i'%DB_NUM not in mysql_url:
			mysql_url = mysql_url.replace('qshot', 'qshot%i'%DB_NUM)
		engine = sqlalchemy.create_engine(mysql_url, echo=echo, convert_unicode=True)

	if create:
		# todo: check if table exists
		tm = time.time()
		import qshot.sql.base as _base
		_base.DeclarativeBase.metadata.create_all(engine)
		print 'DeclarativeBase.metadata.create_all(engine)', time.time()-tm

	# scoped: http://stackoverflow.com/questions/9619789/sqlalchemy-proper-session-handling-in-multi-thread-applications
	session = sqlalchemy.orm.sessionmaker(bind=engine, class_=qSession)()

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

# the eventlog session. This is in a separate session so that main session commits
# are faster - and we need to commit events after the new entities have been
# inserted in any case. Acyually, we could just store the evnts somewhere and only
# add them after entities have been committed, but don't bother
EVENTLOG_SESSION = init(event_logging=False)

# Separate session used for executing random sql statements here and there, without
# running the risk of rollback'y errors sneaking into the main session. Probably decrepate.
SILLY_SESSION = init(event_logging=False)

if __name__=='__main__':
	setup_database()
	import qshot.sql._unittests.test_timetracking as test_timetracking
	test_timetracking.test1()
	#test_main.test2()