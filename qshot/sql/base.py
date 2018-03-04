# -*- coding: utf-8-*-
from __future__ import print_function
__all__ = ['RequiredFieldMissing', 'Base', 'EntityBase', 'ProjectLink_mixin',
           'SequenceLink_mixin', 'ShotLink_mixin', 'Thumbnail_mixin']

import os, time
import warnings
import datetime as dt
from sqlalchemy.orm.collections import InstrumentedList

import qshot
from qshot import ArgumentError
import qshot.config
import qshot.lib.helpers as h
from qshot.lib.error_handling import ERROR

import qshot.sql
from qshot.sql import whore, capitalize
import _sqlalchemy_imports as sq
import helpers as sqh

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
_LOG = qshot.loggers.register_logger(_LOGNAME)

if qshot.sql.FLASK_SQA_HACK:
	# Use flask_sqlalchemy instead of Qshot's butt ugly session system.
	# Still only testing this. Events not supported
	tm = time.time()
	##if USE_FLASK:
	##	import flask
	##	FLASK_APP = flask.Flask('qshot')
	##	print('DB FLASK', round(time.time()-tm, 3))

	import _flask_sqlalchemy as flsqa
	FLASK_APP = flsqa.App()
	# http://flask-sqlalchemy.pocoo.org/2.3/config/
	FLASK_APP.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:a@localhost:3306/qshot4'
	FLASK_APP.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

	FLASK_SQA = flsqa.SQLAlchemy(FLASK_APP)
	FLASK_SQA.init_app(FLASK_APP)
	DeclarativeBase = FLASK_SQA.Model
	print('setup flask_sqlalchemy', round(time.time()-tm, 3))
else:
	DeclarativeBase = sq.declarative_base()


class RequiredFieldMissing(Exception):
	"""Raised when attempting to commit a record with required values not set
	(usually ``project`` and ``code``)."""
	pass

### ------------------------------------------------------------------------------


