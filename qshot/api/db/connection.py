# -*- coding: utf-8-*-
from __future__ import print_function
__all__ = ['ConnectionWrapper', 'batch_update', 'batch_update2',
           'connect', 'execute', 'set_column_value']

import time
import datetime as dt
import warnings
import MySQLdb
import MySQLdb.cursors

import qshot
_dbconfig = qshot.database_config
from qshot.config.debug2 import api_db_print_timing as _PRINT_TIMING
from qshot.lib.debug import typecheck
import qshot.loggers as _loggers
import qshot._timing as _timing
_log = _loggers.register_logger('qshot.api.db')

def PRINT(text, do_it=_PRINT_TIMING):
	if not isinstance(do_it, bool):
		raise TypeError('do_it must be bool')
	if do_it:
		print(text)

class c(qshot._Constants):
	CHANGED    = 'changed-x'
	UNCHANGED  = 'unchanged-x'
	ENTITY_TYPE= 'entity_type-x'
	CHANGED2   = 'changed'
	UNCHANGED2 = 'unchanged'
	OLD_VALUE  = 'old_value'
	NEW_VALUE  = 'new_value'


def batch_update(entity_type,
                 changes,
                 activity = None,
                 precommit = qshot.C.precommit,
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

	The updates are done with SqlAlchemy, so that all relevant validators are
	run and EventLog records are created.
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
	# deprecated:
    ##By default, the updates are done through SqlAlchemy. If ``declarative`` is
    ##False, they will be executed as raw SQL statements. This is a lot faster than
    ##``_update_declarative`` - but changes will not be saved in the EventLog, and
    ##you may get unexpected results, since no model validators are executed.
	_log.info(u'batch_update %s (%i changes)' % (entity_type, len(changes)))
	typecheck(entity_type, str)
	typecheck(changes, (list, tuple))
	typecheck(entity_type, basestring)
	typecheck(activity, dict)
	typecheck(events, bool)
	typecheck(precommit, bool)

	if events is True and qshot.sql.events.NO_EVENTS2 is True:
		warnings.warn('batch_update2() was called with events=True,'
		              'but events are currently disabled')

	if not changes:
		warnings.warn('batch_update %s: No changes to save' % entity_type)
		return
	if not declarative and events:
		raise qshot.ArgumentError('events cannot be used when declarative is False')

	if declarative:
		result = _update_declarative(entity_type, changes, events,
		                             commit=True, precommit=precommit)
	else:
		raise DeprecationWarning('raw update no no')

	if batch_update_activity:
		activity = batch_update_activity # hack hack hack

	if result[c.CHANGED] and activity:
		##import activity as api_activity
		activity = activity.copy()
		activity.setdefault('data',{})
		activity['data']['changes'] = sorted(result[c.CHANGED].values(),
		                                     key=lambda x: (x[c.ENTITY_TYPE], x['code']))
		##activity_record = api_activity.create(activity, commit=False)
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
                  precommit = qshot.C.precommit,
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
	typecheck(changes, (list, tuple))
	typecheck(activity, dict)
	typecheck(events, bool)
	typecheck(precommit, bool)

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

	result = {c.CHANGED2: [], c.UNCHANGED2: []}
	for entity_type, entity_changes in changes_by_type.items():
		enttype_result = batch_update(entity_type, changes=entity_changes,
		                              activity=activity, precommit=precommit,
		                              events=events, callback=callback,
		                              commit_for_real=commit_for_real,
		                              batch_update_activity=batch_update_activity)
		result[c.CHANGED2].extend(enttype_result[c.CHANGED])
		result[c.UNCHANGED2].extend(enttype_result[c.UNCHANGED])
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


def _update_declarative(entity_type, changes, events, commit, precommit):
	"""Perform given changes, using qshot.sql.model."""
	# Todo: Option to pass actual SqlAlchemy records, in cases where we've
	# already fetched those in script calling this function
	# Todo: Maybe merge this with set_value()
	kwargs = locals().copy()
	del(entity_type, changes, events, commit)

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

	result = {c.CHANGED: {},
	          c.UNCHANGED: [],
	          c.ENTITY_TYPE: kwargs['entity_type'],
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
				result[c.UNCHANGED].append({'record': record,
				                            'column': colname, 'value': value})
			else:
				#================================#
				# Set value on record            #
				setattr(record, colname, value)  #
				#================================#

				result[c.CHANGED].setdefault(record.id, {'code': record.code,
					                                     'id':   record.id,
					                                     'entity_type': kwargs['entity_type']})

				if colname in result[c.CHANGED][record.id]:
					if colname=='code':
						# Stupid bug - we're setting code above, but what if we
						# actually want to change the code?
						result[c.CHANGED]['code'] = value
					else:
						# Todo: Check for this *before* we start modifying the SqlAlchemy records
						raise qshot.ArgumentError('got multiple entries for column %s on %s %i' \
						                          % (colname, kwargs['entity_type'], record.id))

				result[c.CHANGED][record.id][colname] = {c.OLD_VALUE: value_orig,
				                                          c.NEW_VALUE: value}

	if kwargs['commit']:
		m.commit()

	if kwargs['events'] is not None:
		qshot.sql.events.NO_EVENTS2 = current_event_state

	return result

def select(table, columns, where, group_by='', order_by='code', _secret_arg=None):
	_log.debug("table='%s', columns='%s', where='%s'" % (table, columns, where))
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
	return execute(query)


def set_column_value(entity_type, ids, column, value, return_type, _secret_arg=None):
	"""
	Set a value on a record in the database. This is only for simple operations
	- for more complex updates involving multiple columns and entities, use `batch_update2()`

	Args:
	    entity_type (str): Shot, Asset, Task etc
		ids (int/list): A single database id or a lost of ids for records to update.
		column (string): Name of column to update.
		value (mixed): Value to save on `column` in database
	::

	    set_column_value('Shot', 312, 'status', 'ip')
	    set_column_value('Shot', [312, 313, 314], 'status', 'ip')

	"""
	# Todo: maybe merge this with _update_declarative()
	_log.info(u"entity_type='%s', ids=%s, column='%s', value=%s" % (entity_type, ids, column, value))

	if entity_type=='Version' and column=='errors':
		qshot.RAISE_HELL('_errors')
	if _secret_arg != '3jkedjeie':
		qshot.RAISE_HELL('api.request.select called')

	assert isinstance(entity_type, basestring), TypeError('entity_type: expected string')
	assert isinstance(ids, (int, long, list, tuple)), TypeError('id: expected int, long, list or tuple')

	import qshot.sql.model as model
	table = model.TABLES[entity_type]

	if isinstance(ids, (int, long)):
		records = table.find(table.id==ids)
	elif len(ids)==1:
		records = table.find(table.id==ids[0])
	else:
		records = table.find(table.id.in_(ids))

	if not records:
		raise qshot.NothingFoundError('found nothing')

	for rec in records:
		setattr(rec, column, value)
	table.commit()

	# Todo: Return record, entity or just dict? Current default is just dicts.
	if return_type=='dict':
		result = [r.extract() for r in records]
	else:
		raise qshot.ArgumentError('Missing return_type')

	if isinstance(ids, (int, long)):
		return result[0]
	else:
		return result

# How to do update with sqlalchemy.core. No point (other than for raw
# updates), since validators and events won't work:
##	update = table.__table__.update()\
##	    .where(table.id==change['id'])\
##	    .values({'_thumbnail': 'asdasd'})#k: value,
##		#.values(_thumbnail='asssdd23d')#k: value,
##		#.values({'_thumbnail': 'asdasd'})#k: value,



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
	if dictcursor:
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
            _PRINT_TIMING = False,
            scoped_session = None,
            timing = None):
	"""Executes SELECT, INSERT, or UPDATE statements.

    Returns...

     * SELECT: List of dicts
     * INSERT: Last row id
     * UPDATE: Number of rows affected
	 """
	# todo: Do we need to support precommit with existing connections?
	# todo: Passing connection not working, we dont get cursor
	# test with c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance\maintenance_2_6_x.py
	reuse_connection = connection is not None
	def EXECUTE(cursor, x):
		tm = time.time()
		if _dbconfig.sqlite:
			from qshot.sql.session import SESSION
			resultproxy = SESSION.execute(x)
			#print(str(SESSION).split(' ')[-1][:-1], x)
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
	operation = _get_operation(statement, _kdowbfpo2bfol) # select, update, insert etc

	tm = time.time()
	if not _dbconfig.sqlite:# and not reuse_connection:
		cursor = EXECUTE(cursor, "SET NAMES 'utf8'")

	timing['start'] = time.time() - tm

	sqlite_resultproxy = None
	if isinstance(statement, (list,tuple)):
		raise TypeError('statement is list or tuple')
##		for x in statement:
##			cursor = EXECUTE(cursor, x)
	else:
		if _dbconfig.sqlite:
			sqlite_resultproxy = EXECUTE(cursor, statement)
		else:
			EXECUTE(cursor, statement)

	if commit or (operation != 'select' and commit is not False):
		tm = time.time()
		connection.commit()
		timing['commit'] = time.time() - tm

	if not _dbconfig.sqlite and connection and not existing_connection:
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
	_timing.TIMING_QUERY2.append((timing['time_total'], query_name, timing))
	return result

def _get_operation(statement, _kdowbfpo2bfol):
	"""Figure out if query is SELECT, UPDATE, INSERT or DELETE"""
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
			qshot.RAISE_HELL('Security through stupidity')
	return operation
