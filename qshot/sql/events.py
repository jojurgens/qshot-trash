"""
Module handling SQLAlchemy events for logging and tracking database changes.

Installs event listeners for various SQLAlchemy ORM events, such as
``before_insert``, ``before_update``, and ``after_commit``. The events trigger
operations such as data validation, logging, and project ID tracking.

See events.md for much more detail

# Edit 2015-01-12: Now we have almost 4 million records.
# Edit 2016-11-30: 8 million
# Edit 2020-12-05: All time total 113 million, though deleted most so real number
                   at the moment is 37 million
# Edit 2023-09-13: All time total 155, current number 36 million
# Edit 2024-09-19: All time total 160 million, current number 4 million rows
"""
# pyright: reportGeneralTypeIssues=false

from __future__ import print_function, absolute_import

from qshot.qsix import unicode, basestring


# 2018-02, Qshot 3 beta 31: Removed a lot of old trash.

import os
import datetime as dt
import sqlalchemy, sqlalchemy.orm, sqlalchemy.orm.base, sqlalchemy.util.langhelpers

import qshot
from . import _sqlalchemy_imports as sq
from .base import RequiredFieldMissing
from .events_record import EventLog

if qshot.TYPE_CHECKING:
	from datetime import datetime, date # type: ignore
	import sqlalchemy.event, sqlalchemy.orm.attributes, sqlalchemy.orm.session, sqlalchemy.orm.unitofwork
	from qshot.sql.base import DeclarativeBase, Base, EntityBase

if qshot.database_config().sqlite:
	NO_EVENTS2 = True #not qshot.database_config().sqlite_events
else:
	NO_EVENTS2 = False

_COUNT_NOTES = False
_RAISE_HELL = True
_FUCKING_USERNAME_HACKSHIT = ''
_INSTALLED_EVENTS = False
EVENTLOG_LOGGING = False
_logalot = EVENTLOG_LOGGING or False

if EVENTLOG_LOGGING:
	from qshot import loggers
	log = loggers.getLogger('qshot.api.sql.events')
else:
	from qshot import loggers
	log = loggers.FakeLogger()
from . import SQA_1_4, SQA_2, SQA_X

def get_user():
	if _FUCKING_USERNAME_HACKSHIT:
		return _FUCKING_USERNAME_HACKSHIT, None
	username = user = qshot.LoggedInUser.name
	return username, user

def get_user2():
	if _FUCKING_USERNAME_HACKSHIT:
		return _FUCKING_USERNAME_HACKSHIT, None
	if os.getenv('USER')=='root' or qshot.REST:
		# hack, fix soon, promise
		username = 'qapi'
	else:
		username = qshot.LoggedInUser.name
	return username

def _is_admin(username):
	""" Checks whether the provided username belongs to an admin (name starts with 'qshot' or 'qclean').
	"""
	return username and (
		username.lower().startswith('qshot')
		or username.lower().startswith('qclean')
	)

def before_update(
	    mapper, # type: sqlalchemy.orm.mapper
				  connection,  # type: sqlalchemy.engine.base.Connection
				  target # type: DeclarativeBase | Base | EntityBase
				  ):
	""" Event listener for the 'before_update' SQLAlchemy event.

	* **Task-specific logic**:
	  If the target is a `Task`, calls `_set_usernames` to ensure the usernames
	  are properly set before the update.

	* **User and Timestamp Management**:
	  Sets the current user and updates the `updated_at` and `updated_by_str` fields on the target.
	"""
	# boo
	""" **Why `before_flush` instead of `before_update`?**:
	- `before_update` fires *before* the actual SQL `UPDATE` statement
	  is generated and executed.
	- In contrast, `before_flush` fires *before* the entire session is flushed,
	  including all insert,  update, and delete operations.
	- **When to use `before_flush`**:
		- `before_flush` might be more appropriate if you want to
		  catch changes across multiple operations in the session
		  (not just individual updates) or ensure all pending changes are
		  captured in a batch before committing them.
		- It's particularly useful when you want to validate or modify
		  the state of objects across many updates within the same
		  flush cycle, rather than acting on a single object.

	**When `before_update` is preferable**:
		- `before_update` is typically better for single-object updates
		   where you only care about capturing modifications to a specific
		   object before its `UPDATE` statement is executed.

	**Conclusion** - We clearly need to refactor this shit and use `before_flush`
	"""
	# object_session(instance).is_modified(instance, include_collections=False)

	if target.__tablename__=='Task':
		# Calls `Task._set_usernames` to ensure the usernames  are properly set before the update.
		if _logalot: log.nag('Call Task._set_usernames', classname='events')
		if qshot._NAVIGATION_HELPER:
			model.Task._set_usernames
		target._set_usernames('before_update') # type: ignore

	# ----------------------------------------------------------------------------------
	# Time to deprecate some dead funtionality:
	# This is added by AttributeExtension_ManyToMany.make_event, so probably dead since the Gulf war
	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		if _logalot: log.nag('Call Task._set_usernames', classname='events')
		set_count_notes(target)

	if _COUNT_NOTES:
	# _COUNT_NOTES has been False since 2017, and code is unchanged since 2014!
		if hasattr(target, '__BEFORE_UPDATE__'):
			#for func, args in target.__BEFORE_UPDATE__:
			if _logalot: log.nag('__BEFORE_UPDATE__', classname='events')
			func, args = target.__BEFORE_UPDATE__
			func(*args)
			del(target.__BEFORE_UPDATE__)

	if not os.getenv('DONT_SET_USER'):
		# Update user and timestamp fields
		username, user = get_user()
		if not _is_admin(username):
			##if _logalot: log.nag2('Set target.updated_at', classname='events')
			#if hasattr(target, 'created_by_str'):
			target.updated_at = dt.datetime.now()
			target.updated_by_str = username

