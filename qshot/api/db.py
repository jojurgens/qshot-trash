import time, sys
import datetime as dt
import database_config as db
import MySQLdb
import MySQLdb.cursors
import qshot
import qshot._config.debugging as dbg
PRINT_TIMING = dbg.print_sql_timing
import qshot.loggers as loggers

_UNITTEST_SQLITE_SESSION = None

__all__= ['ConnectionWrapper', 'connect', 'execute', 'batch_update', 'batch_update2',
          'execute_update']

def PRINT(text, do_it=PRINT_TIMING):
	if not isinstance(do_it, bool):
		raise TypeError('do_it must be bool')
	if do_it:
		print(text)

def batch_update(entity_type,
                 changes,
                 activity = '',
                 declarative = True,
                 events = None,
                 callback = None):
	if not changes:
		print 'batch_update %s: No changes to save' % entity_type
		return
	if not declarative and events:
		raise qshot.ArgumentError('events cannot be used when declarative is False')

	if declarative:
		result = _update_declarative(entity_type, changes, events, True)
	else:
		result = _update_raw(entity_type, changes)

	if activity:
		import activity as api_activity
		if isinstance(activity, (list, tuple)):
			api_activity.create_batch_update_activity(changes, result, *activity)
		else:
			api_activity.create_batch_update_activity(changes, result, **activity)

	if callback:
		callback(entity_type=entity_type,  changes=changes,
                 declarative=declarative, events=events, result=result)
	return result


##	if return_records:
##		if declarative:
##			result['records'] = entities_by_id.values()
##		else:
##			ids = list(set([x['id'] for x in changes]))
##			result['records'] = api.find(entity_type, id=ids).records
##			print [r._thumbnail for r in result['records']]


def batch_update2(changes,
                  activity = '',
                  declarative = True,
                  events = None,
                  callback = None):
	"""Same as batch_update(), but doesn't require an entity_type argument"""
	changes_by_type = {}
	for entry in changes:
		changes_by_type.setdefault(entry['entity_type'], [])
		changes_by_type[entry['entity_type']].append(entry)

	result = []
	for entity_type, entity_changes in changes_by_type.items():
		result.extend(batch_update(entity_type, entity_changes,
		                           activity, declarative, events, callback))
	return result


def _update_raw(entity_type, changes):
	"""Execute a update SQL statement, using MySQLdb"""
	# TODO: Raise if not all entities matched when doing batch_update
	statements = []
	for change in changes:
		for k, value in change.items():
			if k ('id','entity_type') or k.startswith('__'):# not in columns:
				continue
			statement = ('UPDATE {tablename} SET '
		                 '{column}="{value}" '
		                 'WHERE id={id}').format(tablename = entity_type,
		                                          column = k,
			                                      value = value,
		                                          id = change['id'])
			statements.append(statement)
	execute_update(statements)

##	if return_changed:
##		raise NotImplementedError('return_changed')

	return statement

