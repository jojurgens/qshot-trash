from __future__ import print_function, absolute_import 
from qshot.qsix import unicode, basestring
import os
import datetime as dt
import sqlalchemy

import qshot
from . import _sqlalchemy_imports as sq
from .base import RequiredFieldMissing
from .events_record import EventLog

if qshot.TYPE_CHECKING:
	from datetime import datetime, date # type: ignore
	import sqlalchemy.event, sqlalchemy.orm.attributes, sqlalchemy.orm.session, sqlalchemy.orm.unitofwork
	from qshot.sql.base import DeclarativeBase, Base, EntityBase
	from qshot.sql import model

NO_EVENTS2 = not qshot.database_config().sqlite

_RAISE_HELL = True
_FUCKING_USERNAME_HACKSHIT = ''
_INSTALLED_EVENTS = False
EVENTLOG_LOGGING = False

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
		username = 'qapi'
	else:
		username = qshot.LoggedInUser.name
	return username

def _is_admin(username):
	return username and (
		username.lower().startswith('qshot')
		or username.lower().startswith('qclean')
	)

def before_update(
	    mapper, # type: sqlalchemy.orm.mapper
	    connection,  # type: sqlalchemy.engine.base.Connection
	    target # type: DeclarativeBase | Base | EntityBase
	):
	if target.__tablename__=='Task':
		target._set_usernames('before_update') # type: ignore
	if not os.getenv('DONT_SET_USER'):
		username, user = get_user()
		if not _is_admin(username):
			target.updated_at = dt.datetime.now()
			target.updated_by_str = username

def before_insert(
	    mapper,  # type: sqlalchemy.orm.mapper
	    connection,  # type: sqlalchemy.engine.base.Connection
	    target  # type: DeclarativeBase | Base | EntityBase
	):
	if isinstance(target, EventLog):
		return
	if not isinstance(target, qshot.sql.base.Base):
		qshot.RAISE_HELL('what up')
		return
	columnnames = target.__table__.columns
	if 'code' in columnnames and not target.code:
		raise RequiredFieldMissing("%s: 'code' not set" % target)
	if target.__tablename__=='Task':
		target._set_usernames('before_insert')
		if target.status is None:
			if _RAISE_HELL:
				qshot.RAISE_HELL("target.status = ''")
			target.status = ''
	if hasattr(target, 'created_at') and not target.created_at:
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
	    target, # type: DeclarativeBase | Base | EntityBase
	    new_value, # type str | bool | int | float | datetime | date
	    old_value, # type str | bool | int | float | datetime | date
	    initiator # type: sqlalchemy.orm.attributes.Event | sqlalchemy.orm.attributes.AttributeEvent
	):
	if NO_EVENTS2:
		return new_value
	key = initiator.key
	if old_value is sqlalchemy.orm.base.NO_VALUE:
		old_value = None
	elif old_value.__class__.__name__== 'symbol':
		qshot.RAISE_HELL('Old value is <symbol>')
		old_value = None
	if old_value is None and key in (
		'created_by', 'created_at', 'created_by_str', 'id', 'retired'
		):
		return new_value
	elif key in ('updated_by', 'updated_by_str', 'updated_at'):
		return new_value
	if new_value is None and target.__tablename__=='Task' and key in ('usernames', 'status'):
		qshot.RAISE_HELL('bah')
		new_value = ''
	columns = sq.orm.class_mapper(target.__class__).get_property(key).columns
	if columns[0].type.__class__.__name__ == 'PickleType':
		return new_value
	if old_value in (None, '') and new_value in (None, ''):
		return new_value
	if (
		len(columns) == 1
		and old_value is None
		and columns[0].default is not None
		and columns[0].default.arg==new_value
		):
		return new_value
	if isinstance(old_value, str) and not qshot._PY3:
		old_value = unicode(old_value, 'latin1')
	if isinstance(new_value, str) and not qshot._PY3:
		new_value = unicode(new_value, 'latin1')
	if old_value == new_value:
		return new_value
	eventlog_entry(
		entity = target,
		attribute_name = key,
		event_type = 'update',
		old_value = old_value,
		new_value = new_value
	)	
	return new_value

