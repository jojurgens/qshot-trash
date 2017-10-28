__all__ = ['ConnectionWrapper', 'batch_update', 'batch_update2', 'connect', 'execute']


import time, sys
import datetime as dt
import warnings
import MySQLdb
import MySQLdb.cursors

import qshot
_dbconfig = qshot.database_config
import qshot._config.debugging as dbg
PRINT_TIMING = dbg.print_sql_timing
import qshot.loggers as loggers


def PRINT(text, do_it=PRINT_TIMING):
	if not isinstance(do_it, bool):
		raise TypeError('do_it must be bool')
	if do_it:
		print(text)

def batch_update(entity_type,
                 changes,
                 activity = None,
                 declarative = True,
                 events = None,
                 callback = None,
                 commit_for_real = None,
                 batch_update_activity = None):
	"""
    Makes database updates to any number of entities of the same type.

    Changing relational columns has not been tested, and probably won't work.

    ``commit_for_real`` and ``batch_update_activity`` are temporary argument
    names (for debug purposes).

    By default, the updates are done through SqlAlchemy. If ``declarative`` is
    False, they will be executed as raw SQL statements. This is a lot faster than
    ``_update_declarative`` - but changes will not be saved in the EventLog, and
    you may get unexpected results, since no model validators are executed.

	::

       batch_update('Shot', [{'entity_type': 'Shot', 'id': 1,
                            'description': 'New description 1'},
                            {'entity_type': 'Shot', 'id': 2,
                             'description': 'New description 2'}],
                   activity = {'group':'update_desciption',
                               'projectname': 'my_movie',
                               'text': 'Updated descriptions on My Movie',
                               'project_id': 123},
                   events = False,
                   callback = <function after_descriptions_changed at 0x02EFA470>,
                   commit_for_real = True)
	"""
	if events is True and qshot.sql.events.NO_EVENTS2 is True:
		warnings.warn('batch_update2() was called with events=True,'
		              'but events are currently disabled')

	if not changes:
		warnings.warn('batch_update %s: No changes to save' % entity_type)
		return
	if not declarative and events:
		raise qshot.ArgumentError('events cannot be used when declarative is False')

	if declarative:
		result = _update_declarative(entity_type, changes, events)
	else:
		raise DeprecationWarning('raw update no no')
		result = _update_raw(entity_type, changes)

	if batch_update_activity:
		activity = batch_update_activity # hack hack hack

	if result['changed'] and activity:
		import activity as api_activity
		activity = activity.copy()
		activity.setdefault('data',{})
		activity['data']['changes'] = sorted(result['changed'].values(),
		                                     key=lambda x: (x['entity_type'],x['code']))
		#activity_record = api_activity.create(activity, commit=False)
		if not activity.get('name') and not activity.get('code'):
			activity['code'] = activity['group']
			activity['name'] = activity['group']
		if not activity.get('code'):
			activity['code'] = activity['name']
		if not activity.get('name'):
			activity['name'] = activity['code']
		from qshot.sql.model import Activity

		activity_record = Activity(**activity)
		activity_record.add_to_session()

	if commit_for_real: # hack hack hack
		if not declarative:
			raise qshot.ArgumentError('commit_for_real and not declarative')

		import qshot.sql.model as m
		m.commit(events=events)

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
                  callback = None,
                  commit_for_real = True,
                  batch_update_activity = None):
	"""
	Same as ``batch_update()``, but can make changes to entities of different
	types in one go, rather than requiring entity type to be specified, as
	``batch_update()`` does. These two functions will eventually be merged.

	``changes`` is list of dicts containing the updates to be made. For example: ::

	  [{'entity_type': 'Task',
	    'id': 1,
		'status': 'ip'},
	   {'entity_type': 'Task',
	    'id': 2,
		'comment': 'hello',
		'status': 'wtg'},
	   {'entity_type': 'Shot',
	    'id': 221,
		'cut_in': 22}]

	or simply a list of ``[entity_type, id, key, value]`` -
	for example: ::

	  [['Asset', 671, 'code', 'bunny'],
	   ['Asset', 672, 'code', 'squirrel'],
	"""
	changes_by_type = {}
	for entry in changes:
		if isinstance(entry, list):
			assert len(entry) == 4
			assert isinstance(entry[0], str), TypeError('entry[0]')
			assert isinstance(entry[1], (int,long)), TypeError('entry[1]')
			assert isinstance(entry[2], str), TypeError('entry[2]')
			assert isinstance(entry[3], (basestring, type(None),
			                             int, long, bool, float,
			                             dt.date, dt.datetime)), TypeError('entry[3]')

			entry = {'entity_type': entry[0],
			         'id': entry[1],
			         entry[2]: entry[3]}

		changes_by_type.setdefault(entry['entity_type'], [])
		changes_by_type[entry['entity_type']].append(entry)

	result = {'changed': [], 'unchanged': []}
	for entity_type, entity_changes in changes_by_type.items():
		enttype_result = batch_update(entity_type, entity_changes,
		                              activity, declarative, events, callback,
		                              commit_for_real, batch_update_activity)
		result['changed'].extend(enttype_result['changed'])
		result['unchanged'].extend(enttype_result['unchanged'])
	return result

