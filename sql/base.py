# -*- coding: utf-8-*-

import time
import datetime as dt
import qshot
from qshot.sql import whore
from qshot.config import ArgumentError
import qshot.lib.helpers as h
import qshot.sql._sqlalchemy_imports as sq
from sqlalchemy.orm.collections import InstrumentedList
import qshot.sql.config as config
import qshot.sql.helpers as sqh
from qshot.lib.error_handling import ERROR
import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

##if sq.__version__.startswith('0.7'):
##	version = float(sq.__version__[2:])
##	if version < 7.5:
##		raise ImportError(('SqlAlchemy must be version 0.7.5 or higher. '
##			               'Current versions is '+sq.__version__))
##	if version < 7.9:
##		print (('Warning: Only SqlAlchemy 0.7.9 is supported; '
##			    'using ' + sq.__version__))


DeclarativeBase = sq.declarative_base()

ECHO = False
PRINT_SQL = True

### ------------------------------------------------------------------------------

##class SchemaError(BaseException):
##	pass
class RequiredFieldMissing(BaseException):
	pass

### ------------------------------------------------------------------------------


_LOG = qshot.loggers.register_logger(_LOGNAME)
class Base(object):
	#__debug = qshot.loggers.register_logger(_LOGNAME).debug
	_SESSION = []

	id = sq.Column(sq.Integer, primary_key=True)
	code = sq.Column(sq.String(256))

	created_by_str = sq.Column(sq.String(64), nullable=True)
	updated_by_str = sq.Column(sq.String(64), nullable=True)
	created_at = sq.Column(sq.DateTime, nullable=True)
	updated_at = sq.Column(sq.DateTime, nullable=True)

	# todo: retired default value, not nullable
	retired    = sq.Column(sq.Boolean, nullable=False, default=0)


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

		#return cls._one_to_many__relationship('updated_by', 'user')


	@classmethod
	def _one_to_many__remote_id(cls, code, other_side):
		this_side = whore(cls.__tablename__)
		return sq.Column(code+'_id', sq.Integer,
				      sq.ForeignKey(other_side+'.id', use_alter=True,
		                         name='%(this_side)s.%(code)s_id'%locals() ))

##	@classmethod
##	def _one_to_many__relationship(cls, code, other_side):
##		this_side = cls.__tablename__
##		return sq.relationship(other_side,
##		            primaryjoin = '%(this_side)s.%(code)s_id==%(other_side)s.id' % locals(),
##		            post_update = True,
##
##		            uselist=False)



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
##				if isinstance(v, (list, tuple)):
##					join_str = columns[k].info['join']
##					join_list = []
##					for i, linked_entity in enumerate(v):
##						if not isinstance(linked_entity, basestring):
##							join_list.append(str(linked_entity))
##						else:
##							join_list.append(linked_entity)
##
##						self.__dict__[k] = join_str.join(join_list)
##				else:
##					self.__dict__[k] = v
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

			"""	def __setattr__(self, key, value):
					if key not in ('_sa_instance_state','DATA','ID',
								   '_thumbnail_decoded') \
					   and key not in self.__dict__:
						print "Unknown attribute '%s' on %s" % (key, self.__tablename__)
					super(Base, self).__setattr__(key, value)
			"""

			##	def __setattr__(self, key, value):
			##		if key not in ('_sa_instance_state','DATA','ID', '_thumbnail_decoded'):
			##			super(Base, self).__setattr__(key, value)
			##			#self.__dict__[key] = value
			##		elif key in self.__dict__:
			##			#self.__dict__[key] = value
			##			super(Base, self).__setattr__(key, value)
			##		else:
			##			prinxt "Unknown attribute '%s' on %s" % (key, self.__tablename__)
			##			#self.__dict__[key] = value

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
		'''Safely get relatives WITHOUT firing any requests'''
		return self.__dict__.get(key, default)