def _update_declarative(entity_type, changes, events, commit):
	"""Perform given changes, using qshot.sql.model."""
	kwargs = locals().copy()
	del(entity_type, changes, events, commit)
	import _base as api
	import qshot.sql.model as m
	import qshot.sql.events
	table = m.TABLES[kwargs['entity_type']]

	ids = sorted(set([x['id'] for x in kwargs['changes']]))
	entities = table.find(table.id.in_(ids))
	if len(ids) != len(entities):
		raise qshot.FilterError('Could not find all entities specified in update list')
	del(ids)
	entities_by_id = dict((x.id,x) for x in entities)
	result = {'changed': {},
	          'unchanged': [],
	          'records': entities}

	#columns = table.columns()

	for change in kwargs['changes']:
		# for each change, get the record object with corresponding id
		record = entities_by_id.get(change['id'])

		for colname, value in change.items():
			# set the values in the change dict on the record object
			if colname in ('id','entity_type') or colname.startswith('__'):
				continue
			elif not hasattr(record, colname):
				raise KeyError('%s is not a column on %s' % colname, kwargs['entity_type'])

			value_orig = getattr(record, colname)
			if value == value_orig: # Todo 2015-03-24: datetime compare shit
				result['unchanged'].append({'record': record,
				                            'column': colname, 'value': value})
				continue

			#if colname in columns:
			#print '%s - %s > %s' % (record.code, value_orig, value)

			#ID = (record.projectname, record.link_type, record.code)
			setattr(record, colname, value)
			result['changed'].setdefault(record.id, {'record': record, 'changes': []})
			#result['changed'][record.id]['columns'].append(colname)
			result['changed'][record.id]['changes'].append({'column': colname,
			                                                'entity_type': kwargs['entity_type'],
			                                                'entity_id': int(record.id),
			                                                'old_value': value_orig,
			                                                'new_value': value})

	if kwargs['commit'] and result['changed']:
		current_events_setting = qshot.sql.events.NO_EVENTS2
		qshot.sql.events.NO_EVENTS2 = kwargs['events'] is False
		# DO COMMIT
		table.commit()
		qshot.sql.events.NO_EVENTS2 = current_events_setting
	return result


# sqlalchemy.core
##		for change in changes:
##			for k, value in change.items():
##				if k == 'id' or k.startswith('__'):# not in columns:
##					continue
##				if k in columns:
##					update = table.__table__.update()\
##				        .where(table.id==change['id'])\
##				        .values({'_thumbnail': 'asdasd'})#k: value,
##						#.values(_thumbnail='asssdd23d')#k: value,
##						#.values({'_thumbnail': 'asdasd'})#k: value,
##					print update
##				else:
##					print 'Not a column:', k


##	def activity(changes=None, result=None, **kwargs):
##		for res in result['changed'].values():
##			print res['record']
##			for c in res['changes']:
##				try:
##					if isinstance(c['old_value'], basestring):
##						c['old_value'] = u"'%s'" % c['old_value']
##					if isinstance(c['new_value'], basestring):
##						c['new_value'] = u"'%s'" % c['new_value']
##					print "    {column}: {old_value} > {new_value}".format(**c)
##				except:
##					print 'PRINT ERROR'

def execute_update(statements, close=True):
	kwargs = {
	    'host': db.mysql_hostname,
	    'port': db.mysql_port,
	    'user': db.mysql_user,
	    'passwd': db.mysql_password,
	    'db': 'qshot3'}
	PRINT('SQL START')
	connection = MySQLdb.connect(**kwargs)
	cursor = connection.cursor()
	tm = time.time()
	for statement in statements:
		result = cursor.execute(statement)
	PRINT('EXECUTE SQL', round(time.time()-tm, 3))
	tm = time.time()
	connection.commit()
	PRINT('COMMIT', round(time.time()-tm, 3))
	connection.close()
	return result

##def select(statement, close=True, connection=None, **kwargs):
##	if connection:
##		raise NotImplementedError
##	connection = ConnectionWrapper()
##	if close:
##		connection.close()
##	for k,v in kwargs.items():
##		for res in connection.result:
##			res[k] = v
##	return connection.result


def duplicate(entry):
	import _base
	import qshot.sql.model as m
	entry = _base.resolve('Config', entry)

	data = {}
	for k in entry.columns():
		if k not in ('id','sg','created_at','created_by','created_by_str',
		             'updated_at', 'updated_by', 'updated_by_id', 'updated_by_str'):
			data[k] = entry[k]
	new = m.Config(**data) # scoped_session
	new.add_to_session()
	new.commit()
	return new



DICT_CURSOR = True

