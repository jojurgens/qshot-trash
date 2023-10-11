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
from .. import validators

if _qshot.TYPE_CHECKING:
	from ..model import *

class Project(_b.EntityBase, _b.DeclarativeBase,
              _b.Thumbnail_mixin):
	__tablename__ =  'Project'
	_cache_columns = ('code', 'name', 'id', 'technique', 'project_type', 'path_root', 'status',
					  'fps', 'resolution', '_thumbnail', 'properties', 'path_unc',
					  'path_template')

	# main data
	name         = sq.Column(sq.Unicode(256),   nullable=True)
##	if not _qshot.database_config().test_db:
##		client = sq.Column(sq.Unicode(256), nullable=True,
##						   doc='Deprecated - will be replaced with Brand')

	brand        = sq.Column(sq.Unicode(256),   default=u'')
	campaign     = sq.Column(sq.Unicode(256),   default=u'')

	project_type = sq.Column(sq.String(32),     default='')
	technique    = sq.Column(sq.String(32),     default='')
	status       = sq.Column(sq.String(32),     default='')
	stage        = sq.Column(sq.String(32),     default='')
	description  = sq.Column(sq.Unicode(2000))
	tag_str      = sq.Column(sq.Unicode(512),   default=u'') # this should be named tagstr!
	properties   = sq.Column(sq.Unicode(2048),  default=u'')
	department   = sq.Column(sq.Integer, server_default="0")

	fm           = sq.Column(sq.Integer,        nullable=True,
							 doc='ID of corresponding entry in FileMaker')
	tb           = sq.Column(sq.Integer,
							 doc='ID of corresponding entry in TidsBanken')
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
	has_server_folder   = sq.Column(sq.Boolean, default=True, server_ddefault=True)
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
	url                 = sq.Column(sq.String(256)) #uc - nonull

	#maya_version         = sq.Column(sq.String(16), default='',                # deprecate 2022
	#								 doc=tooltips.ProjectColumns.maya_version.replace('\n', ' '))

	if _qshot._QPROJECT:
		# this can wait: Perhaps client / project should be m2m
		##client_id = sq.Column('client_id', # o2m
		##					  sq.Integer,
		##					  sq.ForeignKey('Client.id'))
		##client = relationship(
		##		'Client',
		##		back_populates = 'projects',
		##		primaryjoin = 'Project.client_id==Client.id'
		##	)
		##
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

