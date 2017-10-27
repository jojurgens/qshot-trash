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

  TODO:

   * Only save project_id
   * Save project_id for tasks
   * New/old value: str value not in quotes
   * Screw old/new value fields - we need datatypes
   * Use pickle for meta (faster than eval, less searchable)

Maybe use formatted string for text: less space; allows html formatting.
::

  ``joju changed 'project_id' on Task 'unittest_8504_seq01_s000_light' from None to 8``
  {username} {event_type} on {entity_type} {code} from {old_value} to {new_value}

* Actually, then we don't need description at all
* Nah, less work to search, and readable directly in database.
* Deal with it later when we have a million database records.
* Edit 2015-01-12: Now we have almost 4 million records. Still haven't dealt with it
* Edit 2016-11-30: 8 million
"""
import os, time
import datetime as dt
import sqlalchemy, sqlalchemy.orm, sqlalchemy.util.langhelpers
import qshot
import _sqlalchemy_imports as sq
from base import DeclarativeBase, RequiredFieldMissing
from events_record import EventLog

if qshot.database_config.sqlite:
	NO_EVENTS2 = not qshot.database_config._sqlite_events
else:
	NO_EVENTS2 = qshot.database_config._sqlite_events is not True

_PRINT_EVENTS = False
_COUNT_NOTES = False
_RAISE_HELL = True
_FORCE_PROJECT = False

def get_user():
	username = user = qshot.LoggedInUser.name
	return username, user

def _is_admin(username):
	return username and (username.lower().startswith('qshot')
                         or username.lower().startswith('qclean'))


def before_update(mapper, connection, target):
	"""
	Receive an object instance before an UPDATE statement is emitted
	corresponding to that instance.

	.. warning::

	   We may want to use ``before_flush`` instead of this event, read the SqlAlchemy docs

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.MapperEvents.before_update
	"""

	# object_session(instance).is_modified(instance, include_collections=False)
	if hasattr(target, 'created_by_str'):
		username, user = get_user()
		if not _is_admin(username):
			target.updated_by_str = username

	if target.__tablename__=='Task':
		target._set_usernames('before_update')

	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		set_count_notes(target)

	if _COUNT_NOTES:
		if hasattr(target, '__BEFORE_UPDATE__'):
			#for func, args in target.__BEFORE_UPDATE__:
			func, args = target.__BEFORE_UPDATE__
			func(*args)
			del(target.__BEFORE_UPDATE__)

	if not _is_admin(username):
		target.updated_at = dt.datetime.now()


def before_flush(session):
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
	def _flushed_away(session, flush_context, instances):
		session



def before_insert(mapper, connection, target):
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
##			target.entity_name = entity.code
##			target.project_name = getattr(entity, 'projectname', None)
##
####			target.new_value = ','.join(['%s(id=%i)' % (e.__tablename__, e.id) \
####			                             for e in target.new_value])
####			target.old_value = ','.join(['%s(id=%i)' % (e.__tablename__, e.id) \
####			                             for e in target.old_value])
##
##		return

	columnnames = target.__table__.columns

	# If ``code`` is not set on the target, ``RequiredFieldMissing`` is raised.
	if 'code' in columnnames and not target.code:
		# make config option?: and getattr(conf, '_require_code', True)
		print RequiredFieldMissing("%s: 'code' not set" % target)

	# If ``project_id`` is not set on the target, and a project is required,
	# ``RequiredFieldMissing`` is raised.
# 2016-12-20:
##	if 'project_id' in columnnames and not target.__tablename__=='Project'\
##	   and not target.project \
##	   and target._force_project and _FORCE_PROJECT:
##		raise RequiredFieldMissing("%s: 'project' not set" % target)
	if target._force_project and _FORCE_PROJECT and not target.project \
	   and target._force_project and _FORCE_PROJECT:
		raise RequiredFieldMissing("%s: 'project' not set" % target)

	if target.__tablename__=='Task':
		target._set_usernames('before_insert')
##		# todo: need this on all not_null columns
##		if target.usernames is None:
##			target.usernames = ''
##			target._usernames_debug = 'before_insert 1'
##		elif target.users==[] and target.usernames != '': # test 938328
##			##if _RAISE_HELL:
##			##	raise qshot.FUCK_THIS_SHIT("target.usernames = ''")
##			target.usernames = ''
##			target._usernames_debug = 'before_insert 2'
##		elif target.users:
##			target.usernames = ','.join([x.shortname for x in target.users])
##			target._usernames_debug = 'before_insert 3'

##		if target.usernames is None:
##			##if _RAISE_HELL:
##			##	raise qshot.FUCK_THIS_SHIT("target.usernames = ''")
##			target.usernames = ''
		if target.status is None:
			##if _RAISE_HELL:
			##	raise qshot.FUCK_THIS_SHIT("target.status = ''")
			target.status = ''

	if not NO_EVENTS2:
		event = eventlog_entry(target, None, 'create', None, None)


def set_(target, new_value, old_value, initiator):
	"""
	Receive a scalar set event.

	:param target: the object instance receiving the event.
	:param new_value: the value being set.
	:param old_value: the previous value being replaced.
	:param initiator: An instance of :class:`.attributes.Event`. In the current
	implementation, we only use ``initiator.key``, which represents the column name.

	Returns the given value, or a new effective value.

	----------------------------------------------------------------------------

	shot = Shot('test')
	# > ``set()`` is called here
	shot.add_to_session()
	shot.commit()

	# In the above example, the following values will be passed to ``set``
	* **target** = (``Shot(code='None', id=None``)
	* **new_value** = *'test'*
	* **old_value** = ``None``
	* **initiator** - ``initiator.key`` = *'code'*

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.AttributeEvents.set
	"""
	creating_new_record = target.id is None
	import qshot.sql.model as m

	if isinstance(initiator, str):
		if _RAISE_HELL:
			raise TypeError('initiator')
	else:
		key = initiator.key
	if (key=='_render_passes' and new_value is None):
		# Solan2 render passes bug 38386
		key


##	from sqlalchemy import inspect
##	hist = inspect(target).attrs.code.history


	if _COUNT_NOTES:
		# Do this regardless of whether NO_EVENTS2 is True
		# Todo: Check if this actually has any effect when events are off
		if target.__tablename__ == 'Note'\
		   and key in ('closed','type'):
			for t in target.tasks:
				target.__BEFORE_UPDATE__ = (set_count_notes, [t])

	# --------------------------------------------------------------------------
	# Check if we need, and/or are supposed to, ceate an Event record. Return if not

	if NO_EVENTS2:
		return new_value

	# Don't store events for auditing attributes
	# TODO: Why is set_() called on these? They alread have no_events=True
	if key in ('created_by', 'created_at', 'created_by_str', 'id',
	           'updated_by', 'updated_by_str', 'updated_at'): # retired
		if _RAISE_HELL:
			raise qshot.FUCK_THIS_SHIT('auditing attributes')
		##print 'no events on', target, key
		return new_value

	# Skip certain default values when creating new EvbentLog records
	# TODO: Isn't this reduntant - info=no_events:true
	if creating_new_record and key == 'retired':
		return new_value

	# --------------------------------------------------------------------------
	columnn_property = sq.orm.class_mapper(target.__class__).get_property(key)
	if columnn_property.columns[0].type.__class__.__name__ == 'PickleType':
		# Dont save event entries for pickletype.
		# TODO: Do save, but maybe not the value?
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
			##	raise qshot.FUCK_THIS_SHIT('bah')

	if old_value.__class__.__name__== 'symbol': # huh?
		old_value = None

	if isinstance(old_value, str): #
		# ahem - is this something we want?
		if _RAISE_HELL:
			qshot.FUCK_THIS_SHIT('isinstance(old_value, str)')
		old_value = unicode(old_value, 'latin1')

	if isinstance(new_value, str):
		if _RAISE_HELL:
			qshot.FUCK_THIS_SHIT('isinstance(new_value, str)')
		new_value = unicode(new_value, 'latin1')

# Apr 29, 2014
##		import qshot.sql.maintenance as maintenance
##		if target.tasks:
##			#maintenance.task_set_note_count(target.tasks, commit=False)

	if old_value == new_value:
		# Apr 29, 2014 - dont generate event when value hasnt changed
		# Apr 29, 2014 - todo: set obj.changed
		# todo 2016-12: possible mismatches with datetime may register a new event even if the value hasn't changed
		return new_value


	event = eventlog_entry(target, key, 'update', old_value, new_value)
	if _PRINT_EVENTS:
		try:
			print event.description
		except:
			try:
				print event.description.encode('utf8')
			except:
				pass

	return new_value

def after_commit(session):
	"""
	Execute after a commit has occurred. Note that this may not be per-flush
	if a longer running transaction is ongoing.

	For newly created records, we modify the existing EventLog entry's text
	so that we get the correct record id and code - this won't be set properly
	until the new record has been committed. We then commit the EventLog entries.

	http://docs.sqlalchemy.org/en/latest/orm/events.html#sqlalchemy.orm.events.SessionEvents.after_commit
	"""
	def _set_ids_names(event, entity):
		#try:
		#	print '_set_ids_names', entity, event.description
		#except:
		#	pass
		event.entity_id   = entity.id
		event.entity_name = entity.code
		if hasattr(entity, 'projectname'):
			event.projectname = entity.projectname
		if hasattr(entity, 'project_id'):
			event.project_id = entity.project_id

	if NO_EVENTS2:
		return

	pending_events = {}
	# ``Session.new``: The set of all instances marked as 'new' within this ``Session``.
	new_instances = [e for e in EventLog.session.new]
	_dirty = EventLog.session.dirty

	for event_type in ('create', 'update', 'set_one2many',
	                   'append_many2many', 'remove_many2many'):
		pending_events[event_type] = [e for e in new_instances
		                              if e.event_type==event_type]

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
			#print event.description # Apr 29, 2014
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

	# Apr 29, 2014
	#events['previous_commits'] = {'update': events['update'],
	#	                          'create': events['create']}
	#events['update'] = {}
	#events['create'] = []
	EventLog.commit()

# Aug 13, 2016
"""
def _set_ids_names(event, entity):
	event.entity_id   = entity.id
	event.entity_name = entity.code
	if hasattr(entity, 'projectname'):
		event.projectname = entity.projectname
	if hasattr(entity, 'project_id'):
		event.project_id = entity.project_id
"""
# Apr 29, 2014
##def eventlog_entry(entity, attribute_name, event_type, old_value,  new_value, meta=None):
##	#entity = entity.__tablename__
##	entity_type = entity.__tablename__
##	if entity_type in ('Take', 'solan_take', 'solan_imseq'):
##		return
##
##	try:
##		entry = _eventlog_entry(meta, old_value, entity, event_type, new_value,
##				                attribute_name, entity_type)
##	except:
##		pass

def eventlog_entry(entity, attribute_name, event_type, old_value, new_value, meta=None):
	eventlog_key = unicode('%(event_type)s %(entity)s.%(attribute_name)s: %(old_value)s > %(new_value)s' \
		                   % locals())
	# todo: only save latest edit when doing multiple on one attr
# Apr 29, 2014
##	if eventlog_key in EventLog.session.EVENTS['update']:
##		return

	entity_type = entity.__tablename__
	username, user = get_user()

	meta = meta or {}
	#old_value = getattr(entity, attribute_name)
	if isinstance(old_value, str):
		old_value = unicode(old_value, 'latin1')

	projectname = getattr(entity, 'projectname', None)
	if projectname:
		ent_name = '%s/%s' % (projectname, entity.code)
	else:
		#if entity.__tablename__=='Recipient':
		ent_name = entity.code

	meta.update({
		'old_value': old_value,
		'new_value': new_value
	})

	if event_type=='update':
		if isinstance(old_value, basestring):
			old_value = "'%s'" % old_value
		if isinstance(new_value, basestring):
			new_value = "'%s'" % new_value

		description = (u"%(username)s changed '%(attribute_name)s' on %(entity_type)s "
				       "'%(ent_name)s' from %(old_value)s to %(new_value)s") % locals()
	else:
		description = (u"%(username)s created %(entity_type)s 'ENTITY_NAME'") % locals()


	args = dict(
		created_at = dt.datetime.now(),
	    # Apr 29, 2014 - created_by = 'qshot %s %s' % (qshot.__version_string__, qshot.__qscripts_version__),
		user = user,
		description = description,
		event_type = event_type,
		entity_type = entity_type,
		entity_name = entity.code,
		entity_id = entity.id,
		projectname = projectname,
	    project_id = getattr(entity, 'project_id', None),
		attribute_name = attribute_name,
		old_value = old_value,
		new_value = new_value,
		meta = unicode(meta),
	)

	event =  EventLog(**args)
	event.ENTITY = entity
	event.add_to_session()

	return event



# ------------------------------------------------------------------------------
# http://stackoverflow.com/questions/2296502/updating-a-de-normalized-attribute-automatically-with-an-attributeextension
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
		return self.make_event('set', state, child, oldchild, initiator)

	def make_event(self, what, state, child, oldchild, initiator):
		hello = []
		if NO_EVENTS2:
			return child

		if child == oldchild:
			# nothing changed, so no event
			return child

		parent = state.obj()
		#prinxt 'append %s.%s = %s' % (child, initiator.key, parent)

		key = initiator.key
		back_populates = initiator.parent_token.back_populates

		username, user = get_user()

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

		# Apr 29, 2014
		#prinxt description
		args1 = dict(
			created_at = dt.datetime.now(),
			#created_by = 'qshot %s %s' % (qshot.__version_string__, qshot.__qscripts_version__),
			user = user,
			description = description1,
			event_type = what+'_one2many',
			entity_type = parent.__tablename__,
			#entity_name = parent.code,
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
			# 3014-03-30 changed events on remove o2m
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
			#'entity_name': child.code,# Apr 29, 2014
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
		return self.make_event('append', state, child, None, initiator)

	def set(self, state, child, oldchild, initiator):
		return self.make_event('set', state, child, oldchild, initiator)

	def remove(self, state, child, initiator):
		parent = state.obj()
		return self.make_event('remove', state, child, None, initiator)

	def make_event(self, what, state, child, oldchild, initiator):
		if NO_EVENTS2:
			return child
		parent = state.obj()
		username, user = get_user()
		key = initiator.key
		back_populates = initiator.parent_token.back_populates

		import qshot.sql.model as m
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
	target


def set_count_notes(target):
	import qshot.sql.maintenance as maintenance # avoid circular import
	maintenance.task_set_note_count(tasks=[target], commit=False, precommit=False)
	del(target.__TASK__CHANGED_NOTES__)

# Apr 29, 2014
##def set_note_thumbnail(target):
##	import qshot.sql.maintenance as maintenance # avoid circular import
##	maintenance.note_set_thumbnail(target, commit=False)


def __set_puppet_count(shot):
	count = len([x for x in shot.assets if x.type.lower()=='char'])
	if count != shot.sm_puppet_count:
		shot.sm_puppet_count = count


def _install_event(target, event_name, fn):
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
		before_flush(target)
	else:
		sqlalchemy.event.listen(target, event_name, fn)


def _install_table_events(TABLES):
	for cls in (TABLES.values()):
		for k in cls.__table__._columns._data.keys():
			col = getattr(cls, k)
			if not hasattr(col, 'info') or col.info.get('no_events') is not True:
				_install_event(col, 'set', set_)
				if _APPEND_EVENT:
					_install_event(col, 'append', _append)

import __main__
if not getattr(__main__, 'CREATING_DATABASE', False):
	_install_event(sqlalchemy.orm.mapper, 'before_insert', before_insert)
	_install_event(sqlalchemy.orm.mapper, 'before_update', before_update)



"""
SELECT entity_type, COUNT(entity_type), attribute_name, COUNT(attribute_name)
FROM eventlog GROUP BY entity_type,attribute_name ORDER BY entity_type,attribute_name


DELETE FROM eventlog WHERE attribute_name='_thumbnail';
DELETE FROM eventlog WHERE  USER = 'qshot(refresh_takes) 9257';
DELETE FROM eventlog WHERE old_value IS NULL AND new_value = "''"

SELECT  entity_type, attribute_name, COUNT(attribute_name) FROM eventlog GROUP BY entity_type, attribute_name


SELECT * FROM EventLog where entity_type='Version' AND attribute_name='path_base'

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog /*WHERE attribute_name='projectname'*/ GROUP BY entity_type, attribute_name

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog WHERE entity_type='Version' AND attribute_name='path_base' AND old_value!="''" GROUP BY entity_type, attribute_name

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog WHERE old_value="''" GROUP BY entity_type, attribute_name

DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='age_difference';
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='seqname';
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='shotname';
DELETE  FROM EventLog WHERE entity_type='Shot' AND attribute_name='seqname';
DELETE  FROM EventLog WHERE attribute_name='projectname';
DELETE  FROM EventLog WHERE entity_type='Task' AND attribute_name='projectname';
DELETE  FROM EventLog WHERE entity_type='Activity' AND attribute_name='sequence_code';

DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='path_base' AND old_value="''";
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='path_root' AND old_value="''";

"""
"""

SELECT * FROM eventlog WHERE description LIKE "%'created_by_str'%";
SELECT * FROM eventlog WHERE description LIKE "%'path_thumbnail'%";
SELECT * FROM eventlog WHERE description LIKE "%'updated_by_str'%";
SELECT * FROM eventlog WHERE description LIKE "%'updated_at'%";
SELECT * FROM eventlog WHERE description LIKE "%'created_at'%";
SELECT * FROM eventlog WHERE description LIKE "%'retired' ON %s '%s' FROM NONE TO 0%";
SELECT * FROM eventlog WHERE description LIKE "%'comment' on Task 'solan/%";
SELECT * FROM eventlog WHERE description LIKE "%on Media%";


DELETE FROM EventLog WHERE attribute_name='_thumbnail';
DELETE FROM EventLog WHERE attribute_name='_metadata';
DELETE FROM EventLog WHERE attribute_name='projectname';
DELETE FROM EventLog WHERE attribute_name='_path_meta';
DELETE FROM EventLog WHERE entity_type='Version' AND attribute_name IN ('size','age_difference','_filetypes');
/*
audio_offset
length_real
*/
SELECT entity_type, COUNT(attribute_name), attribute_name FROM EventLog GROUP BY entity_type, attribute_name ORDER BY entity_type, COUNT(attribute_name) DESC

SELECT entity_type, COUNT(entity_type), attribute_name, COUNT(attribute_name)
FROM eventlog GROUP BY entity_type,attribute_name ORDER BY entity_type,attribute_name

DELETE FROM eventlog WHERE attribute_name='_thumbnail';
DELETE FROM eventlog WHERE  USER = 'qshot(refresh_takes) 9257';
DELETE FROM eventlog WHERE old_value IS NULL AND new_value = "''"

"""

# SELECT USER, entity_type, projectname, entity_name FROM eventlog WHERE created_at > '2013-12-01' GROUP BY entity_id, USER, entity_type, projectname, entity_name

