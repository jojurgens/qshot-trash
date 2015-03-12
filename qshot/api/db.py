import time
import database_config as db
import MySQLdb
import MySQLdb.cursors

class ConnectionWrapper(object):
	"""
	Execute a query using standard SQL instead of SqlAlchemy.
	The query string is executed by compiling ``self._queryset.query``
	to a SELECT statement.

	Result is a list of dicts.

	**expire** (bool): If True, immediately delete session and do not store
	any SqlAlchemy objects in QueryResult2 object.

	**whats_this**: Used for debug and logging

	**session**: Execute query on given session, rather than opening a new
	MySQLdb session. Note that the session will not be auto committed.
	"""
	def __init__(self, querystring, whats_this='',
	             connection=None, session=None,
	             _timing=None, lazy=False):
		self.querystring = querystring
		self._whats_this = whats_this
		self._timing = _timing
		self.result = None
##		self._execute__errorcheck()
		self.connection = connection # MySQLdb
		self.session = session # SqlAlchemy

		if not lazy:
			self.execute()

	def execute(self):
		tm = time.time()

		if self.session:
			self.result = self._execute_sqlalchemy_session(self.querystring)
		else:
			self.result = self._execute_mysqldb()

##		if CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
##			tm = time.time()
##			sqh.execute('SHOW PROcessLIST', scoped_session=True)
##			self._timing['session']	= time.time()-tm

		# KNOWN ERRORS:
		# Lost connection to MySQL server

##		self._debug__execute(self._whats_this)



		return self.result

	def _execute_mysqldb(self):
		"""Execute a query string using MySQLdb directly."""
		#print 'host', db.mysql_hostname
		self._timing = self._timing or {}
		tm_total = time.time()

##		if not self.connection:
##			print '\n\nNEW CONNECTION\n\n'
##			self.connect()
##		else:
##			print 'REUSE CONNECTION'

		tm = time.time()
		self.cursor().execute(self.querystring)
		self._timing['_execute_mysqldb > cursor.execute'] = round(time.time()-tm, 4)

		tm = time.time()
		records = self.cursor().fetchall()

		self._timing['_execute_mysqldb > cursor.FETCH'] = round(time.time()-tm, 4)
		self._timing['_execute_mysqldb > total'] = round(time.time()-tm_total, 4)

		return list(records)

	def _execute_sqlalchemy_session(self):
		import qshot.sql.helpers as sqh
		sqh.execute(self.querystring, session=self.session)


	def connect(self):
		"""
		Connecting with MySQLdb is slightly faster than using an SqlALchemy session.
		At least I think so"""
		tm = time.time()
		self.connection = connect()
		self.cursor().execute('SELECT 1')
		self._timing['connect'] = round(time.time()-tm, 4)

	def cursor(self):
		if not self.connection:
			self.connection = connect()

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


def connect():
	connection = MySQLdb.connect(host = db.mysql_hostname,
	                             port = db.mysql_port,
	                             user = db.mysql_user,
	                             passwd = db.mysql_password,
	                             db='qshot3',
	                             cursorclass=MySQLdb.cursors.DictCursor)
	return connection

##	def _debug__execute(self, whats_this):
##		if CONFIG.FANCY_EXECUTE_COMPARE:
##			import database_config
##			if 'query' not in self._timing:
##				self.data
##			if CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
##				print whats_this+': session', round(self._timing['session'], 4), '>', round(self._timing['session']-self._timing['connect'], 4)
##				print whats_this+': connect', round(self._timing['connect'], 4)
##
##			if CONFIG.FANCY_PRINT:
##				print whats_this+': query  ', round(self._timing['query'], 4), '#', round(self._timing['query']-self._timing['raw'], 4)
##				print whats_this+': extract', round(self._timing['extract'], 4)
##				both = self._timing['query']+self._timing['extract']
##				print whats_this+': both   ', round(both, 4)
##				print whats_this+': raw    ', round(self._timing['raw'], 4), '#', round(both-self._timing['raw'], 4)
##
##			old_dict = dict((v.id, v)    for v in self._records)
##			new_dict = dict((v['id'], v) for v in self._raw)
##			assert sorted(old_dict.keys()) == sorted(new_dict.keys())
##			if CONFIG.FANCY_PRINT:
##				print 'fucking great, man'
##		elif CONFIG.FANCY_PRINT:
##			if CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
##				print whats_this+': session', round(self._timing['session'], 4), '>', round(self._timing['session']-self._timing['connect'], 4)
##				print whats_this+': connect', round(self._timing['connect'], 4)
##				print whats_this+': raw    ', round(self._timing['raw'], 4)
##				print whats_this+': total  ', round(self._timing['raw']+self._timing['connect'], 4)
##			else:
##				print whats_this, round(self._timing['raw'], 4), '(%s)'%len(self._raw)
##
##		if CONFIG.FANCY_PRINT and (CONFIG.FANCY_EXECUTE_COMPARE or CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB):
##			print '-'*80