def before_insert(
	    mapper,  # type: sqlalchemy.orm.mapper
	    connection,  # type: sqlalchemy.engine.base.Connection
	    target  # type: DeclarativeBase | Base | EntityBase
				  ):
	"""Receive an object instance before an INSERT statement is emitted.

	* Ensures `code` and `project_id` are set where required
	* If the target is a `Task` object:
          * `_set_usernames` is called to set the usernames.
          * If `status` is not defined, it raises an exception or defaults to an empty string.

	Creates an `EventLog` record for the insert event.
	"""
	# Don't save events for EventLog itself
	if isinstance(target, EventLog):
		# Don't save events for EventLog
		return

	# Check that the target is a valid instance of qshot.sql.base.Base
	if not isinstance(target, qshot.sql.base.Base):
		qshot.RAISE_HELL('what up')
		return
	"""
	# this is added by AttributeExtension_ManyToMany.make_event, so has been dead for years
	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		if _logalot: log.nag('set_count_notes', classname='events')
		set_count_notes(target)
	"""
	columnnames = target.__table__.columns

	if 'code' in columnnames and not target.code:
		# make config option?: and getattr(conf, '_require_code', True)
		raise RequiredFieldMissing("%s: 'code' not set" % target)

	if target.__tablename__=='Task':
		if _logalot: log.nag('_set_usernames', classname='events')
		target._set_usernames('before_insert')

		if target.status is None:
			if _RAISE_HELL:
				qshot.RAISE_HELL("target.status = ''")
			target.status = ''

	if hasattr(target, 'created_at') and not target.created_at:
		# __init__ won't be called if class inherits DeclarativeBase
		#  BEFORE Base/EntityBase.
		qshot.RAISE_HELL(
		    '`created_at` not set. Most likely, `__init__` has'
		    ' not been called on %s. Please check class inheritance order'
			% str(target.__class__).split("'")[1]
		)

	if not NO_EVENTS2:
		eventlog_entry(
			entity = target,
			attribute_name = None,
			event_type = 'create',
			old_value = None,
			new_value = None
		)


