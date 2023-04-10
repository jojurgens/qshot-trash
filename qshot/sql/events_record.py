from __future__ import print_function, absolute_import
from qshot.qsix import basestring

import time
from . import _sqlalchemy_imports as sq
from .base import DeclarativeBase
from qshot.qsix import basestring
DISABLE_META_COLUMN = True
from .config import ATTRIBUTE_KEYS, TABLE_IDS

RAW = False
if qshot.TYPE_CHECKING:
	import sqlalchemy.orm.session

class EventLog(DeclarativeBase):
	__tablename__ = 'eventlog'
	_SESSION = None
	_ENTITIES = []
	_force_project = None # maya backwards compatibility hack

	id = sq.Column(sq.Integer, primary_key=True)
	user           = sq.Column(sq.String(128), nullable=True)

	# @2023-04-10 deprecating description
	description    = sq.Column(sq.VARCHAR(2048), nullable=True)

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
	if not DISABLE_META_COLUMN:
		meta           = sq.Column(sq.VARCHAR(2048))
	entity_id      = sq.Column(sq.Integer, nullable=True, index=True)
	projectname    = sq.Column(sq.String(64), nullable=True)
	project_id     = sq.Column(sq.Integer, nullable=True, index=True)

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
		del(cls._ENTITIES[:])

	# ---------------------------------------------

	def _get_session(cls):
		if not cls._SESSION:
			from . import session
			cls._SESSION = session.EVENTLOG_SESSION
		return cls._SESSION

	_get_session = classmethod(_get_session)  # type: ignore # reportGeneralTypeIssues

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	session = _ClassProperty(_get_session, None) # type: sqlalchemy.orm.session.Session # type: ignore


	@classmethod
	def columns(class_):
		from sqlalchemy.orm import class_mapper
		columns = dict((prop.key, prop) for prop in class_mapper(class_).iterate_properties)
		return columns

	# ---------------------------------------------

	@classmethod
	def query(cls):
		return cls.session.query(EventLog)

	@sq.orm.validates('attribute_name')
	def validate_attribute_name(self, key, value):
		self.attribute_id = ATTRIBUTE_KEYS.get(value)
		return value

	@sq.orm.validates('entity_name')
	def validate_entity_name(self, key, value):
		if value:
			return value[:127]
		return value

	@sq.orm.validates('entity_type')
	def validate_entity_type(self, key, value):
		self.table_id = TABLE_IDS.get(value)
		return value

	@sq.orm.validates('description')
	def validate_description(self, key, value):
		# @2023-04-10 deprecating description
		# Deprecated column - takes up way too much disk space
		import qshot
		qshot.RAISE_HELL('EventLog.description')
		return ''

	@sq.orm.validates('old_value', 'new_value')
	def validate_value(self, key, value):
		if isinstance(value, basestring) and len(value)>2047:
			value = value[:2047]
		return value