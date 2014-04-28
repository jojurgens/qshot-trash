# @sx
import datetime as dt

import qshot.lib.helpers as h
import qshot.sql._sqlalchemy_imports as sq
from sqlalchemy.orm.collections import InstrumentedList
import qshot.sql.config as config
import qshot.sql.helpers as sqh

version = float(sq.__version__[2:])
if version < 7.5:
	raise ImportError(('SqlAlchemy must be version 0.7.5 or higher. '
	                   'Current versions is '+sq.__version__))
if version < 7.9:
	print (('Warning: Only SqlAlchemy 0.7.9 is supported; '
	        'using ' + sq.__version__))


DeclarativeBase = sq.declarative_base()

ECHO = False
PRINT_SQL = True

### ------------------------------------------------------------------------------

##class SchemaError(BaseException):
##	pass
class RequiredFieldMissing(BaseException):
	pass

### ------------------------------------------------------------------------------


class EntityBase(object):
	_SESSION = None
	_auto_set_code = True
	_force_project = False

	# COLUMN PROPERTIES
	id = sq.Column(sq.Integer, primary_key=True)
	sg = sq.Column(sq.Integer, unique=True)
	code = sq.Column(sq.String(256))

	created_at = sq.Column(sq.DateTime, nullable=True)
	updated_at = sq.Column(sq.DateTime, nullable=True)

	# todo: retired default value, not nullable
	retired    = sq.Column(sq.Boolean, nullable=False, default=0)


	@sq.declared_attr
	def created_by_id(cls):
		return cls._one_to_many__remote_id('created_by', 'User')

	@sq.declared_attr
	def created_by(cls):
		return cls._one_to_many__relationship('created_by', 'User')

	@sq.declared_attr
	def updated_by_id(cls):
		return cls._one_to_many__remote_id('updated_by', 'User')

	@sq.declared_attr
	def updated_by(cls):
		return cls._one_to_many__relationship('updated_by', 'User')


	# TODO: EntityBase.__init__ not touched
	def __init__(self, code='', project=None, **kwargs):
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
				raise ValueError('FUCK YOU WHORE this table doesnt have project fucker')
# too much magic, man
##		if not _dont_set_project and self._force_project:
##			if hasattr(self, 'project_id') and 'project' not in kwargs:
##				# Entity class contains project_id, so user must pass project it must be linked to
##				raise SchemaError('Missing required property: project')

#		if not _dont_set_code and self._auto_set_code:
##			if not code and not name:
##				self.code = '%s_%s' % (self.__class__.__name__, dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'))
##				self.name = self.code
##			if not code:
##				self.code, self.name = name, name
##			elif not name:
##				self.code, self.name = code, code
##			else:
##				self.code, self.name = code, name

#		columns = self.__table__.columns
#		self._none_db_attributes = []

		for k, v in kwargs.items():
			# sq.Column config for each entry passed as named argument
			# Note that sq.backref attrs are not included
			column = columns.get(k)
			if column is not None and column.info.get('join'):
				if isinstance(v, (list, tuple)):
					join_str = columns[k].info['join']
					join_list = []
					for i, x in enumerate(v):
						if not isinstance(x, basestring):
							join_list.append(str(x))
						else:
							join_list.append(x)

						self.__dict__[k] = join_str.join(join_list)
				else:
					#elif isinstance(v, dict):
					#if v:
					#	print 'DICT', k, v
					self.__dict__[k] = v
					#else:
					#	self.__dict__[k] = None
			else:
				setattr(self, k, v)

		if 'created_at' not in kwargs:
			self.created_at = dt.datetime.now()
		if 'updated_at' not in kwargs:
			self.created_at = dt.datetime.now()

		if self.retired is None:
			# sq.Column 'retired' cannot be null
			self.retired = 0
##		if 'created_by' not in kwargs:
##			self.created_by = os.getenv('USERNAME', os.getenv('USER'))

	@sq.orm.reconstructor
	def init_on_load(self):
		self.DATA = self.__dict__
		self._set_id()