class ConnectionWrapper(object): # waste of time
	"""
	Execute a query using standard SQL instead of SqlAlchemy.
	The query string is executed by compiling ``self._queryset.query``
	to a SELECT statement.

	Result is a list of dicts.

	**expire** (bool): If True, immediately delete session and do not store
	any SqlAlchemy objects in Entity object.

	**query_name**: Used for debug and logging

	**session**: Execute query on given session, rather than opening a new
	MySQLdb session. Note that the session will not be auto committed.
	"""
	def __init__(self,
		         connection = None,
	             session = None,
		         _timing = None,
	             auto_close = True):

		if session:
			import sqlalchemy.orm.session
			if not isinstance(session, sqlalchemy.orm.session.Session):
				raise TypeError('session must be instance of sqlalchemy.orm.session.Session')
		if connection:
			import MySQLdb.connections
			if not isinstance(session, MySQLdb.connections.Connection):
				raise TypeError('connection must be instance of MySQLdb.connections.Connection')

		self._timing = _timing or {}
		self._auto_close = auto_close
		self.result = None
##		self._execute__errorcheck()
		self.connection = connection # MySQLdb
		self.session = session # SqlAlchemy

	def execute(self, query='', second_statement_hahaa=1, query_name='', **kwargs):
		tm = time.time()
		querystring = self._compile_sqlalchemy_query(query)

		if second_statement_hahaa != 1:
			raise TypeError(second_statement_hahaa)

		if not self.session and not _UNITTEST_SQLITE_SESSION:
			if not self.connection:
				self.connect()

			querystring = querystring.replace('"Asset".','Asset.')
			result = execute(querystring,
			                 query_name=query_name,
			                 inject = kwargs,
			                 cursor = self.cursor())
			if self._auto_close:
				self.connection.close()
				self.connection = None
		else:
			if _UNITTEST_SQLITE_SESSION:
				# _UNITTEST_SQLITE_SESSION._ENGINE > Engine(sqlite:///:memory:)
				result = _execute_sqlalchemy_session(_UNITTEST_SQLITE_SESSION, querystring)
			elif self.session:
				result = _execute_sqlalchemy_session(self.session, querystring)
			else:
				return result

			# Inject any data passed by kwargs. Note that this is normally done by
			# db.execute(); this point is only reached when doing SqLite testing or
			# reusing an existing SqlALchemy session
			for k,v in kwargs.items():
				for res in self.result:
					res[k] = v
		return result

##	def _execute_mysqldb(self, querystring):
##		"""Execute a query string using MySQLdb directly."""
##		#print 'host', db.mysql_hostname
##		self._timing = self._timing or {}
##		tm_total = time.time()
##
##		tm = time.time()
##		querystring = querystring.replace('"Asset".','Asset.') # huh
##		result = execute(querystring,
##		                 cursor = self.cursor())
####		self.cursor().execute(querystring,
####		                      connection = self.c
####		self._timing['cursor.execute'] = round(time.time()-tm, 4)
##
####		tm = time.time()
####		result = self.cursor().fetchall()
####		self._timing['cursor.fetchall'] = round(time.time()-tm, 4)
##
##
####		if not DICT_CURSOR:
####			result2 = []
####			tm = time.time()
####			columns = [x[0] for x in self._cursor.description]
####			for row in result:
####				entry = {}
####				for y, k in enumerate(columns):
####					entry[k] = columns[y]
####				result2.append(entry)
####			result = result2
####
####			print ' -: TO DICT',round(time.time()-tm, 4), len(result)
##
##		self._timing['_execute_mysqldb total'] = round(time.time()-tm_total, 4)
##
##		if self._auto_close:
##			self.connection.close()
##			self.connection = None
##
##		return list(result)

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

	def _compile_sqlalchemy_query(self, query):
		if not isinstance(query, basestring) \
		   and 'sqlalchemy.orm.query.Query' in repr(query):
			from qshot.sql.helpers import format_query
			query = format_query(query)
		return query


def connect(dictcursor=True):
	kwargs = {
	    'host':        db.mysql_hostname,
	    'port':        db.mysql_port,
	    'user':        db.mysql_user,
	    'passwd':      db.mysql_password,
	    'use_unicode': True,
	    'charset':    'utf8',
	    'db':         'qshot3'}
	if DICT_CURSOR:
		kwargs['cursorclass'] = MySQLdb.cursors.DictCursor

	connection = MySQLdb.connect(**kwargs)
	return connection

