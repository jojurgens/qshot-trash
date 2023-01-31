from __future__ import print_function, division
import datetime as dt

from .. import _sqlalchemy_imports as sq
from sqlalchemy.orm import relationship, deferred as _DEFERRED
from sqlalchemy.ext.associationproxy import association_proxy

import qshot as _qshot
import qshot.gui.tooltips as tooltips
from ..schema import SCHEMA
from .. import config
from .. import base as _b


class Project(_b.EntityBase, _b.DeclarativeBase,
              _b.Thumbnail_mixin):
	__tablename__ =  'Project'
	_cache_columns = ('code', 'name', 'id', 'technique', 'project_type', 'path_root', 'status',
					  'fps', 'resolution', '_thumbnail', 'properties', 'path_unc', 'maya_version',
					  'path_template')

	# main data
	name         = sq.Column(sq.Unicode(256),   nullable=True)
	client       = sq.Column(sq.Unicode(256),   nullable=True,
							 doc='Deprecated - will be replaced with Brand')
	brand        = sq.Column(sq.Unicode(256),   default='')
	campaign     = sq.Column(sq.Unicode(256),   default='')
	project_type = sq.Column(sq.String(32),     default='')
	technique    = sq.Column(sq.String(32),     default='')
	status       = sq.Column(sq.String(32),     default='')
	stage        = sq.Column(sq.String(32),     default='')
	description  = sq.Column(sq.Unicode(2000))
	tag_str      = sq.Column(sq.Unicode(512),   default=u'') # this should be named tagstr!
	properties   = sq.Column(sq.Unicode(2048),  default=u'')

	fm           = sq.Column(sq.Integer,        nullable=True,
							 doc='ID of corresponding entry in FileNaker')
	qshot        = sq.Column(sq.Boolean, default=True)

	# production info
	start_date   = sq.Column(sq.Date) # default can't be '' because SqLite will fail
	due_date     = sq.Column(sq.Date) # default can't be '' because SqLite will fail
	year         = sq.Column(sq.Integer,         default=dt.datetime.now().year)
	agency       = sq.Column(sq.Unicode(256),    nullable=True)
	pitch        = sq.Column(sq.Boolean,         nullable=True)

	# tech
	resolution   = sq.Column(sq.String(32))
	fps          = sq.Column(sq.Integer,         nullable=True)

	#credits           = _DEFERRED(sq.Column(sq.Unicode(2345)))                 # deprecate 2022
	#crew_director     = _DEFERRED(sq.Column(sq.Unicode(64),   nullable=True))  # deprecate 2022
	#crew_art_director = _DEFERRED(sq.Column(sq.Unicode(64),   nullable=True))  # deprecate 2022
	#crew_producer     = _DEFERRED(sq.Column(sq.Unicode(64),   nullable=True))  # deprecate 2022
	#crew_supervisor   = _DEFERRED(sq.Column(sq.Unicode(64),   nullable=True))  # deprecate 2022
	#crew_production_manager = sq.Column(sq.Unicode(64))                        # deprecate 2022

	# paths
	path_root           = sq.Column(sq.Unicode(256), default=u'',
									doc=tooltips.ProjectColumns.path_root.replace('\n', ' '))
	path_unc            = sq.Column(sq.Unicode(256), default=u'',
									doc=tooltips.ProjectColumns.path_unc.replace('\n', ' '))

	path_template       = sq.Column(sq.Float, default=2020) #uc - nonull
	path_movie          = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_online         = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_offline        = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_root_exists    = _DEFERRED(sq.Column(sq.Boolean, default=False))
	path_movie_exists   = _DEFERRED(sq.Column(sq.Boolean, default=False))

	#maya_version         = sq.Column(sq.String(16), default='',                # deprecate 2022
	#								 doc=tooltips.ProjectColumns.maya_version.replace('\n', ' '))

	if _qshot._QPROJECT:
		client_id = sq.Column('client_id', # o2m
							  sq.Integer,
							  sq.ForeignKey('Client.id'))
		client = relationship(
				'Client',
				back_populates = 'projects',
				primaryjoin = 'Project.client_id==Client.id'
			)

		positions = relationship(
				'Position',
				back_populates = 'project',
				cascade = 'all, delete-orphan',
				primaryjoin = 'Project.id==Position.project_id'
			)
		department_assignments = association_proxy(
				target_collection = 'positions',
				attr = 'department',
				creator=lambda d: not_implemented(d)
			)
		user_assignments = association_proxy(
				target_collection = 'positions',
				attr = 'user',
				creator=lambda d: not_implemented(d)
			)

		@property
		def departments(self):
			return sorted(set(self.department_assignments), key=lambda x: x.id)

		@property
		def users(self):
			return sorted(set(self.user_assignments), key=lambda x: x.id)

	def __repr__(self):
		try:
			return "%s(name='%s', code='%s', id=%s)" \
					   % (self.__class__.__name__, self.name, self.code, self.id)
		except:
			return "%s(code='%s', id=%s)" \
					   % (self.__class__.__name__, self.code, self.id)

	def type(self):
		print("Warning: Use 'project_type', not 'type'")
		return self.project_type

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		#_local_paths_hack('path_root', data)
		return data

	@sq.orm.validates('path_root')
	def validate_path_root(self, key, value):
		if not value:
			return ''
		value = value.replace('\\','/')
		while value.endswith('/'): # strip trailing slash
			value = value[:-1]
		if value[1]==':': # upper case drive letter
			value = value[0].upper() + value[1:]
		return value

	@sq.orm.validates('projectunc')
	def validate_projectunc(self, key, value):
		if not value:
			return ''
		value = os.path.normpath(value).replace('\\','/')
		while value.endswith('/'): # strip trailing slash
			value = value[:-1]
		if value.startswith('//qfile02/'):
			value = value.replace('//qfile02/', '//qfile02.qvisten.no/')
		elif value.startswith('//storage01/'):
			value = value.replace('//storage01/', '//storage01.qvisten.no/')
		return value

	@sq.orm.validates('fps')
	def _validate_fps(self, key, value):
		return self._validate_int(value, set_zero_to_none=True)

	@sq.orm.validates('size')
	def _validate_size(self, key, value):
		return self._validate_int(value, set_zero_to_none=True)

	@sq.orm.validates('year')
	def _validate_year(self, key, value):
		return self._validate_int(value, set_zero_to_none=True)

	@sq.orm.validates('code')
	def _validate_code(self, key, value):
		'''Update ``projectname`` value on all entitities that are linked to this project'''
		if value=='default':
			raise _qshot.exc.ArgumentError("A project's code cannot be 'default'")
		old_value = self.code
		if not self.id:
			if not value:
				raise _qshot.exc.SchemaError('Project code is empty')
			if not self.name:
				self.name = value

		for col in sorted(SCHEMA['Project'].keys()):
			data = SCHEMA['Project'][col]
			if col in ('created_by','updated_by'):
				continue
			if data['type']=='RelationshipProperty':
				entities = [x for x in getattr(self, col) if x.projectname==old_value]
				if entities and hasattr(entities[0], 'projectname'):
					[setattr(x, 'projectname', value) for x in entities]
					print('Update projectname on %i %ss' \
					      % (len(entities), entities[0].entity_type.lower()))
		return value


##from sqlalchemy.orm import relationship#, backref
##from sqlalchemy.ext.associationproxy import association_proxy
##
##Project.positions = relationship(
##        'Position',
##        back_populates='project',
##        cascade='all, delete-orphan',
##        primaryjoin='Project.id==Position.project_id'
##    )
##Project.departments = association_proxy(
##        'positions',
##        'department',
##        creator=lambda d: _creator(d)
##    )
##Project.users = association_proxy(
##        'positions',
##        'user',
##        #creator=lambda d: _creator(d)
##    )