##		for name, column in self.__table__._columns._data.items():
##			if column.info.get('join'):
##				value = self.__dict__[name]
##				if value:
##					setattr(self, name, value.split(column.info['join']))

	def __repr__(self):
		if self.code is None:
			return "%s(code=None, id=%s)" % (self.__class__.__name__, self.id)
		return "%s(code='%s', id=%s)"\
			   % (self.__class__.__name__, self.code, self.id)

	def _set_id(self):
		self.ID = {'type': self.__tablename__, 'id': self.id}
		if 'code' in self.columns():
			self.ID['code'] = self.code
		elif 'name' in self.columns():
			self.ID['name'] = self.name

	def __getitem__(self, key):
		return getattr(self, key)

	def __setitem__(self, key, value):
		setattr(self, key, value)

	def get(self, key, default=-666666666):
		if default==-666666666:
			return self.__dict__[key]
		return self.__dict__.get(key, default)

	@classmethod
	def columns(class_):
		return class_.__table__._columns._data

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
		data = {}
		#for k in self.columns():
		for k in self.__dict__.keys():
			if isinstance(self.__dict__[k], InstrumentedList):
				k
				data[k] = [x.extract() for x in self.__dict__[k]]
			elif k not in ('DATA', '_sa_instance_state'):
				data[k] = self.__dict__[k]
		return data

	# ---------------------------------------------
	#@ classproperty
	def _get_session(cls):
		if not cls._SESSION:
			import qshot.sql.session
			cls._SESSION = qshot.sql.session.SESSION

		if config.PRINT_SESSION_ID:
			print 'get', str(cls._SESSION).split(' ')[-1][:-1]

		return cls._SESSION

	_get_session = classmethod(_get_session)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	session = _ClassProperty(_get_session,None)

	# ---------------------------------------------


	@classmethod
	def commit(cls):
		'''Shortcut to session.commit'''
		cls.session.commit()

	@classmethod
	def _query_include_retired(cls, *args):
		if any([isinstance(a, sq.expression._BinaryExpression) for a in args]):
			raise TypeError("Can't pass filter arguments to query. Use x.query().filter()")
		if args:
			query = cls.session.query(*args)
		else:
			query = cls.session.query(cls)
		return query

	@classmethod
	def query(cls, *args):
		query = cls._query_include_retired(*args)
		query = query.filter(sq.or_(cls.retired != True, cls.retired == None))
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
	def find(cls, *filters):
		query = cls.query().filter(*filters)
		query = cls._query_default_order_by(query)
		#sqh.print_query(query)
		return query.all()

	@classmethod
	def find_one(cls, *filters):
		return cls.query().filter(*filters).one()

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

		sqh.print_query(query)

		if len(fields)==1:
			return [x[0] for x in query]
		else:
			result = []
			for x in query:
				row = dict((k,v) for k,v in x.__dict__.items() if k != '_labels')
				result.append(row)

			return result

	@classmethod
	def _one_to_many__remote_id(cls, code, other_side):
		this_side = cls.__tablename__
		return sq.Column(code+'_id', sq.Integer,
				      sq.ForeignKey(other_side+'.id', use_alter=True,
		                         name='%(this_side)s.%(code)s_id'%locals() ))

	@classmethod
	def _one_to_many__relationship(cls, code, other_side):
		this_side = cls.__tablename__
		return sq.relationship(other_side,
		            primaryjoin = '%(this_side)s.%(code)s_id==%(other_side)s.id' % locals(),
		            post_update = True,
		            uselist=False)
	# if uselist=False: TypeError: Incompatible collection type: User is not list-like
	"""
		return sq.relationship('Project',
				            primaryjoin = tablename + '.project_id==Project.id',
				            post_update = True, # for project itself
				            uselist = False,
		                    extension = events.ChildrenAttributeExtension(),
				            backref = h.str_plural(tablename.lower()))
	"""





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
##		if 'joju' in os.getenv('USERNAME'):
##			try:
##				print_query(query)
##				return True
##			except Exception as err:
##				print 'print_query error: ', err
##				return False
##		return None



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

	# todo: maybe we should use have corresponding column on project - ie Project.shots <> Shot.project
	# lazy though
	@sq.declared_attr
	def project_id(cls):
		return sq.Column('project_id', sq.Integer,
				      sq.ForeignKey('Project.id', use_alter=True,
				                 name='fk_'+cls.__tablename__+'_project_id'))

	@sq.declared_attr
	def project(cls):
		tablename = cls.__tablename__
		return sq.relationship('Project',
				            primaryjoin = tablename + '.project_id==Project.id',
				            post_update = True, # for project itself
				            uselist = False,
		                    #extension = events.ChildrenAttributeExtension(),
		                    backref = h.str_plural(tablename.lower()))

	@sq.orm.validates('project')
	def _validate_project(self, key, project):
		'''sq.validates the given project value'''
		if project in (None, ''):
			return None
		if not isinstance(project, EntityBase) or project.__tablename__ != 'Project':
			raise TypeError('project must be an instance of the Project class')
		if hasattr(self, 'projectname'):
			self.projectname = project.code
		#events.set(self, project.id, self.project_id, 'project_id')
		return project

##	@sq.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value and value.code or None
##		return value





