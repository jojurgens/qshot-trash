from __future__ import absolute_import
from qshot.qsix import basestring, map2
<<<<<<< HEAD
from qshot.lib.helpers import wordwrap
=======
>>>>>>> 10d1a603f9 (api2 imports)

__all__ = ['ConnectionWrapper',  'connect', 'execute', 'execute_query']

import sys, time
<<<<<<< HEAD
=======

if '-api2' in sys.argv and 'api2' not in __file__:
	from qshot.api import WrongApi
	raise WrongApi('Wrong api')

import MySQLdb
>>>>>>> 10d1a603f9 (api2 imports)

import qshot
if '-api2' in sys.argv:
	qshot.RAISE_HELL('Shouldnt have made it here')

if qshot._POSTGRES:
	import psycopg2 # type: ignore
else:
	import MySQLdb

_dbconfig = qshot.database_config()
import qshot.sql.helpers as sqh
import qshot.core._timing as _timing
from qshot import loggers
from .update import *

LOG = loggers.getLogger('qshot.api.db')

def select(table, columns, where, group_by='', order_by='code', _secret_arg=None):
	qshot.RAISE_HELL('db.select')

	LOG.debug("table='%s', columns='%s', where='%s'" % (table, columns, where))
	if _secret_arg != '3jkedjeie':
		print('api.request.select called') # breakpoint 2016-03-12
	if 'retired' not in where.lower():
		if where:
			where += ' AND retired=0'
		else:
			where = 'retired=0'
	query = 'SELECT {0} FROM {1} WHERE {2}'.format(columns, table, where)
	if group_by:
		query += ' GROUP BY '+group_by
	if order_by:
		query += ' ORDER BY '+order_by
	return execute_query(query)


class ConnectionWrapper(object): # Will be deprecated - waste of time
	"""
    Execute a query using standard SQL instead of SqlAlchemy.
    The query string is executed by compiling ``self._queryset.query``
    to a SELECT statement.

    Result is a list of dicts.

    * **expire** (bool):
      If True, immediately delete session and do not store
      any SqlAlchemy objects in Entity object.
    * **query_name**:
      Used for debug and logging
    * **session**:
      Execute query on given session, rather than opening a new
      MySQLdb session. Note that the session will not be auto committed.
	"""
	def __init__(self,
	             connection = None,
	             session = None,
	             _timing = None,
	             auto_close = True):
		if connection:
			import MySQLdb.connections
			if not isinstance(session, MySQLdb.connections.Connection):
				raise TypeError('connection must be instance of MySQLdb.connections.Connection')

		if _timing is None:
			self._timing = {}
		else:
			self._timing = _timing
		self._auto_close = auto_close
		self.result = None
		self.connection = connection

	def execute(self, query='', query_name='', **kwargs):
		tm = time.time()
		querystring = self._compile_sqlalchemy_query(query)

		if not self.connection:
			self.connect()

		querystring = querystring.replace('"Asset".','Asset.')
		result = execute_query(querystring,
		                       query_name = query_name,
		                       inject = kwargs,
		                       cursor = self.cursor(),
		                       timing=self._timing)
		if not _dbconfig.sqlite and self._auto_close:
			self.connection.close()
			self.connection = None
		return result
	_execute_query = execute

	def connect(self):
		"""Connecting with MySQLdb is slightly faster than using an SqlALchemy
		session. At least I think so"""
		if _dbconfig.sqlite:
			return
		tm = time.time()
		self.connection = connect()
		#self.cursor().execute('SELECT 1')
		self._timing['connect'] = round(time.time()-tm, 4)
		return self.connection

	def cursor(self):
		if _dbconfig.sqlite:
			return
		if not self.connection:
			self.connection = self.connect()

		if not qshot._POSTGRES:
			# should we reuse the cursor?
			if hasattr(self.connection, 'CURSOR'):
				self._cursor = self.connection.CURSOR
			else:
				self._cursor = self.connection.cursor()
				self.connection.CURSOR = self._cursor

		return self._cursor

	def close(self):
		if self.connection:
			self.connection.close()
		self.connection = None
		self._cursor = None

	def commit(self):
		self.connection.commit()

	def _compile_sqlalchemy_query(self, query):
		if not isinstance(query, basestring) \
		   and ('sqlalchemy.orm.query.Query' in repr(query)
		        or 'flask_sqlalchemy' in repr(query)):
			from qshot.sql.helpers import format_query
			query = format_query(query)
		return query