##	def get(self, key, default=-666666666):
##		if default==-666666666:
##			return self.__dict__[key]
##		return self.__dict__.get(key, default)

	@classmethod
	def columns(class_):
		#for col in model._sa_class_manager.mapper.mapped_table.columns:
		from sqlalchemy.orm import class_mapper
		columns1 = class_.__table__._columns._data
		columns2 = dict((prop.key, prop) for prop in class_mapper(class_).iterate_properties)
		#prinxt [k for k in columns2 if k not in columns1]

		return columns2

	@sq.orm.reconstructor
	def init_on_load(self):
		self.DATA = self.__dict__

	@property
	def entity_type(self):
		return self.__tablename__
		#self._cached_data = {}


##	def keys(self, none_schema=False):
##		if none_schema:
##			return [k for k in self.__dict__.keys() if k !='saod'
##		return self.__table__._columns.keys()
##
##	def values(self, none_schema=False):
##		if none_schema:
##			return [v for k,v in self.__dict__ if k !='saod']
##		return [v for k,v in self.__dict__ \
##		        if k !='saod' and k not in self._none_db_attributes]
##		return self.__table__._columns.keys()
##
##	def keys(self):
##		return self.__table__._columns.keys() # todo: self.__dict__?

	def extract(self):
##		if not self.__tablename__=='Shot':
##			# goddamn, why exactly did we do this cached data thing?
##			# something to do with project/users, wasnt it?
##			# i seriously dont remember
##		if getattr(self, '_cached_data', None):
##			return self._cached_data
		data = {'id': self.id, 'entity_type': self.__tablename__.capitalize()}
		#self._cached_data = data

		keys = sorted(self.__dict__.keys())
		for k in keys:
			if k=='notes' and self.notes:
				data['notes'] = [n.extract() for n in notes]
			if isinstance(self.__dict__[k], InstrumentedList):
				#prinxt 'A', k
				data[k] = []
				for linked_entity in self.__dict__[k]:
##					if linked_entity._cached_data:
##						data[k].append(linked_entity._cached_data)
					#prinxt '  linked', k
					# Hmmm - SHot.tasks firesd Project query
					data[k].append(linked_entity.extract())
				k # breakpoint
##					if caller_data \
##					   and linked_entity.id==caller_data['id'] \
##					   and linked_entity.__tablename__ == caller_data['entity_type']:
##						data[k].append(caller_data)
##					else: #"X1 linked_entity.id/caller_data['id']", linked_entity.id, caller_data['id']
##						data[k].append(linked_entity.extract(caller_data=data))

			elif k not in ('DATA', '_sa_instance_state', '_cached_data'):
				if k=='year':
					k
				#try:
				#	prinxt 'B', self.__repr__(), k
				#except:
				#	prinxt 'B', self.id, k

				if isinstance(self.__dict__[k], long):
					data[k] = int(self.__dict__[k])
				else:
					data[k] = self.__dict__[k]
		del(keys, k)

		if '_thumbnail' in data:
			data['thumbnail'] = self.thumbnail
			#del(data['_thumbnail'])

		if '_note_count' in data:
			if data['_note_count']:
				data['note_count'] = eval(data['_note_count'])
			else:
				data['note_count'] = {}
			del(data['_note_count'])

		if data.get('project_id') and self.__tablename__!='Project':
			data['project'] = self.project.extract()
			return data

##		has_projects = hasattr(self.__class__,'projects')
##		if hasattr(self, 'projects'):#User HACKY
##			prinxt 'D', self, 'projects'
##			data['projects'] = [x.extract() for x in self.projects]
####			for linked_entity in self.projects:
####				if caller_data and linked_entity.id==caller_data['id']:
####					data['projects'].append(caller_data)
####				else: #"X2 linked_entity.id/caller_data['id']", linked_entity.id, caller_data['id']
####					data['projects'].append(linked_entity.extract(caller_data=data))