def set_(
	    target, # type: # type: DeclarativeBase | Base | EntityBase
         new_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
         old_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
         initiator # type: sqlalchemy.orm.attributes.Event | sqlalchemy.orm.attributes.AttributeEvent
         ):

	""" Creates an EventLog entry for the attribute change.
	Called immediately when any attribute is set on a record, but after any validators have been called.
	"""
	# DEAD CODE:
    """
		# Notes are linked to tasks by Note._validate_step(); while count notes is
		# done by a maintenance script. This is all waiting for an agressive
		# refactor, but keeping this here as a reminder
		if (qshot.config.debug2.AUTO_LINK_NOTE_TASKS=='event'
			and target.__tablename__ == 'Note'
			and target.linked_entity_type != 'Sequence'
			and key == 'step'
			):
			# Current default is validator
			qshot.RAISE_HELL("AUTO_LINK_NOTE_TASKS == 'event'")
			import qshot.sql._maintenance.set_note_tasks as set_note_tasks
			set_note_tasks.oh_my_god_what_a_mess(target, new_value)

		if _COUNT_NOTES:
			# Do this regardless of whether NO_EVENTS2 is True
			# Todo: Check if this actually has any effect when events are off
			if target.__tablename__ == 'Note'\
			   and key in ('closed','type'):
				qshot.RAISE_HELL("Count notes")
				for t in target.tasks:   # type: ignore # reportGeneralTypeIssues
					if _logalot: log.nag('_COUNT_NOTES - target.__BEFORE_UPDATE__', classname='events')
					target.__BEFORE_UPDATE__ = (set_count_notes, [t])  # type: ignore # reportGeneralTypeIssues

	# --------------------------------------------------------------------------
	# Get out'a here if event logging is disabled
	if NO_EVENTS2:
		if _logalot: log.nag2('No set_ events', classname='events')
		return new_value

	key = initiator.key
	if old_value is sqlalchemy.orm.base.NO_VALUE:
		old_value = None
	elif old_value.__class__.__name__== 'symbol': # huh?
		qshot.RAISE_HELL('Old value is <symbol>')
		old_value = None

	# Don't store events for auditing attributes
	if old_value is None and key in (
		'created_by', 'created_at', 'created_by_str', 'id', 'retired'
		):
		# Most of the time, these attributes are defined on EntityBase and already
		# have no_events=True, so we never make it here. But it may be missing from
		# tables that only inherit from DeclarativeBase or Base
		return new_value
	elif key in ('updated_by', 'updated_by_str', 'updated_at'): # Never eany events on these columns
		return new_value

	if new_value is None and target.__tablename__=='Task' and key in ('usernames', 'status'):
		qshot.RAISE_HELL('bah')
		new_value = ''
	# --------------------------------------------------------------------------
	columns = sq.orm.class_mapper(target.__class__).get_property(key).columns
	if columns[0].type.__class__.__name__ == 'PickleType':
		# Dont save event entries for pickletype.
		# TODO: Do save, but maybe not the value?
		log.nag2('Dont save events for PickleType')
		return new_value

	if old_value in (None, '') and new_value in (None, ''):
		return new_value

	if (
		len(columns) == 1
		and old_value is None
		and columns[0].default is not None
		and columns[0].default.arg==new_value
		):
		print(
			"Don't save events when setting default values:"
			" {table}.{attr} = {old_value} > {new_value}".format(
				table = columns[0].table.name,
				attr = columns[0].name,
				old_value = "'%s'" if isinstance(old_value, basestring) else old_value,
				new_value = "'%s'" if isinstance(new_value, basestring) else new_value
			)
		)
		return new_value

	if isinstance(old_value, str) and not qshot._PY3:
		# ahem - is this something we want?
		# This has been here for 9 years, but doesn't work with Python 3
		old_value = unicode(old_value, 'latin1')

	if isinstance(new_value, str) and not qshot._PY3:
		# I really have no idea...
		new_value = unicode(new_value, 'latin1')

	if old_value == new_value:
		# Apr 29, 2014 - todo: set obj.changed
		# todo 2016-12: possible mismatches with datetime may register a new event even if the value hasn't changed
		if _logalot: log.nag2("Value hasn't changed")
		return new_value

	# Create EventLog entries and add them to session.
	# They will *not* be committed at this point.
	log.debug('Create Event: %s = %s > %s' % (key, old_value, new_value))
	eventlog_entry(
		entity = target,
		attribute_name = key,
		event_type = 'update',
		old_value = old_value,
		new_value = new_value
	)
	return new_value

def after_commit(session):
	# type: (sqlalchemy.orm.session.Session) -> None
	""" Executes after a commit has occurred.

	For newly created records, we modify the existing EventLog entry's text
	so that we get the correct record id and code - this won't be set properly
	until the new record has been committed. We then commit the EventLog entries.
	"""
	if NO_EVENTS2:
		if _logalot: log.nag2('NO_EVENTS2', classname='events')
		return # you sure?

	def _set_ids_names(event, entity):
		event.entity_id   = entity.id
		event.entity_name = entity.code[:127]
		if hasattr(entity, 'projectname'):
			event.projectname = entity.projectname
		if hasattr(entity, 'project_id'):
			event.project_id = entity.project_id

	pending_events = {}
	# ``Session.new``: The set of all instances marked as 'new' within this ``Session``.
	new_instances = [e for e in EventLog.session.new]
	#_dirty = EventLog.session.dirty

	got_events = False # deprecate this
	for event_type in ('create', 'update', 'set_one2many',
	                   'append_many2many', 'remove_many2many'):
		[e.event_type for e in new_instances if e.event_type==event_type
		]
		pending_events[event_type] = [
			e for e in new_instances if e.event_type==event_type
		]
		if pending_events[event_type]:
			got_events = True # deprecate this

	assert any([e!=[] for e in pending_events.values()]) == got_events  # deprecate this
	if not any([e!=[] for e in pending_events.values()]):
		if _logalot: log.nag2('No pending events', classname='events')
		return

	# Process 'create' events
	for event in pending_events['create']:
		if event.ENTITY.code:
			""" # deprecated description, but keeping for reference until we refactor this
			event.description = event.description.replace('ENTITY_NAME', event.ENTITY.code)
			"""
		_set_ids_names(event, event.ENTITY)

	# Process 'update' events
	for event in pending_events['update']:
		if not event.entity_id:
			if event.ENTITY:
				_set_ids_names(event, event.ENTITY)

	for event in pending_events['set_one2many']:
		if 'unlinked' in event.description:
			""" # deprecated description, but keeping for reference until we refactor this
			# 2014-03-30 changed events on remove o2m
			event.description = event.description \
				% {'parent': event.PARENT_ENTITY, 'child': event.OLD_CHILD}
			# print event.description # Apr 29, 2014
			"""
			if not event.ENTITY:
				# Apr 29, 2014:
				# Extra trouble with shot.scene = None - but only on Shot side
				# print 'old child is entity (%s)' % event.OLD_CHILD
				event.ENTITY = event.OLD_CHILD
		"""
		else:
			event.description = event.description \
				% {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		"""
		_set_ids_names(event, event.ENTITY)

	for event in pending_events['append_many2many']:
		"""
		event.description = event.description \
		    % {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		"""
		_set_ids_names(event, event.ENTITY)

	for event in pending_events['remove_many2many']:
		"""
		event.description = event.description \
		    % {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		"""
		# remove_many2many event fail. Fixed but not tested (event.CHILD_ENTITY)
		# 2.6.3 _set_ids_names(event, event.ENTITY)
		_set_ids_names(event, event.CHILD_ENTITY) # breakpoint 2016-08
	EventLog.commit()


# Write project data to a cache file. Disabled, because writing it locally makes no sense. Will revisit this
	# Finally, run some script if we want to write cache
	# This has only been implemented for projects
	if not qshot.database_config().test_db and not qshot._MAC:
		write_cache(pending_events['create'] + pending_events['update'])

def write_cache(events):
	"""Fucking ugly hack that updates the studio project cache file in a separate process."""
	for event in events:
		if event.entity_type=='Project':
			from qshot.sql.model import Project
			if event.attribute_name in Project._cache_columns:
				cmd = 'python %s/scripts/write_qshot_projects.py' % qshot.PACKAGE_ROOT
				import subprocess
				print(cmd)
				subprocess.Popen(cmd)
				return True


def eventlog_entry(entity, # type: DeclarativeBase | Base | EntityBase
                   attribute_name, # type str
                   event_type, # type: str
                   old_value, # type str | bool | int | float | datetime | date # or any other type supported by SqlAlchemy
                   new_value, # type str | bool | int | float | datetime | date # or any other type supported by SqlAlchemy
                   ):
	"""
	try:
		msg = unicode(
			'eventlog_entry {event_type}: {entity}.{attribute_name}: {old_value_str} > {new_value_str}'
			.format(
				old_value_str = "'%s'" % old_value if isinstance(old_value, basestring) else old_value,
				new_value_str = "'%s'" % new_value if isinstance(new_value, basestring) else new_value,
				**locals()
			)
		)
		print(msg)
	except:
		print('eventlog_entry: {event_type} {entity[entity_type]}.{attribute_name}'.format(**locals()))
	"""
	# todo: only save latest edit when doing multiple on one attr
	if new_value in (None, '') and old_value in (None, '') and event_type != 'create':
		qshot.RAISE_HELL('How did we make it here?')
		return

	entity_type = entity.__tablename__
	if entity_type=='CustomColumn' and isinstance(new_value, (list,tuple)):
		# HACK
		# CustomColumn.validate_value() is called AFTER slq.events.set_(),
		# so the value may still be a list at the time that this event is created.
		# This has never been an issue before - deal with it later
		new_value = entity.validate_value('', new_value)

	if os.getenv('DONT_SET_USER'):
		user = username = ''
	else:
		username = get_user2()

	#old_value = getattr(entity, attribute_name)
	if isinstance(old_value, str) and not qshot._PY3:
		old_value = unicode(old_value, 'latin1')

	args = dict(
	    created_at = dt.datetime.now(),
	    user = username,
	    event_type = event_type,
	    entity_type = entity_type,
	    entity_name = entity.code[:127] if entity.code else '',
	    entity_id = entity.id,
	    projectname = getattr(entity, 'projectname', None),
	    project_id = getattr(entity, 'project_id', None),
	    attribute_name = attribute_name,
	    old_value = old_value,
	    new_value = new_value
	)

	event = EventLog(**args)

	# For records that are being inserted, we won't be able to add its id to the
	# corresponding records until the record has been committed. Store the actual entity
	# this event refers to on the EventLog instance, so that after_commit() can add the
	# id when needed
	# committed ()
	event.ENTITY = entity
	event.add_to_session()

	return event

# ------------------------------------------------------------------------------
# #FixMe: This has been dead for a long time, and neds to be refactored for SqlAclhemy 1.4 anyway
# http://stackoverflow.com/questions/2296502/updating-a-de-normalized-attribute-automatically-with-an-attributeextension
if SQA_X:
	AttributeExtension = object
else:
	from sqlalchemy.orm import AttributeExtension

class ChildrenAttributeExtension(AttributeExtension):
	# last changed 2016.12
	"""Deprecated like FUCK.

	This class extended the now-deprecated AttributeExtension to manage and
	log changes in one-to-many relationships. It specifically handled the
	addition, removal, or setting of child objects in a parent-child
	relationship.
	"""
	# last changed 2014.12
	active_history = True

	def append(self, state, child, initiator):
		raise Exception('nah')

	def remove(self, state, child, initiator):
		raise Exception('nah')

	def set(self, state, child, oldchild, initiator):
		if _logalot: log.nag('', classname='events')
		return self.make_event('set', state, child, oldchild, initiator)

	def make_event(self, what, state, child, oldchild, initiator):
		"""
		The `make_event` method in this class was responsible for creating
		`EventLog` records whenever a child entity in a one-to-many relationship
		was appended, removed, or replaced. The method captured detailed data
		about the parent-child relationship change and stored it in the
		`EventLog`.

		#### Data Logged in `EventLog`:

		1.  **Event Type**:

			-   Logged as `'set_one2many'` when a new child was set in place of an old child.
			-   Logged as `'append_one2many'` when a child was added to the parent.
			-   Logged as `'remove_one2many'` when a child was removed from the parent.
		2.  **Parent Entity Details**:
			-   **`parent`**: The parent object whose relationship to the child was being modified.
			-   **`parent.__tablename__`**: The name of the table representing the parent entity.
			-   **`back_populates`**: The reverse attribute on the child entity that referred back to the parent.
		3.  **Child Entity Details**:
			-   **`child`**: The new child object being appended, set, or removed.
			-   **`oldchild`**: The previous child object being replaced (if applicable).
			-   **`child.__tablename__`**: The table name of the child entity being added or removed.
		4.  **User Information**:
			-   **`user`**: The username of the user responsible for the change.
			-   **`get_user()`**: This function was used to retrieve the current user.
			      If a global override (`_FUCKING_USERNAME_HACKSHIT`) was set, it returned that;
			      otherwise, it fetched the currently logged-in user from `qshot.LoggedInUser`.
		5.  **Description** (Partial):
			- Ignore. Even more deprecated than the rest of this piss
		6.  **Custom Fields in `EventLog`**:
			-   **`created_at`**: Timestamp of when the event was created.
			-   **`user`**: Username responsible for the action.
			-   **`entity_type`**: The type of the entity being modified (e.g., the parent entity).
			-   **`entity_id`**: The ID of the parent entity (if available at this stage).
			-   **`entity_name`**: A shortened name of the entity (usually the `code` field if available).
			-   **`attribute_name`**: The name of the relationship being modified.
			-   **`old_value`**: The old child entity, when replacing one child with another.
			-   **`new_value`**: The new child entity, when appending or setting a child.
			-   **`PARENT_ENTITY`**: The parent entity object itself.
			-   **`CHILD_ENTITY`**: The child entity object itself (both old and new).

		The events logged here were used to track relationship changes between a
		parent and its children and ensure that any modifications in these
		relationships were logged with specific details about both the parent
		and child.
		"""
		if _logalot: log.nag('', classname='events')
		hello = []
		if NO_EVENTS2:
			return child

		if child == oldchild:
			# nothing changed, so no event
			return child

		parent = state.obj()
		key = initiator.key
		back_populates = initiator.parent_token.back_populates

		username, user = get_user()

		"""
		# @2023-04-10 deprecating description
		if child is None:
			description1 = (u"%(username)s unlinked %(parent)s.%(key)s "
			                "from %%(child)s.%(back_populates)s") % locals() #  - old child: %(oldchild)s
			description2 = (u"%(username)s unlinked %%(child)s.%(back_populates)s "
			                "from %%(parent)s.%(key)s") % locals() #  - old child: %(oldchild)s
			hello.append(1)
		else:
			description1 = (u"%(username)s linked %%(parent)s.%(key)s "
			                "to %%(child)s.%(back_populates)s") % locals() #  - old child: %(oldchild)s
			description2 = (u"%(username)s linked %%(child)s.%(back_populates)s "
			                "to %%(parent)s.%(key)s") % locals() #  - old child: %(oldchild)s
			hello.append(2)
		"""


		args1 = dict(
		    created_at = dt.datetime.now(),
		    #created_by = 'qshot %s %s' % (qshot.__version__, qshot.__qscripts_version__),
		    user = user,
		    event_type = what+'_one2many',
		    entity_type = parent.__tablename__,
		    #entity_name = parent.code[:127],
		    #entity_id = parent.id,
		    #projectname = getattr(parent, 'projectname', None),
		    attribute_name = back_populates,
		    #old_value = 'old_value',
		    #new_value = str(child),
		    #meta = unicode(meta)
		)

		args2 = args1.copy()
		if not child:
			if oldchild:
				tablename = oldchild.__tablename__
			else:
				# this is turning into more trouble than it's worth, man
				tablename = 'WHATEVER'
# Apr 29, 2014
##			if 'Scene' in str(oldchild):
##				hello.append(3)
##			else:
##				#child = oldchild
##				# 3014-03-30 changed events on remove o2m
##				# why in heaven's name would i do this? Ned to test; just solve
##				# that scene issue now. Maybe juste because of getting tablename?
##				print 'fluffy bunny event'
##				hello.append(4)
		else:
			tablename = child.__tablename__
			hello.append(5)

		args2.update({
		    #'ENTITY': child, # Apr 29, 2014
		    #'entity_id': child.id,# Apr 29, 2014
		    'entity_type': tablename,
		    #'entity_name': child.code[:127],# Apr 29, 2014
		    #'projectname': getattr(child, 'projectname', None),# Apr 29, 2014
		    'attribute_name': key
		})

		event1 =  EventLog(**args1)
		event2 =  EventLog(**args2)

		event1.ENTITY = parent
		event1.PARENT_ENTITY = parent
		event1.CHILD_ENTITY = child
		event1.OLD_CHILD = oldchild
		event1.HELLO = hello

		event2.ENTITY = child
		event2.PARENT_ENTITY = parent
		event2.CHILD_ENTITY = child
		event2.OLD_CHILD = oldchild
		event2.HELLO = hello

		# Apr 29, 2014
		"""
		event1.ENTITY = parent
		event1.PARENT_ENTITY = parent
		event1.EVENT = 1
		event1.HELLO = hello

		event2.PARENT_ENTITY = parent
		event2.EVENT = 2
		event2.HELLO = hello


		if child:
			event1.ENTITY = child
			event1.CHILD_ENTITY = child
			event2.CHILD_ENTITY = child
			hello.append(6)
		else:
			# removal has been done
			event2.ENTITY = oldchild
			event1.CHILD_ENTITY = oldchild
			event2.CHILD_ENTITY = oldchild
			hello.append(7)
		"""

		event1.add_to_session()
		event2.add_to_session()

		return child


class AttributeExtension_ManyToMany(AttributeExtension):
	""" DEPRECATED LIKE FUCK

	This class extended AttributeExtension to manage events related to
	many-to-many relationships between entities. It handled cases where an
	entity had multiple relationships with another entity type, such as
	linking tasks to multiple notes or other entities.

    """
	active_history = False

	def append(self, state, child, initiator):
		if _logalot: log.nag('', classname='events')
		return self.make_event('append', state, child, None, initiator)

	def set(self, state, child, oldchild, initiator):
		if _logalot: log.nag('', classname='events')
		return self.make_event('set', state, child, oldchild, initiator)

	def remove(self, state, child, initiator):
		if _logalot: log.nag('', classname='events')
		parent = state.obj()
		return self.make_event('remove', state, child, None, initiator)

	def make_event(self, what, state, child, oldchild, initiator):
		"""
		The `make_event` method in this class was used to create `EventLog`
		entries whenever an entity was appended, removed, or set in a
		many-to-many relationship. This was particularly important for logging
		changes between entities like `Task` and `Note`, which could have
		many-to-many relationships with other entities.

		#### Data Logged in `EventLog`:

		1.  **Event Type**:
			-   Logged as `'append_many2many'` when an entity was added to a many-to-many collection.
			-   Logged as `'remove_many2many'` when an entity was removed from the collection.
			-   Logged as `'set_many2many'` when an existing entity was replaced in the relationship.
		2.  **Parent and Child Entity Details**:
			-   **`parent`**: The parent entity whose many-to-many relationship was being modified (e.g., a `Task`).
			-   **`child`**: The entity being added or removed from the many-to-many collection (e.g., a `Note`).
			-   **`oldchild`**: The old entity being replaced (if applicable).
			-   **`parent.__tablename__`**: The table name of the parent entity.
			-   **`child.__tablename__`**: The table name of the child entity.
		3.  **User Information**:
			-   **`user`**: The username of the user responsible for the change.
			-   **`get_user()`**: As with the one-to-many case, this function retrieved the current user.
		4.  **Description**:
			-   Ignore. Really realy deprecated as FUCK
		5.  **Custom Fields in `EventLog`**:
			-   **`created_at`**: Timestamp of when the event was created.
			-   **`user`**: Username responsible for the action.
			-   **`entity_type`**: The type of the entity being modified (e.g., the parent entity).
			-   **`attribute_name`**: The relationship being modified.
			-   **`PARENT_ENTITY`**: The parent entity object.
			-   **`CHILD_ENTITY`**: The child entity object.

		#### Special Cases for `Task` and `Note`:

		-   **Handling of `Task` and `Note`**:
			-   When a `Task` was the parent entity and a `Note` was the child entity,
			    the `__TASK__CHANGED_NOTES__` flag was set on the `Task`. This was a signal
				indicating that the task’s notes had changed and that subsequent processes
				(like note counting) should be triggered.
			-   If the parent was a `Note`, the specific `key` (relationship attribute)
			    like `'tasks'`, `'shots'`, or `'assets'` was used to trigger additional
				logic. However, this handling was largely incomplete or dead.
			"""
		if NO_EVENTS2:
			return child
		parent = state.obj()
		username, user = get_user()
		key = initiator.key
		back_populates = initiator.parent_token.back_populates

		# Handle Task and Note specific cases for many-to-many relationships
		from . import model as m
		if parent.__tablename__=='Task' \
		   and child.__tablename__=='Note'\
		   and key in ('notes', 'tasks'):
			parent.__TASK__CHANGED_NOTES__ = True
		elif parent.__tablename__=='Note'\
			and key in ('tasks', 'shots', 'assets'):
			key # nothing here yet

# Apr 29, 2014
##		if child.__tablename__=='Note' and key=='notes':
##			child.linked_entity_type = parent.__tablename__
##		if child.__tablename__=='Note' and key=='tasks':
##			child.step = parent.step

##		elif parent.__tablename__=='Task' and child.__tablename__=='Note' \
##		     and key=='tasks':
##			parent.__TASK__CHANGED_NOTES__ = True

##		old_value_parent = [e for e in getattr(parent, back_populates)]
##		old_value_child = [e for e in getattr(child, key)]

##		if what == 'remove':
##			description = [(u"%(username)s unlinked %(parent)s.%(key)s "
##						    "and %(child)s.%(back_populates)s") % locals()]
##		else:
##			description = [(u"%(username)s linked %(parent)s.%(key)s "
##						    "and %(child)s.%(back_populates)s") % locals()]

		""" # deprecated description, but keeping for reference until we refactor this
		if what == 'remove':
			description = (u"%(username)s unlinked %%(parent)s.%(key)s "
						    "and %%(child)s.%(back_populates)s") % locals()
		else:
			description = (u"%(username)s linked %%(parent)s.%(key)s "
						    "and %%(child)s.%(back_populates)s") % locals()
		"""
		args1 = {
			'created_at':     dt.datetime.now(),
			'user':           user,
			'event_type':     what + '_many2many',
			'entity_type':    child.__tablename__,
			'attribute_name': key,
		}
# Apr 29, 2014
##		EventLog.session.EVENTS['update']['e1: '+description[0] % locals()] = (child, event1)
##		prinxt description[0] % description[1]

		args2 = args1.copy()
		args2.update(dict(
			entity_type = parent.__tablename__,
			#entity_id = parent,
			attribute_name = back_populates
		))
		event1 =  EventLog(**args1)
		event1.ENTITY = child
		event1.PARENT_ENTITY = parent
		event1.CHILD_ENTITY = child
		event1.hello = '2r21d'

		event2 = EventLog(**args2)
		event2.ENTITY = parent
		event2.PARENT_ENTITY = parent
		event2.CHILD_ENTITY = child
		event2.hello = 'wde21'

# Apr 29, 2014
##		#event2.ENTITY = parent
##		#EventLog.session.EVENTS['update']['e2: '+description[0] % locals()] = (child, event2)
##		event2.PARENT_ENTITY = parent
##		event2.CHILD_ENTITY = child
##		event2.hello = '2r21d'

		event1.add_to_session()
		event2.add_to_session()
		return child



_APPEND_EVENT = False
def _append(target, value, initiator):
	"""Receive a collection append event.

	This event is not in use, but it's included here as a reminder that we are
	currently using ``ChildrenAttributeExtension`` and ``AttributeExtension``,
	which appearantly are deprecated. I just couldn't get this to work, so leave
	it for a sunny day.

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.AttributeEvents.append

	# last changed 2016.12
	"""
	if _logalot: log.nag('', classname='events')
	target


'''
def before_flush(session):
	# type: (sqlalchemy.orm.session.Session) -> None
	"""Execute before flush process has started.

	:param session: The target :class:`.Session`.
	:param flush_context: Internal :class:`.UOWTransaction` object
	 which handles the details of the flush.
	:param instances: Usually ``None``, this is the collection of
	 objects which can be passed to the :meth:`.Session.flush` method
	 (note this usage is deprecated).

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.SessionEvents.before_flush
	"""
	@sqlalchemy.event.listens_for(session, 'before_flush')
	def _flushed_away(session,  # type: sqlalchemy.orm.session.Session
	                  flush_context, # type: sqlalchemy.orm.unitofwork.UOWTransaction
	                  instances
	                  ):
		session
'''
# Dead and buried and untocuhed since 2018



def set_count_notes(target):
	"""
	This function recalculated the number of notes linked to a task. It
	was triggered after changes to a task’s notes, typically as part of a
	maintenance process that updated the task’s note count.

	-   **Details**:

		-   It called a maintenance script (`task_set_notecount`) to recalculate the number of notes.
		-   After the count was updated, the `__TASK__CHANGED_NOTES__` flag was removed from the task, signaling that the note count was now up-to-date.
	"""
	# mostly unchanged since 2014-16
	log.debug('', classname='events')
	import qshot.sql._maintenance.maintenance as maintenance # avoid circular import
	maintenance.task_set_notecount(tasks=[target], commit=False,
	                               precommit=qshot._NOCOMMIT)
	del(target.__TASK__CHANGED_NOTES__)


def _install_event(session, # type: sqlalchemy.orm.session.Session
				   event_name,  # type: str
				   fn # type: function
				   ):
	"""Define events for object attributes.
	""" Installs event listeners for specific SQLAlchemy ORM events.

	This function installs event listeners such as 'before_flush', 'before_insert',
	'before_update', etc., on the given session. It uses SQLAlchemy's
	event system to track various database changes.

	Args:
		session (sqlalchemy.orm.session.Session): The SQLAlchemy session.
		event_name (str): The name of the event (e.g., 'before_flush').
		fn (function): The function to be called when the event occurs.

	Bla bla bla:

    Listeners have the option to return a possibly modified version
    of the value, when the ``retval=True`` flag is passed
    to :func:`~.event.listen`::

        def validate_phone(target, value, oldvalue, initiator):
            "Strip non-numeric characters from a phone number"
            return re.sub(r'(?![0-9])', '', value)

        # setup listener on UserContact.phone attribute, instructing
        # it to use the return value
        listen(UserContact.phone, 'set', validate_phone, retval=True)

    A validation function like the above can also raise an exception
    such as :exc:`ValueError` to halt the operation.

	http://docs.sqlalchemy.org/en/latest/orm/events.html#attribute-events
	http://docs.sqlalchemy.org/en/latest/orm/events.html#mapper-events
	http://docs.sqlalchemy.org/en/latest/orm/events.html#session-events
	"""
	sqlalchemy.orm.events.AttributeEvents # wing shortcut
	sqlalchemy.orm.events.SessionEvents.before_flush # wing shortcut

	if event_name=='before_flush':
		#before_flush(session)
		pass
	else:
		sqlalchemy.event.listen(session, event_name, fn)


def _install_table_events(TABLES):
	""" Installs event listeners for table-level events.

	This function sets up attribute event listeners for every column of the tables
	in the database, allowing for real-time tracking of changes in ORM-mapped objects.

	Args:
		TABLES (dict): A dictionary of table classes from the ORM mapping.
	for cls in (TABLES.values()):
		columns = cls.__table__._columns
		if hasattr(columns, '_data'):
			# SqlAlchemy 1.3x
			column_names = list(columns._data.keys())
		elif SQA_1_4:
			# SqlAlchemy 1.4x
			column_names = [k for k, col in columns._collection]
		elif SQA_2:
			column_names = [name for name, col, metrics in columns._collection]

		for k in column_names:
			col = getattr(cls, k.replace(' ', '_'))
			if not hasattr(col, 'info') or col.info.get('no_events') is not True:
				_install_event(col, 'set', set_)
				if _APPEND_EVENT:
					_install_event(col, 'append', _append)

import __main__
if not getattr(__main__, 'CREATING_DATABASE', False):
	_install_event(sqlalchemy.orm.mapper, 'before_insert', before_insert)
	_install_event(sqlalchemy.orm.mapper, 'before_update', before_update)
