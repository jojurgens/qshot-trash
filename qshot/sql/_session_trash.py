
'''
2016-09
sqlalchemy.orm.exc.DetachedInstanceError:
 Parent instance <Asset at 0xe132e10> is not bound to a Session; lazy load
 operation of attribute 'project' cannot proceed

--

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

def print_do_execute():
	"""
	Patch into SqlAlchemy so that all queries to the database are printed.
	Obviously, there must be a proper way to do this, but since this is only for
	testing, and kind of silly hack will do.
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
		try:
			statement_str = statement % parameters
		except Exception as err:
			print 'SQL STATEMENT PRINT ERROR', repr(err)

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
			from qshot.config import DatabaseError
			raise DatabaseError(err)
	return result