def execute(statement,
            second_statement_hahaa = 1,
            query_name = '',
            connection = None,
            cursor = None,
            caller = '',
            commit = None,
            _kdowbfpo2bfol = False,
            #close = None,
            inject = None,
            record_class = None,

            # just for compatibility w sqh.execute
            print_query = False,
            print_timing = False,
            scoped_session = None,
            timing = None):
	"""Executes SELECT, INSERT, or UPDATE statements.

	Returns:

	 * SELECT: List of dicts
	 * INSERT: Last row id
	 * UPDATE: Number of rows affected
	 """
	if second_statement_hahaa != 1:
		raise TypeError(second_statement_hahaa)
	timing = timing or {}
	timing['time_total'] = time.time()

	if query_name in (None,'','api.find'):
		if caller:
			query_name = caller
		else:
			query_name = statement.replace('\t',' ') \
						    .replace('\n',' ')
			if query_name.lower().startswith('select'):
				query_name = ("\nSELECT ... " + \
				              query_name.split('FROM ')[-1][:100])

	if query_name is not None and not isinstance(query_name, basestring):
		raise TypeError(query_name)

	if _UNITTEST_SQLITE_SESSION:
		return _execute_sqlalchemy_session(_UNITTEST_SQLITE_SESSION, statement)

	existing_connection = connection is not None
	if not connection and not cursor:
		tm = time.time()
		connection = connect()
		timing['connect'] = time.time() - tm

	operation = 'select'
	if isinstance(statement, (list,tuple)):
		operation = statement[0][:30].lower().strip().split(' ')[0]
	else:
		operation = statement[:30].lower()\
		    .strip().split(' ')[0].split('\t')[0]

	if operation.strip() not in ('select','update','insert')\
	   and not (operation == 'delete' and _kdowbfpo2bfol)\
	   and statement != 'SHOW PROCESSLIST':
		raise Exception('security through stupidity')

	tm = time.time()
	cursor = cursor or connection.cursor()
	cursor.execute("SET NAMES 'utf8'")
	timing['start'] = time.time() - tm

	if isinstance(statement, (list,tuple)):
		for x in statement:
			cursor.execute(x)
	else:
		tm = time.time()
		cursor.execute(statement)
		timing['execute'] = time.time() - tm

	if commit or (operation != 'select' and commit is not False):
		tm = time.time()
		connection.commit()
		timing['commit'] = time.time() - tm

	if connection and not existing_connection:#close or 'maya' in sys.executable.lower():
		tm = time.time()
		connection.close()
		timing['close'] = time.time() - tm

	if operation=='select':
		tm = time.time()
		result = cursor.fetchall()
		timing['fetchall'] = time.time() - tm

		if inject:
			for k,v in inject.items():
				for res in result:
					res[k] = v
		if record_class:
			result = map(record_class, result)
		timing['time_total'] = time.time() - timing['time_total']
		loggers.TIMING_QUERY2.append((timing['time_total'], query_name, timing))
		return list(result)

	elif operation == 'insert':
		timing['time_total'] = time.time() - timing['time_total']
		loggers.TIMING_QUERY2.append((timing['time_total'], query_name, timing))
		return cursor.lastrowid

	else:
		timing['time_total'] = time.time() - timing['time_total']
		loggers.TIMING_QUERY2.append((timing['time_total'], query_name, timing))
		return cursor.rowcount


#x = execute("UPDATE `qshot3`.`versionfiles` SET `path_root` = 'wasdasd' WHERE `id` = '2969'")

def _execute_sqlalchemy_session(session, querystring):
	import qshot.sql.helpers as sqh
	return sqh.execute(querystring, session=session)

def print_query(query):
	import qshot.sql.helpers as sqh
	sqh.print_query(query)


if __name__=='__main__':
	import time
	from all import find
	import db as api_db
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
		print '* VERSIONS',tm,len(versions)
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