##		# this houlda happened in the reader, but fuck that
##		# since we call Table.find/query directly in lots of places
##		if 'entity_type' not in data:
##			data['entity_type'] = self.__tablename__.capitalize()
		return data

	# ---------------------------------------------
	#@ classproperty
	def _get_session(cls):
		if not cls._SESSION:
			_LOG.critical('init session')
			import qshot.sql.session
			cls._SESSION.append(qshot.sql.session.SESSION)
			#cls._SHITBANG.append((cls, id(cls._SESSION)))

		if config.PRINT_SESSION_ID:
			print 'get', str(cls._SESSION).split(' ')[-1][:-1]

		return cls._SESSION[0]

	_get_session = classmethod(_get_session)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	session = _ClassProperty(_get_session,None)



	@classmethod
	def scoped_session(cls):
		import qshot.sql.session
		session = qshot.sql.session(scoped=True)
		return session
	# ---------------------------------------------

	"""
	@classmethod
	def commit(cls):
		'''Shortcut to session.commit'''
		try:
			cls.session.commit()
		except Exception as err:
			if config.HANDLE_ERRORS:
				ERROR(err)#, message='Sql query error:\n'+statement_str)
			else:
				raise(err)

	#_ADDED_HACK = []
	def add_to_session(self):
		#self._ADDED_HACK.append(self)
		try:
			self.session.commit()
		except Exception as err:
			if config.HANDLE_ERRORS:
				ERROR(err)
			else:
				raise(err)

	"""
	@classmethod
	def commit(cls):
		'''Shortcut to session.commit'''
		cls.session.commit()

	#_ADDED_HACK = []
	def add_to_session(self):
		#self._ADDED_HACK.append(self)
		self.session.add(self)


	@classmethod
	def query_include_retired(cls, *args, **kwargs):
		# this is just a shitload of trouble. Should be argument to query
		if args:
			args
		if kwargs:
			kwargs
		if any([isinstance(a, sq.expression._BinaryExpression) for a in args]):
			raise TypeError("Can't pass filter arguments to query.")
		#if args:
		query = cls.query(retired=True, *args, **kwargs)
		#else:
		#	query = cls.query(retired=True)
		return query
	_query_include_retired = query_include_retired



	@classmethod
	def query(cls, *args, **kwargs):
		# "C:\Python26\Lib\site-packages\sqlalchemy\engine\default.py" do_execute
		#if cls._SESSION and kwargs.get('precommit') is not False:
		if cls._SESSION and kwargs.get('precommit') is not False and not kwargs.get('scoped'):
			"""
			By default, SqlAlchemy keeps previously fetched records in memory
			and reuses them whenever they're accessed later. Unfortunately, this
			means that we may not get the latest data from the database, if other
			users have made changes to those records. Use session.commit() -
			OR IS IT flush()? - before fetching data where you must be certain
			that you have the latest version of each record.

			This isn't on by default, as there are a lot of situation where auto
			committing will result in hundreds or thousands of database queries
			being issued when looping through a previously fetched result set.

			MAYBE THIS ISNT TRUE?
			"""
			tm = time.time()
			cls._SESSION[0].commit()

##			try:
##				cls._SESSION[0].commit()
##			except Exception as err:f001
##				#sqlalchemy.exc.OperationalError: (OperationalError) (2006, 'MySQL server has gone away') None None
##				if 'MySQL server has gone away' in str(err):

			if time.time()-tm > 1:
				print 'SESSION COMMIT TAKING TOO LONG', round(time.time()-tm, 4)

		# assert that user isnt passing filters to query - eg Table.query(Table.id==1)
		if any([isinstance(a, sq.expression._BinaryExpression) for a in args]):
			raise TypeError("Can't pass filter arguments to query.")

		if kwargs.get('scoped'):
			session = cls.scoped_session()
		else:
			session = cls.session

		# create the query
		try:
			if args: # passing columns or whatever
				query = session.query(*args)
			else:
				query = session.query(cls)
		except Exception as err:
			ERROR(err)
			return

		if not kwargs.get('retired') is True:
			query = query.filter(sq.or_(cls.retired != True, cls.retired == None))

		for wrong, right in (('joined_load','joinedload'), ('lazy_load','lazyload')):
			if wrong in kwargs:
				raise ArgumentError("Unknown argument: '%s'. Maybe you meant '%s'?" % (wrong, right))

		if kwargs.get('order_by'):
			query = query.order_by(*kwargs['order_by'])

		for what, function in (('joinedload', sq.orm.joinedload),
		                       ('lazyload', sq.orm.lazyload)):
			if kwargs.get(what):
				load_options = kwargs[what]
				if isinstance(load_options, basestring):
					load_options = [load_options]

				if load_options != -1:
					for name in load_options:
						query = query.options(function(name))

		return query


	@classmethod
	def exclude_omit(cls):
		return sq.or_(cls.status != 'omt', cls.status == None)


	@classmethod
	def _query_default_order_by(cls, query):
		if hasattr(cls, 'code'):
			return query.order_by(cls.code)
		return query