class Base(object):
	_SESSION = []
	EXCEPTION_CALLBACK = None

	id = sq.Column(sq.Integer, primary_key=True,
				   doc='The record\'s primary key',
	               info={'no_events': True})

	code = sq.Column(sq.String(256),
					 doc=('String(256) - The entity\'s name. This is required on '
	                      'all entity types,  and usually must be unique on a per '
	                      'project basis. Lower case is reccomended.'))

	created_by_str = sq.Column(sq.String(64), nullable=True, info={'no_events': True})
	updated_by_str = sq.Column(sq.String(64), nullable=True, info={'no_events': True})
	created_at     = sq.Column(sq.DateTime,   nullable=True, info={'no_events': True})
	updated_at     = sq.Column(sq.DateTime,   nullable=True, info={'no_events': True})

	# todo: retired default value, not nullable
	retired	= sq.Column(sq.Boolean, nullable=False, default=0,
	                    doc = ('If 1, record should be considered deleted. '
	                           'If 2, record should be omitted from most queries.'))


	@sq.declared_attr
	def created_by_id(cls):
		return cls._one_to_many__remote_id('created_by', whore('User'))

	@sq.declared_attr
	def created_by(cls):
		return sq.relationship(whore('User'),
							   primaryjoin = '%s.created_by_id==%s.id' % (whore(cls.__tablename__), whore('User')),
							   post_update = True,
							   uselist=False)

	@sq.declared_attr
	def updated_by_id(cls):
		return cls._one_to_many__remote_id('updated_by', whore('User'))

	@sq.declared_attr
	def updated_by(cls):
		return sq.relationship(whore('User'),
							   primaryjoin = '%s.updated_by_id==%s.id' % (whore(cls.__tablename__), whore('User')),
							   post_update = True, uselist=False)


	@classmethod
	def _one_to_many__remote_id(cls, code, other_side):
		name =  '%s.%s_id' % (whore(cls.__tablename__), code)
		return sq.Column(code+'_id', sq.Integer,
						 sq.ForeignKey(other_side+'.id', use_alter=True,
									   name=name))



	def __init__(self, **kwargs):
		_LOG.debug('')
		columns = self.__table__.columns._data
		self.DATA = self.__dict__

		for k, v in kwargs.items():
			# sq.Column config for each entry passed as named argument
			# Note that sq.backref attrs are not included
			column = columns.get(k)
			if column is not None and column.info.get('join'):
				self._set_joined_attr(k, v)
			else:
				setattr(self, k, v)

		# auto set auditing columns
		# maybe move this to insert event?
		if 'created_at' not in kwargs:
			self.created_at = dt.datetime.now()

		if self.retired is None:
			# sq.Column 'retired' cannot be null
			self.retired = 0
		#if 'created_by' not in kwargs:
		if 'created_by_str' in columns and 'created_by_str' not in kwargs:
			self.created_by_str = qshot.LoggedInUser.name


	def _set_joined_attr(self, key, value):
		columns = self.__table__.columns._data
		column = columns.get(key)
		if isinstance(value, (list, tuple)):
			if not value:
				setattr(self, key, None)
				return
			join_str = columns[key].info['join']
			join_list = []
			for i, linked_entity in enumerate(value):
				if not isinstance(linked_entity, basestring):
					join_list.append(str(linked_entity))
				else:
					join_list.append(linked_entity)

				setattr(self, key, join_str.join(join_list))
		else:
			setattr(self, key, value)

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		columns = self.__table__.columns._data
		column = self.__table__.columns._data.get(key)
		if column is not None and column.info.get('join'):
			self._set_joined_attr(key, value)
		else:
			setattr(self, key, value)

	def get(self, key, default=None):
		'''Safely get relatives *without* firing any requests'''
		return self.__dict__.get(key, default)

	@sq.orm.reconstructor
	def init_on_load(self):
		self.DATA = self.__dict__

	@property
	def entity_type(self):
		return self.__tablename__


	def extract(self, extract_thumbnails=True):
		'''Attempt to extract all data to a dict containg no SqlAlchemy classes.
		This should be safe for pickling and deepcopy.'''
		# ERROR: Version.render_passes > str
		data = {'id': self.id, 'entity_type': self.__tablename__.capitalize()}

		keys = sorted(self.__dict__.keys())
		for k in keys:
			if k=='notes' and self.notes:
				data['notes'] = [n.extract() for n in self.notes]
			if isinstance(self.__dict__[k], InstrumentedList):
				#prinxt 'A', k
				data[k] = []
				for linked_entity in self.__dict__[k]:
					linked_extracted = linked_entity.extract(extract_thumbnails=extract_thumbnails)
					data[k].append(linked_extracted)

			elif k not in ('DATA', '_sa_instance_state', '_cached_data'):
				if isinstance(self.__dict__[k], long):
					data[k] = int(self.__dict__[k])
				else:
					data[k] = self.__dict__[k]
		del(keys, k)

		if '_thumbnail' in data and extract_thumbnails:
			data['thumbnail'] = qshot._extract_thumbnail(data, sql=True)

		if '_note_count' in data:
			if data['_note_count']:
				data['note_count'] = eval(data['_note_count'])
			else:
				data['note_count'] = {}
			del(data['_note_count'])

		if data.get('project_id') \
		   and self.__tablename__ not in ('Candidate','Project'):
			data['project'] = self.project.extract(extract_thumbnails=extract_thumbnails)
			return data

		return data