_DB_TIMES_CONNECTED = 0

def connect(dictcursor=True, database_type='postgres' if qshot._POSTGRES else 'mysql'):
	global _DB_TIMES_CONNECTED
	_DB_TIMES_CONNECTED += 1
	dbconfig = qshot.database_config()

	if not dbconfig._inited:
		dbconfig.init('api.db.connect')

	if database_type == 'mysql':
		kwargs = {
		    'host': dbconfig.hostname,
		    'port': dbconfig.port,
		    'user': dbconfig.user,
		    'passwd': dbconfig.password,
		    'db': dbconfig.db_name,
		    'use_unicode': True,
		    'charset': 'utf8'
		}

		if dictcursor:
			kwargs['cursorclass'] = MySQLdb.cursors.DictCursor

		connection = MySQLdb.connect(**kwargs)
		return connection
	elif database_type == 'postgres':
		kwargs = {
		    'host': dbconfig.hostname,
		    'port': dbconfig.port,
		    'user': dbconfig.user,
		    'password': dbconfig.password,
		    'dbname': dbconfig.db_name
		}

		if dictcursor:
			kwargs['cursor_factory'] = psycopg2.extras.DictCursor

		connection = psycopg2.connect(**kwargs)
		return connection
	else:
		raise ValueError("Invalid database_type. Use 'mysql' or 'postgres'.")



def execute_query(
	    statement,
	    query_name = '',
	    connection = None,
	    cursor = None,
	    caller = '',
	    commit = None,
	    _kdowbfpo2bfol = False,
	    inject = None,
	    record_class = None,

	    # just for compatibility w sqh._sq_exe
	    print_query = False,
	    print_timing = False,
	    scoped_session = None,
	    timing = None
	):
	"""Executes SELECT, INSERT, or UPDATE statements.

    Returns...

     * SELECT: List of dicts
     * INSERT: Last row id
     * UPDATE: Number of rows affected
	 """
	# todo: Do we need to support precommit with existing connections?
	# todo: Passing connection not working, we dont get cursor
	# test with c:\qvisten_pipeline\qshit-dev\qshot\sql\_maintenance\maintenance_2_6_x.py
	#if scoped_session:
	#	qshot.RAISE_HELL('scoped_session')
	try:
		if len(statement) > 80:
			# Query string may be too long to show in RollBar
			__STATEMENT_SPLIT = [
				wordwrap(statement).split('FROM')[0].split('\n'),
				'FROM',
				wordwrap(statement).split('FROM')[-1].split('\n')
			] # type: ignore
	except:
		qshot.report_exception()
	import qshot
	if qshot._POSTGRES:
		statement = sqh.my2pg(statement).replace('`', '"').replace('Project', '"Project"').replace('""Project""', '"Project"')
	if qshot.REST_NO_SQLA:
		qshot.RAISE_HELL('rest')

	def EXECUTE(cursor, x):
		tm = time.time()
		if _dbconfig.sqlite:
			from qshot.sql.session import SESSION
			resultproxy = SESSION.execute(x)
			#print(str(SESSION).split(' ')[-1][:-1], x)
			timing['execute'] = time.time() - tm
			return resultproxy
		else:
			if qshot._POSTGRES:
				cursor = cursor or connection.cursor(cursor_factory=psycopg2.extras.DictCursor)
			else:
				cursor = cursor or connection.cursor()
			cursor.execute(x)
			timing['execute'] = time.time() - tm
			return cursor

	if timing is not None:
		timing['execute'] = {}
		timing = timing['execute']
	else:
		timing = {}
	timing['time_total'] = time.time()

	if query_name in (None,'','api.find'): # figure out the query name - this is useful for debug purposes but not important
		if caller:
			query_name = caller
		else:
			query_name = ' '.join(statement.split())
			if query_name.lower().startswith('select') and 'FROM' in statement:
				query_name = ("\nSELECT ... " + query_name.split('FROM ')[-1][:100])

	if query_name is not None and not isinstance(query_name, basestring):
		raise TypeError(query_name)

	# Connect to MySQL database - unless an already established connection has
	# been passed. If this is an SqLite unittest, we do other shit
	existing_connection = connection is not None
	if not _dbconfig.sqlite and (not connection and not cursor):
		tm = time.time()
		connection = connect()
		timing['connect'] = time.time() - tm

	# Figure out if query is SELECT, UPDATE, INSERT or DELETE
	operation = _get_operation(statement, _kdowbfpo2bfol)

	tm = time.time()
	if not _dbconfig.sqlite:
		cursor = EXECUTE(cursor, "SET NAMES 'utf8'")

	timing['start'] = time.time() - tm

	sqlite_resultproxy = None
	if isinstance(statement, (list,tuple)):
		raise TypeError('statement is list or tuple')
	else:
		if _dbconfig.sqlite:
			sqlite_resultproxy = EXECUTE(cursor, statement)
		else:
			EXECUTE(cursor, statement)

	if commit or (operation != 'select' and commit is not False):
		tm = time.time()
		connection.commit()
		timing['commit'] = time.time() - tm

	if not _dbconfig.sqlite and connection and not existing_connection and not qshot._POSTGRES:
		tm = time.time()
		connection.close()
		timing['close'] = time.time() - tm

	if operation in ('select', 'show'):
		tm = time.time()
		if _dbconfig.sqlite:
			result = []
			for row in sqlite_resultproxy.cursor.fetchall():
				_keys = list(sqlite_resultproxy.keys())
				result.append(dict(zip(_keys, row)))
		else:
			result = cursor.fetchall()

		timing['fetchall'] = time.time() - tm

		if inject:
			if isinstance(inject, (list, tuple)):
				inject = dict(*zip(inject))
			for k,v in inject.items():
				for res in result:
					res[k] = v
		if record_class:
			result = map2(record_class, result)
		result = list(result)
		if qshot._POSTGRES:
			result = [dict(row.items()) for row in result]
		else:
			result = list(result)
	elif operation == 'insert':
		result = cursor.lastrowid
	else:
		result = cursor.rowcount

	if qshot._POSTGRES and connection and not existing_connection:
		tm = time.time()
		connection.close()
		timing['close'] = time.time() - tm

	timing['time_total'] = time.time() - timing['time_total']
	_timing.TIMING_QUERY2.append((timing['time_total'], query_name, timing))
	return result