##	def create(self, *args, **kwargs):
##		new = cls(*args, **kwargs)
##		return new


	@classmethod
	def find(cls, *filters, **kwargs):
		tm = time.time()

		query = cls.query(**kwargs).filter(*filters)
		query = cls._query_default_order_by(query)
		result = query.all()

		_LOG.critical('SQL Query: found %i %s%s in %s seconds'
		              % (len(result), cls.__tablename__, ('','s')[len(result)>1],
		                 round(time.time()-tm, 4)))

		return result


	@classmethod
	def find_one(cls, *filters, **kwargs):
		return cls.query_include_retired(**kwargs).filter(*filters).one()


	@classmethod
	def find_fields(cls, fields, filters, order_by=None):
		""" ::

		  Q = model.Sequence
		  q1 = model.Sequence.find_fields(Q.code,
										  Q.projectname=='pelle2')
		  q2 = model.Sequence.find_fields([Q.code, Q.title],
										  Q.projectname=='pelle2')
		  q3 = model.Sequence.find_fields([Q.code, Q.title],
										  [Q.projectname=='pelle2', Q.code.startswith('q1')])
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

		if len(fields)==1:
			result = [linked_entity[0] for linked_entity in query]
		else:
			result = []
			for linked_entity in query:
				row = dict((k,v) for k,v in linked_entity.__dict__.items() if k != '_labels')
				result.append(row)

		_LOG.warn('SQL Query: found %i records in %s seconds'
		             % (len(result), round(time.time()-tm, 4)))

		return result


##	def _do_query(self, query):
##		try:
##			result = query.all()
##		except Exception as err:
##			# File "C:\Python26\Lib\site-packages\sqlalchemy\orm\session.py", line 217, in _assert_is_active
##			# sqlalchemy.exc.InvalidRequestError: This Session's transaction has been
##			# rolled back by a nested rollback() call. To begin a new transaction,
##			# issue Session.rollback() first.
##
##			#StatementError('This Connection is closed (original cause: ResourceClosedError: This Connection is closed)',)
##
##			#AttributeError("'Connection' object has no attribute '_Connection__connection'",)
##
##			# InvalidRequestError('This transaction is inactive',)
##
##			# has gone away -- rollback
##
##			if 'issue Session.rollback()' in str(err):
##				if 'jj' in __file__:
##					self.widget.database_error.emit(err)
##				query.session.rollback()
##				try:
##					result = query.all()
##				except Exception as err:
##					self.widget.database_error.emit(err)
##			else:
##				self.widget.database_error.emit([err])
##
##		return result

##	@classmethod
##	def print_query(class_, query):
##			try:
##				prinxt_query(query)
##				return True
##			except Exception as err:
##				prinxt 'print_query error: ', err
##				return False
##		return None


class EntityBase(Base):
	_auto_set_code = True
	_force_project = False

	# COLUMN PROPERTIES
	sg = sq.Column(sq.Integer, unique=True)


	# TODO: EntityBase.__init__ not touched
	def __init__(self, code='', project=None, **kwargs):
		super(EntityBase, self).__init__(**kwargs)

		columns = self.__table__.columns._data
		if code:
			if 'code' in columns:
				self.code = code
			else:
				raise ValueError('NO NO NO this table doesnt have code')
		if project:
			if 'project_id' in columns:
				if not isinstance(project, EntityBase) and project.__tablename__=='Project':
					raise TypeError("'project' must be instance of Project")
				self.project = project
			else:
				raise ValueError('%s has no relations to Project' % self.__tablename__)

		#self._vissvass = {'columns':{}, 'unknown':{}, 'related': {}}


	@sq.orm.reconstructor
	def init_on_load(self):
		super(EntityBase, self).init_on_load()
		self._set_id()

##		for name, column in self.__table__._columns._data.items():
##			if column.info.get('join'):
##				value = self.__dict__[name]
##				if value:
##					setattr(self, name, value.split(column.info['join']))

	def __repr__(self):
		if hasattr(self, 'name') and self.name:
			return "%s(name='%s', code='%s', id=%s)" \
			       % (self.__class__.__name__, self.name, self.code, self.id)
		elif self.code:
			return u"%s(code='%s', id=%s)"\
				   % (self.__class__.__name__, self.code, self.id)
		else:
			return "%s(code=None, id=%s)" \
			       % (self.__class__.__name__, self.id)

	__str__ = __repr__

	def _set_id(self):
		self.ID = {'type': self.__tablename__, 'id': self.id}
		if 'code' in self.columns():
			self.ID['code'] = self.code
		elif 'name' in self.columns():
			self.ID['name'] = self.name

##	@property
##	def thumbnail(self):
##		import datetime
##		from qshot import Path # CLEN THIS!
##		if not hasattr(self, '_thumbnail_decoded'):
##			if not self._thumbnail:
##				self._thumbnail_decoded = None
##			else:
##				data = eval(self._thumbnail)
##				if ',' in data['thumbnail_sizes']:
##					data['thumbnail_sizes'] = map(int, data['thumbnail_sizes'].split(','))
##
##				data['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##			                              for k,v in data.items() if k.startswith('filmstrip_'))
##				data['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##			                              for k,v in data.items() if k.startswith('thumbnail_'))
##				self._thumbnail_decoded = data
##
##		return self._thumbnail_decoded


	@property
	def thumbnail(self):
		import datetime
		from qshot import Path # CLEN THIS!
		#if not hasattr(self, '_thumbnail_decoded'):
		if not self._thumbnail:
			return {}
			#self._thumbnail_decoded = None
		else:
			data = eval(self._thumbnail)
			if ',' in data.get('thumbnail_sizes', ''):
				data['thumbnail_sizes'] = map(int, data['thumbnail_sizes'].split(','))

			data['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
		                              for k,v in data.items() if k.startswith('filmstrip_'))
			data['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
		                              for k,v in data.items() if k.startswith('thumbnail_'))
			return data
			#self._thumbnail_decoded = data

		#return self._thumbnail_decoded

##				thumbnail =
##							value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##			                          for k,v in value.items() if k.startswith('filmstrip_'))
##			value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##			                          for k,v in value.items() if k.startswith('thumbnail_'))




class ProjectLink_mixin(object):
	'''
	All entity classes that are linked to projects inherit this class.

	Adds a ``project_key`` sq.ForeignKey column to the entity in question, and a
	``project`` property that allows us to access the related project.

	A corresponding sq.backref field is created on the Project class. For example,
	``Shot`` will have an attribute named ``project``, and the Project class
	will get a corresponding ``shots`` attribute.

	Note that neither the ``project`` attribute or the sq.backref ``shots`` (or similar)
	exist in the database. They are created through abunch of magic by SqlALchemy.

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
			return None
		if not isinstance(project, EntityBase) or project.__tablename__ != whore('Project'):
			raise TypeError('project must be an instance of the Project class')
		if hasattr(self, 'projectname'):
			self.projectname = project.code
		#events.set(self, project.id, self.project_id, 'project_id')
		return project

##	@sq.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value and value.code or None
##		return value