# This hasnt been used in a very long while, so disabld until we can see if we want to keep it
##def __update_raw(entity_type, changes):
##	"""
##	Execute an update SQL statement, using MySQLdb directly; not
##	SqlAlchemy. This is a lot faster than ``_update_declarative``, which does
##	use SqlAlchemy. However, changes will not be saved in the EventLog and you
##	may get unexpected results, since no model validators are executed. will
##	not be saved in the EventLog.
##	"""
##	# TODO: Raise if not all entities matched when doing batch_update
##	statements = []
##	for change in changes:
##		for k, value in change.items():
##			if k ('id','entity_type') or k.startswith('__'):# not in columns:
##				continue
##			statement = ('UPDATE {tablename} SET '
##			             '{column}="{value}" '
##			             'WHERE id={id}').format(tablename = entity_type,
##			                                     column = k,
##			                                     value = value,
##			                                     id = change['id'])
##			statements.append(statement)
##	_execute_update(statements)
##	return statement


def _update_declarative(entity_type, changes, events, commit=False, precommit=True):
	"""Perform given changes, using qshot.sql.model."""
	# Todo: Option to pass actual SqlAlchemy records, in cases where we've
	# already fetched those in script callingthis function
	kwargs = locals().copy()
	del(entity_type, changes, events, commit, precommit)

	import qshot.sql.model as m
	import qshot.sql.events

	if kwargs['events'] is not None:
		# This might be redundant - it's done by qshot.sql.base.Base.commit already.
		# Todo 2017-03-15: Check if no event stuff happens when it's only disabled
		#                  once we reach Base.commit()
		current_event_state = qshot.sql.events.NO_EVENTS2
		qshot.sql.events.NO_EVENTS2 = not kwargs['events']

	table = m.TABLES[kwargs['entity_type']]

	# Fetch SqlAlchemy records for all entitities specified in `changes`
	ids = sorted(set([x['id'] for x in kwargs['changes']]))
	entities = table.find(table.id.in_(ids))
	if len(ids) != len(entities):
		raise qshot.FilterError('Could not find all entities specified in update list')
	del(ids)
	entities_by_id = dict((x.id,x) for x in entities)

	result = {'changed': {},
	          'unchanged': [],
	          'entity_type': kwargs['entity_type'],
	          'events_logged': kwargs['events']}

	for change in kwargs['changes']:
		# For each change entry, get the record object with corresponding id
		record = entities_by_id.get(change['id'])

		for colname, value in change.items():
			# Set the values in the change dict on the record object
			if colname in ('id','entity_type') or colname.startswith('__'):
				# We obviously don't want to set the id on an existing record.
				# entity_type is not a database column, and dict keys starting
				# with __ are only used for debuggin.
				continue
			elif not hasattr(record, colname):
				raise KeyError('%s is not a column on %s' % (colname, kwargs['entity_type']))

			value_orig = getattr(record, colname)
			if value == value_orig:
				# Todo 2015-03-24: Improve comparing old and new values when
				# using datetime (tz, date vs datetime vs string)
				result['unchanged'].append({'record': record,
				                            'column': colname, 'value': value})
			else:
				#================================#
				# Set value on record            #
				setattr(record, colname, value)  #
				#================================#

				result['changed'].setdefault(record.id, {'code': record.code,
					                                     'id':   record.id,
					                                     'entity_type': kwargs['entity_type']})

				if colname in result['changed'][record.id]:
					if colname=='code':
						# Stupid bug - we're setting code above, but what if we
						# actually want to change the code?
						result['changed']['code'] = value
					else:
						# Todo: Check for this *before* we start modifying the SqlAlchemy records
						raise qshot.ArgumentError('got multiple entries for column %s on %s %i' \
						                          % (colname, kwargs['entity_type'], record.id))

				result['changed'][record.id][colname] = {'old_value': value_orig,
					                                     'new_value': value}

	if kwargs['commit']:
		m.commit()

	if kwargs['events'] is not None:
		qshot.sql.events.NO_EVENTS2 = current_event_state

	return result