##	def _serialize(self, encoder=BaseEncoder(), **kwargs):
##		"""https://github.com/silenius/sautils/blob/master/serializers.py"""
##		data = {}
##
##		include_columns = kwargs.get('include_columns')
##		exclude_columns = kwargs.get('exclude_columns')
##
##		include_relations = kwargs.get('include_relations')
##		exclude_relations = kwargs.get('exclude_relations')
##
##		if exclude_columns is None and include_columns is None:
##			raise ValueError('You must specify either include_colums or '
##						     'exclude_columns')
##
##		if exclude_relations is None and include_relations is None:
##			raise ValueError('You must specify either include_relations or '
##						     'exclude_relations')
##
##		# Iterate on all MapperProperty objects.
##		# A mapped column is represented as an instance of ColumnProperty and a
##		# relationship() is represented as an instance of RelationshipProperty.
##		for prop in self.mapper.iterate_properties:
##			# An object attribute that corresponds to a table column
##			# Public constructor is the orm.column_property() function.
##			if isinstance(prop, orm.properties.ColumnProperty) and\
##			   ((include_columns is True or (not include_columns in (None, False) and prop.key in include_columns)) or\
##				(include_columns is None and (exclude_columns is not None and prop.key not in exclude_columns))):
##				data[prop.key] = encoder(getattr(self.obj, prop.key))
##
##			# An object property that holds a single item or list of items that
##			# correspond to a related database table.
##			elif isinstance(prop, orm.properties.RelationshipProperty) and\
##				 ((include_relations is True or (not include_relations in (None, False) and prop.key in include_relations)) or\
##				  (include_relations is None and (exclude_relations is not None and prop.key not in exclude_relations))):
##				obj = getattr(self.obj, prop.key)
##
##				# A many-to-many relationship (secondary=)
##				if isinstance(obj, orm.collections.InstrumentedList):
##					data[prop.key] = [self.__class__(i).dict(encoder,
##										                     include_columns=True,
##										                     include_relations=False) for i in obj]
##				elif isinstance(obj, orm.dynamic.AppenderMixin):
##					# TODO
##					pass
##				elif isinstance(obj, orm.dynamic.AppenderQuery):
##					# TODO
##					pass
##				elif obj is not None:
##					data[prop.key] = self.__class__(obj).dict(encoder,
##										                      include_columns=True, include_relations=False)

	# ---------------------------------------------

	def __session(): pass

	def _get_session(cls):
		if not cls._SESSION:
			_LOG.debug('init session')
			import qshot.sql.session
			_LOG.debug('init session 1')
			cls._SESSION.append(qshot.sql.session.SESSION)
			_LOG.debug('init session: '+str(cls._SESSION).split(' ')[-1][:-1])

		import qshot.sql
		if qshot.sql.PRINT_SESSION_ID:
			print('get', str(cls._SESSION).split(' ')[-1][:-1])

		return cls._SESSION[0]

	_get_session = classmethod(_get_session)

	@classmethod
	def _replace_sessions(cls, exception=None, print_=True,
	                      caller='Base._replace_sessions'):
		assert not isinstance(exception, basestring), TypeError
		assert isinstance(caller, basestring), TypeError
		assert isinstance(print_, bool), TypeError
		return sqh.replace_sessions(caller, print_=print_, exception=exception)

	class _Session(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	session = _Session(_get_session,None)

	@classmethod
	def scoped_session(cls):
		import qshot.sql.session
		session = qshot.sql.session(scoped=True)
		return session

	@classmethod
	def commit(cls, auto_reconnect=True, quiet=False,
	           catch_errors=qshot.sql.CATCH_SQL_COMMIT_ERRORS,
	           events = None):
		"""
		Shortcut to ``session.commit`` - with some basic error handling that
		will create a new session if the commit fails. This is pretty important
		when running in a web app or desktop gui, since nothing will work as long
		as we have a dirty session.
		"""
		if events is not None:
			# Todo: Make sure no events are saved, delete those that have been created?
			import qshot.sql.events
			current_event_state = qshot.sql.events.NO_EVENTS2
			qshot.sql.events.NO_EVENTS2 = not events

		if hasattr(cls.session, 'DONT_EVEN_THINK_ABOUT_IT'):
			# Cheap hack to make absolutely sure that nothing is committed by
			# accident during debug
			return

		if not catch_errors:
			# Commit right away and deal with errors yourself, instead of trying
			# to keep things alive
			cls.session.commit()
		else:
			try:
				cls.session.commit()
			except Exception as err:
				# Oh darn. Attempt to replace the session so that we can continue
				# running.
				print('session commit error: %s' % repr(err))
				import qshot
				if not quiet \
				   and qshot.sql.USE_SESSION_ERROR_CALLBACK \
				   and qshot.sql.EXCEPTION_CALLBACK:
					# Do stuff such as displaying a message box in the gui
					# informing the user that the database got sick
					qshot.sql.EXCEPTION_CALLBACK('commit', err)

				if auto_reconnect:
					cls._replace_sessions(caller='commit', exception=err)

		if events is not None:
			qshot.sql.events.NO_EVENTS2 = current_event_state


	def add_to_session(self, commit=False):
		"""Equivalent to doing ``self.session.add(self)``"""
		self.session.add(self)
		if commit:
			self.commit()

	def __query(): pass



	@classmethod
	def query(cls, *args, **kwargs):
		# "C:\Python2x\Lib\site-packages\sqlalchemy\engine\default.py" do_execute
		#if cls._SESSION and kwargs.get('precommit') is not False:
		if cls._SESSION \
		   and kwargs.get('precommit') is not False \
		   and not kwargs.get('scoped'):
			"""
			Use session.commit() before fetching data where you must be certain
			that you have the latest version of each record.

			This is currently the default, but should be changed to optional.
			"""
			tm = time.time()
			cls.commit()

			if time.time()-tm > 1:
				print('SESSION COMMIT TAKING TOO LONG', round(time.time()-tm, 4))

		# assert that user isnt passing filters to query - eg Table.query(Table.id==1)
		if any([isinstance(a, sq.expression._BinaryExpression) for a in args]):
			raise TypeError("Can't pass filter arguments to query.")

		if kwargs.get('scoped'):
			session = cls.scoped_session()
		else:
			session = cls.session

		# create the query
		#try:
		if args: # passing columns or whatever
			query = session.query(*args)
		else:
			query = session.query(cls)
##		except Exception as err:
##			ERROR(err)
##			return

		if not kwargs.get('retired') is True:
			query = query.filter(cls.retired==0)

		for wrong, right in (('joined_load','joinedload'),
		                     ('lazy_load','lazyload')):
			if wrong in kwargs:
				raise ArgumentError("Unknown argument: '%s'. Maybe you meant '%s'?" % (wrong, right))

		if kwargs.get('order_by'):
			if isinstance(kwargs['order_by'], basestring):
				query = query.order_by(kwargs['order_by'])
			else:
				query = query.order_by(*kwargs['order_by'])

		for what, function in (('joinedload', sq.orm.joinedload),
							   ('lazyload', sq.orm.lazyload)):
			if kwargs.get(what):
				load_options = kwargs[what]
				if isinstance(load_options, basestring):
					load_options = [load_options]

				if load_options==-1: # no_value break
					print('no_value break')
				elif load_options != qshot.NO_VALUE:
					for name in load_options:
						query = query.options(function(name))

		#query.all = None
		return query


	def _session_is_active(self):
		try:
			self._SESSION[0].is_active()
			return True
		except:
			return False

	@classmethod
	def query(cls, *args, **kwargs):
		"""
		    :param bool precommit:
		    :param bool scoped:
		    :param list/str defer:
		    :param list/str undefer:
		    :param bool retired:
		    :param list/str joinedload:
		    :param list/str lazyload:
		    :param list/str order_by:

		"""
		# assert that user isn't passing filters to query - eg Table.query(Table.id==1)
		if any([isinstance(a, sq.expression._BinaryExpression) for a in args]):
			raise TypeError("Can't pass filter arguments to query.")

		if cls._SESSION and not cls._SESSION[0].is_active:
			cls._replace_sessions(caller='query', print_=True)

		if cls._SESSION and not kwargs.get('scoped'):
			if kwargs.get('precommit') is not False:
				"""
				Use session.commit() before fetching data where you must be certain
				that you have the latest version of each record.

				This is currently the default, but should be changed to optional.
				"""
				tm = time.time()
				cls.commit(quiet=True)

				if time.time()-tm > 1:
					print('Session precommit taking too long', round(time.time()-tm, 4))
			else:

				if qshot.sql.CHECK_CONNECTION_BEFORE_QUERY and not qshot.database_config.sqlite:
					# Hacky way to test for broken SQL connections before executing a query.
					# We need to ensure that connection hasn't timed out - which isn't covered
					# by session.is_active.
					try:
						cls._SESSION[0].execute("SHOW PROCESSLIST")
					except Exception as err:
						# Create new session. No point committing, since it's - you know - new
						cls._replace_sessions(caller='query', exception=err)

		# use existing session or create scoped one
		session = cls.scoped_session() if kwargs.get('scoped') else cls.session

		# convert string args to list
		for k in ('defer', 'undefer', 'joinedload', 'lazyload', 'order_by'):
			if k in kwargs:
				v = kwargs[k]
				if v == -1:
					raise qshot.ArgumentError(k)
				elif 'InstrumentedAttribute' in str(type(v)):
					kwargs[k] = [v]
				elif v == qshot.NO_VALUE:
					raise Exception('v == qshot.NO_VALUE')
				elif v is None or v=='':
					kwargs.pop(k)
				elif not isinstance(kwargs.get(k), (list,tuple)):
					kwargs[k] = [v]

		# create the query
		if args: # passing columns or whatever
			query = session.query(*args)
		else:
			query = session.query(cls)

		if not kwargs.get('retired'):
			query = query.filter(sq.or_(cls.retired != True, cls.retired == None))

		if kwargs.get('order_by'):
			query = query.order_by(*kwargs['order_by'])

		for wrong, right in (('joined_load','joinedload'), ('lazy_load','lazyload')):
			# can never remember how to write joinedload, lazyload, so just allow both
			if wrong in kwargs:
				if right in kwargs:
					raise ArgumentError("Both versions of argument in use: '%s' and '%s'" % (wrong, right))
				else:
					kwargs[right] = kwargs.pop(wrong)

		for what, function in (('defer', sq.orm.defer),
							   ('undefer', sq.orm.undefer)):
			if kwargs.get(what):
				for value in kwargs[what]:
					query = query.options(function(value))

		for what, function in (('joinedload', sq.orm.joinedload),
							   ('lazyload', sq.orm.lazyload)):
			if kwargs.get(what):
				load_options = kwargs[what]
				for name in load_options:
					# hm, do we have to add one at a time?
					query = query.options(function(name))
		return query


	@classmethod
	def query_include_retired(cls, *args, **kwargs):
		'''By default, retired entities are excluded from all queries. Not here.'''
		if any([isinstance(a, sq.expression._BinaryExpression) for a in args]):
			raise TypeError("Can't pass filter arguments to query.")
		query = cls.query(retired=True, *args, **kwargs)
		return query


	@classmethod
	def exclude_omit(cls):
		return sq.or_(cls.status != 'omt', cls.status == None)


	@classmethod
	def _query_default_order_by(cls, query):
		if hasattr(cls, 'code'):
			return query.order_by(cls.code)
		return query


	@classmethod
	def find(cls, *filters, **kwargs):
		tm = time.time()

		query = cls.query(**kwargs).filter(*filters)
		query = cls._query_default_order_by(query)
		result = query.all()

		_LOG.info('SQL Query: found %i %s%s in %s seconds'
					  % (len(result), cls.__tablename__, ('','s')[len(result)>1],
						 round(time.time()-tm, 4)))

		return result

	@classmethod
	def find_by(cls, **kwargs):
		tm = time.time()

		query = cls.query(**kwargs).filter_by(**kwargs)
		query = cls._query_default_order_by(query)
		result = query.all()

		_LOG.info('SQL Query: found %i %s%s in %s seconds'
					  % (len(result), cls.__tablename__, ('','s')[len(result)>1],
						 round(time.time()-tm, 4)))

		return result


	@classmethod
	def find_one(cls, *filters, **kwargs):
		return cls.query_include_retired(**kwargs).filter(*filters).one()

	@classmethod
	def find_columns(cls, fields, filters, order_by=None, return_query=False): # NOT IN MUCH USE!
		"""
		Returns a list of dicts with column names/values from records matching filters.::

		   >>> Q = Sequence
		   >>> Q.find_columns(Q.code,
		   ...                Q.projectname=='big_buck_bunny')
		   [u'08_a-team', u'09_tree_trunk']
		   >>> Q.find_columns([Q.code, Q.title],
		   ...                [Q.projectname=='big_buck_bunny',
		   Q.code.like('%08%')])
		   [{'code': u'08_a-team', 'title': None}]

		"""
		tm = time.time()
		if not isinstance(fields, (list, tuple)):
			fields = fields,
		if not isinstance(filters, (list, tuple)):
			filters = filters,
		if order_by and not isinstance(order_by, (list, tuple)):
			order_by = order_by,

		query = cls.query(*fields).filter(*filters)
		if order_by:
			query = query.order_by(*order_by)
		else:
			query = query.order_by(cls.code)
		if return_query:
			return query

		if len(fields)==1:
			result = [linked_entity[0] for linked_entity in query]
		else:
			result = []
			for linked_entity in query:
				row = dict((k,v) for k,v in linked_entity.__dict__.items() if k != '_labels')
				result.append(row)

		_LOG.info('SQL Query: found %i records in %s seconds'
				  % (len(result), round(time.time()-tm, 4)))

		return result

	def __misc(): pass

	@classmethod
	def columns(class_, relationships=True, columns=True):
		'''Return dict of column names and ColumnProperty instances.
		::

		   >>> column = Asset.columns()['code']
		   >>> column
		   <sqlalchemy.orm.properties.ColumnProperty object at 0x030D8770>
		   >>> column.columns
		   [Column('code', String(length=256), table=<Asset>)]
		'''
		#for col in model._sa_class_manager.mapper.mapped_table.columns:
		from sqlalchemy.orm import class_mapper

		result = {}
		for prop in class_mapper(class_).iterate_properties:
			if prop.strategy_wildcard_key == 'relationship':
				if relationships:
					result[prop.key] = prop
			elif prop.strategy_wildcard_key == 'column':
				if columns:
					result[prop.key] = prop
			else:
				raise TypeError(prop.strategy_wildcard_key)

		return result


	@classmethod
	def _instrumented_attributes(class_):
		svette = {}
		for k in dir(class_):
			attr = getattr(class_, k)
			if 'InstrumentedAttribute' in str(type(attr)):
				svette[k] = attr
		return svette


	@classmethod
	def _get_column_info(cls, column=None, detailed=False, print_=False):
		'''
		Returns dict with various info about each column on the table, or for
		one specific column. ::

		   >>> m.Asset._get_column_info('code')
		   {'name': 'code', 'type': 'String'}
		   ...
		   >>> m.Asset._get_column_info('shots')
		   {'name': 'shots',
		   'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
		   'type': 'many_to_many'}
		   ...
		   >>> m.Asset._get_column_info('shots', detailed=True)
		   {'collection': 'list',
		   'default': None,
		   'many_to_many': True,
		   'name': 'shots',
		   'nullable': False,
		   'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
		   'type': 'RelationshipProperty',
		   'uselist': True}
		'''
		import qshot.sql.util.introspect as introspect
		if column:
			data = introspect.get_column_metadata(cls, column, detailed)
		else:
			data = introspect.get_table_metadata(cls, detailed)

		if print_:
			import pprint
			print(pprint.pformat(data))
		else:
			return data

	@classmethod
	def get_column_info_all(cls):
		data = {}
		for c in cls.columns():
			data[c] = cls.get_column_info(c)
		return data

	def _validate_int(self, key, set_zero_to_none=False):
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if isinstance(value, basestring):
			value = int(value)
		return value


	def _validate_float(self, value, set_zero_to_none=False):
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if isinstance(value, basestring):
			return float(value.replace(',','.'))
		return value


	def _validate_int(self, value, set_zero_to_none=False):
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if value=='None': # bug, fix later (happened in Project Details form)
			warnings.warn("int is 'None'")
			if set_zero_to_none:
				return None
			return 0
		if isinstance(value, basestring):
			value = int(value)
		return value


	def _validate_float(self, value, set_zero_to_none=False):
		if not value:
			if set_zero_to_none:
				return None
			return 0
		if value=='None': # possible bug, though not seen yet
			warnings.warn("float is 'None'")
			if set_zero_to_none:
				return None
		if isinstance(value, basestring):
			return float(value.replace(',','.'))
		return value


class EntityBase(Base):
	_auto_set_code = True
	_force_project = False

	# TODO: EntityBase.__init__ not touched
	def __init__(self, code='', project=None, **kwargs):
		super(EntityBase, self).__init__(**kwargs)

		columns = self.__table__.columns._data

		# Always set project first, since we *may* need it when validating code (ProjectFile, for example)
		if project:
			if 'project_id' in columns:
				if not isinstance(project, EntityBase) and project.__tablename__=='Project':
					raise TypeError("'project' must be instance of Project")
				self.project = project
			else:
				raise ValueError('%s has no relations to Project' % self.__tablename__)

		if code:
			if 'code' in columns:
				self.code = code
			else:
				raise ValueError("This table doesn't have a 'code' column")



	@sq.orm.reconstructor
	def init_on_load(self):
		super(EntityBase, self).init_on_load()
		self.ID = _set_id(self.__tablename__, self.__dict__)

	def __repr__(self):
		return u"%s(code='%s', id=%s)"\
	           % (self.__class__.__name__, self.code, self.id)
	__str__ = __repr__


	@property
	def thumbnail(self):
		return qshot._extract_thumbnail(self, sql=True)


def _set_id(entity_type, data):
	ID = {'type': entity_type, 'id': data['id']}
	if 'code' in data:
		ID['code'] = data['code']
	if 'projectname' in data:
		ID['projectname'] = data['projectname']
	elif 'name' in data:
		ID['name'] = data['name']
	return ID


class ProjectLink_mixin(object):
	'''
	All SqlAlchemy entity classes that are linked to projects inherit this class.

	Adds a ``project_key`` ``sq.ForeignKey`` column to the entity in question, and a
	``project`` property that allows us to access the related project.

	A corresponding ``sq.backref`` field is created on the Project class. For
	example, ``Shot`` will have an attribute named ``project``, and the Project
	class will get a corresponding ``shots`` attribute.

	Note that neither the ``project`` attribute or the ``sq.backref`` ``shots``
	(or similar) exist in the database. They are created magically by SqlAlchemy.

	Additionally, each entity type will have a ``projectname`` attribute, which
	is set automatically when an entity is linked to a project. This is mainly
	to help with doing raw SQL queries without having to do joins. Note that if
	the project itself is renamed, the ``projectname`` values must be updated manually.
	'''
	_force_project = True

	projectname = sq.Column(sq.Unicode(64), nullable=True)

	# todo: maybe we should use have corresponding column on project - ie Project.shots <> Shot.project
	# lazy though
	@sq.declared_attr
	def project_id(cls):
		return sq.Column('project_id', sq.Integer,
						 sq.ForeignKey(whore('Project.id'), use_alter=True,
									   name='fk_'+cls.__tablename__+'_project_id'))

	@sq.declared_attr
	def project(cls):
		tablename = whore(cls.__tablename__)
		return sq.relationship(whore('Project'),
							   primaryjoin = tablename + '.project_id=='+whore('Project.id'),
							   post_update = True, # for project itself
							   uselist = False,
							   #extension = events.ChildrenAttributeExtension(),
							   backref = h.str_plural(tablename.lower()))


	@sq.orm.validates('project')
	def _validate_project(self, key, project):
		'''sq.validates the given project value'''
		if project in (None, ''):
			if hasattr(self, 'projectname'):
				self.projectname = None
			return None
		if not isinstance(project, EntityBase)\
		   or project.__tablename__ != whore('Project'):
			raise TypeError('project must be an instance of the Project class')
		if hasattr(self, 'projectname'):
			self.projectname = project.code
		#events.set(self, project.id, self.project_id, 'project_id')
		return project


class SequenceLink_mixin(object):
	'''
	All SqlAlchemy entity classes that are linked to sequences (Shot, Version, Take) inherit this class.

	Adds a ``sequence_key`` sq.ForeignKey column to the entity in question, and a
	``sequence`` property that allows us to access the related sequence.

	A corresponding sq.backref field is created on the Sequence class. For example,
	Shot will have an attribute named ``sequence``, and the Sequence class
	will get a corresponding ``shots`` attribute.

	Note that neither the ``sequence`` attribute or the ``sq.backref`` ``shots``
	(or similar) exist in the database. They are created magically by SqlAlchemy.

	Additionally, each entity type will have a ``seqname`` attribute, which
	is set automatically when an entity is linked to a sequence. This is mainly
	to help with doing raw SQL queries without having to do joins. Note that if
	the sequence itself is renamed, the ``seqname`` values must be updated manually.
	'''
	_force_sequence = True

	seqname = sq.Column(sq.Unicode(64), nullable=True)

	@sq.declared_attr
	def sequence_id(cls):
		return sq.Column('sequence_id', sq.Integer,
						 sq.ForeignKey(whore('Sequence.id'), use_alter=True,
									   name='fk_'+cls.__tablename__+'_sequence_id'))

	@sq.declared_attr
	def sequence(cls):
		tablename = whore(cls.__tablename__)
		return sq.relationship(whore('Sequence'),
							   primaryjoin = tablename + '.sequence_id=='+whore('Sequence.id'),
							   post_update = True, # for sequence itself
							   uselist = False,
							   #extension = events.ChildrenAttributeExtension(),
							   backref = h.str_plural(tablename.lower()))


	@sq.orm.validates('sequence')
	def _validate_sequence(self, key, sequence):
		'''sq.validates the given sequence value'''
		if sequence in (None, ''):
			return None
		if not isinstance(sequence, EntityBase) or sequence.__tablename__ != whore('Sequence'):
			raise TypeError('sequence must be an instance of the Sequence class')

		self.seqname = sequence.code
		#events.set(self, sequence.id, self.sequence_id, 'sequence_id')
		return sequence


class ShotLink_mixin(object):
	"""Mixin for entitities that have a *single* shot parent, such as versions"""
	shotname = sq.Column(sq.Unicode(64), nullable=True)

	@sq.declared_attr
	def shot_id(cls):
		return sq.Column('shot_id', sq.Integer,
						 sq.ForeignKey(whore('Shot.id'), use_alter=True,
									   name='fk_'+cls.__tablename__+'_shot_id'))

	@sq.declared_attr
	def shot(cls):
		tablename = whore(cls.__tablename__)
		return sq.relationship(whore('Shot'),
							   primaryjoin = tablename + '.shot_id=='+whore('Shot.id'),
							   post_update = True, # for shot itself
							   uselist = False,
							   #extension = events.ChildrenAttributeExtension(),
							   backref = h.str_plural(tablename.lower()))


	@sq.orm.validates('shot')
	def _validate_shot(self, key, shot):
		'''Validates the given shot value'''
		if shot in (None, ''):
			self.shotname = None
			return None
		if not isinstance(shot, EntityBase) or shot.__tablename__ != whore('Shot'):
			raise TypeError('shot must be an instance of the Shot class')
		self.shotname = shot.code
		#events.set(self, shot.id, self.shot_id, 'shot_id')
		return shot


try:
	# ujson is a lot faster than standard json. msgpack is even faster when it
	# comes to deserializing, but it's not completely reliable
	import ujson as json
except:
	import json

from qshot import Path
import datetime
class Thumbnail_mixin(object):
	"""Mixin for entitities that have thumbnails, dealing with various Json issues"""
	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	_thumbnail2    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	@sq.orm.validates('_thumbnail')
	def _validate_thumbnail(self, key, value):
		if value in ('',{},'None'):
			self._thumbnail2 = None
			return None
		if value is None:
			self._thumbnail2 = None
			return None
		if not value.startswith('{') \
		   or not value.endswith('}'):
			raise Exception('THUMBNAIL FUCK: %s, %s' % (self.__tablename__, self.id))

		data = eval(value)
		data.pop('thumbnail', None)
		data.pop('filmstrip', None)
		for k,v in data.items():
			if isinstance(v, (datetime.date, datetime.datetime)):
				data[k] = str(v)
		text = json.dumps(data)
		data2 = json.loads(text)
		self._thumbnail2 = text
		return value

if __name__=='__main__':
	from qshot.lib.debug import list_callable, list_callable2
	print( list_callable(__file__))
	print( list_callable2(__file__))