# Helper functions to make locating different calls to api.execute_query easier
def _select(stmnt, *args, **kwargs):
	if not stmnt.lower().startswith('select'):
		qshot.RAISE_HELL('select statement')
	return execute_query(stmnt, *args, **kwargs)

# Helper functions to make locating different calls to api.execute_query easier
def _insert(stmnt, *args, **kwargs):
	if not stmnt.lower().startswith('insert'):
		qshot.RAISE_HELL('insert statement')
	return execute_query(stmnt, *args, **kwargs)

# Helper functions to make locating different calls to api.execute_query easier
def _update(stmnt, *args, **kwargs):
	if not stmnt.lower().startswith('update'):
		qshot.RAISE_HELL('update statement')
	return execute_query(stmnt, *args, **kwargs)

def execute(*args, **kwargs):
	qshot.RAISE_HELL('api.execute')
	return execute_query(*args, **kwargs)

def _get_operation(statement, _kdowbfpo2bfol):
	"""Figure out if query is SELECT, UPDATE, INSERT or DELETE"""
	if isinstance(statement, (list,tuple)):
		operation = statement[0][:30].lower().strip().split(' ')[0]
	else:
		operation = statement[:30].lower()\
		                          .strip().split(' ')[0].split('\t')[0].strip()

	# Incredibly stupid protection against SQL injection. At least it makes it
	# easier to locate none-standard queries in the code
	if _kdowbfpo2bfol!='ejdieje0wjeo':
		if operation.strip() not in ('select','update','insert')\
		   and not (operation == 'delete' and _kdowbfpo2bfol)\
		   and statement != 'SHOW PROCESSLIST':
			qshot.RAISE_HELL('Security through stupidity')
	return operation
