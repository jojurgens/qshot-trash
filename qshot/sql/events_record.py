from __future__ import print_function, absolute_import
from qshot.qsix import basestring

import time
import qshot
from . import _sqlalchemy_imports as sq
from .base import DeclarativeBase
from qshot.qsix import basestring
from .config import ATTRIBUTE_KEYS, TABLE_IDS

RAW = False

class EventLog(DeclarativeBase):
	"""
	ORM model for logging events related to database changes.

	Stores information about changes made to entities, including the user,
	type of change, and the old/new values of attributes.

	Attributes:
		* id: Primary key of the event log.
		* user: User responsible for the change.
		* event_type: Type of event (e.g., insert, update).
		* entity_type: Type of entity being modified.
		* entity_name: Name of the entity.
		* attribute_name: Name of the attribute being modified.
		* old_value: Old value before the change.
		* new_value: New value after the change.
		* created_at: Timestamp of when the event occurred.
		* entity_id: ID of the affected entity.
		* projectname: Name of the project, if applicable.
	"""
	__tablename__ = 'eventlog'
	_session = None
	_ENTITIES = []
	_force_project = None # maya backwards compatibility hack

	id = sq.Column(sq.Integer, primary_key=True)
	user           = sq.Column(sq.String(128), nullable=True)
	# description    = sq.Column(sq.VARCHAR(2048), nullable=True) # deprecated 2023-09-13

	event_type     = sq.Column(sq.String(64), nullable=True)
	entity_type    = sq.Column(sq.String(64), nullable=True)
	table_id       = sq.Column(sq.Integer, nullable=True)
	entity_name    = sq.Column(sq.String(128), nullable=True)
	attribute_name = sq.Column(sq.String(64), nullable=True)
	attribute_id   = sq.Column(sq.Integer, nullable=True, index=True)
	old_value      = sq.Column(sq.VARCHAR(2048), nullable=True)
	new_value      = sq.Column(sq.VARCHAR(2048), nullable=True)

	created_at     = sq.Column(sq.DateTime, nullable=True)
	created_by     = sq.Column(sq.String(128), nullable=True)
	entity_id      = sq.Column(sq.Integer, nullable=True, index=True)
	projectname    = sq.Column(sq.String(64), nullable=True)
	project_id     = sq.Column(sq.Integer, nullable=True, index=True)
	session_name   = sq.Column(sq.String(64))


	def __init__(self, *args, **kwargs):
		super(EventLog, self).__init__(*args, **kwargs)
		self.session_name = qshot._SESSION_NAME

	def add_to_session(self):
		"""
		Adds the current EventLog instance to the session, unless RAW mode is enabled.
		"""
		self._ENTITIES.append(self)
		if not RAW:
			self.session.add(self)

	@classmethod
	def commit(cls):
		"""
		Commits all collected EventLog entries to the database, or inserts them in RAW mode.
		"""
		if not cls._ENTITIES:
			return
		if not RAW:
			cls._session.commit()
		else:
			entries = []
			for x in cls._ENTITIES:
				data = x.__dict__.copy()
				for k in data.keys():
					if k not in cls.columns():
						data.pop(k)
				entries.append(data)
			inserts = cls.__table__.insert(entries)
			cls._session._ENGINE.execute(inserts)
		del(cls._ENTITIES[:])

	# ---------------------------------------------

	def _get_session(cls):
		"""
		Fetches the EventLog session instance, initializing it if necessary.
		"""
		if not cls._session:
			from . import session
			cls._session = session.EVENTLOG_SESSION
		return cls._session

	_get_session = classmethod(_get_session)  # type: ignore # reportGeneralTypeIssues

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	session = _ClassProperty(_get_session, None) # type: sqlalchemy.orm.session.Session # type: ignore


	@classmethod
	def columns(class_):
		"""
		Returns a dict of the column names for the current EventLog model.
		"""
		from sqlalchemy.orm import class_mapper
		columns = dict((prop.key, prop) for prop in class_mapper(class_).iterate_properties)
		return columns

	@classmethod
	def query(cls):
		"""
		Returns a query object for retrieving EventLog entries.
		"""
		return cls.session.query(EventLog)

	@sq.orm.validates('attribute_name')
	def validate_attribute_name(self, key, value):
		"""
		Validates attribute names and assigns attribute_id using the ATTRIBUTE_KEYS dict.
		"""
		self.attribute_id = ATTRIBUTE_KEYS.get(value)
		return value

	@sq.orm.validates('entity_name')
	def validate_entity_name(self, key, value):
		"""
		Truncates entity names if they exceed 127 characters.
		"""
		if value:
			return value[:127]
		return value

	@sq.orm.validates('entity_type')
	def validate_entity_type(self, key, value):
		"""
		Sets table_id based on the entity type using TABLE_IDS dict.
		"""
		self.table_id = TABLE_IDS.get(value)
		return value

	@sq.orm.validates('old_value', 'new_value')
	def validate_value(self, key, value):
		"""
		Truncates attribute values if they exceed 2047 characters.
		"""
		if isinstance(value, basestring) and len(value) > 2047:
			value = value[:2047]
		return value