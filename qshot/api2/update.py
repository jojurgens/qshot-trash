# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
from qshot.qsix import basestring, long

__all__ = ['batch_update', 'set_column_value']

import os, time
import datetime as dt

if os.getenv('QSHOT_SQLITE') not in ('1', 'True'):
	import MySQLdb
	import MySQLdb.cursors

import qshot

from qshot.sql.schema import SCHEMA
from qshot.lib.qdebug import typecheck
import qshot.sql.model as m
import qshot.sql.events
import qshot.sql.helpers as sqh
from . import custom_columns
from . import config

if qshot._FEED:
	from qshot.sql.model import Feed as FEEDTABLE
else:
	from qshot.sql.model import Activity as FEEDTABLE

from qshot import loggers
LOG = loggers.getLogger('qshot.api.update')

class constants: # hack, haha
	CHANGED   = 'changed'
	UNCHANGED  = 'unchanged-x'
	ENTITY_TYPE= 'entity_type-x'
	UNCHANGED2 = 'unchanged'
	OLD_VALUE  = 'old_value'
	NEW_VALUE  = 'new_value'
	RECORD     = '-record-'
	ACTIVITY_DATA = 'activity'

from qshot import constants as qc

def _update_entities(entity_type,
                     changes,
                     activity = None,
                     precommit = qc.precommit,
                     declarative = True,
                     events = None,
                     callback = None,
                     use_api2 = False,
                     **secret_debug_arguments):
	"""
    Makes database updates to any number of entities of the same type.

    Changing relational columns has not been tested, and probably won't work.

	The updates are done with SqlAlchemy, so that all relevant validators are
	run and EventLog records are created.
	::

       batch_update('Project', [{
               'agency': 'CIA',
               'description': 'foo:barf',
               'entity_type': 'Project',
               'id': 1636
		   }],
           activity = {
		       'group':'boofers',
                'projectname': 'my_movie',
                'text': 'Updated stuff on My Movie',
                'project_id': 123
		    },
            commit_for_real = True
		)
	"""
	if (use_api2 or (use_api2 is not False and config.USE_API2)) and 'api2' not in __file__:
		api2_strip_args = (
			'commit_for_real', 'use_api2', 'batch_update_activity'
		)
		ARGS = {k: v for k, v in locals().copy().items() if k not in api2_strip_args}
		#ARGS['map_entity'] = False
		from qshot.api2.update import _update_entities
		return _update_entities(**ARGS)

	# Currenty we ONLY use ``batch_update()``, which can update entities of different
	# types in one go, rather than requiring entity type to be specified, as
	# this one does. These two functions will eventually be merged.

	LOG.debug(u'batch_update %s (%i changes)' % (entity_type, len(changes)))
	# FixMe:  Don't need this typechecking in both batch_update() and _update_entities()
	typecheck(entity_type, str)
	typecheck(changes, (list, tuple))
	typecheck(entity_type, basestring)
	typecheck(activity, (dict, basestring))
	typecheck(events, bool)
	typecheck(precommit, bool)

	if events is True and qshot.sql.events.NO_EVENTS2 is True:
		LOG.warn('batch_update() was called with events=True,'
		         'but events are currently disabled')

	if not changes:
		LOG.warn('batch_update %s: No changes to save' % entity_type)
		return

	if not declarative and events:
		raise qshot.exc.ArgumentError('events cannot be used when declarative is False')

	result = _update_declarative(entity_type, changes, events,
                                 commit=True, precommit=precommit)

	# -------------------------------------------------------------------------
	if activity or 'batch_update_activity' in secret_debug_arguments:
		ac = _save_activity(entity_type, result[constants.CHANGED],
		                    activity, secret_debug_arguments)
		activity_record, activity_data = ac
		result[constants.ACTIVITY_DATA] = activity_data
	else:
		activity_record = None

	# From 3.13:
	"""
		if result[qc.api_changedvalue] and activity:
		# Is this ever used? Perhaps overkill to support this here
		#qshot.RAISE_HELL('So... we ARE creating activities from api.db.batch_update')
		activity = activity.copy()
		activity.setdefault('data',{})
		activity['data']['changes'] = sorted(
			result[qc.api_changedvalue],
			key=lambda x: (x[qc.ENTITY_TYPE], x['code']),
		)
		if not activity.get('name') and not activity.get('code'):
			activity['code'] = activity['group']
			activity['name'] = activity['group']
		if not activity.get('code'):
			activity['code'] = activity['name']
		if not activity.get('name'):
			activity['name'] = activity['code']

		activity_record = FEEDTABLE(**activity)
		activity_record.add_to_session()
	"""
	# -------------------------------------------------------------------------

	# Do commit
	m.commit(events=events)

	# TODO: Should we return records, or just extracted data?

	# We have kept the actual SqlAlchemy records up til this point, as
	# _save_activity() needs them, but we *probably* don't want to return
	# them, as that won't work with a Rest system - and I'm not sure what use
	# they would be anyway. But we'll see how we do this - for now, we'll
	# just return it, but with a silly dict key (-record-), to catch any place
	# where it's currently used
	if activity_record:
		activity_data['id'] = activity_record.id

	if callback:
		callback(entity_type=entity_type,  changes=changes,
		         declarative=declarative, events=events, result=result)
	return result

