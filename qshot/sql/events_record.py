import time
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql.base import DeclarativeBase


ATTRIBUTE_KEYS = {
    'asset_id':           1,
    'assets':             2,
    'audio':              3,
    'audio_offset':       4,
    'author':             5,
    'code':               6,
    'content':            7,
    'cut_duration':       8,
    'cut_in':             9,
    'cut_out':           10,
    'days':              11,
    'edit_in':           12,
    'edit_out':          13,
    'equal_length':      14,
    'file_created':      15,
    'file_date':         16,
    'layer':             17,
    'length':            18,
    'length_xsheet':     19,
    'link_type':         20,
    'local_purged':      21,
    'master':            22,
    'moved':             23,
    'name':              24,
    'newest':            25,
    'notes':             26,
    'oldest':            27,
    'path':              28,
    'path_base':         29,
    'path_root':         30,
    'project_id':        31,
    'retired':           32,
    'rotate':            33,
    'sched_date':        34,
    'sched_unit':        35,
    'seqname':           36,
    'sequence':          37,
    'sequence_id':       38,
    'shot_id':           39,
    'shotname':          30,
    'shots':             40,
    'size_bytes':        41,
    'source_in':         42,
    'source_out':        43,
    'status':            44,
    'step':              45,
    'tagstr':            46,
    'tasks':             47,
    'type':              48,
    'usernames':         49,
    'users':             50}

RAW = False

class EventLog(DeclarativeBase):
	__tablename__ = 'eventlog'
	_SESSION = None
	_ENTITIES = []

	id = sq.Column(sq.Integer, primary_key=True)
	user           = sq.Column(sq.String(128), nullable=True)
	description    = sq.Column(sq.VARCHAR(2048), nullable=True)

	event_type     = sq.Column(sq.String(64), nullable=True)
	entity_type    = sq.Column(sq.String(64), nullable=True)
	table_id       = sq.Column(sq.String(64), nullable=True)
	entity_name    = sq.Column(sq.String(128), nullable=True)
	attribute_name = sq.Column(sq.String(64), nullable=True)
	attribute_id   = sq.Column(sq.Integer, nullable=True, index=True)
	old_value      = sq.Column(sq.VARCHAR(2048), nullable=True)
	new_value      = sq.Column(sq.VARCHAR(2048), nullable=True)

	created_at     = sq.Column(sq.DateTime, nullable=True)
	created_by     = sq.Column(sq.String(128), nullable=True)
	meta           = sq.Column(sq.VARCHAR(2048))
	entity_id      = sq.Column(sq.Integer, nullable=True, index=True)
	projectname    = sq.Column(sq.String(64), nullable=True)
	project_id     = sq.Column(sq.Integer, nullable=True, index=True)
##	from_shotgun   = sq.Column(sq.Boolean)

##	def __init__(self, *args, **kwargs):
##		super(EventLog, self).__init__(*args, **kwargs)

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


	@sq.orm.validates('attribute_name')
	def validate_attribute_name(self, key, value):
		self.attribute_id = ATTRIBUTE_KEYS.get(value)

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

		return value

	@sq.orm.validates('entity_type')
	def validate_entity_type(self, key, value):
		import qshot.sql.model as m
		self.table_id = m.TABLE_IDS.get(value)
		return value