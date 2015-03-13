import time
import database_config as db
import MySQLdb
import MySQLdb.cursors


DICT_CURSOR = True

class ConnectionWrapper(object): # waste of time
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
	def __init__(self, querystring='', whats_this='',
		         connection=None, session=None,
		         _timing=None, lazy=False):
		self.querystring = querystring
		self._whats_this = whats_this
		self._timing = _timing or {}
		self.result = None
##		self._execute__errorcheck()
		self.connection = connection # MySQLdb
		self.session = session # SqlAlchemy

		if not lazy and querystring:
			self.execute()

	def execute(self, querystring=''):
		tm = time.time()
		querystring = querystring or self.querystring

		if self.session:
			self.result = self._execute_sqlalchemy_session(querystring)
		else:
			if not self.connection:
				self.connect()
			self.result = self._execute_mysqldb(querystring)

		# KNOWN ERRORS:
		# Lost connection to MySQL server

		self._timing['execute total'] = round(time.time()-tm, 3)
##		print '  :-',str(self._timing['cursor.fetchall']).rjust(10)
##		print '  :-',str(self._timing['execute total']).rjust(10)
##		print ' -: TOTAL EXECUTE', round(time.time()-tm, 3)
		return self.result

	def _execute_mysqldb(self, querystring):
		"""Execute a query string using MySQLdb directly."""
		#print 'host', db.mysql_hostname
		self._timing = self._timing or {}
		tm_total = time.time()

		tm = time.time()
		self.cursor().execute(querystring)
		self._timing['cursor.execute'] = round(time.time()-tm, 4)

		tm = time.time()
		result = self.cursor().fetchall()
		self._timing['cursor.fetchall'] = round(time.time()-tm, 4)


##		if not DICT_CURSOR:
##			result2 = []
##			tm = time.time()
##			columns = [x[0] for x in self._cursor.description]
##			for row in result:
##				entry = {}
##				for y, k in enumerate(columns):
##					entry[k] = columns[y]
##				result2.append(entry)
##			result = result2
##
##			print ' -: TO DICT',round(time.time()-tm, 4), len(result)

		self._timing['_execute_mysqldb total'] = round(time.time()-tm_total, 4)

		return list(result)

	def _execute_sqlalchemy_session(self):
		import qshot.sql.helpers as sqh
		sqh.execute(self.querystring, session=self.session)


	def connect(self):
		"""
		Connecting with MySQLdb is slightly faster than using an SqlALchemy session.
		At least I think so"""
		tm = time.time()
		self.connection = connect()
		#self.cursor().execute('SELECT 1')
		self._timing['connect'] = round(time.time()-tm, 4)
		return self.connection


	def cursor(self):
		if not self.connection:
			self.connection = self.connect()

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


def connect():
	kwargs = {
	    'host': db.mysql_hostname,
	    'port': db.mysql_port,
	    'user': db.mysql_user,
	    'passwd': db.mysql_password,
	    'db': 'qshot3'}
	if DICT_CURSOR:
		kwargs['cursorclass'] = MySQLdb.cursors.DictCursor

	connection = MySQLdb.connect(**kwargs)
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


if __name__=='__main__':
	import time
	from qshot.api.all import find
	import qshot.api.db as api_db
	from qshot.sql.model import Movie,Version

	def __print_timing(x):
		print '-'*50
		for k in ('connect','cursor.execute', 'cursor.fetchall', 'execute total','close'):
			if k in x._timing:
				print '  :-',k.ljust(10),str(self._timing[k]).rjust(10)

	if __name__=='__main__':
		connection = api_db.connect()
		connection = None

		find('Version', projectname = 'knutsen').execute2(connection)
		tm = time.time()
		versions = find('Version', projectname = 'knutsen').execute2(connection)
		versions = find('Version', projectname = 'knutsen').execute2(connection)
		versions = find('Version', projectname = 'knutsen').execute2(connection)

		print'-'*80
		tm = round(time.time()-tm, 3)
		#versions.print_query()
		print '* VERSIONS',tm,len(versions.raw)
		query = versions._querystring
		#__print_timing(versions._timing)
		print'-'*80

		import qshot.sql.helpers as sqh
		tm = time.time()
		xxx = sqh.execute(versions._querystring)
		print 'sqh1', round(time.time()-tm, 3)
		tm = time.time()
		xxx = sqh.execute(versions._querystring)
		print 'sqh2', round(time.time()-tm, 3)
		tm = time.time()
		xxx = sqh.execute(versions._querystring)
		print 'sqh3', round(time.time()-tm, 3)