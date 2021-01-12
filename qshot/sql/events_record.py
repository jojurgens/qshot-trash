from __future__ import print_function

import time
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql.base import DeclarativeBase
DISABLE_META_COLUMN = True


ATTRIBUTE_KEYS = {
	'asset_id':             1,
    'assets':               2,
    'audio':                3,
    'audio_offset':         4,
    'author':               5,
    'code':                 6,
    'content':              7,
    'cut_duration':         8,
    'cut_in':               9,
    'cut_out':             10,
    'days':                11,
    'edit_in':             12,
    'edit_out':            13,
    'equal_length':        14,
    'file_created':        15,
    'file_date':           16,
    'layer':               17,
    'length':              18,
    'length_xsheet':       19,
    'link_type':           20,
    'local_purged':        21,
    'master':              22,
    'moved':               23,
    'name':                24,
    'newest':              25,
    'notes':               26,
    'oldest':              27,
    'path':                28,
    'path_base':           29,
    'path_root':           30,
    'project_id':          31,
    'retired':             32,
    'rotate':              33,
    'sched_date':          34,
    'sched_unit':          35,
    'seqname':             36,
    'sequence':            37,
    'sequence_id':         38,
    'shot_id':             39,
    'shots':               40,
    'size_bytes':          41,
    'source_in':           42,
    'source_out':          43,
    'status':              44,
    'step':                45,
    'tagstr':              46,
    'tasks':               47,
    'type':                48,
    'usernames':           49,
    'users':               50,
	'slatenames':          51,
	'size':                52,
	'bid_days':            53,
	'snapshot':            54,
	'worked':              55,
	'comment':             56,
	'file_exists':         57,
	'age_difference':      58,
	'assetnames':          59,
	'status_changed':      60,
	'sm_cameradata':       61,
	'entity_id':           62,
	'file_size':           63,
	'file_modified':       64,
	'missing_frameranges': 65,
	'closed':              66,
	'cutlist_id':          67,
	'order':               68,
	'duration':            69,
	'scene_id':            70,
	'status_changed_by':   71,
	'schema_id':           72,
	'note_id':             73,
	'frame':               74,
	'version_id':          75,
	'primary_owner_name':  76,
    'shotname':            77,
	}


RAW = False

class EventLog(DeclarativeBase):
	__tablename__ = 'eventlog'
	_SESSION = None
	_ENTITIES = []
	_force_project = None # maya backwards compatibility hack

	id = sq.Column(sq.Integer, primary_key=True)
	user           = sq.Column(sq.String(128), nullable=True)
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
			import qshot.sql.session
			cls._SESSION = qshot.sql.session.EVENTLOG_SESSION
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

	@sq.orm.validates('attribute_name')
	def validate_attribute_name(self, key, value):
		self.attribute_id = ATTRIBUTE_KEYS.get(value)
		return value

	@sq.orm.validates('entity_name')
	def validate_attribute_name(self, key, value):
		if value:
			return value[:127]
		return value

	@sq.orm.validates('entity_type')
	def validate_entity_type(self, key, value):
		import qshot.sql.model as m
		self.table_id = m.TABLE_IDS.get(value)
		return value

	@sq.orm.validates('description', 'old_value', 'new_value', 'meta')
	def validate_attribute_name(self, key, value):
		if isinstance(value, basestring) and len(value)>2047:
			value = value[:2047]
		return value