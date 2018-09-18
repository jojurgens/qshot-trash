# -*- coding: utf-8-*-
from __future__ import print_function
__all__ = ['batch_update', 'batch_update2', 'set_column_value']

import time
import datetime as dt
import warnings
import MySQLdb
import MySQLdb.cursors

import qshot
_dbconfig = qshot.database_config
import qshot.sql.model as m
from qshot.config.debug2 import api_db_print_timing as _PRINT_TIMING
from qshot.lib.debug import typecheck

import qshot.loggers2 as _loggers
import qshot._timing as _timing
LOG = _loggers.getLogger('qshot.api.update')

class c(qshot._Constants):
	CHANGED    = 'changed-x'
	UNCHANGED  = 'unchanged-x'
	ENTITY_TYPE= 'entity_type-x'
	CHANGED2   = 'changed'
	UNCHANGED2 = 'unchanged'
	OLD_VALUE  = 'old_value'
	NEW_VALUE  = 'new_value'
from qshot import constants as qc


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
	LOG.info(u'batch_update %s (%i changes)' % (entity_type, len(changes)))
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

	if result[qc.api_changedvalue] and activity:
		##import activity as api_activity
		activity = activity.copy()
		activity.setdefault('data',{})
		activity['data']['changes'] = sorted(result[qc.api_changedvalue].values(),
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
		result[c.CHANGED2].extend(enttype_result[qc.api_changedvalue])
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
	# Todo: Maube merge this with set_value()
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

	if kwargs['entity_type']=='Columnschema':
		table = m.TABLES['ColumnSchema'] # hack
	else:
		table = m.TABLES[kwargs['entity_type']]

	# Fetch SqlAlchemy records for all entitities specified in `changes`
	ids = sorted(set([x['id'] for x in kwargs['changes']]))
	entities = table.find(table.id.in_(ids))
	if len(ids) != len(entities):
		raise qshot.FilterError('Could not find all entities specified in update list')
	del(ids)
	entities_by_id = dict((x.id,x) for x in entities)

	result = {
	    qc.api_changedvalue: {},
	    c.UNCHANGED: {},
	    c.ENTITY_TYPE: kwargs['entity_type'],
	    'events_logged': kwargs['events']}

	for change in kwargs['changes']:
		# For each change entry, get the record object with corresponding id
		record = entities_by_id.get(change['id'])

		i = 0
		for colname, value in change.items():
			entry = {
			    'code': record.code,
			    'id':   record.id,
			    'record': record,
			    'boohoo': i,
			    'columns': {},
			    'entity_type': kwargs['entity_type']
			}

			# Set the values in the change dict on the record object
			if colname in ('id','entity_type') or colname.startswith('__'):
				# We obviously don't want to set the id on an existing record.
				# entity_type is not a database column, and dict keys starting
				# with __ are only used for debugging.
				continue
			##elif not hasattr(record, colname):
			##	raise qshot.SchemaError('%s is not a column on %s' % (colname, kwargs['entity_type']))

			value_orig = getattr(record, colname, None)
			if value == value_orig:
				# Todo 2015-03-24: Improve comparing old and new values when
				# using datetime (tz, date vs datetime vs string)
				entry = result[c.UNCHANGED].setdefault(record.id, entry)
				entry['columns'][colname] = value
			else:
# DO IT!!!
				setvalue_result = _set_record_value(record, colname, value)
				entry = result[qc.api_changedvalue].setdefault(record.id, entry)

				if colname in entry['columns']:
					##if colname=='code':
					##	# Stupid bug - we're setting code above, but what if we
					##	# actually want to change the code?
					##	entry['columns']['code'] = value
					##else:
					# Todo: Check for this *before* we start modifying the SqlAlchemy records
					raise qshot.ArgumentError('got multiple entries for column %s on %s %i' \
				                              % (colname, kwargs['entity_type'], record.id))

				entry['columns'][colname] = {c.OLD_VALUE: value_orig,
				                             c.NEW_VALUE: value}
				qshot.CUSTOM_COLUMNS # ide helper
				entry[qshot.C.api_customcolumn] = setvalue_result[qshot.C.api_customcolumn]

	if kwargs['commit']:
		m.commit()

	if kwargs['events'] is not None:
		qshot.sql.events.NO_EVENTS2 = current_event_state

	# For convenience, result['changed/unchanged'] are dicts keyed by entity id
	# inside this function, but we want to return them as lists
	result[qc.api_changedvalue] = sorted(result[qc.api_changedvalue].values(), key=lambda x: x.pop('boohoo'))
	result[c.UNCHANGED] = sorted(result[c.UNCHANGED].values(), key=lambda x: x.pop('boohoo'))
	return result


def select(table, columns, where, group_by='', order_by='code', _secret_arg=None):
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
	return execute(query)


def set_column_value(entity_type, ids, column, value, return_type='dict'):
	"""
	Set a value on a record in the database. This is only for simple operations
	- for more complex updates involving multiple columns and entities, use `batch_update2()`

	Args:
	    entity_type (str): Shot, Asset, Task etc
		ids (int/list): A single database id or a lost of ids for records to update.
		column (string): Name of column to update.
		value (mixed): Value to save on `column` in database.
	::

	    set_column_value('Shot', 312, 'status', 'ip')
	    set_column_value('Shot', [312, 313, 314], 'status', 'ip')

	"""
	LOG.notice(u"set_column_value(entity_type='%s', ids=%s, column='%s', value=%s" % (entity_type, ids, column, value))
	assert isinstance(entity_type, basestring), TypeError('entity_type: expected string')
	assert isinstance(ids, (int, long, list, tuple)), TypeError('id: expected int, long, list or tuple')

	if ids is None:
		raise TypeError('ids')
	if not isinstance(ids, (list,tuple, set)):
		ids = [ids]

	changes = []
	for id in ids:
		changes.append({'entity_type': entity_type, 'id': id, column: value})

	result = batch_update2(changes, precommit=False)
	#records = [x['record'] for x in result[c.CHANGED2]]

	# old verson that does this directly, rather than using batch_update2
	"""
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
	"""

	# Todo: Return record, entity or just dict? Current default is just dicts.
	if return_type=='dict':
##		extracted = []
##		for entry in result[c.api_changedvalue]:
##			qshot.CUSTOM_COLUMNS # ide helper
##			data = entry['record'].extract()
##			##if entry[qshot.C.api_customcolumn]:
##			##	print( 'CUNT COL', data['code'])
##			##	from properties import fetch_custom_columns
##			if entity_type=='Shot':
##				from properties import fetch_custom_columns
##				fetch_custom_columns(entitylist)
		result = [r['record'].extract() for r in result[c.CHANGED2]]

		if entity_type in m._HAS_CUSTOM_COLUMNS:
			# Lots of opportunities for optimization here, like only fetching
			# custcols for entities that have actually changed, and reusing
			# previously fetched cols for the remaining
			assert qshot.CUSTOM_COLUMNS # ide helper
			import properties as api_custcol
			api_custcol.fetch(result)
	else:
		raise qshot.ArgumentError('Missing return_type')


	# Do the CustomColumn thing here maybe

	if isinstance(ids, (int, long)):
		return result[0]
	else:
		return result


def _set_record_value(record, column, value, validate=True, placeholder_hack=False):
	"""
	Set value on an SqlAlchemy record. This is exactly the same as setting
	the value directly on the record, but we route as many record updates as
	possible through this, in order to keep track of what changes are made by
	all parts of Qshot.
	"""
	LOG.warn(u"  _set_record_value(%s, %s, %s')" % (record, column, value))
	#assert isinstance(record, m.)
	if value == qshot.NULL:
		return qshot.NULL, None

	if placeholder_hack:
		setattr(record, column, value)
		current_value = qshot.NULL

	elif not hasattr(record, column):
		if not qshot.CUSTOM_COLUMNS:
			raise qshot.SchemaError("'%s' is not a column on %s" %
				                    (column, record.__tablename__))
		else:
			# See if this is a custom colum
			from qshot.api import ColumnSchemaCache
			schema = ColumnSchemaCache.get(record.entity_type, record.project, column)
			if schema:
				import properties as api_custcol
				custcol = api_custcol.set_data(record, schema, value)
				return {
				    'current_value': qshot.NULL,
				    qshot.C.api_customcolumn: custcol
					}
			else:
				raise qshot.SchemaError("'%s' is not a column on %s" %
					                    (column, record.__tablename__))
	else:
		current_value = getattr(record, column)
		if current_value == value:
			return current_value, qshot.NULL
		else:
			setattr(record, column, value)
	return {'current_value': getattr(record, column),
	        qshot.C.api_customcolumn: False}

# Example of how to do update with sqlalchemy.core. No point (other than
# for raw updates), since validators and events won't work:
##	update = table.__table__.update()\
##	    .where(table.id==change['id'])\
##	    .values({'_thumbnail': 'asdasd'})#k: value,
##		#.values(_thumbnail='asssdd23d')#k: value,
##		#.values({'_thumbnail': 'asdasd'})#k: value,