def select(table, columns, where, group_by='', order_by='code', _secret_arg=None):
	if _secret_arg != '3jkedjeie':
		print 'api.request.select called' # breakpoint 2016-03-12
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
	#print query
	return execute(query)


def set_value(entity_type, ids, column, value, _secret_arg=None):
	"""
	Set a value on a record in the database. This is only for simple operations
	- for more complex updates involving multiple columns and etities, `update()`

	Args:
	    entity_type (str): Shot, Asset, Task etc
		ids (int/list): A single database id or a lost of ids for records to update.
		column (string): Name of column to update.
		value (mixed): Value to save on `column` in database
	::

	    set_value('Shot', 312, 'status', 'ip')
	    set_value('Shot', [312, 313, 314], 'status', 'ip')

	"""
	if entity_type=='Version' and column=='errors':
		column = '_errors' # fuckit

	if _secret_arg != '3jkedjeie':
		raise qshot.DebugError('api.request.select called') # breakpoint 2016-03-12
	assert isinstance(entity_type, basestring), TypeError('entity_type: expected string')
	assert isinstance(ids, (int, long, list, tuple)), TypeError('id: expected int, long, list or tuple')

	if isinstance(ids, (tuple, list, set))\
	   and len(ids) > 1:
		return _set_multi_value(entity_type, ids, column, value)
	else:
		if isinstance(ids, (list,tuple)):
			ids = ids[0]
		return _set_single_value(entity_type, ids, column, value)


def _set_single_value(entity_type, entity_id, column, value):
	__debug(u'_set_single_value: %s(%s).%s = %s' % (entity_type, entity_id, column, value))
	if entity_type=='Version' and column=='errors':
		column = '_errors' # fuckit

	#print(u'_set_single_value: %s(%s).%s = %s' % (entity_type, entity_id, column, value))
	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (column, entity_type, entity_id)
	record = cls.find_one(cls.id==entity_id)
	qshot.PRINT(u'_set_single_value %s %s %s %s' % (record, entity_id, column, value), dev=True)
	setattr(record, column, value) # getattr(record, column, value)
	record.commit()
	return [record.extract()]


def _set_multi_value(entity_type, ids, column, value):#, append=False, separator=''):
	"""
	Sets given value on matching entity/entities. ``ids`` can be a single int -
	in which case only a single record is updated - or a list of ids for entities
	to update.

	NOT IMPLEMENTED: If column type is string and ``append`` is True, given
	value is added to each record's valueSets given ``value`` on ``column`` on
	table of ``entity_type`` matching ``id`` given ``value`` on
	``entity_type``'s table *same* value on several records at once. If
	``append`` adds to string or adds entities etc

	"""
	__debug(u'set_multi_value: %s(%s).%s = %s' % (entity_type, ids, column, value))
	#print('set_multi_value: %s(%s).%s = %s' % (entity_type, ids, column, value))
	if entity_type=='Version' and column=='errors':
		column = '_errors' # fuckit

	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (column, entity_type, entity_id)
	records = cls.find(cls.id.in_(ids))
	for rec in records:
		print '_set_single_value', rec, column, value
		setattr(rec, column, value)
	cls.commit()
	return [r.extract() for r in records]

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


##def duplicate(entry):
##	import _base
##	import qshot.sql.model as m
##	entry = _base.resolve('Config', entry)
##
##	data = {}
##	for k in entry.columns():
##		if k not in ('id','sg','created_at','created_by','created_by_str',
##		             'updated_at', 'updated_by', 'updated_by_id', 'updated_by_str'):
##			data[k] = entry[k]
##	new = m.Config(**data) # scoped_session
##	new.add_to_session()
##	new.commit()
##	return new



DICT_CURSOR = True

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
		result = execute(querystring,
	                     query_name = query_name,
	                     inject = kwargs,
	                     cursor = self.cursor(),
		                 timing=self._timing)
		if not _dbconfig.sqlite and self._auto_close:
			self.connection.close()
			self.connection = None
		return result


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