if 'api2' in __file__:
	_api2_batch_update = lambda *x, **xx: batch_update(*x, **xx)
def batch_update(changes,
                 activity = None,
                 precommit = qc.precommit,
                 declarative = True,
                 events = None,
                 callback = None,
                 use_api2 = False,
                 **secret_debug_arguments):
	"""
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
	if (use_api2 or (use_api2 is not False and config.USE_API2)) and 'api2' not in __file__:
		api2_strip_args = (
			'commit_for_real', 'use_api2', 'batch_update_activity', 'swallow'
		)
		ARGS = {k: v for k, v in locals().copy().items() if k not in api2_strip_args}
		from qshot.api2.update import _api2_batch_update
		return _api2_batch_update(**ARGS)

	typecheck(changes, (list, tuple))
	typecheck(activity, dict)
	typecheck(events, bool)
	typecheck(precommit, bool)

	changes_by_type = {}
	for entry in changes:
		if isinstance(entry, (list, tuple)):
			# Entries passed as list/tuple - ('Project', 1, 'code', 'BigBunny')
			if not os.getenv('RUNNING_UNITTEST'):
				# Not sure if we gonna keep this. It's pretty smooth though
				# Not used anywhere, appearently...
				qshot.RAISE_HELL('Entries passed as list')
			assert len(entry) == 4
			assert isinstance(entry[0], str), TypeError('entry[0]')
			assert isinstance(entry[1], (int, long)), TypeError('entry[1]')
			assert isinstance(entry[2], str), TypeError('entry[2]')
			assert isinstance(entry[3], (basestring, type(None),
			                             int, long, bool, float,
			                             dt.date, dt.datetime)), TypeError('entry[3]')
			entry = {
			    'entity_type': entry[0],
			    'id': entry[1],
			    entry[2]: entry[3]
			}

		changes_by_type.setdefault(entry['entity_type'], [])
		changes_by_type[entry['entity_type']].append(entry)

	result = {
	    constants.CHANGED: [],
	    constants.UNCHANGED2: [],
	    constants.ACTIVITY_DATA: []}

	for entity_type, entity_changes in changes_by_type.items():
		enttype_result = _update_entities(entity_type=entity_type,
		                                  changes=entity_changes,
		                                  activity=activity, precommit=precommit,
		                                  events=events, callback=callback,
		                                  **secret_debug_arguments)
		result[constants.CHANGED].extend(enttype_result[constants.CHANGED])
		result[constants.UNCHANGED2].extend(enttype_result[constants.UNCHANGED])
		activity_result = enttype_result.get(constants.ACTIVITY_DATA, [])
		if activity_result:
			result[constants.ACTIVITY_DATA].append(activity_result)
	return result


def _save_activity(entity_type, changes, activity, secret_debug_arguments):
	# This needs a lot more work
	def __ugly_debug(activity):
		if activity:
			# Still debugging activity functionality, so using `batch_update_activity` as
			# argument in gui/api code, to make finding usages easier
			qshot.RAISE_HELL('activity')
			if secret_debug_arguments.get('batch_update_activity'):
				raise qshot.ArgumentError("can't pass both 'activity' and 'batch_update_activity'")
		else:
			activity = secret_debug_arguments.pop('batch_update_activity', qshot.NULL)

		typecheck(activity, (dict, basestring))
		if secret_debug_arguments:
			qshot.RAISE_HELL('Unknown arguments')
		return activity
	activity = __ugly_debug(activity)
	# .........................................................................

	if isinstance(activity, basestring):
		# Activity just passed as string, in which case we'll use the string
		# value as activity name, and defaults for the rest
		ac_data = {
	        'code': ('update %s%s'
		             % (entity_type.lower(), 's' if len(changes)> 1 else '')),
	        'group': 'update',
	        'name': activity,
		    'data': {'entity_type': entity_type}
	        }
	else:
		# Activity passed as dict. Just set default group if not specified
		ac_data = activity.copy()
		ac_data.setdefault('data', {})
		if 'group' not in ac_data:
			ac_data['group'] = 'update'
	del activity
	# .........................................................................

	# Add all changed data to the activity.
	# This may be too much ac_data at times, but we'll deal with that later
	changelist = {}
	for entry in changes:
		change_entry = dict((colname, coldata['new_value'])
		                    for colname, coldata in entry['columns'].items())
		changelist[entry['id']] = change_entry

	if 'changes' in ac_data['data']:
		qshot.RAISE_HELL('changes already specified in data will be overwritten')
	ac_data['data']['changes'] = changelist
	# .........................................................................

	# Add project id to activity if all records belong to same project
	records = [c[constants.RECORD] for c in changes]
	if entity_type=='Project':
		project_ids = [r.id for er in records]
		projectname = records[0].code
	else:
		project_ids = [getattr(r, 'project_id') for r in records]
		projectname = records[0].project.code
	if len(set(project_ids))==1:
		ac_data['project_id'] = project_ids[0]
		ac_data['projectname'] = projectname

	# FixMe: Also set shot_id, asset_id etc, but only if we updated
	#        a single entity. Should maybe support m2m on activities,
	#        or have an option to create one activity record per changed record
	# .........................................................................

	# Bit hacky... But we want to make it as easy as possible to add Activity
	# entries while updating, so there you have it
	if not ac_data.get('name') and not ac_data.get('code'):
		ac_data['code'] = ac_data['name'] = 'update %s' %  entity_type.lower()
	elif not ac_data.get('code'):
		ac_data['code'] = ac_data['name']
	elif not ac_data.get('name'):
		ac_data['name'] = ac_data['code']

	# Create the SqlAlchemy record
	from qshot.sql.model import Activity
	activity_record = Activity(**ac_data)
	activity_record.add_to_session()

	# We may support saving multiple activites in the future, so maybe we
	# should just return list here
	return activity_record, ac_data

def _update_declarative(entity_type, changes, events=True, commit=True, precommit=False):
	"""
	Perform given changes, using qshot.sql.model. ::

        >>> _update_declarative('Project', [{
            'agency': 'CIA',
            'description': 'foo:barf',
            'entity_type': 'Project',
            'id': 1636}],
            True, True, False
        )
        {'changed_value': [{'code': '12',
                            'columns': {'description': {'new_value': 'foo:barf',
                                                        'old_value': 'foo'}},
                            'custom_column': False,
                            'entity_type': 'Project',
                            'id': 1636,
                            'record': Project(code='12', id=1636, name='Testings 12')}],
         'entity_type': 'Project',
         'events_logged': True,
         'unchanged-x': [{'code': '12',
                          'columns': {'agency': 'CIA'},
                          'entity_type': 'Project',
                          'id': 1636,
                          'record': Project(code='12', id=1636, name='Testings 12')}]}
	"""
	# Todo: Option to pass actual SqlAlchemy records, in cases where we've
	# already fetched those in script calling this function
	if config.USE_API2 and 'api2' not in __file__:
		qshot.RAISE_HELL('Shouldnt have made it here')

	# Todo: Maybe merge this with set_value()
	LOG.info(u'Update %s: ' % changes)

	# Replace SqlAlchemy sessions. We always do this before any write, just to
	# be on the safe side, since things will go spectacularly wrong if database
	# connection has been broken since last read/write - plus doing this is faster
	# than SqlAlchemy suddenly deciding to re-fetch hundreds of previously fetchd records.
	sqh.replace_sessions(caller='api._update_declarative')

	kwargs = locals().copy()
	del(entity_type, changes, events, commit)
	# Check if events should be logged
	if kwargs['events'] is not None:
		# This might be redundant - it's done by qshot.sql.base.Base.commit() already.
		# Todo 2017-03-15: Check if no event stuff happens when it's only disabled
		#                  once we reach Base.commit()
		current_event_state = qshot.sql.events.NO_EVENTS2
		qshot.sql.events.NO_EVENTS2 = not kwargs['events']

	entity_type = kwargs['entity_type']

	if entity_type=='Taskwork':
		# Annoying case bug that happens some times when this is called from gui.
		# Just pretend like nothing happened
		entity_type = 'TaskWork'
	elif entity_type=='Columnschema':
		# Same problem
		entity_type = 'ColumnSchema'
	elif entity_type=='Taskgroupdefault':
		# Damnit
		entity_type = 'TaskGroupDefault'
	elif entity_type=='Taskgroup':
		# Kill me
		entity_type = 'TaskGroup'
	elif entity_type=='Softwareassignment':
		# What IS this shit?
		entity_type = 'SoftwareAssignment'

	table = m.TABLES[entity_type]

	# Fetch SqlAlchemy records for all entities specified in `changes`
	ids = sorted(set([x['id'] for x in kwargs['changes']]))
	entities = table.find(table.id.in_(ids))

	# If the number of ids in `changes` and found entities do not match, raise an exception
	if len(ids) != len(entities):
		raise qshot.exc.FilterError('Could not find database records for'
		                            ' all entities specified in update list')
	del(ids)
	entities_by_id = dict((x.id,x) for x in entities)

	# Initialize the result dictionary that we'll be returning
	result = {
	    constants.CHANGED: {},
	    constants.UNCHANGED: {},
	    qc.ENTITY_TYPE: entity_type,
	    'events_logged': kwargs['events']
	}

	# For each change entry, get the record object with corresponding id
	for change in kwargs['changes']:
		record = entities_by_id.get(change['id'])

		i = 0
		for colname, value in change.items():
			entry = {
			    'code': record.code,
			    'id':   record.id,
			    constants.RECORD: record,
			    'update_order': i,
			    'columns': {},
			    'entity_type': entity_type
			}

			# Set the values in the change dict on the record object
			if colname in ('id','entity_type') or colname.startswith('__'):
				# We obviously don't want to set the id on an existing record.
				# entity_type is not a database column, and dict keys starting
				# with __ are only used for debugging.

				# FixMe: What about the tables where we do have an entity_type column
				# (which is completely stupid, by the way)
				continue

			# Check if the column name is valid
			# FixMe: This was commented out in 2018 - shouldn't we do this here?
			##elif not hasattr(record, colname):
			##	raise qshot.exc.SchemaError('%s is not a column on %s' % (colname, kwargs['entity_type']))

			# Get the original value of the column
			value_orig = getattr(record, colname, None)

			# Do not update db if new value is same as old
			if value == value_orig:
				# Todo 2015-03-24: Improve comparing old and new values when
				# using datetime (tz, date vs datetime vs string)
				entry = result[constants.UNCHANGED].setdefault(record.id, entry)
				entry['columns'][colname] = value
			else:
				setvalue_result = _set_record_value(record, colname, value)
				entry = result[constants.CHANGED].setdefault(record.id, entry)

				if colname in entry['columns']:
					# FixMe: Isn't this handled upstairs already?
					# FixMe: Check for this *before* we start modifying the SqlAlchemy records
					raise qshot.exc.ArgumentError('got multiple entries for column %s on %s %i' \
					                              % (colname, entity_type, record.id))

				if setvalue_result == {'current_value': [], 'custom_column': False}:
					# Probably an empty EntityList
					# FixMe: Not sure if merge from 3.10 is correct here...
					if not value._empty:
						qshot.RAISE_HELL('Hey, i thought this was an empty EntityList')
					entry['columns'][colname] = {
						constants.OLD_VALUE: value_orig,
					    constants.NEW_VALUE: setvalue_result['current_value']
					}
				else:
					entry['columns'][colname] = {
						constants.OLD_VALUE: value_orig,
						constants.NEW_VALUE: value
					}
					assert qc.CUSTOM_COLUMNS # ide helper
					entry[qc.api_customcolumn] = setvalue_result[qc.api_customcolumn]

	if kwargs['commit']:
		m.commit()

	if kwargs['events'] is not None:
		# Restore SqlA events if it was disabled above
		qshot.sql.events.NO_EVENTS2 = current_event_state

	# For convenience, result['changed/unchanged'] are dicts keyed by entity id
	# inside this function, but we want to return them as lists
	result[constants.CHANGED] = sorted(result[constants.CHANGED].values(),
	                                   key=lambda x: x.pop('update_order'))
	result[constants.UNCHANGED] = sorted(result[constants.UNCHANGED].values(),
	                                     key=lambda x: x.pop('update_order'))
	return result



if 'api2' in __file__:
	_api2_set_column_value = lambda *x, **xx: set_column_value(*x, **xx)

def set_column_value(entity_type, # type: str
					 ids, # type: int | list[int]
					 column, # type: str
					 value, # type: str | int | float | datetime | Any
					 return_type='dict',
					 **swallow
					 ):
	"""
	Set a value on a record in the database. This is only for simple operations
	- for more complex updates involving multiple columns and entities, use `batch_update()`

	Args:
	    entity_type (str): Shot, Asset, Task etc
		ids (int/list): A single database id or a lost of ids for records to update.
		column (string): Name of column to update.
		value (mixed): Value to save on `column` in database.
	::

	    set_column_value('Shot', 312, 'status', 'ip')
	    set_column_value('Shot', [312, 313, 314], 'status', 'ip')

	"""

	
	if config.USE_API2 and 'api2' not in __file__:
		ARGS = {k: v for k, v in locals().copy().items() if k != 'swallow'}
		from qshot.api2.update import _api2_set_column_value
		return _api2_set_column_value(**ARGS)

	if swallow:
		qshot.RAISE_HELL('swallowed args to api.set_column_value()')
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

	if 'api2' in __file__:
		result = _api2_batch_update(changes, precommit=False)
	else:
		result = batch_update(changes, precommit=False)

	# Todo: Return record, entity or just dict? Current default is just dicts.
	if return_type=='dict':
		result = [r[constants.RECORD].extract() for r in result[constants.CHANGED]]

		if result and entity_type in m._HAS_CUSTOM_COLUMNS:
			# Lots of opportunities for optimization here, like only fetching
			# custcols for entities that have actually changed, and reusing
			# previously fetched cols for the remaining
			assert qc.CUSTOM_COLUMNS # ide helper
			custom_columns.fetch_custom_columns(result)
	else:
		raise qshot.exc.ArgumentError('Missing return_type')

	if isinstance(ids, (int, long)):
		return result[0]
	else:
		return result

def _set_record_value(record, column, value, validate=True, placeholder_hack=None):
	"""
	Set value on an SqlAlchemy record. This is exactly the same as setting
	the value directly on the record, but we route as many record updates as
	possible through this, in order to keep track of what changes are made by
	all parts of Qshot.

	This is only used internally. Normally, batch_update() is reccomended, but
	in cases where we already have the SqlAlchemy object, modifying it directly
	is quicker. This function is currently only used by api.task and api.note,
	so we may want to get rid of it. On the other hand, any direct modification
	of SqlAlchemy objects should be rerouted through here, for easier debug.
	"""
	LOG.info(u"_set_record_value(%s, %s, %s')" % (record, column, value))
	if value == qshot.NULL:
		return qshot.NULL, None
	if placeholder_hack:
		# Set value on SqlAlchemy record --------------------------------------
		setattr(record, column, value)
		current_value = qshot.NULL

	elif not hasattr(record, column):
		# When no column with given name exists on table, see if it is a custom colum
		# ToDo: Optionally pass CustomColumn info rather than always having to get it here
		from .custom_columns import ColumnSchemaCache
		qshot.constants.CUSTOM_COLUMNS
		schema = ColumnSchemaCache.get(record.entity_type,
		                               getattr(record, 'project', None),
		                               column)
		if schema:
			# Set CustomColumn value ------------------------------------------
			# This will either create a new CustomColumn record, or update the existing one
			LOG.debug('Set custom column value on %s' % schema.code)
			custcol = custom_columns._set_custom_column_value(record, schema, value, commit=False)
			return {
		        'current_value': qshot.NULL,
		        qc.api_customcolumn: custcol
		        }
		else:
			qshot.RAISE_HELL("'%s' is not a column on %s" %
			                (column, record.__tablename__))
			return
			#raise qshot.exc.SchemaError("'%s' is not a column on %s" %
            #                            (column, record.__tablename__))
	else:
		current_value = getattr(record, column)
		if current_value == value:
			return current_value, qshot.NULL
		else:
			if SCHEMA[record.entity_type][column]['type'] == 'RelationshipProperty':
				if value in (None, []):
					setattr(record, column, value)
				else:
					_set_relationship(record, column, value, validate)
			else:
				setattr(record, column, value)
	return {
	    'current_value': getattr(record, column),
	    qc.api_customcolumn: False
	}

def _set_relationship(record, column, value, validate):
	from . import _base, EntityList

	# Just use standard resolve to get the SqlALchemy records that we're setting.
	if getattr(value, '_empty', False) and 'qshot.api._entities.entities' in str(value):
		if value._raw:
			raise Exception('This is supposed to be an empty EntityList')
		setattr(record, column, [])
		return

	enttype = SCHEMA[record.entity_type][column]['relationship']['primaryjoin'][1][0]

	if isinstance(value, (list, tuple)):
		if value:
			assert value[0]['entity_type']==enttype
	elif isinstance(value, EntityList) and getattr(value, '_empty'):
		# Setting to empty EntityList, which is equivalent to []
		setattr(record, column, [])
		return
	else:
		assert value[0]['entity_type']==enttype

	entities = _base.resolve(enttype, value, precommit=qshot.constants.precommit_false)
	setattr(record, column, entities)


# TODO: Do we want to have these methods, similar to Shotgun?
'''
    def update(self, entity_type, entity_id, data, multi_entity_update_modes=None):
        """
        Update the specified entity with the supplied data.
        >>> shots = [
        ...    {'type':'Shot', 'id':'40435'},
        ...    {'type':'Shot', 'id':'40438'},
        ...    {'type':'Shot', 'id':'40441'}]
        >>> data = {
        ...    'shots': shots_asset_is_in,
        ...    'sg_status_list':'rev'}
        >>> sg.update("Asset", 55, data)
        {'type': 'Shot',
         'id': 55,
         'sg_status_`list`': 'rev',
         'shots': [{'id': 40435, 'name': '100_010', 'type': 'Shot', 'valid': 'valid'},
                   {'id': 40438, 'name': '100_040', 'type': 'Shot', 'valid': 'valid'},
                   {'id': 40441, 'name': '100_070', 'type': 'Shot', 'valid': 'valid'}]
        }
        :param str entity_type: Entity type to update.
        :param id entity_id: id of the entity to update.
        :param dict data: key/value pairs where key is the field name and value is the value to set
            for that field. This method does not restrict the updating of fields hidden in the web
            UI via the Project Tracking Settings panel.
        :param dict multi_entity_update_modes: Optional dict indicating what update mode to use
            when updating a multi-entity link field. The keys in the dict are the fields to set
            the mode for, and the values from the dict are one of ``set``, ``add``, or ``remove``.
            Defaults to ``set``.
            ::
                multi_entity_update_modes={"shots": "add", "assets": "remove"}
        :returns: Dictionary of the fields updated, with the default keys `type` and `id` added as well.
        :rtype: dict
        """


    def batch(self, requests):
        """
        Make a batch request of several :meth:`~shotgun_api3.Shotgun.create`,
        :meth:`~shotgun_api3.Shotgun.update`, and :meth:`~shotgun_api3.Shotgun.delete` calls.
        All requests are performed within a transaction, so either all will complete or none will.
        Ex. Make a bunch of shots::
            batch_data = []
            for i in range(1,100):
                data = {
                    "code": "shot_%04d" % i,
                    "project": project
                }
                batch_data.append({"request_type": "create", "entity_type": "Shot", "data": data})
            sg.batch(batch_data)
        Example output::
             [{'code': 'shot_0001',
               'type': 'Shot',
               'id': 3624,
               'project': {'id': 4, 'name': 'Demo Project', 'type': 'Project'}},
              ...
              ... and a bunch more ...
              ...
              {'code': 'shot_0099',
               'type': 'Shot',
               'id': 3722,
               'project': {'id': 4, 'name': 'Demo Project', 'type': 'Project'}}]
        Ex. All three types of requests in one batch::
            batch_data = [
              {"request_type": "create", "entity_type": "Shot", "data": {"code": "New Shot 1", "project": project}},
              {"request_type": "update", "entity_type": "Shot", "entity_id": 3624, "data": {"code": "Changed 1"}},
              {"request_type": "delete", "entity_type": "Shot", "entity_id": 3624}
            ]
            sg.batch(batch_data)
        Example output::
             [{'code': 'New Shot 1', 'type': 'Shot', 'id': 3723, 'project': {'id': 4, 'name': 'Demo Project', 'type': 'Project'}},
              {'code': 'Changed 1', 'type': 'Shot', 'id': 3624},
              True]
        :param list requests: A list of dict's of the form which have a request_type key and also
            specifies:
            - create: ``entity_type``, data dict of fields to set
            - update: ``entity_type``, ``entity_id``, data dict of fields to set, and optionally ``multi_entity_update_modes``
            - delete: ``entity_type`` and entity_id
        :returns: A list of values for each operation. Create and update requests return a dict of
            the fields updated. Delete requests return ``True`` if the entity was deleted.
        :rtype: list
        """
'''
