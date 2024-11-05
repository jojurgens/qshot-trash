"""
See http://docs.sqlalchemy.org/en/latest/orm/events.html for details about SqlAlchemy events.

Event listener arguments:

The following events are used:

 * ``after_commit`` and ``before_flush`` - installed by ``session.init()``
 * ``before_insert`` and ``before_update`` - installed at the end of this module.
 * ``set`` - installed at the end of ``model``

 ``before_flush`` is curently not in use.

 Additionally, ``ChildrenAttributeExtension`` is added by ``qshot.sql.helpers.setup_one_to_many()``,
 and ``AttributeExtension_ManyToMany`` is SUPPOSED to be added by  by ``qshot.sql.helpers.setup_many_to_many``.

.. note::

   * TODO: Only save project_id
   * TODO: Save project_id for tasks
   * TODO: New/old value: str value not in quotes
   * TODO: Screw old/new value fields - we need datatypes
   * TODO: Use pickle for meta (faster than eval, less searchable)


# Edit 2015-01-12: Now we have almost 4 million records.
# Edit 2016-11-30: 8 million
# Edit 2016-11-30: 8 million
# Edit 2020-12-05: All time total 113 million, though deleted most so real number
                   at the moment is 37 million
# Edit 2023-09-13: All time total 155, current number 36 million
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
	return username and (
		username.lower().startswith('qshot')
		or username.lower().startswith('qclean')
	)

def before_update(mapper, # type: sqlalchemy.orm.mapper
				  connection,  # type: sqlalchemy.engine.base.Connection
				  target # type: DeclarativeBase | Base | EntityBase
				  ):
	"""
	Receive an object instance before an UPDATE statement is emitted
	corresponding to that instance.

	.. warning::

	   We may want to use ``before_flush`` instead of this event, read the SqlAlchemy docs

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.MapperEvents.before_update
	"""
	# object_session(instance).is_modified(instance, include_collections=False)

	if target.__tablename__=='Task':
		if _logalot: log.nag('Call Task._set_usernames', classname='events')
		target._set_usernames('before_update')

	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		if _logalot: log.nag('Call Task._set_usernames', classname='events')
		set_count_notes(target)

	if _COUNT_NOTES:
		if hasattr(target, '__BEFORE_UPDATE__'):
			#for func, args in target.__BEFORE_UPDATE__:
			if _logalot: log.nag('__BEFORE_UPDATE__', classname='events')
			func, args = target.__BEFORE_UPDATE__
			func(*args)
			del(target.__BEFORE_UPDATE__)

	if not os.getenv('DONT_SET_USER'):
		username, user = get_user()
		if not _is_admin(username):
			##if _logalot: log.nag2('Set target.updated_at', classname='events')
			#if hasattr(target, 'created_by_str'):
			target.updated_at = dt.datetime.now()
			target.updated_by_str = username

def before_insert(mapper,
				  connection,
				  target # type: # type: DeclarativeBase | Base | EntityBase
				  ):
	"""
	Receive an object instance before an INSERT statement is emitted
	corresponding to that instance.

	``before_insert`` is called when committing a newly created record is
	called, but *before* the database commit happens. The id on the target will
	not have been set yet. All validators have already been called.

	If ``code`` is not set on the target, ``RequiredFieldMissing`` is raised.

	If ``project_id`` is not set on the target, and a project is required,
	``RequiredFieldMissing`` is raised.

	If all checks pass - and ``NO_EVENTS2`` is ``False`` - an ``EventLog``
	entry is created.


	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.MapperEvents.before_insert
	"""
	if isinstance(target, EventLog):
		# Don't save events for EventLog
		return
	if not isinstance(target, qshot.sql.base.Base):
		qshot.RAISE_HELL('what up')
		return
	"""
	# this is added by AttributeExtension_ManyToMany.make_event, so dead at the moment
	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		if _logalot: log.nag('set_count_notes', classname='events')
		set_count_notes(target)
	"""
	columnnames = target.__table__.columns # type: ignore # reportGeneralTypeIssues

	# If ``code`` is not set on the target, ``RequiredFieldMissing`` is raised
	if 'code' in columnnames and not target.code:
		# make config option?: and getattr(conf, '_require_code', True)
		raise RequiredFieldMissing("%s: 'code' not set" % target)

	if target.__tablename__=='Task':
		if _logalot: log.nag('_set_usernames', classname='events')
		target._set_usernames('before_insert')  # type: ignore # reportGeneralTypeIssues

		if target.status is None:  # type: ignore # reportGeneralTypeIssues
			if _RAISE_HELL:
				qshot.RAISE_HELL("target.status = ''")
			target.status = ''  # type: ignore # reportGeneralTypeIssues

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


def set_(target, # type: # type: DeclarativeBase | Base | EntityBase
         new_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
         old_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
         initiator # type: sqlalchemy.orm.attributes.Event | sqlalchemy.orm.attributes.AttributeEvent
         ):

	"""
    Receive a scalar set event. This is called immediately when any attribute
	is set on a record, but after any validators have been called.

    Args:
        target (table object): The object instance receiving the event.
        new_value (mixed): The value being set.
        old_value (mixed): The previous value being replaced.
        initiator (object): An instance of :class:`sqlalchemy.orm.attributes.Event`.
            In the current implementation, we only use ``initiator.key``, which
            represents the column name.

    Returns: The given value, or a new effective value.

    ----------------------------------------------------------------------------

    shot = Shot('test')
    shot.add_to_session()
    shot.commit()

    # In the above example, the following values will be passed to ``set``
    * **target** = ``Shot(code='None', id=None``
    * **new_value** = *'test'*
    * **old_value** = ``None``
    * **initiator** - ``initiator.key`` = *'code'*

    https://docs.sqlalchemy.org/en/20/orm/events.html#sqlalchemy.orm.AttributeEvents.set
    """
	if 0:
		# Amazing Note/Task linking mess. This is being completely replaced, but we
		# won't touch any old code until funky note refactor October Revolution of 2024 is done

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
	"""
	Execute after a commit has occurred. Note that this may not be per-flush
	if a longer running transaction is ongoing.

	For newly created records, we modify the existing EventLog entry's text
	so that we get the correct record id and code - this won't be set properly
	until the new record has been committed. We then commit the EventLog entries.

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.SessionEvents.after_commit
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

	for event in pending_events['create']:
		if event.ENTITY.code:
			""" # deprecated description, but keeping for reference until we refactor this
			event.description = event.description.replace('ENTITY_NAME', event.ENTITY.code)
			"""
		_set_ids_names(event, event.ENTITY)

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
	"""."""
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
		new_value = entity.validate_value('', new_value)  # type: ignore # reportGeneralTypeIssues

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
	    entity_id = entity.id,  # type: ignore # reportGeneralTypeIssues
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
	"""
	.. warning::

	   :class:`.AttributeExtension` is deprecated.   Please
	   refer to :func:`.event.listen` as well as
	   :class:`.AttributeEvents`.

	Created by ``qshot.sql.helpers.setup_one_to_many``.
	"""
	active_history = True

	def append(self, state, child, initiator):
		raise Exception('nah')

	def remove(self, state, child, initiator):
		raise Exception('nah')

	def set(self, state, child, oldchild, initiator):
		if _logalot: log.nag('', classname='events')
		return self.make_event('set', state, child, oldchild, initiator)

	def make_event(self, what, state, child, oldchild, initiator):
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
	"""
	.. warning::

	   :class:`.AttributeExtension` is deprecated.   Please
	   refer to :func:`.event.listen` as well as
	   :class:`.AttributeEvents`.

	Created by ``qshot.sql.helpers.setup_one_to_many``.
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
		if NO_EVENTS2:
			return child
		parent = state.obj()
		username, user = get_user()
		key = initiator.key
		back_populates = initiator.parent_token.back_populates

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

def set_count_notes(target):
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
