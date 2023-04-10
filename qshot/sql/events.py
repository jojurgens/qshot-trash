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

Maybe use formatted string for text: less space; allows html formatting.
::

  ``joju changed 'project_id' on Task 'unittest_8504_seq01_s000_light' from None to 8``
  {username} {event_type} on {entity_type} {code} from {old_value} to {new_value}

# Actually, then we don't need description at all
# Nah, less work to search, and readable directly in database.
# Deal with it later when we have a million database records.
# Edit 2015-01-12: Now we have almost 4 million records. Still haven't dealt with it
# Edit 2016-11-30: 8 million
# Edit 2016-11-30: 8 million
# Edit 2020-12-05: All time total 113 million, though deleted most so real number
                   at the moment is 37 million
"""
from __future__ import print_function, absolute_import
from qshot.qsix import unicode


# 2018-02, Qshot 3 beta 31: Removed a lot of old trash.

import os
import datetime as dt
import sqlalchemy, sqlalchemy.orm, sqlalchemy.util.langhelpers
import qshot

from . import _sqlalchemy_imports as sq
from .base import RequiredFieldMissing
from .events_record import EventLog, DISABLE_META_COLUMN

if qshot.TYPE_CHECKING:
	from datetime import datetime, date
	import sqlalchemy.event, sqlalchemy.orm.attributes, sqlalchemy.orm.session, sqlalchemy.orm.unitofwork
	import qshot.sql.base

if qshot.database_config().sqlite:
	NO_EVENTS2 = True #not qshot.database_config().sqlite_events
else:
	NO_EVENTS2 = False

_COUNT_NOTES = False
_RAISE_HELL = True
_FORCE_PROJECT = False
_FUCKING_USERNAME_HACKSHIT = ''
_INSTALLED_EVENTS = False
EVENTLOG_LOGGING = False
CRAZY_LOGGING = EVENTLOG_LOGGING or False

if EVENTLOG_LOGGING:
	from qshot import loggers
	log = loggers.getLogger('qshot.api.sql.events')
else:
	from qshot import loggers
	log = loggers.FakeLogger()
from . import SQA_1_4

def get_user():
	if _FUCKING_USERNAME_HACKSHIT:
		return _FUCKING_USERNAME_HACKSHIT, None
	username = user = qshot.LoggedInUser.shortname
	return username, user

def get_user2():
	if _FUCKING_USERNAME_HACKSHIT:
		return _FUCKING_USERNAME_HACKSHIT, None
	if os.getenv('USER')=='root' or qshot.REST:
		# hack, fix soon, promise
		username = 'qapi'
	else:
		username = qshot.LoggedInUser.shortname
	return username

def _is_admin(username):
	return username and (username.lower().startswith('qshot')
	                     or username.lower().startswith('qclean'))

def before_update(mapper, # type: sqlalchemy.orm.mapper
	              connection,  # type: sqlalchemy.engine.base.Connection
	              target # type: qshot.sql.base.Base
	              ):
	"""
	Receive an object instance before an UPDATE statement is emitted
	corresponding to that instance.

	.. warning::

	   We may want to use ``before_flush`` instead of this event, read the SqlAlchemy docs

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.MapperEvents.before_update
	"""
	# object_session(instance).is_modified(instance, include_collections=False)
	##if hasattr(target, 'created_by_str'):
	##	username, user = get_user()
	##	if not _is_admin(username):
	##		if CRAZY_LOGGING:
	##			log.nag('Set updated_by_str', classname='events')
	##		target.updated_by_str = username

	if target.__tablename__=='Task':
		if CRAZY_LOGGING:
			log.nag('Call Task._set_usernames', classname='events')
		target._set_usernames('before_update')

	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		log.nag('Call Task._set_usernames', classname='events')
		set_count_notes(target)

	if _COUNT_NOTES:
		if hasattr(target, '__BEFORE_UPDATE__'):
			#for func, args in target.__BEFORE_UPDATE__:
			log.nag('__BEFORE_UPDATE__', classname='events')
			func, args = target.__BEFORE_UPDATE__
			func(*args)
			del(target.__BEFORE_UPDATE__)

	##if not _is_admin(username):
	##	if CRAZY_LOGGING:
	##		log.nag2('Set target.updated_at', classname='events')
	##	target.updated_at = dt.datetime.now()

	if not os.getenv('DONT_SET_USER'):
		username, user = get_user()
		if not _is_admin(username):
			##if CRAZY_LOGGING:
			##    log.nag2('Set target.updated_at', classname='events')
			#if hasattr(target, 'created_by_str'):
			target.updated_at = dt.datetime.now()
			target.updated_by_str = username


def before_flush(session # type: sqlalchemy.orm.session.Session
                 ):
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
		pass



def before_insert(mapper,
	              connection,
	              target # type: qshot.sql.base.Base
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
		"""
		if target.project_id==1000\
		   and target.attribute_name=='assets' \
		   and target.ENTITY.__tablename__=='Shot'\
		   and target.PARENT_ENTITY.__tablename__=='Asset':
			# This SERIOUSLY belongs somewhere else, but I couldnt figure it out
			set_puppet_count(target.ENTITY)
        """
		return

	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		log.nag('set_count_notes', classname='events')
		set_count_notes(target)

# Apr 29, 2014
##		d = target.__dict__
##		if isinstance(target.description, list):
##			if len(target.description)==1:
##				target.description = target.description # when where why
##			else:
##				target.description = target.description[0] % target.description[1] # when where why
##			entity = target.ENTITY
##			target.entity_id = entity.id
##			target.entity_name = entity.code[:127]
##			target.project_name = getattr(entity, 'projectname', None)
##
####			target.new_value = ','.join(['%s(id=%i)' % (e.__tablename__, e.id) \
####			                             for e in target.new_value])
####			target.old_value = ','.join(['%s(id=%i)' % (e.__tablename__, e.id) \
####			                             for e in target.old_value])
##
##		return

	columnnames = target.__table__.columns # type: ignore # reportGeneralTypeIssues

	# If ``code`` is not set on the target, ``RequiredFieldMissing`` is raised.
	if 'code' in columnnames and not target.code:
		# make config option?: and getattr(conf, '_require_code', True)
		raise RequiredFieldMissing("%s: 'code' not set" % target)
	if not isinstance(target, qshot.sql.base.EntityBase):
		return

	# If ``project_id`` is not set on the target, and a project is required,
	# ``RequiredFieldMissing`` is raised.
# 2016-12-20:
##	if 'project_id' in columnnames and not target.__tablename__=='Project'\
##	   and not target.project \
##	   and target._force_project and _FORCE_PROJECT:
##		raise RequiredFieldMissing("%s: 'project' not set" % target)

	if target._force_project and _FORCE_PROJECT and not target.project: # type: ignore # reportGeneralTypeIssues
		# Deprecate... _FORCE_PROJECT has been False since 2017
		raise RequiredFieldMissing("%s: 'project' not set" % target)


	if target.__tablename__=='Task':
		log.nag('_set_usernames', classname='events')
		target._set_usernames('before_insert')  # type: ignore # reportGeneralTypeIssues
##		# todo: need this on all not_null columns
##		if target.usernames is None:
##			target.usernames = ''
##			target._usernames_debug = 'before_insert 1'
##		elif target.users==[] and target.usernames != '': # test 938328
##			##if _RAISE_HELL:
##			##	qshot.RAISE_HELL("target.usernames = ''")
##			target.usernames = ''
##			target._usernames_debug = 'before_insert 2'
##		elif target.users:
##			target.usernames = ','.join([x.shortname for x in target.users])
##			target._usernames_debug = 'before_insert 3'

##		if target.usernames is None:
##			##if _RAISE_HELL:
##			##	qshot.RAISE_HELL("target.usernames = ''")
##			target.usernames = ''
		if target.status is None:  # type: ignore # reportGeneralTypeIssues
			##if _RAISE_HELL:
			##    qshot.RAISE_HELL("target.status = ''")
			target.status = ''  # type: ignore # reportGeneralTypeIssues

	if not target.created_at:
		# __init__ won't be called if class inherits DeclarativeBase
		#  BEFORE Base/EntityBase.
		qshot.RAISE_HELL(('`created_at` not set. Most likely, `__init__` has'
		                  ' not been called on %s. Please check class inheritance order')
		                 % str(target.__class__).split("'")[1])

	if not NO_EVENTS2:
		eventlog_entry(entity = target,
		               attribute_name = None,
		               event_type = 'create',
		               old_value = None,
		               new_value = None)


def set_(target, # type: qshot.sql.base.Base
         new_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
         old_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
         initiator # type: sqlalchemy.orm.attributes.Event
         ):

	"""
    Receive a scalar set event.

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

    http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.AttributeEvents.set
    """
	from . import model as m
	creating_new_record = target.id is None  # type: ignore # reportGeneralTypeIssues
	key = initiator.key

	if (qshot.config.debug2.AUTO_LINK_NOTE_TASKS=='event'
	    and target.__tablename__ == 'Note'
	    and target.linked_entity_type != 'Sequence'  # type: ignore # reportGeneralTypeIssues
	    and key == 'step'):
		import qshot.sql._maintenance.set_note_tasks as set_note_tasks
		set_note_tasks.oh_my_god_what_a_mess(target, new_value)

	if _COUNT_NOTES:
		# Do this regardless of whether NO_EVENTS2 is True
		# Todo: Check if this actually has any effect when events are off
		if target.__tablename__ == 'Note'\
		   and key in ('closed','type'):
			for t in target.tasks:   # type: ignore # reportGeneralTypeIssues
				log.nag('_COUNT_NOTES - target.__BEFORE_UPDATE__', classname='events')  # type: ignore # reportGeneralTypeIssues
				target.__BEFORE_UPDATE__ = (set_count_notes, [t])  # type: ignore # reportGeneralTypeIssues

	# --------------------------------------------------------------------------
	# Check if we need, and/or are supposed to, create an Event record. Return if not
	if NO_EVENTS2:
		log.nag2('No set_ events', classname='events')
		return new_value

	# Don't store events for auditing attributes
	# TODO: Why is set_() called on these? They alread have no_events=True
	if key in ('created_by', 'created_at', 'created_by_str', 'id',
	           'updated_by', 'updated_by_str', 'updated_at', 'retired'):
		#qshot.RAISE_HELL('auditing attributes')
		log.warn('Trying to create event on auditing column %s' % key)
		return

	# Skip certain default values when creating new EventLog records
	# TODO: Isn't this reduntant - info=no_events:true
	if creating_new_record and key == 'retired':
		log.nag2('Ignore default value - retired', classname='events')
		return new_value

	# --------------------------------------------------------------------------
	columnn_property = sq.orm.class_mapper(target.__class__).get_property(key)
	if columnn_property.columns[0].type.__class__.__name__ == 'PickleType':
		# Dont save event entries for pickletype.
		# TODO: Do save, but maybe not the value?
		log.nag2('Dont save events for PickleType', classname='events')
		return new_value

# Apr 29, 2014
##	if isinstance(target, m.Task):
##		if key=='asset_id':
##			target.link_type = (None,'Asset')[new_value is not None]
##		elif key=='shot_id':
##			target.link_type = (None,'Shot')[new_value is not None]

	if new_value is None:
		# why are we doing this.
		if target.__tablename__=='Task':
			if key in ('usernames', 'status'):
				new_value = ''
			##if _RAISE_HELL:
			##    qshot.RAISE_HELL('bah')

	if old_value.__class__.__name__== 'symbol': # huh?
		log.warn('Old value is <symbol>')
		old_value = None

	if isinstance(old_value, str) and not qshot._PY3:
		# ahem - is this something we want?
		# This has been here for 8 years, but doesn't work with Python 3
		old_value = unicode(old_value, 'latin1')

	if isinstance(new_value, str) and not qshot._PY3:
		# I really have no clue...
		new_value = unicode(new_value, 'latin1')

	if old_value == new_value:
		# Apr 29, 2014 - dont generate event when value hasnt changed
		# Apr 29, 2014 - todo: set obj.changed
		# todo 2016-12: possible mismatches with datetime may register a new event even if the value hasn't changed
		if CRAZY_LOGGING:
			log.nag2("Value hasn't changed")
		return new_value
	log.debug('Create Event: %s = %s > %s' % (key, old_value, new_value), classname='events')
	eventlog_entry(entity = target,
	               attribute_name = key,
	               event_type = 'update',
	               old_value = old_value,
	               new_value = new_value)
	return new_value


def after_commit(session # type: sqlalchemy.orm.session.Session
                 ):
	"""
	Execute after a commit has occurred. Note that this may not be per-flush
	if a longer running transaction is ongoing.

	For newly created records, we modify the existing EventLog entry's text
	so that we get the correct record id and code - this won't be set properly
	until the new record has been committed. We then commit the EventLog entries.

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.SessionEvents.after_commit
	"""
	if NO_EVENTS2:
		log.nag2('NO_EVENTS2', classname='events')
		return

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
	_dirty = EventLog.session.dirty

	got_events = False # deprecate this
	for event_type in ('create', 'update', 'set_one2many',
	                   'append_many2many', 'remove_many2many'):
		pending_events[event_type] = [e for e in new_instances
		                              if e.event_type==event_type]
		if pending_events[event_type]:
			got_events = True # deprecate this

	assert any([e!=[] for e in pending_events.values()]) == got_events  # deprecate this
	if not any([e!=[] for e in pending_events.values()]):
		log.nag2('No pending events', classname='events')
		return


	for event in pending_events['create']:
		if event.ENTITY.code:
			event.description = event.description.replace('ENTITY_NAME',
			                                              event.ENTITY.code)
		_set_ids_names(event, event.ENTITY)

	for event in pending_events['update']:
		if not event.entity_id:
			if event.ENTITY:
				_set_ids_names(event, event.ENTITY)

	for event in pending_events['set_one2many']:
		if 'unlinked' in event.description:
			# 2014-03-30 changed events on remove o2m
			event.description = event.description \
			    % {'parent': event.PARENT_ENTITY, 'child': event.OLD_CHILD}
			# print event.description # Apr 29, 2014
			if not event.ENTITY:
				# Apr 29, 2014:
				# Extra trouble with shot.scene = None - but only on Shot side
				# print 'old child is entity (%s)' % event.OLD_CHILD
				event.ENTITY = event.OLD_CHILD
		else:
			event.description = event.description \
			    % {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		_set_ids_names(event, event.ENTITY)

	for event in pending_events['append_many2many']:
		event.description = event.description \
		    % {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		_set_ids_names(event, event.ENTITY)

	for event in pending_events['remove_many2many']:
		event.description = event.description \
		    % {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		# remove_many2many event fail. Fixed but not tested (event.CHILD_ENTITY)
		# 2.6.3 _set_ids_names(event, event.ENTITY)
		_set_ids_names(event, event.CHILD_ENTITY) # breakpoint 2016-08
	EventLog.commit()


# Write project data to a cache file. Disabled, because writing it locally makes no sense. Will revisit this
	# Finally, run some script if we want to write cache
	# This has only been implemented for projects
	if not qshot.database_config().test_db:
		write_cache(pending_events['create'] + pending_events['update'])

def write_cache(events):
	"""."""
	for event in events:
		if event.entity_type=='Project':
			from qshot.sql.model import Project
			if event.attribute_name in Project._cache_columns:
				cmd = 'python %s/scripts/write_qshot_projects.py' % qshot.PACKAGE_ROOT
				import subprocess
				subprocess.Popen(cmd)
				return True


def eventlog_entry(entity, # type: qshot.sql.base.Base
                   attribute_name, # type str
                   event_type, # type: str
                   old_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
                   new_value, # type str | bool | int | float | datetime | date # or ay other type supported by SqlAlchemy
                   meta=None # DEPRECATED
                   ):
	eventlog_key = unicode('%(event_type)s %(entity)s.%(attribute_name)s: %(old_value)s > %(new_value)s' \
	                       % locals())
	# todo: only save latest edit when doing multiple on one attr
	if new_value in (None, '') and old_value in (None, ''):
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

	if meta and DISABLE_META_COLUMN:
		qshot.RAISE_HELL('meta')
	meta = meta or {}
	#old_value = getattr(entity, attribute_name)
	if isinstance(old_value, str) and not qshot._PY3:
		old_value = unicode(old_value, 'latin1')

	projectname = getattr(entity, 'projectname', None)
	if projectname:
		ent_name = '%s/%s' % (projectname, entity.code)
	else:
		ent_name = entity.code

	if not DISABLE_META_COLUMN:
		# 2019-05-14: Don't store meta on EventLog record- it just takes up a lot
		# of db space If we want to implement undo or something in the future, casting
		# old/new_value back to proper type should work just fine ho hey
		meta.update({
		    'old_value': old_value,
		    'new_value': new_value
		})

	args = dict(
	    created_at = dt.datetime.now(),
	    user = username,
	    event_type = event_type,
	    entity_type = entity_type,
	    entity_name = entity.code[:127] if entity.code else '',
	    entity_id = entity.id,  # type: ignore # reportGeneralTypeIssues
	    projectname = projectname,
	    project_id = getattr(entity, 'project_id', None),
	    attribute_name = attribute_name,
	    old_value = old_value,
	    new_value = new_value
	)
	if not DISABLE_META_COLUMN:
		args['meta'] = unicode(meta)

	event =  EventLog(**args)
	event.ENTITY = entity
	event.add_to_session()

	return event

# ------------------------------------------------------------------------------
# #FixMe: This has been dead for a long time, and neds to be refactored for SqlAclhemy 1.4 anyway
# http://stackoverflow.com/questions/2296502/updating-a-de-normalized-attribute-automatically-with-an-attributeextension
if SQA_1_4:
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
		log.nag('', classname='events')
		return self.make_event('set', state, child, oldchild, initiator)

	def make_event(self, what, state, child, oldchild, initiator):
		log.nag('', classname='events')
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


		args1 = dict(
		    created_at = dt.datetime.now(),
		    #created_by = 'qshot %s %s' % (qshot.__version__, qshot.__qscripts_version__),
		    user = user,
		    event_type = what+'_one2many',
		    entity_type = parent.__tablename__,
		    description = description2,
		    #entity_name = parent.code[:127],
		    #entity_id = parent.id,
		    #projectname = getattr(parent, 'projectname', None),
		    attribute_name = back_populates,
		    # todo: restore; pickle meta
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
		    'description': description2,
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
		log.nag('', classname='events')
		return self.make_event('append', state, child, None, initiator)

	def set(self, state, child, oldchild, initiator):
		log.nag('', classname='events')
		return self.make_event('set', state, child, oldchild, initiator)

	def remove(self, state, child, initiator):
		log.nag('', classname='events')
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
##        if child.__tablename__=='Note' and key=='notes':
##            child.linked_entity_type = parent.__tablename__
##        if child.__tablename__=='Note' and key=='tasks':
##            child.step = parent.step

##        elif parent.__tablename__=='Task' and child.__tablename__=='Note' \
##             and key=='tasks':
##            parent.__TASK__CHANGED_NOTES__ = True

##        old_value_parent = [e for e in getattr(parent, back_populates)]
##        old_value_child = [e for e in getattr(child, key)]

##        if what == 'remove':
##            description = [(u"%(username)s unlinked %(parent)s.%(key)s "
##                            "and %(child)s.%(back_populates)s") % locals()]
##        else:
##            description = [(u"%(username)s linked %(parent)s.%(key)s "
##                            "and %(child)s.%(back_populates)s") % locals()]

		if what == 'remove':
			description = (u"%(username)s unlinked %%(parent)s.%(key)s "
			               "and %%(child)s.%(back_populates)s") % locals()
		else:
			description = (u"%(username)s linked %%(parent)s.%(key)s "
			               "and %%(child)s.%(back_populates)s") % locals()

		args1 = dict(
		    created_at = dt.datetime.now(),
		    user = user,
		    description = description,
		    event_type = what+'_many2many',
		    entity_type = child.__tablename__,
		    #entity_id = child,
		    attribute_name = key
		)
# Apr 29, 2014
##        EventLog.session.EVENTS['update']['e1: '+description[0] % locals()] = (child, event1)
##        prinxt description[0] % description[1]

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
##        #event2.ENTITY = parent
##        #EventLog.session.EVENTS['update']['e2: '+description[0] % locals()] = (child, event2)
##        event2.PARENT_ENTITY = parent
##        event2.CHILD_ENTITY = child
##        event2.hello = '2r21d'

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
	log.nag('', classname='events')
	target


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
		before_flush(session)
	else:
		sqlalchemy.event.listen(session, event_name, fn)


def _install_table_events(TABLES):
	for cls in (TABLES.values()):
		columns = cls.__table__._columns
		if hasattr(columns, '_data'):
			# SqlAlchemy 1.3x
			column_names = list(columns._data.keys())
		else:
			# SqlAlchemy 1.4x
			column_names = [k for k, col in columns._collection]

		for k in column_names:
			if cls.__tablename__.startswith('Qa_'):# and not k.startswith('qs_'):
				continue
			col = getattr(cls, k.replace(' ', '_'))
			if not hasattr(col, 'info') or col.info.get('no_events') is not True:
				_install_event(col, 'set', set_)
				if _APPEND_EVENT:
					_install_event(col, 'append', _append)

import __main__
if not getattr(__main__, 'CREATING_DATABASE', False):
	_install_event(sqlalchemy.orm.mapper, 'before_insert', before_insert)
	_install_event(sqlalchemy.orm.mapper, 'before_update', before_update)