def after_commit(session):
	if NO_EVENTS2:
		return
	def _set_ids_names(event, entity):
		event.entity_id   = entity.id
		event.entity_name = entity.code[:127]
		if hasattr(entity, 'projectname'):
			event.projectname = entity.projectname
		if hasattr(entity, 'project_id'):
			event.project_id = entity.project_id
	pending_events = {}
	new_instances = [e for e in EventLog.session.new]
	got_events = False
	for event_type in ('create', 'update', 'set_one2many', 'append_many2many', 'remove_many2many'):
		pending_events[event_type] = [e for e in new_instances if e.event_type==event_type]
		if pending_events[event_type]:
			got_events = True
	if not any([e!=[] for e in pending_events.values()]):
		return
	for event in pending_events['create']:
		if event.ENTITY.code:
			_set_ids_names(event, event.ENTITY)
	for event in pending_events['update']:
		if not event.entity_id:
			if event.ENTITY:
				_set_ids_names(event, event.ENTITY)
	for event in pending_events['set_one2many']:
		if 'unlinked' in event.description:
			if not event.ENTITY:
				event.ENTITY = event.OLD_CHILD
		_set_ids_names(event, event.ENTITY)
	for event in pending_events['append_many2many']:
		_set_ids_names(event, event.ENTITY)
	for event in pending_events['remove_many2many']:
		_set_ids_names(event, event.CHILD_ENTITY) 
	EventLog.commit()

def write_cache(events):
	for event in events:
		if event.entity_type=='Project':
			from qshot.sql.model import Project
			if event.attribute_name in Project._cache_columns:
				cmd = 'python %s/scripts/write_qshot_projects.py' % qshot.PACKAGE_ROOT
				import subprocess
				subprocess.Popen(cmd)
				return True

def eventlog_entry(
	    entity, # type: DeclarativeBase | Base | EntityBase
	    attribute_name, # type str
	    event_type, # type: str
	    old_value, # type str | bool | int | float | datetime | date
	    new_value, # type str | bool | int | float | datetime | date
	):
	if new_value in (None, '') and old_value in (None, '') and event_type != 'create':
		qshot.RAISE_HELL('How did we make it here?')
		return
	entity_type = entity.__tablename__
	if entity_type=='CustomColumn' and isinstance(new_value, (list,tuple)):
		new_value = entity.validate_value('', new_value)
	username = get_user2()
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
	event.ENTITY = entity
	event.add_to_session()
	return event

if SQA_X:
	AttributeExtension = object
else:
	from sqlalchemy.orm import AttributeExtension

_APPEND_EVENT = False

def _install_table_events(TABLES):
	""" Installs event listeners for table-level events. Called by qshot.sql.model"""
	for cls in (TABLES.values()):
		columns = cls.__table__._columns
		if hasattr(columns, '_data'):  # SqlAlchemy 1.3x
			column_names = list(columns._data.keys())
		elif SQA_1_4:  # SqlAlchemy 1.4x
			column_names = [k for k, col in columns._collection]
		elif SQA_2:  # SqlAlchemy 2.x
			column_names = [name for name, col, metrics in columns._collection]

		for k in column_names:
			col = getattr(cls, k.replace(' ', '_'))
			if not hasattr(col, 'info') or col.info.get('no_events') is not True:
				_install_event(col, 'set', set_)

if not getattr(__main__, 'CREATING_DATABASE', False):
	sqlalchemy.event.listen(sqlalchemy.orm.mapper, 'before_insert', before_insert)
	sqlalchemy.event.listen(sqlalchemy.orm.mapper, 'before_update', before_update)