##	# placeholders for type hinting
##	assetfiles           = None # type: Optional[list[Assetfile]]
##	assets               = None # type: Optional[list[Asset]]
##	columnschemas        = None # type: Optional[list[ColumnSchema]]
##	created_by           = None # type: Optional[User]
##	created_by_id        = None # type: Optional[int]
##	customcolumns        = None # type: Optional[list[CustomColumn]]
##	cutitems             = None # type: Optional[list[CutItem]]
##	cutlists             = None # type: Optional[list[CutList]]
##	dconfig              = None # type: Optional[list[Config]]
##	medias               = None # type: Optional[list[Media]]
##	movies               = None # type: Optional[list[Movie]]
##	notes                = None # type: Optional[list[Note]]
##	playitems            = None # type: Optional[list[PlayItem]]
##	playlists            = None # type: Optional[list[PlayList]]
##	positions            = None # type: Optional[list[Position]]
##	project_costs        = None # type: Optional[list[ProjectCost]]
##	projectfiles         = None # type: Optional[list[ProjectFile]]
##	publishevents        = None # type: Optional[list[PublishEvent]]
##	scenes               = None # type: Optional[list[Scene]]
##	schemacolumndefaults = None # type: Optional[list[SchemaColumnDefault]]
##	sequences            = None # type: Optional[list[Sequence]]
##	services             = None # type: Optional[list[Service]]
##	shotgroups           = None # type: Optional[list[Shotgroup]]
##	shots                = None # type: Optional[list[Shot]]
##	slates               = None # type: Optional[list[Slate]]
##	smlightsetups        = None # type: Optional[list[SmLightSetup]]
##	stuffs               = None # type: Optional[list[Stuff]]
##	takes                = None # type: Optional[list[Take]]
##	taskgroups           = None # type: Optional[list[TaskGroup]]
##	tasks                = None # type: Optional[list[Task]]
##	taskworks            = None # type: Optional[list[TaskWprk]]
##	updated_by           = None # type: Optional[User]
##	updated_by_id        = None # type: Optional[int]
##	versions             = None # type: Optional[list[Version]]


	def __repr__(self):
		return super(Project, self).__repr__(columns=['name'])

	def type(self):
		print("Warning: Use 'project_type', not 'type'")
		return self.project_type

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		#_local_paths_hack('path_root', data)
		return data

	@sq.orm.validates('code')
	def _validate_code(self, key, value):
		'''Update ``projectname`` value on all entitities that are linked to this project'''
		if value == 'default':
			raise _qshot.exc.ArgumentError("A project's code cannot be 'default'")

		if not self.id:
			if not value:
				raise _qshot.exc.SchemaError('Project code is empty')
			if not self.name:
				self.name = value

		validators.set_cached_name_attrs(self, 'projectname', value)
		return value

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


	def __init__(
		self,
		code,
		name               = u'',
		brand              = u'',
		campaign           = u'',
		project_type       = '',
		technique          = '',
		status             = '',
		stage              = '',
		description        = u'',
		tag_str            = u'',
		properties         = u'',
		department         = 0,      # type: int
		fm                 = None,   # type: int
		tb                 = None,   # type: int
		qshot              = False,
		start_date         = None,   # type: date
		due_date           = None,   # type: date
		year               = dt.date.today().year,
		agency             = u'',
		pitch              = None,
		resolution         = '',
		fps                = None,   # type: int
		path_root          = u'',
		path_unc           = u'',
		path_template      = 2020.0, # type: float
		path_movie         = u'',
		path_online        = u'',
		path_offline       = u'',
		path_root_exists   = False,
		path_movie_exists  = False,
		url                = '',     # type: str


		assetfiles           = None, # type: Optional[list[Assetfile]]
		assets               = None, # type: Optional[list[Asset]]
		columnschemas        = None, # type: Optional[list[ColumnSchema]]
		created_by           = None, # type: Optional[User]
		created_by_id        = None, # type: Optional[int]
		customcolumns        = None, # type: Optional[list[CustomColumn]]
		cutitems             = None, # type: Optional[list[CutItem]]
		cutlists             = None, # type: Optional[list[CutList]]
		dconfig              = None, # type: Optional[list[Config]]
		medias               = None, # type: Optional[list[Media]]
		movies               = None, # type: Optional[list[Movie]]
		notes                = None, # type: Optional[list[Note]]
		playitems            = None, # type: Optional[list[PlayItem]]
		playlists            = None, # type: Optional[list[PlayList]]
		positions            = None, # type: Optional[list[Position]]
		project_costs        = None, # type: Optional[list[ProjectCost]]
		projectfiles         = None, # type: Optional[list[ProjectFile]]
		publishevents        = None, # type: Optional[list[PublishEvent]]
		scenes               = None, # type: Optional[list[Scene]]
		schemacolumndefaults = None, # type: Optional[list[SchemaColumnDefault]]
		sequences            = None, # type: Optional[list[Sequence]]
		services             = None, # type: Optional[list[Service]]
		shotgroups           = None, # type: Optional[list[Shotgroup]]
		shots                = None, # type: Optional[list[Shot]]
		slates               = None, # type: Optional[list[Slate]]
		smlightsetups        = None, # type: Optional[list[SmLightSetup]]
		stuffs               = None, # type: Optional[list[Stuff]]
		takes                = None, # type: Optional[list[Take]]
		taskgroups           = None, # type: Optional[list[TaskGroup]]
		tasks                = None, # type: Optional[list[Task]]
		taskworks            = None, # type: Optional[list[TaskWprk]]
		updated_by           = None, # type: Optional[User]
		updated_by_id        = None, # type: Optional[int]
		versions             = None, # type: Optional[list[Version]]

		**kwargs
		):
		kwargs.update({
		    k: v for k, v in locals().items()
			if k not in ('self', 'kwargs', '__class__', '')
		})
		super(Project, self).__init__(**kwargs)



"""
class ProjectType(_b.EntityBase, _b.DeclarativeBase):
	__tablename__ =  'ProjectRequirement'
	name       = sq.Column(sq.String(128), default='', server_default='')
	icon       = sq.Column(sq.String(128), default='', server_default='')
	brand      = sq.Column(sq.Boolean, default=False, server_default=False)
	fps        = sq.Column(sq.Boolean, default=False, server_default=False)
	resolution = sq.Column(sq.Boolean, default=False, server_default=False)
	default_fps= sq.Column(sq.Integer, default=0, server_default=0)
	default_res= sq.Column(sq.Integer, default=0, server_default=0)
"""