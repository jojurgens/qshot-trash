"""
Events are installed in three places:

  * *session.py* - 'after_commit' listener on main session, set by ``init()``.
  * *model.py* - 'set' listener on each table class. Added at end of script.
  * *events.py* - 'before_insert' listener added to sqlalchemy.mapper,
                  at the end of this script.

.. note::

  TODO:

  * only save project_id
  * save project_id for tasks
  * new/old value: str value not in quotes
  * screw old/new value fields - we need datatypes
  * use pickle for meta (faster than eval, less searchable)

  Maybe use formatted string for text: less space; allows html formatting.
  ::

    ``joju changed 'project_id' on Task 'unittest_8504_seq01_s000_light' from None to 8``
	{username} {event_type} on {entity_type} {code} from {old_value} to {new_value}

  * Actually, then we don't need description at all
  * Nah, less work to search, and readable directly in database.
  * Deal with it later when we have a million database records.
  * Edit 2015-01-12: Now we have almost 4 million records. Still haven't dealt with it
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


import os, time
import datetime as dt
import sqlalchemy, sqlalchemy.orm, sqlalchemy.util.langhelpers
import qshot
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql.base import DeclarativeBase, RequiredFieldMissing

NO_EVENTS2 = os.getenv('QSHOT_SQLITE') is not None
PRINT_EVENTS = False
COUNT_NOTES = False
RAW = False

class EventLog(DeclarativeBase):
	__tablename__ = 'eventlog'
	_SESSION = None
	_ENTITIES = []

	id = sq.Column(sq.Integer, primary_key=True)
	user       = sq.Column(sq.String(128), nullable=True)
	description = sq.Column(sq.VARCHAR(2048), nullable=True)

	event_type     = sq.Column(sq.String(64), nullable=True)
	entity_type    = sq.Column(sq.String(64), nullable=True)
	entity_name    = sq.Column(sq.String(128), nullable=True)
	attribute_name = sq.Column(sq.String(64), nullable=True)
	old_value      = sq.Column(sq.VARCHAR(2048), nullable=True)
	new_value      = sq.Column(sq.VARCHAR(2048), nullable=True)

	created_at     = sq.Column(sq.DateTime, nullable=True)
	created_by     = sq.Column(sq.String(128), nullable=True)
	meta           = sq.Column(sq.VARCHAR(2048))
	entity_id      = sq.Column(sq.Integer, nullable=True, index=True)
	projectname    = sq.Column(sq.String(64), nullable=True)
	from_shotgun   = sq.Column(sq.Boolean)

	def __init__(self, *args, **kwargs):
		super(EventLog, self).__init__(*args, **kwargs)

	def add_to_session(self):
		self._ENTITIES.append(self)
		if not RAW:
			self.session.add(self)

	@classmethod
	def commit(cls):
		if not cls._ENTITIES:
			return
		if not RAW:
			tm = time.time()
			cls._SESSION.commit()
			#print 'EVENTLOG COMMIT', round(time.time()-tm, 3)
		else:
			entries = []
			for x in cls._ENTITIES:
				data = x.__dict__.copy()
				for k in data.keys():
					if k not in cls.columns():
						data.pop(k)
				entries.append(data)
			tm = time.time()
			inserts = cls.__table__.insert(entries)
			cls._SESSION._ENGINE.execute(inserts)
			#print 'EVENTLOG INSERT', round(time.time()-tm, 3)
		del(cls._ENTITIES[:])

	# ---------------------------------------------
	#@ classproperty
	def _get_session(cls):
		if not cls._SESSION:
			import qshot.sql.session
			cls._SESSION = qshot.sql.session.EVENTLOG_SESSION

##		if not hasattr(cls._SESSION, '_shotgun_sync'):
##			cls._SESSION._shotgun_sync = False

		#if config.PRINT_SESSION_ID:
		#	prinxt 'get', str(cls._SESSION).split(' ')[-1][:-1]
		return cls._SESSION

	_get_session=classmethod(_get_session)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	session = _ClassProperty(_get_session,None)


	@classmethod
	def columns(class_):
		from sqlalchemy.orm import class_mapper
		columns = dict((prop.key, prop) for prop in class_mapper(class_).iterate_properties)
		return columns

	# ---------------------------------------------

	@classmethod
	def query(cls):
		return cls.session.query(EventLog)

##	@sq.orm.validates('old_value')
##	def _validate_old_value(self, key, value):
##		if isinstance(value, (list, tuple, dict)):
##			return type(value)
##		return value
##
##	@sq.orm.validates('new_value')
##	def _validate_new_value(self, key, value):
##		if isinstance(value, (list, tuple, dict)):
##			return type(value)
##		return value


def get_user():
##	if EventLog.session._shotgun_sync:
##		user = 'shotgun_sync (%s %s)' % (qshot.__version__, qshot.__qscripts_version__)
##		username = 'shotgun_sync'
##	else:
	username = user = qshot.LoggedInUser.name
	return username, user

def _is_admin(username):
	return username and (username.lower().startswith('qshot')
                         or username.lower().startswith('qclean'))

def before_update(mapper, connection, target):
	""" set the updated_at  """

	if hasattr(target, 'created_by_str'):
		username, user = get_user()
		if not _is_admin(username):
			target.updated_by_str = username

	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		set_count_notes(target)

	if COUNT_NOTES:
		if hasattr(target, '__BEFORE_UPDATE__'):
			#for func, args in target.__BEFORE_UPDATE__:
			func, args = target.__BEFORE_UPDATE__
			func(*args)
			del(target.__BEFORE_UPDATE__)

	if not _is_admin(username):
		target.updated_at = dt.datetime.now()


def before_insert(mapper, connection, target):
	"""
	Receive an object instance before an INSERT statement is emitted
	corresponding to that instance.

	This event is used to modify local, non-object related attributes on the
	instance before an INSERT occurs, as well as to emit additional SQL
	statements on the given connection.

	The event is often called for a batch of objects of the same class before
	their INSERT statements are emitted at once in a later step. In the
	extremely rare case that this is not desirable, the mapper() can be
	configured with batch=False, which will cause batches of instances to be
	broken up into individual (and more poorly performing) event->persist->event
	steps.
	"""

	if isinstance(target, EventLog):
		return

	if hasattr(target, '__TASK__CHANGED_NOTES__'):
		set_count_notes(target)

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

	if 'code' in columnnames and not target.code:
		# make config option?: and getattr(conf, '_require_code', True)
		print RequiredFieldMissing("%s: 'code' not set" % target)

	if 'project_id' in columnnames and not target.__tablename__=='Project'\
	   and not target.project_id\
	   and target._force_project:
		raise RequiredFieldMissing("%s: 'project' not set" % target)

	if target.__tablename__=='Task':
		# todo: need this on all not_null columns
		if target.usernames is None:
			target.usernames = ''
		if target.status is None:
			target.status = ''

	if not NO_EVENTS2:
		event = eventlog_entry(target, None, 'create', None, None)


def set(target, new_value, old_value, initiator):
	import qshot.sql.model as m

	if isinstance(initiator, str):
		key = initiator
	else:
		key = initiator.key
	if (key=='_render_passes' and new_value is None):
		# Solan2 render passes bug 38386
		key

	columnn_property = sq.orm.class_mapper(target.__class__).get_property(key)
	if columnn_property.columns[0].type.__class__.__name__ == 'PickleType':
		return new_value

##	if isinstance(target, m.Task):
##		if key=='asset_id':
##			target.link_type = (None,'Asset')[new_value is not None]
##		elif key=='shot_id':
##			target.link_type = (None,'Shot')[new_value is not None]

	# dont store events for boring attributes
	# deprecate: this is already set on columns
	if key in ('created_by', 'created_at', 'created_by_str', 'id',
	           'updated_by', 'updated_by_str', 'updated_at'): # retired
		return new_value

	if key == 'retired':
		if old_value is None and new_value==0:
			# dont store events when just setting defaults
			return new_value

	if new_value in (None, ''):
		if target.__tablename__=='Task':
			if key in ('usernames', 'status'):
				new_value = ''
# how insanely stupid 2015-02-01
##			else:
##				new_value = None
##		else:
##			new_value = None

	if old_value.__class__.__name__== 'symbol': # huh?
		old_value = None

	if isinstance(old_value, str): #
		old_value = unicode(old_value, 'latin1')
	if isinstance(new_value, str):
		new_value = unicode(new_value, 'latin1')

	if COUNT_NOTES:
		if target.__tablename__ == 'Note'\
		   and key in ('closed','type'):
			for t in target.tasks:
				target.__BEFORE_UPDATE__ = (set_count_notes, [t])

##		import qshot.sql.maintenance as maintenance
##		if target.tasks:
##			#maintenance.task_set_note_count(target.tasks, commit=False)

	if old_value == new_value: # todo: possible mismatches with datetime may register a new event even if that is not the case
		# dont generate event when value hasnt changed
		# todo: set obj.changed
		return new_value


	if not NO_EVENTS2:
		event = eventlog_entry(target, key, 'update', old_value, new_value)
		if PRINT_EVENTS:
			try:
				print event.description
			except:
				try:
					print event.description.encode('utf8')
				except:
					pass

	return new_value



def append(target, value, initiator):
	if NO_EVENTS2:
		return

	if isinstance(old_value, str): #
		old_value = unicode(old_value, 'latin1')
	if isinstance(new_value, str):
		new_value = unicode(new_value, 'latin1')

	if old_value == new_value:
		return

	if isinstance(initiator, str):
		key = initiator
	else:
		key = initiator.key

	if key in ('id','sg'):
		return

	event = eventlog_entry(target, key, 'update', old_value, new_value)


def after_commit(session):
	"""
	Execute after a commit has occurred.

	Note that this may not be per-flush if a longer running transaction is ongoing.

	"""
	if NO_EVENTS2:
		return

	pending_events = {}
	for typ in ('create', 'update', 'set_one2many', 'append_many2many', 'remove_many2many'):
		pending_events[typ] = [e for e in EventLog.session.new if e.event_type==typ]
##		: [e for e in EventLog.session.new if e.event_type=='create'],
##	                  'update': [e for e in EventLog.session.new if e.event_type=='update'],
##	                  'set_one2many' [e for e in EventLog.session.new if e.event_type=='update']:
##	                  'append_many2many': [e for e in EventLog.session.new if e.event_type=='update']}


	new = EventLog.session.new # The set of all instances marked as 'new' within this ``Session``.
	dirty = EventLog.session.dirty

	for event in pending_events['create']:
		entity = event.ENTITY
		#code = entity.code or '(no code)'
		if entity.code:
			event.description = event.description.replace('ENTITY_NAME', entity.code)
		event.entity_id   = entity.id
		event.entity_name = entity.code
		if hasattr(entity, 'projectname'):
			event.projectname = entity.projectname

		#EventLog.add_to_session_NO_NOT_REALLY(event)

	for event in pending_events['update']:
		entity = event.ENTITY
		if not event.entity_id:
			if entity:
				event.entity_id = entity.id
				event.entity_name = entity.code
				if hasattr(entity, 'projectname'):
					event.projectname = entity.projectname

	for event in pending_events['set_one2many']:
		#entity = event.ENTITY
		if 'unlinked' in event.description:
			# 3014-03-30 changed events on remove o2m
			event.description = event.description \
				% {'parent': event.PARENT_ENTITY, 'child': event.OLD_CHILD}
			#print event.description
			if not event.ENTITY:
				# extra trouble with shot.scene = None - but only on Shot side
				#print 'old child is entity (%s)' % event.OLD_CHILD
				event.ENTITY = event.OLD_CHILD

		else:
			event.description = event.description \
				% {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}

		event.entity_id = event.ENTITY.id
		event.entity_name = event.ENTITY.code
		if hasattr(event.ENTITY, 'projectname'):
			event.projectname = event.ENTITY.projectname
			event.project_id = event.ENTITY.project_id

	for event in pending_events['append_many2many']:
		event.description = event.description \
		    % {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		event.entity_id = event.ENTITY.id
		event.entity_name = event.ENTITY.code
		if hasattr(event.ENTITY, 'projectname'):
			event.projectname = event.ENTITY.projectname
			event.project_id = event.ENTITY.project_id

	for event in pending_events['remove_many2many']:
		event.description = event.description \
		    % {'parent': event.PARENT_ENTITY, 'child': event.CHILD_ENTITY}
		event.entity_id = event.ENTITY.id
		event.entity_name = event.ENTITY.code
		if hasattr(event.ENTITY, 'projectname'):
			event.projectname = event.ENTITY.projectname
			event.project_id = event.ENTITY.project_id

		#EventLog.add_to_session_NO_NOT_REALLY(event)

	#events['previous_commits'] = {'update': events['update'],
	#	                          'create': events['create']}
	#events['update'] = {}
	#events['create'] = []
	EventLog.commit()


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
		#created_by = 'qshot %s %s' % (qshot.__version_string__, qshot.__qscripts_version__),
		user = user,
		description = description,
		event_type = event_type,
		entity_type = entity_type,
		entity_name = entity.code,
		entity_id = entity.id,
		projectname = projectname,
		attribute_name = attribute_name,
		old_value = old_value,
		new_value = new_value,
		meta = unicode(meta),
##		from_shotgun = EventLog.session._shotgun_sync
	)

	event =  EventLog(**args)
	event.ENTITY = entity
	event.add_to_session()

	return event



# ------------------------------------------------------------------------------
# http://stackoverflow.com/questions/2296502/updating-a-de-normalized-attribute-automatically-with-an-attributeextension
from sqlalchemy.orm import AttributeExtension

class ChildrenAttributeExtension(AttributeExtension):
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
		    #'ENTITY': child,
			#'entity_id': child.id,
			'entity_type': tablename,
			#'entity_name': child.code,
			'description': description2,
			#'projectname': getattr(child, 'projectname', None),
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
	active_history = False

	def append(self, state, child, initiator):
		return self.make_event('append', state, child, None, initiator)

	def set(self, state, child, oldchild, initiator):
		return self.make_event('set', state, child, oldchild, initiator)

	def remove(self, state, child, initiator):
		parent = state.obj()
		#prinxt 'remove %s.%s = %s' % (child, initiator.key, parent)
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
			key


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

		#EventLog.session.EVENTS['update']['e1: '+description[0] % locals()] = (child, event1)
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

		#event2.ENTITY = parent
		#EventLog.session.EVENTS['update']['e2: '+description[0] % locals()] = (child, event2)


##		event2.PARENT_ENTITY = parent
##		event2.CHILD_ENTITY = child
##		event2.hello = '2r21d'

		event1.add_to_session()
		event2.add_to_session()
		return child

def set_count_notes(target):
	import qshot.sql.maintenance as maintenance # avoid circular import
	maintenance.task_set_note_count(tasks=[target], commit=False, precommit=False)
	del(target.__TASK__CHANGED_NOTES__)

##def set_note_thumbnail(target):
##	import qshot.sql.maintenance as maintenance # avoid circular import
##	maintenance.note_set_thumbnail(target, commit=False)

import __main__
if not getattr(__main__, 'CREATING_DATABASE', False):
	sqlalchemy.event.listen(sqlalchemy.orm.mapper, 'before_insert', before_insert)
	#sqlalchemy.event.listen(sqlalchemy.orm.mapper, 'before_insert', before_insert)
	sqlalchemy.event.listen(sqlalchemy.orm.mapper, 'before_update', before_update)