def connect(dictcursor=True):
	dbconfig = qshot.database_config
	dbconfig.init('api.db.connect')
	kwargs = {
	    'host':        dbconfig._mysql_hostname,
	    'port':        dbconfig._mysql_port,
	    'user':        dbconfig._mysql_user,
	    'passwd':      dbconfig._mysql_password,
	    'db':          dbconfig._db_name,
	    'use_unicode': True,
	    'charset':    'utf8'}
	if DICT_CURSOR:
		kwargs['cursorclass'] = MySQLdb.cursors.DictCursor

	connection = MySQLdb.connect(**kwargs)
	return connection

def execute(statement,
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

    Returns...

     * SELECT: List of dicts
     * INSERT: Last row id
     * UPDATE: Number of rows affected
	 """
	# todo: Passing connection not working, we dont get cursor
	# test with c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance\maintenance_2_6_x.py
	reuse_connection = connection is not None
	def EXECUTE(cursor, x):
		tm = time.time()
		if _dbconfig.sqlite:
			from qshot.sql.session import SESSION
			resultproxy = SESSION.execute(x)
			#print str(SESSION).split(' ')[-1][:-1], x
			timing['execute'] = time.time() - tm
			return resultproxy
		else:
			cursor = cursor or connection.cursor()
			result = cursor.execute(x)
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
			query_name = statement.replace('\t',' ') \
			    .replace('\n',' ')
			if query_name.lower().startswith('select'):
				query_name = ("\nSELECT ... " + \
				              query_name.split('FROM ')[-1][:100])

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
	operation = _get_operation(statement, _kdowbfpo2bfol) # select, update, insert etc

	tm = time.time()
	if not _dbconfig.sqlite:# and not reuse_connection:
		cursor = EXECUTE(cursor, "SET NAMES 'utf8'")

	timing['start'] = time.time() - tm

	sqlite_resultproxy = None
	if isinstance(statement, (list,tuple)):
		raise TypeError('statement is list or tuple')
		for x in statement:
			cursor = EXECUTE(cursor, x)
	else:
		if _dbconfig.sqlite:
			sqlite_resultproxy = EXECUTE(cursor, statement)
		else:
			EXECUTE(cursor, statement)

	if commit or (operation != 'select' and commit is not False):
		tm = time.time()
		connection.commit()
		timing['commit'] = time.time() - tm

	if not _dbconfig.sqlite \
	   and connection and not existing_connection:#close or 'maya' in sys.executable.lower():
		tm = time.time()
		connection.close()
		timing['close'] = time.time() - tm

	if operation=='select':
		tm = time.time()
		if _dbconfig.sqlite:
			result = []
			for row in sqlite_resultproxy.cursor.fetchall():
				result.append(dict(zip(sqlite_resultproxy.keys(), row)))
		else:
			result = cursor.fetchall()

		timing['fetchall'] = time.time() - tm

		if inject:
			for k,v in inject.items():
				for res in result:
					res[k] = v
		if record_class:
			result = map(record_class, result)
		result = list(result)

	elif operation == 'insert':
		result = cursor.lastrowid

	else:
		result = cursor.rowcount

	timing['time_total'] = time.time() - timing['time_total']
	loggers.TIMING_QUERY2.append((timing['time_total'], query_name, timing))
	return result

def _get_operation(statement, _kdowbfpo2bfol):
	"""Figure out if query is SELECT, UPDATE, INSERT or DELETE"""
	operation = 'select'
	if isinstance(statement, (list,tuple)):
		operation = statement[0][:30].lower().strip().split(' ')[0]
	else:
		operation = statement[:30].lower()\
		    .strip().split(' ')[0].split('\t')[0]

	# Incredibly stupid protection against SQL injection. Better than
	# nothing I guess, at least for providing a false feeling of security
	if _kdowbfpo2bfol!='ejdieje0wjeo':
		if operation.strip() not in ('select','update','insert')\
		   and not (operation == 'delete' and _kdowbfpo2bfol)\
		   and statement != 'SHOW PROCESSLIST':
			raise Exception('security through stupidity')
	return operation

def print_query(query):
	import qshot.sql.helpers as sqh
	sqh.print_query(query)


if __name__=='__main__':
	import time
	#from all import find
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