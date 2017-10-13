# -*- coding: utf-8-*-
__all__ = ['NOT', 'OR', 'TABLES', 'TASKABLE_ENTITIES', 'Version', 'DeclarativeBase', 'Base',
           'func', '_or', '_not', '_and',
           'Activity', 'Asset', 'Assetfile', 'Audiofile', 'Computer', 'Config', 'Media',
           'Movie', 'Note', 'Playlist', 'Playlistentry', 'Project', 'ProjectFile',
           'PublishEvent', 'Recipient', 'Reply', 'Retired', 'Scene', 'Sequence', 'Shot',
           'Shotgroup', 'Take', 'Task', 'User',  'commit']

# ------------------------------------------------------------------------------
import os, time, sys
import datetime
import datetime as dt
import warnings

PUBLISH_TABLE = True

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot.lib.helpers import str_safe as _str_safe
import qshot.lib.qpath as _qpath

import sqlalchemy
from qshot.sql import capitalize as cap
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql._sqlalchemy_imports import not_, or_, and_, or_
from qshot.sql._sqlalchemy_imports import not_ as _not, or_ as _or, and_ as _and
from sqlalchemy import or_ as OR, and_ as AND, not_ as NOT

func = sq.expression.func

import qshot.sql.config as _config
import qshot.sql.base as _b
# need to import Base for backw compatibility
from qshot.sql.base import DeclarativeBase, Base
import qshot.sql.events as _events
import qshot.sql.helpers as sqh

from qshot.entities.version.model import Version

_DEFERRED = sq.deferred

# ------------------------------------------------------------------------------

def commit(events=None):
	_b.EntityBase.commit(events)


class Project(_b.EntityBase, DeclarativeBase,
              _b.Thumbnail_mixin):
	"""
	The Project entity is the center of the pipeline. Almost all entities except
	``User`` are children of projects.
	"""
	__tablename__ =  cap('Project')

	# main data
	name         = sq.Column(sq.Unicode(256),  nullable=True)
	client       = sq.Column(sq.Unicode(256),  nullable=True)
	project_type = sq.Column(sq.String(32),    nullable=True)
	technique    = sq.Column(sq.String(32),    nullable=True)
	status       = sq.Column(sq.String(32),    nullable=True)
##	shortname    = sq.Column(sq.String(256),   nullable=True)
	description  = sq.Column(sq.Unicode(2000))
	tag_str      = sq.Column(sq.Unicode(512),  default=u'')

	# production info
	start_date  = sq.Column(sq.Date) # default can't be '' because SqLite will fail
	due_date    = sq.Column(sq.Date) # default can't be '' because SqLite will fail
##	due         = sq.Column(sq.Date,          nullable=True) # delete
	year        = sq.Column(sq.Integer,       nullable=True)
	agency      = sq.Column(sq.Unicode(256),  nullable=True)
	pitch       = sq.Column(sq.Boolean,       nullable=True)

	# tech
	resolution  = sq.Column(sq.String(32))
	fps         = sq.Column(sq.Integer,       nullable=True)

	# credits
	credits           = sq.Column(sq.Unicode(2345))
	crew_director     = sq.Column(sq.Unicode(64),   nullable=True)
	crew_art_director = sq.Column(sq.Unicode(64),   nullable=True)
	crew_producer     = sq.Column(sq.Unicode(64),   nullable=True)
	crew_supervisor   = sq.Column(sq.Unicode(64),   nullable=True)
	crew_production_manager = sq.Column(sq.Unicode(64))

	project_id     = sq.Column(sq.Integer) # qvisten project number; rename column
	#timetracker_id = sq.Column(sq.Integer)#_DEFERRED(sq.Column(sq.Integer))
	#timetracker_active = sq.Column(sq.Boolean)#_DEFERRED(sq.Column(sq.Integer))

	path_root      = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_movie     = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_online    = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_offline   = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	online_verified=sq.Column(sq.Boolean, default=False)

	# paths
	path_root_exists    = sq.Column(sq.Boolean, default=False)
	path_movie_exists   = sq.Column(sq.Boolean, default=False)
	path_online_exists  = sq.Column(sq.Boolean, default=False)
	path_offline_exists = sq.Column(sq.Boolean, default=False)
	_thumbnail_source_exists = sq.Column(sq.Boolean, default=False)

##	_thumbnail2    = sq.Column(sq.VARCHAR(2048))
	youtube        = sq.Column(sq.String(256),  nullable=True) #lc
	vimeo          = sq.Column(sq.String(256))  #lc
	report         = sq.Column(sq.String(256))
	size           = sq.Column(sq.Integer, nullable=True)
	file_count     = sq.Column(sq.Integer, nullable=True)
	tape           = sq.Column(sq.String(32))   #force lc
	_thumbnail     = sq.Column(sq.VARCHAR(2048), doc='silly monkey fucker')

	def __repr__(self):
		return "%s(name='%s', code='%s', id=%s)" \
				   % (self.__class__.__name__, self.name, self.code, self.id)

	def type(self):
		print "Warning: Use 'project_type', not 'type'"
		return self.project_type

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		#_local_paths_hack('path_root', data)
		return data

	@sq.orm.validates('path_tape')
	def _validate_path_tape(self, key, value):
		if value and '/' in value:
			value = value.split('/')[-1]
		if value and '\\' in value:
			value = value.split('\\')[-1]
		if value:
			value = value.replace('Tape_','')
		return value

	@sq.orm.validates('path_root')
	def validate_path_root(self, key, value):
		if not value:
			return ''
		value = value.replace('\\','/')
		while value.endswith('/'): # strip trailing slash
			value = value[:-1]
		if os.name=='nt' and value[1]==':': # upper case drive letter
			value = value[0].upper() + value[1:]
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
		"""Update ``projectname`` value on all entitities that are linked to this project"""
		if value=='default':
			raise qshot.ArgumentError("A project's code cannot be 'default'")
		from qshot.sql.schema import SCHEMA
		import qshot.sql.events as ev
		events = ev.NO_EVENTS2
		ev.NO_EVENTS2 = True
		projectschema = SCHEMA['Project']
		for key, data in SCHEMA['Project'].items():
			if key in ('created_by','updated_by'):
				continue
			if data['type']=='RelationshipProperty':
				entities = getattr(self, key)
				if entities and hasattr(entities[0], 'projectname'):
					[setattr(x, 'projectname', value) for x in entities]
					print 'Update projectname on %i %ss' \
					      % (len(entities), entities[0].entity_type.lower())
		ev.NO_EVENTS2 = events
		return value

# ==============================================================================

class User(_b.EntityBase, DeclarativeBase,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('User')

	#_lazy_load = ['tasks']

	created_by_str = sq.Column(sq.String(64), info={'no_events': True})
	updated_by_str = sq.Column(sq.String(64), info={'no_events': True})

	firstname     = sq.Column(sq.String(64))
	lastname      = sq.Column(sq.Unicode(64))
	shortname     = sq.Column(sq.Unicode(64))
	ms_project_name=sq.Column(sq.Unicode(64))
	name_os       = sq.Column(sq.Unicode(256),
	                          doc=('User name in Active Directory - or similar on Linux/Mac.'))
	login         = sq.Column(sq.String(256),
	                          doc=('Login name in Active Directory - or similar on Linux/Mac.'))
	employee_id   = sq.Column(sq.Integer)
	name          = sq.Column(sq.Unicode(77))
	active        = sq.Column(sq.Boolean, default=1)
	assign_tasks  = sq.Column(sq.Boolean, default=1)
	email         = sq.Column(sq.String(64))
	email_private = sq.Column(sq.String(64))
	shotgun_status= _DEFERRED(sq.Column(sq.String(16)))
	retired       = sq.Column(sq.Boolean, default=0)
	info          = sq.Column(sq.String(256))
	location      = sq.Column(sq.String(64))
	phone         = sq.Column(sq.String(16))
	long_gone     = sq.Column(sq.Boolean, default=0)
	_read_notes     = sq.Column(sq.String(6666))
##	_thumbnail     = sq.Column(sq.VARCHAR(2048))
##	_thumbnail2    = sq.Column(sq.VARCHAR(2048))


	@sq.orm.validates('firstname')
	def _validate_firstname(self, key, value):
		if not self.name and self.lastname:
			self.name = value + ' ' + self.lastname
		return value

	@sq.orm.validates('lastname')
	def _validate_lastname(self, key, value):
		if not self.name and self.firstname:
			self.name = self.firstname + ' ' + value
		return value

	@sq.orm.validates('name')
	def _validate_name(self, key, value):
		if not self.code:
			self.code = _str_safe(value)
		return value


class Candidate(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('Candidate')
	name              = sq.Column(sq.Unicode(77),     nullable=False)
	email             = sq.Column(sq.String(64),      default='')
	phone             = sq.Column(sq.String(32),      default='')
	retired           = sq.Column(sq.Boolean,         default=0)
	job_ad            = sq.Column(sq.Unicode(1024) ,  default=u'',  doc='We currently have these positions available')
	category          = sq.Column(sq.Unicode(128) ,   default=u'')
	position          = sq.Column(sq.Unicode(1024),   default=u'')
	position_tags     = sq.Column(sq.Unicode(1024),   default=u'')
	worked_at_tags    = sq.Column(sq.Unicode(1024),   default=u'')
	tagstr            = sq.Column(sq.Unicode(1024),   default=u'')
	comment           = sq.Column(sq.Unicode(1024),   default=u'')
	strengths         = sq.Column(sq.Unicode(2048),   default=u'', doc='Your key strengths')
	main_text         = sq.Column(sq.Text,                         doc='Application text')
	additional_info   = sq.Column(sq.Unicode(2048),  default=u'')
	url_cv            = sq.Column(sq.String(2083),   default='',   doc='Paste a link to your CV or website here')
	url_showreel      = sq.Column(sq.String(2083),   default='',   doc='Paste a separate link to your Show-reel here')
	showreel_password = sq.Column(sq.String(512),    default='',   doc='Show-reel password if necessary')
	submitted         = sq.Column(sq.DateTime)
	from_when         = sq.Column(sq.DateTime,                     doc='From when will you potentially be available?')
	nationality       = sq.Column(sq.String(64),     default='',   doc='Paste a separate link to your Show-reel here')
	city              = sq.Column(sq.Unicode(128),   default=u'',  doc='City of residence')
	how_find          = sq.Column(sq.Unicode(2048),  default=u'',  doc='Finally, please tell us how you came across Qvisten and our job openings')
	path_folder       = sq.Column(sq.Unicode(256),   default=u'')
	path_cv           = sq.Column(sq.Unicode(256),   default=u'')
	path_showreel     = sq.Column(sq.Unicode(256),   default=u'')
	project_id        = sq.Column(sq.Unicode(256),   default=0,    doc='Hack. Not actually conneted to any project')
	sent_mail         = sq.Column(sq.Boolean,        default=False)
	assign_to         = sq.Column(sq.String(256),    default='')


# ==============================================================================


class Asset(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.Thumbnail_mixin):
	"""Assets are the individual entities that make up a shot; such as characters,
	props and sets.

	We consider matte paintings, background plates and so on as elements,
	rather than assets. We do not have any definition or tracking of sub-asset
	components, such as textures and shaders.

	All new assets must be initialized with a :class:`~qshot.sql.model.Project`
	link and a name (code). The name should preferably not have any spaces and
	none-standard characters, but this is not an absolute requirement.

	Assets can own tasks and gallery items, and can be linked to sequences, shots and scenes.

	The `type` property is used to distinguish between different asset types -
	such as *char, prop, set, vehicle* and *setdress*.
	"""
	__tablename__ =  cap('Asset')
	_force_project = True

	shortname   = sq.Column(sq.String(16))
	type        = sq.Column(sq.Unicode(256), default=u'',
		                    doc=('Distinguish between diferent asset categories, '
		                         'such as *char, prop, set, vehicle* and *setdress*'))
	subtype     = sq.Column(sq.Unicode(2000),
		                    doc=('This will  probably be deprecated in favour of using *tags*.'))

	tagstr      = sq.Column(sq.Unicode(2000), default=u'')

	projectname = sq.Column(sq.Unicode(64),
		                    doc = 'Same as project.code')
	technique   = sq.Column(sq.String(32),
		                    doc='3d, 3d rig, stop motion, etc')

	status      = sq.Column(sq.String(16))

	description = sq.Column(sq.Unicode(4000))

	path_root      = sq.Column(sq.Unicode(256),
		                       doc = 'The path to the main asset folder') # defer
	path_ref       = sq.Column(sq.Unicode(256),
		                       doc =('The path to the main Maya scene that is '
		                             'referenced into animation scenes')) # defer
	url            = sq.Column(sq.String(256),
		                       doc=('Link to web page.')) # defer
##	_thumbnail  = sq.Column(sq.VARCHAR(2048))
##	_thumbnail2 = sq.Column(sq.VARCHAR(2048))
	_path_meta     = sq.Column(sq.VARCHAR(2048), doc='Decrepating')
	animatable     = sq.Column(sq.String(256), default=False)

	def ppaths(self):
		from qshot import Path
		class AssetPath(object):
			def __init__(self, asset):
				if asset.project.code!='WHAT HACK IS THIS, MAN':
					if asset.path_root:
						self.root = Path(asset.path_root)
					else:
						if asset['type']:
							self.root = Path('%s/asset/%s/%s' \
											 % (asset.project.path_root, asset['type'].lower(), asset['code']))
						else:
							self.root = ''
					if asset.path_ref:
						self.ref = Path(asset.path_ref)
					else:
						self.ref = Path(asset.code+'.mb')
				else:
					if asset.path_root:
						self.root = Path(asset.path_root)
					if asset.path_root:
						self.ref = Path(asset.path_ref)

				if asset._path_meta:
					self._meta = eval(asset._path_meta)
				else:
					self._meta = {'root_exists': None,
								  #'root_is_default': None,
								  'ref_exists': None,
								  #'ref_is_default': None
								  }
				self.path_root_exists = self._meta.get('root_exists')
				self.path_ref_exists = self._meta.get('ref_exists')

				if self.root=='-1':
					self.root = None
				if self.ref=='-1':
					self.ref = None
		try:
			return AssetPath(self)
		except:
			return ''

	def extract(self, extract_thumbnails=True):
		data = super(Asset, self).extract(extract_thumbnails)
		if not self.retired:
			try:
				data['ppaths'] = self.ppaths()
				if data['projectname']=='knutsen':
					# gonna remove path_root, path_ref
					data['path_root'] = data['ppaths'].root
					data['path_ref'] = data['ppaths'].ref
				data['path_meta'] = data['ppaths']._meta
				_local_paths_hack('path_root', data)
			except:
				data['path_root'] = 'ERROR'
				data['path_ref'] = 'ERROR'
				data['path_meta'] = {'ref_exists': None, 'root_exists': None}
		else:
			data['path_root'] = 'RETIRED'
			data['path_ref'] = 'RETIRED'
			data['path_meta'] = {'ref_exists': None, 'root_exists': None}

		return data

	@property
	def path_meta(self):
		if self._path_meta:
			return eval(self._path_meta)
		return {'root_exists': None, 'ref_exists': None}

	def set_path_meta(self, path_root=None, path_ref=None):
		path_root = path_root or self.path_root
		path_ref = path_ref or self.path_ref

		import os
		meta = {'root_exists': None,
				'ref_exists': None}
		try:
			meta['root_exists'] = os.path.exists(path_root)
		except:
			pass

		try:
			ref = (path_root + '/' + path_ref)
			meta['ref_exists'] = os.path.exists(ref)
		except:
			pass

		self._path_meta = str(meta)
		return meta

	@sq.orm.validates('type')
	def _validate_type(self, key, value):
		value = value.capitalize()
		for t in self.tasks:
			# will this fire a commit?
			t.asset_type = value
		return value


	@sq.orm.validates('path_root')
	def _validate_path_root(self, key, value):
		if not value:
			self.set_path_meta(None)
			return None
		if value.endswith('/'):
			value = value[:-1]

		if value.startswith('\\\\'): # unc
			return value

		self.set_path_meta(value)
		return value.replace('\\','/').replace('//','/')


	@sq.orm.validates('path_ref')
	def _validate_path_ref(self, key, value):
		if not value:
			self.set_path_meta(path_ref=None)
			return None
		value = value.replace('\\','/')
		if self.path_root:
			value = value.replace(self.path_root,'')
		##if not value.startswith('rig/'):
		##	# too much magic?
		##	import os
		##	value = os.path.basename(value)
		##	self.set_path_meta(path_ref=value)
		return value


# ==============================================================================

class Assetfile(_b.EntityBase, DeclarativeBase,
                _b.ProjectLink_mixin,
                _b.Thumbnail_mixin):
	__tablename__ =  'Assetfile' # two caps! case sensitive pain
	name           = sq.Column(sq.Unicode(256))
	type           = sq.Column(sq.Unicode(256))
	step           = sq.Column(sq.Unicode(16))
	status         = sq.Column(sq.Unicode(16))
	link_type      = sq.Column(sq.Unicode(32))
	format         = sq.Column(sq.Unicode(16))
	path           = sq.Column(sq.Unicode(256))
	path_origin    = sq.Column(sq.Unicode(256))
	file_created   = sq.Column(sq.DateTime, nullable=True)
	file_modified  = sq.Column(sq.DateTime, nullable=True)
	status_changed = sq.Column(sq.DateTime, nullable=True)
	file_size      = sq.Column(sq.Integer, nullable=True)
	file_size_pretty = sq.Column(sq.Unicode(256))
	comment        = sq.Column(sq.VARCHAR(6666))
	link_code      = sq.Column(sq.Unicode(256))
	frame          = sq.Column(sq.Integer, nullable=True)
	version        = sq.Column(sq.Unicode(256))
	data           = sq.Column(sq.PickleType)
	show_in_project_gallery = sq.Column(sq.Boolean, default=0)
	#_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	#_thumbnail2    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	def extract(self, extract_thumbnails=True):
		data = super(Assetfile, self).extract(extract_thumbnails)
		if data.get('asset'):
			data['asset'] = self.asset.extract(extract_thumbnails)
		return data


	@sq.orm.validates('status')
	def _validate_status(self, key, value):
		if (value or self.status)\
		   and value != self.status:
			self.status_changed = dt.datetime.now()
			self.status_changed_by = qshot.LoggedInUser.name
		return value

# ==============================================================================

class Config(_b.EntityBase, DeclarativeBase):
	__tablename__ =  'Config'

	projectname      = sq.Column(sq.String(256),  default='')  #lc
	category         = sq.Column(sq.String(256),  default='')  #uc
	key              = sq.Column(sq.String(256),  default='')  #uc
	code             = sq.Column(sq.String(256),  default='')  #uc
	value            = sq.Column(sq.Unicode(9999),default=u'') #uc
	data             = sq.Column(sq.PickleType)
	datatype         = sq.Column(sq.Unicode(16),  default=u'') #uc
	qshot            = sq.Column(sq.Boolean,      default=False)
	project_config   = sq.Column(sq.Boolean,      default=False)
	environment      = sq.Column(sq.Boolean,      default=False)
	protected        = sq.Column(sq.Boolean,      default=False)
	retired          = sq.Column(sq.Boolean,      default=False)
	type             = sq.Column(sq.Unicode(64),  default=u'') #uc
	username         = sq.Column(sq.Unicode(64),  default=u'') #uc
	description      = sq.Column(sq.Unicode(9999),default=u'') #uc

	project_id  = sq.Column(sq.Integer, sq.ForeignKey(cap('Project.id')))
	project     = sq.orm.relationship(cap('Project'),
	                                  primaryjoin='Config.project_id==Project.id',
	                                  backref='dconfig',
	                                  lazy='select')
	user_id = sq.Column(sq.Integer, sq.ForeignKey(cap('User.id')))
	user    = sq.orm.relationship(User, # can use both table class and just name here
	                              primaryjoin='Config.user_id==User.id',
	                              backref='dconfig',
	                              lazy='select')

# $787844
#Using sqh.setup_one_to_many breaks in a strange way:
##sqh.setup_one_to_many(Project, Config, backref='dconfig', print_=True)
##sqh.setup_one_to_many(User,  Config, backref='dconfig', print_=True)
"""
--------------------------------------------------------------------------------
#setup_one_to_many
config.project_id = Column('project_id', Integer,
                            ForeignKey('Project.id', use_alter=True,
                                        name='config_Project'))
config.project = relationship(Project,
                              primaryjoin = 'config.project_id==Project.id',
                              post_update = True, uselist = False,
                              backref = 'dconfig'))

#setup_one_to_many
config.user_id = Column('user_id', Integer,
                         ForeignKey('User.id', use_alter=True,
                                     name='config_User'))
config.user = relationship(User,
                           primaryjoin = 'config.user_id==User.id',
                           post_update = True, uselist = False,
                           backref = 'dconfig'))

The following suddenly stops working

Project.find_one(Project.id==1000)
> Table has no property `code`
"""

# ==============================================================================

class Computer(_b.EntityBase, DeclarativeBase):
	__tablename__ =  'Computer'
	name                = sq.Column(sq.String(256),  default='')  #lc
	category            = sq.Column(sq.String(32),  default='')  #lc
	device_type         = sq.Column(sq.String(72),   default='')  #lc
	primary_owner_name  = sq.Column(sq.String(128),  default='')  #lc
	comments            = sq.Column(sq.Unicode(2048), default=u'')  #lc
	site                = sq.Column(sq.VARCHAR(128), default='')  #lc
	location            = sq.Column(sq.VARCHAR(128), default='')  #lc
	manufacturer        = sq.Column(sq.String(128),  default='')  #lc
	raw_model           = sq.Column(sq.String(128),  default='')  #lc
	processor_type      = sq.Column(sq.String(128),  default='')  #lc
	human_readable_memory = sq.Column(sq.String(128),default='')  #lc
	location            = sq.Column(sq.String(128),  default='')  #lc
	ip_address          = sq.Column(sq.String(128),  default='')  #lc
	last_boot_up_time   = sq.Column(sq.DateTime)
	number_of_processors= sq.Column(sq.Integer,      default=0)
	spiceworks_id       = sq.Column(sq.Integer,      default=0)
	spiceworks_sync     = sq.Column(sq.DateTime)
	qshot               = sq.Column(sq.String(24),  default='')  #lc
	qshot_beta          = sq.Column(sq.String(24),  default='')  #lc
	qshot_64            = sq.Column(sq.String(24),  default='')  #lc
	python_benchmark    = sq.Column(sq.Float)
	comprank_group      = sq.Column(sq.Integer)

# ==============================================================================

class Sequence(_b.EntityBase, DeclarativeBase,
               _b.ProjectLink_mixin,
               _b.Thumbnail_mixin):
	"""Sequences are made up of shots, and (optionally) scenes.

	The Sequence table has only a limited number of unique attributes.
	It also has a number of attributes that *can* be set on a sequence basis,
	but where it may be preferable to set them on each individual shot. These
	include ``time_of_day``, ``location``, and ``status``.

	Finally, each sequence has several summary attributes that are set automatically
	whenever the corresponding attributes are changed on any of the shots that
	belong to the sequence. These include ``shot_count`` and ``cut_duration`` (``length``).

	Note that depending on the workflow chosen, a sequence may be linked to
	several scenes, in addition to being linked to shots. If so, these scene
	records will also be linked to the same shots. We generally define scenes
	as the exact equivalents of Maya scene files, so if a sequence has 10 shots that
	are animated in 3 Maya scenes, the corresponding database record for that
	sequence will have 10 shots and 3 scenes.

	``Sequence`` must be initialized with ``code`` and ``project``.
	Shots may be added later. Each sequence must have unique names on a per project basis.

	``Sequence`` can be linked to ``Asset``, ``Shot``, ``Scene``, ``Version``,
	``Assetfile``, ``Task``
	"""
	__tablename__ =  cap('Sequence')
	_force_project = True

	title       = sq.Column(sq.Unicode(256))
	description = sq.Column(sq.Unicode(4000))
	projectname = sq.Column(sq.Unicode(64))
	status      = sq.Column(sq.String(16))
	##old_name    = sq.Column(sq.String(32)) # deprecate

	location    = sq.Column(sq.String(64))
	##int_ext     = sq.Column(sq.String(12)) # deprecate
	char_names  = sq.Column(sq.String(888))
	#screenplay  = sq.Column(sq.Unicode(6666))

	time_of_day = sq.Column(sq.Unicode(256))
	shot_count  = sq.Column(sq.Integer, nullable=True)
	cut_duration = sq.Column(sq.Integer, nullable=True)
	seconds     = sq.Column(sq.Integer, nullable=True)

	audio          = sq.Column(sq.String(256), default='')
	seq_grouping   = sq.Column(sq.String(256), default='') # hakkebakke
	##path_root      = sq.Column(sq.Unicode(256)) # deprecate
	##_thumbnail     = sq.Column(sq.VARCHAR(2048))

	# project specific stuff
	##water          = sq.Column(sq.String(256)) # elias
	##mood           = sq.Column(sq.String(256)) # elias

	@sq.orm.validates('audio', 'path_root')
	def _validate_sequence(self, key, value):
		return value.replace('\\','/').replace('"','')


# ==============================================================================


class Scene(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin):
	__tablename__ =  cap('Scene')

	description = sq.Column(sq.Unicode(2000))
	projectname = sq.Column(sq.String(64))
	seqname = sq.Column(sq.String(64))
	path_root  = sq.Column(sq.String(64))
	path_base = sq.Column(sq.String(256))

	@sq.orm.validates('sequence')
	def _validate_sequence(self, key, value):
		self.seqname = value and value.code or None
		return value

# Sequence > Scene
Sequence.scenes = sq.orm.relationship(cap('Scene'),   back_populates='sequence', lazy='select')
Scene.sequence = sq.orm.relationship(cap('Sequence'), back_populates='scenes', lazy='subquery')
##                                     primaryjoin='Scene.sequence_id==Sequence.id',
##                                      lazy=False)
Scene.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Sequence.id')))


# ==============================================================================



class Shot(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Shot')
	_force_project = True

	id = sq.Column(sq.Integer, primary_key=True, doc="Primary key",
	               info={'no_events': True})

	#projectname = sq.Column(sq.String(64))
	seqname     = sq.Column(sq.String(64))
	scenename   = sq.Column(sq.String(256),nullable=True)
	shortname   = sq.Column(sq.String(16))
	_color      = _DEFERRED(sq.Column(sq.String(16)))

	title       = sq.Column(sq.String(256))
	description = sq.Column(sq.Unicode(2000))
	tagstr      = sq.Column(sq.Unicode(512), default=u'')
	status      = sq.Column(sq.String(64))

	# solan
	time_of_day  = sq.Column(sq.String(64), default='')
	location     = sq.Column(sq.String(64), default='')
	has_dialogue = sq.Column(sq.Boolean, default=0)
	screenplay   = _DEFERRED(sq.Column(sq.Unicode(9999), default=u''))

	cut_duration = sq.Column(sq.Integer, default=0)
	cut_in       = sq.Column(sq.Integer, default=0)
	cut_order    = sq.Column(sq.Integer, default=0)
	cut_out      = sq.Column(sq.Integer, default=0)

	play_in       = sq.Column(sq.Integer, default=0)
	play_out      = sq.Column(sq.Integer, default=0)

	edit_in      = sq.Column(sq.Integer, default=0)
	edit_out     = sq.Column(sq.Integer, default=0)
	cut_data     = _DEFERRED(sq.Column(sq.PickleType))
	fps          = _DEFERRED(sq.Column(sq.Integer, default=0))
	rotate       = sq.Column(sq.Integer, default=0)
	audio        = sq.Column(sq.String(256))
	audio_offset = sq.Column(sq.Integer, default=0)

	# path_root: 39265 custom_shotdir - deprecated in sql.model
	# only in use on knerten, but expected by shot_menu.setup_path_actions
	# but some gui code still expects it
	path_root    = sq.Column(sq.Unicode(256))
##	_thumbnail   = sq.Column(sq.VARCHAR(1500))
##	_thumbnail2  = sq.Column(sq.VARCHAR(1500))

	sm_passes          = sq.Column(sq.Unicode(1111),  default=u'', info={'name': 'Layers to shoot'})
	sm_notes           = sq.Column(sq.Unicode(6666), default=u'')
	sm_anim            = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Animation notes'})
	sm_set             = sq.Column(sq.Unicode(512),  default=u'', info={'name': 'Set notes'})
	sm_prop_anim       = sq.Column(sq.Unicode(256),  default=u'')
	#sm_prop_special    = sq.Column(sq.Unicode(256),  default=u'')
	#sm_puppet          = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet_count    = sq.Column(sq.Integer,       default=0)
	sm_rig             = sq.Column(sq.Unicode(1600), default=u'', info={'name': 'Rig notes'})
	sm_camera          = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Camera notes'})
	sm_moco            = sq.Column(sq.Unicode(1111), default=u'', info={'name': 'Moco'})
	sm_vfx             = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Vfx notes'})
	sm_mattepaint      = sq.Column(sq.Unicode(256),  default=u'')
	sm_custom_light    = sq.Column(sq.Unicode(128),  default=u'')
	sm_shoot_comment   = sq.Column(sq.Unicode(1600), default=u'')

	vfx_chromakey      = sq.Column(sq.Boolean, default=False)
	vfx_mattepainting  = sq.Column(sq.Boolean, default=False)
	vfx_backdrop       = sq.Column(sq.Boolean, default=False)
	vfx_setextension   = sq.Column(sq.Boolean, default=False)
	vfx_rigremoval     = sq.Column(sq.Boolean, default=False)
	vfx_cg             = sq.Column(sq.Boolean, default=False)
	vfx_tracking       = sq.Column(sq.Boolean, default=False)
	vfx_roto           = sq.Column(sq.Boolean, default=False)
	vfx_prep           = sq.Column(sq.Boolean, default=False)
	vfx_comp           = sq.Column(sq.Boolean, default=False)
	vfx_deflicker      = sq.Column(sq.Boolean, default=False)
	vfx_5k             = sq.Column(sq.Boolean, default=False)

##	vfx_fire_smoke     = sq.Column(sq.Boolean, default=False)
##	vfx_ui             = sq.Column(sq.Boolean, default=False)
##	vfx_3d_rocket      = sq.Column(sq.Boolean, default=False)
##	vfx_fishbowl       = sq.Column(sq.Boolean, default=False)


	sec_per_day        = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled seconds per day'})
	sched_setup_time   = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled setup time'})
	sched_light_time   = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled lighting time'})
	sched_unit         = sq.Column(sq.Integer,  info={'name': 'Scheduled unit'})
	sched_date         = sq.Column(sq.DateTime, info={'name': 'Scheduled date'})
	sched_anim         = sq.Column(sq.String(32), default='', info={'name': 'Scheduled anmator'})
	sched_dop          = sq.Column(sq.String(32), default='', info={'name': 'Scheduled cinematographer'})

	shoot_started      = sq.Column(sq.DateTime)
	shoot_finished     = sq.Column(sq.DateTime)
	shoot_week         = sq.Column(sq.Integer)
	comp_week          = _DEFERRED(sq.Column(sq.Integer))
	audio_created      = _DEFERRED(sq.Column(sq.Date))
	xsheet_created     = _DEFERRED(sq.Column(sq.Date))
	xsheet_audio_offset= _DEFERRED(sq.Column(sq.Integer))

	dialogue           = sq.Column(sq.Unicode(1000))
	dialogue_english   = sq.Column(sq.Unicode(1000))

	parent_id = sq.Column(sq.Integer, sq.ForeignKey(id))
	_cache_parent_child = sq.Column(sq.String(1024), default='')
	#_parent   = sq.Column(sq.String(256), default='')
	parent = sq.orm.relation('Shot', remote_side=[id], backref="children", lazy='select')

##	# many2many link to same table
##	# http://docs.sqlalchemy.org/en/latest/orm/join_conditions.html#self-referential-many-to-many-relationship
##	"""
##	CREATE TABLE x_shot_2_shot (
##	    parent_id INTEGER NOT NULL,
##		child_id INTEGER NOT NULL,
##		PRIMARY KEY (parent_id, child_id),
##		FOREIGN KEY(parent_id) REFERENCES `Shot` (id),
##		FOREIGN KEY(child_id) REFERENCES `Shot` (id)
##	)
##	"""
##	_relationship_shot_shot = sq.Table('x_shot_2_shot', DeclarativeBase.metadata,
##	                                   sq.Column("parent_id", sq.Integer, sq.ForeignKey("Shot.id"), primary_key=True),
##	                                   sq.Column("child_id",  sq.Integer, sq.ForeignKey("Shot.id"), primary_key=True))
##
##	right_nodes = relationship("Node",
##	                           secondary=node_to_node,
##	                           primaryjoin=id==node_to_node.c.left_node_id,
##	                           secondaryjoin=id==node_to_node.c.right_node_id,
##	                           backref="left_nodes"
##	)

	# dont think this is in use
	_duplicate = {
	    'exclude': ['_thumbnail','code','created_at','created_by_id','created_by_str',
	                'cut_duration','cut_in','cut_order','cut_out', 'edit_in','edit_out',
	                'id','project_id','projectname','retired','shortname','seqname',
	                'sequence_id','sm_puppet_count',
	                'title','updated_at','updated_by_id','updated_by_str',
	                'xsheet_audio_offset','xsheet_created'],
	    'merge': ['description','dialogue','dialogue_english','has_dialogue','location',
	              'path_root','rotate','scene_id','scenename','sched_anim','sched_date',
	              'sched_dop','sched_unit','shoot_finished','shoot_started','shoot_week',
	              'shotgroup_id','sm_anim','sm_camera','sm_mattepaint','sm_moco','sm_notes',
	              'sm_passes','sm_rig','sm_set','sm_vfx','status','tagstr','time_of_day',],
	    'anytrue': ['vfx_5k','vfx_backdrop','vfx_cg','vfx_chromakey','vfx_comp','vfx_deflicker','vfx_mattepainting','vfx_prep',
	                'vfx_rigremoval','vfx_roto','vfx_setextension','vfx_tracking']}

	@sq.orm.validates('audio')
	def _validate_audio(self, key, value):
		if value in (-1,'-1',None):
			value = ''
		else:
			value = value.replace('\\','/')\
			              .replace('"','')\
			              .replace('[Vo|VoMu]', 'VoMu')
		return value

	@sq.orm.validates('sequence')
	def _validate_sequence(self, key, value):
		self.seqname = value and value.code or None
		return value

	@sq.orm.validates('scene')
	def _validate_scene(self, key, value):
		self.scenename = value and value.code or None
		return value

	@sq.orm.validates('audio')
	def _validate_audio(self, key, value):
		if value in (-1,'-1', None):
			value = '' # stupid bug
		return value

	@sq.orm.validates('cut_in')
	def _validate_cut_in(self, key, value):
		self._set_duration(cut_in=value)
		return value

	@sq.orm.validates('cut_out')
	def _validate_cut_out(self, key, value):
		self._set_duration(cut_out=value)
		return value

	def _set_duration(self, cut_in=None, cut_out=None):
		if cut_in is None:
			cut_in = self.cut_in
		if cut_out is None:
			cut_out = self.cut_out

		if cut_in is not None and cut_out is not None:
			if (cut_in, cut_out) == (0,0):
				duration = 0
			else:
				duration = cut_out - cut_in + 1
			if self.cut_duration != duration:
				self.cut_duration = duration
		else:
			# Bad idea! None + 123 will fail. Should set to 0, but think about side effects first
			self.cut_duration = None

	@sq.orm.validates('sched_unit')
	def _validate_sched_unit(self, key, value):
		if isinstance(value, (int,long)) and value < 0:
			value = None
		return value

	@sq.orm.validates('_cache_parent_child')
	def _validate_cache_parent_child(self, key, value):
		print '_cache_parent_child', self, "'%s'" % value
		return value

##	@sq.orm.validates('parent')
##	def _setting_parent_id(self, key, value):
##		if value is None:
##			# When setting value on self to None, self.parent has already been
##			# set to None, so need to find the parent in another way, in order
##			# to change the corresponding value on the parent and siblings
##			parent = self.find(Shot.id==self.parent_id)
##		else:
##			parent = self.parent
##
##		data = {'parent': {'id': parent.id, 'code': parent.code},
##		        'children': [{'id': c.id, 'code': c.code}
##		                     for c in parent.children]}
##		import json
##		jsondata = json.dumps(data)
##
##		parent._cache_parent_child = jsondata
##		#parent.code += ' %s' % id(parent)
##		for c in self.parent.children:
##			#c.code += ' %s' % id(c)
##			c._cache_parent_child = jsondata
##		#print parent
##		#print '   ', parent.children[0]
##		#print '   ', parent.children[1]
##		return value

	@sq.orm.validates('parent')
	def _validate_parent(self, key, parent):
		if parent is None:
			if self.parent:
				# TODO: Looks like we're removing the current shot, so we need to
				# update the parent and other children as well. But maybe that's
				# hard, cause this shot is still a child of the parent
				children = [c for c in self.parent.children if c is not self]
				removed_parent = self.parent
				self.parent.children = children
				#self.parent._validate_children(None, None)

				data = {'parent': {'id': self.id, 'code': self.code},
						'children': [{'id': c.id, 'code': c.code}
						             for c in children]}
				import json
				jsondata = json.dumps(data)

				removed_parent._cache_parent_child = jsondata
				for c in children:
					c._cache_parent_child = jsondata

			self._cache_parent_child = ''
		else:
			#self.parent._validate_children('', self.parent.children)
			children = sorted(set(parent.children + [self]), key=lambda x: x.code)
			data = {'parent': {'id': parent.id, 'code': parent.code},
				    'children': [{'id': c.id, 'code': c.code}
				                 for c in children]}
			import json
			jsondata = json.dumps(data)

			parent._cache_parent_child = jsondata
			for c in children:
				c._cache_parent_child = jsondata
##			# When setting value on self to None, self.parent has already been
##			# set to None, so need to find the parent in another way, in order
##			# to change the corresponding value on the parent and siblings
##			parent = self.find(Shot.id==self.parent_id)
##		#else:
##		#	parent = self.parent
##		CHILDREN = parent.children
##		data = {'parent': {'id': parent.id, 'code': parent.code},
##		        'children': [{'id': c.id, 'code': c.code}
##		                     for c in parent.children]}
##		import json
##		jsondata = json.dumps(data)
##
##		#parent._cache_parent_child = jsondata
##		#parent.code += ' %s' % id(parent)
##		##for c in self.parent.children:
##		##	c._cache_parent_child = jsondata
##		###print parent
##		#print '   ', parent.children[0]
##		#print '   ', parent.children[1]
		return parent

	@sq.orm.validates('children')
	def _validate_children(self, key, value):
##		##if value is None:
##		##	# When setting value on self to None, self.parent has already been
##		##	# set to None, so need to find the parent in another way, in order
##		##	# to change the corresponding value on the parent and siblings
##		##	parent = self.find(Shot.id==self.parent_id)
##		##else:
##		##	parent = self.parent
##        ##
		children = self.children[:]
		children.append(value)
		children = sorted(children, key=lambda x: x.id)

		data = {'parent': {'id': self.id, 'code': self.code},
		        'children': [{'id': c.id, 'code': c.code}
		                     for c in children]}
		import json
		jsondata = json.dumps(data)

		self._cache_parent_child = jsondata
		###parent.code += ' %s' % id(parent)
		for c in children:
			##c.code += ' %s' % id(c)
			c._cache_parent_child = jsondata
		###print parent
		###print '   ', parent.children[0]
		###print '   ', parent.children[1]
		return value
	@property
	def seconds(self):
		if self.cut_duration not in (None, '') and self.project:
			fps = self.project.fps
			import qshot.lib.helpers as h
			return h.sec2str(float(self.cut_duration) / 24, shortname=True, decimals=1)
		return ''

	def extract(self, extract_thumbnails=True):
		data = super(Shot, self).extract(extract_thumbnails)
		data['seconds'] = self.seconds
		return data

	def add_tag(self, value):
		if not value:
			return
		if not self.tagstr:
			self.tagstr = value
		else:
			tags = map(unicode.lower, self.tagstr.split('#'))
			if value.lower() not in tags:
				self.tagstr += '#'+value

	def add_metadata(self, key, value):
		if not key and isinstance(value, dict):
			# replace existing metadata
			for k, v in value.items():
				if v is not None \
				   and not isinstance(v, (basestring, int, float, long,
				                          datetime.date, datetime.datetime)):
					value[k] = str(v)
			self._metadata = unicode(value)
		else:
			metadata = eval(self._metadata) if self._metadata else {}
			metadata[key] = key

	@property
	def data(self):
		if self._metadata:
			return eval(self._metadata)
		else:
			return {}

	def resolve_audio(self):
		if self.audio:
			if ':' in self.audio:
				return self.audio
			else:
				return os.path.join(self.project.path_root, self.audio)
		return None

	@property
	def anim_days(self):
		if self.cut_duration and self.sec_per_day:
			return (self.cut_duration / 24) / self.sec_per_day
		return 0

class Shotgroup(_b.EntityBase, DeclarativeBase,
                _b.ProjectLink_mixin):
	__tablename__ =  cap('Shotgroup')
	name = sq.Column(sq.String(256))
	count = sq.Column(sq.Integer)
	shotnames = sq.Column(sq.String(256))
sqh.setup_one_to_many(Shotgroup,  Shot)



class Audiofile(_b.EntityBase, DeclarativeBase):
	"""Represents an audio file connected to a shot"""
	__tablename__ =  cap('Audiofile')
	sourcefile = sq.Column(sq.String(256))
	data       = sq.Column(sq.PickleType)
	length     = sq.Column(sq.Integer)
	head       = sq.Column(sq.Integer)
	tail       = sq.Column(sq.Integer)
	fps        = sq.Column(sq.Integer)
	offset_seconds = sq.Column(sq.Float)
	offset_microseconds = sq.Column(sq.Integer)
	file_created = sq.Column(sq.DateTime)
	path_root  = sq.Column(sq.String(256))
	path_base  = sq.Column(sq.String(256))

	#project_id = sq.Column(sq.Integer, sq.ForeignKey('Project.id'))
	shot_id    = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))
	shot       = sq.relationship('Shot', backref=sq.backref('audio_file', uselist=False))
	take_id    = sq.Column(sq.Integer, sq.ForeignKey('Take.id'))
	take       = sq.relationship('Take', backref=sq.backref('audio_file', uselist=False))

	@property
	def path(self):
		from qshot import Path
		return Path(os.path.normpath('%s/%s' % (self.path_root, self.path_base)))


# ==============================================================================


class Note(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Note')

	author         = sq.Column(sq.String(64),     default='')
	status         = sq.Column(sq.String(16),     default='')
	closed         = sq.Column(sq.Boolean,        default=0)
	type           = sq.Column(sq.String(16),     default='')
	linked_entity_type = sq.Column(sq.String(16), default='')
	link_code      = sq.Column(sq.String(256),    nullable=True)
	step           = sq.Column(sq.String(16),     default='')
	subject        = sq.Column(sq.String(256),    default='')
	content        = sq.Column(sq.String(4444),   default='')
	attachment     = sq.Column(sq.Text)
##	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##	_thumbnail2    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})


	# notebranch
	@sq.orm.validates('subject','content')
	def _validate_subject_content(self, key, value):
		if hasattr(self, '_CHECK_NOTEWIDGET_BUG')\
			and getattr(self, key) and value in (None,''):
			raise Exception('pikkefaen')
		return value

	@sq.orm.validates('linked_entity_type', 'step', 'attachment')
	def _validate_set_thumbnail(self, key, value):
		if not hasattr(self, 'DONT_SET_THUMBNAIL'):
			if key=='attachment':
				self.set_thumbnail(value)
			else:
				self.set_thumbnail()
		return value

	@sq.orm.validates('takes')
	def _validate_takes(self, key, take):
		# NOT TESTED: Having more than one take assigned to Note.
		if self.shots:
			warnings.warn('Note already has shots assigned')
		if take.shots:
			self.shots.extend(take.shots)
			self.linked_entity_type = 'Shot'
			self.link_code =  take.shots[0].code
		else:
			self.linked_entity_type = 'Take'
			self.link_code =  take.code

		if take.versions:
			# Todo: Should maybe use corresponding version step, like shoot version if this is a shoot note
			versions_by_date = sorted([v for v in take.versions], key=lambda x: x.newest)
			self._thumbnail = versions_by_date[-1]._thumbnail
		return take

	def link_tasks_to_note(self, tasks, append=False):
		"""Links a list of tasks to the current note"""
		# 2.5/3.0 versions of this method are sightly different - should combine
		self.DONT_SET_THUMBNAIL =  True
		if not tasks:
			return None
		if not all([isinstance(t, Task) for t in tasks]):
			raise TypeError('tasks not Task')

		all_tasks = tasks
		if append:
			print 'NOT TESTED e30ejd'
			tasks = tasks[:]
			#all_tasks.extend(note.tasks)
			all_tasks.extend([t for t in self.tasks if t not in tasks])

		if len(set([t.step for t in all_tasks])) != 1:
			raise Exception('Tasks with different step')

		task_entities = [t.entity for t in all_tasks]
		task_entities = list(set(task_entities))
		task_entity_type = [t.__tablename__ for t in task_entities]
		task_entity_type = list(set(task_entity_type))
		if len(task_entity_type) != 1:
			raise Exception('tasks connected to different types')

		if not tasks:
			raise Exception('no matching tasks')

		if append:
			print 'NOT TESTED e30ejd'
			self.tasks.extend([t for t in tasks if t not in self.tasks]) # new ones first or last?
		else:
			self.tasks = tasks

		self.linked_entity_type = task_entity_type[0]
		self.step = tasks[0].step

		del(self.DONT_SET_THUMBNAIL)
		self.set_thumbnail()
		return True


	def set_task_step(self, step, auto_create_tasks=False):
		self.DONT_SET_THUMBNAIL =  True
		if not step:
			self.tasks = []
			self.step = None
			return []
		if self.linked_entity_type=='Asset':
			linked_ids = [x.id for x in self.assets]
			tasks = Task.find(Task.asset_id.in_(linked_ids),
						      Task.step == step)
		elif self.linked_entity_type=='Shot':
			linked_ids = [x.id for x in self.shots]
			tasks = Task.find(Task.shot_id.in_(linked_ids),
						      Task.step == step,
			                  precommit = False)
		else:
			self.step = step
			del(self.DONT_SET_THUMBNAIL)
			self.set_thumbnail()
			return

		if not linked_ids:
			warnings.warn('No linked entities found')

		self.tasks = tasks
		self.step = step

		del(self.DONT_SET_THUMBNAIL)
		self.set_thumbnail()
		return tasks


	def set_thumbnail(self, attachment=None):
		def equal(ent1, ent2):
			return ent1.thumbnail.get('thumbnail_created_at') == ent2.get('thumbnail_created_at')
		n = self
		attachment = attachment or n.attachment
		if attachment:
			try:
				from qshot import Path
				import datetime
				attached = eval(attachment)[0][0]
				if n._thumbnail != str(attached):
					n._thumbnail = str(attached)
					return
			except:
				pass
		elif n.tasks and n.tasks[0]._thumbnail:
			n._thumbnail = n.tasks[0]._thumbnail
		elif n.shots:
			if n.versions:
				n._thumbnail = n.versions[0]._thumbnail
			else:
				n
			# if shot has thumbnails
			#elif n.shots[0]._thumbnail:
			#	n._thumbnail = n.shots[0]._thumbnail
		elif n.assets:
			if n._thumbnail != n.assets[0]._thumbnail:
				n._thumbnail = n.assets[0]._thumbnail



# ==============================================================================


class Recipient(DeclarativeBase):
	__tablename__ =  cap('Recipient')

	id = sq.Column(sq.Integer, primary_key=True,
				   info={'no_events': True})
	user_name      = sq.Column(sq.String(256))
	user_shortname = sq.Column(sq.String(256))
	read           = sq.Column(sq.Boolean)
	auto_linked    = sq.Column(sq.Boolean, nullable=True)

	@sq.orm.validates('user') #link
	def _validate_name(self, key, value):
		self.user_name = value.name
		self.user_shortname = value.shortname
		return value



# ==============================================================================


class Reply(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('Reply')

	author         = sq.Column(sq.String(64))
	written_by     = sq.Column(sq.String(10))
	status         = sq.Column(sq.String(16))
	content        = sq.Column(sq.String(4444))

Note.replies = sq.orm.relationship(cap('Reply'),
                                   back_populates = 'note',
                                   lazy=True)
Reply.note = sq.orm.relationship(cap('Note'),
                                 back_populates='replies',
                                 primaryjoin='Reply.note_id==Note.id',
                                 lazy=True)
Reply.note_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Note.id')))


# ==============================================================================

class Playlist(_b.EntityBase, DeclarativeBase,
               _b.ProjectLink_mixin,
               _b.Thumbnail_mixin):
	__tablename__ =  cap('Playlist')

	name         = sq.Column(sq.String(128))
	#seqname      = sq.Column(sq.String(32))
	type         = sq.Column(sq.String(32))
	link_type    = sq.Column(sq.String(16))
	status       = sq.Column(sq.String(16))
	description  = sq.Column(sq.VARCHAR(2048))
	length       = sq.Column(sq.Integer, default=0)
	count        = sq.Column(sq.Integer, default=0)
	edl          = sq.Column(sq.VARCHAR(256))
##	_thumbnail   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##	_thumbnail2   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})


class Playlistentry(_b.EntityBase, DeclarativeBase,
                    _b.ProjectLink_mixin):
	__tablename__ =  cap('Playlistentry')
	#order  = sq.Column(sq.Integer)
	length = sq.Column(sq.Integer)
	link_type    = sq.Column(sq.String(16))
	link_code    = sq.Column(sq.String(256))
	length       = sq.Column(sq.Integer, default=0)
	cut_in       = sq.Column(sq.Integer, default=0)
	cut_order    = sq.Column(sq.Integer, default=0)
	cut_out      = sq.Column(sq.Integer, default=0)
	edit_in      = sq.Column(sq.Integer, default=0)
	edit_out     = sq.Column(sq.Integer, default=0)
	#source_in    = sq.Column(sq.Integer, default=0)
	#source_out   = sq.Column(sq.Integer, default=0)
	#fps          = sq.Column(sq.Integer, default=0)

	#aspect_ratio = _DEFERRED(sq.Column(sq.Float, default=''))
	#rotate       = sq.Column(sq.Integer)
	#published    = sq.Column(sq.String(128))
	audio        = sq.Column(sq.String(256), default='')
	audio_offset = sq.Column(sq.Integer, nullable=0)


sqh.setup_one_to_many(Playlist, Playlistentry)
sqh.setup_one_to_many(Shot,     Playlistentry)
sqh.setup_one_to_many(Version,  Playlistentry)


# ==============================================================================

class Take(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.SequenceLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Take')

	def __init__(self, *args, **kwargs):
		super(Take, self).__init__(*args, **kwargs)

	code          = sq.Column(sq.String(64))
	name          = sq.Column(sq.String(64), default='') # name
	description   = sq.Column(sq.Unicode(256), default=u'') # name
	started       = sq.Column(sq.DateTime,
	                          doc='The oldest frame in the main take X1 folder, not including deleted frames.')
	oldest_frame  = sq.Column(sq.DateTime,
	                          doc='The oldest frame in the whole take folder, including frames removed by conform.')
	finished      = sq.Column(sq.DateTime) # 'timeFinished',
	seqname       = sq.Column(sq.String(32), default='')
	shotname      = sq.Column(sq.String(32), default='')
	layer         = sq.Column(sq.String(32), default='')
	takenum       = sq.Column(sq.Integer)
	exposures     = sq.Column(sq.Integer)
	image_quality = sq.Column(sq.String(16), default='')
	status        = sq.Column(sq.String(32), default='')

	length_full   = sq.Column(sq.Integer) # move solan1 data and deprecate this
	length_real   = sq.Column(sq.Integer)
	length_xsheet = sq.Column(sq.Integer)
	head          = sq.Column(sq.Integer)
	tail          = sq.Column(sq.Integer)
	cut_in        = sq.Column(sq.Integer)
	cut_out       = sq.Column(sq.Integer)
	audio         = sq.Column(sq.String(256), default='')
	audio_offset  = sq.Column(sq.Integer)

	animator      = sq.Column(sq.Unicode(32), default=u'')
	lighting_camera = sq.Column(sq.Unicode(32), default=u'')
	camera_assistant = sq.Column(sq.Unicode(32), default=u'')
	camera        = sq.Column(sq.String(32), default='')
	lens          = sq.Column(sq.String(32), default='')
	iso           = sq.Column(sq.String(32), default='')
	aperture      = sq.Column(sq.String(32), default='')
	shutter       = sq.Column(sq.String(32), default='')
	camera_motion = sq.Column(sq.String(32), default='')
	aspect        = sq.Column(sq.Float)
	rotate        = sq.Column(sq.Integer)
	comment       = sq.Column(sq.Unicode(2048))
	path_base     = sq.Column(sq.String(256), default='')
	created       = sq.Column(sq.Boolean)
	local_shoot   = sq.Column(sq.Boolean, default=False)
	local_purged  = sq.Column(sq.Boolean, default=False)
	moved         = sq.Column(sq.Boolean, default=False)
	machine       = sq.Column(sq.VARCHAR(32), default='')
	main          = sq.Column(sq.Boolean)
	_overrides    = sq.Column(sq.String(256), info={'join': ','})
	tagstr        = sq.Column(sq.Unicode(2000), default=u'')
	#xml          = sq.Column(sq.VARCHAR(256))
	# new knerten columns
	#comment_shot = sq.Column(sq.Unicode(2000), default=u'')
	cut_in_tc    = sq.Column(sq.Integer)
	cut_out_tc   = sq.Column(sq.Integer)
	shoot_day    = sq.Column(sq.Integer)
##	_thumbnail    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##	_thumbnail2   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	@sq.orm.validates('main')
	def _validate_main(self, key, value):
		if hasattr(self, 'NO_VALIDATION'):
			return value
		if not self.id:
			return value
		if value:
			# When setting this take no main, set all others to not main,
			# including each take's versions
			parent_shot = self.shots[0]
			for take in parent_shot.takes:
				if take is not self:
					take.NO_VALIDATION = True
					take.main = False
					del(take.NO_VALIDATION)
					for version in take.versions:
						version.master = False

		# set all master on this take's versions to same value
		for version in self.versions:
			version.master = value
		return value

# ==============================================================================


class Task(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Task')
	"""
	ALTER TABLE `qshot4`.`task`
	   ADD COLUMN `bid_days2` INT(11) NULL AFTER `_thumbnail2`,
	   ADD COLUMN `days_adjust2` INT(11) NULL AFTER `bid_days2`,
	   ADD COLUMN `worked2` INT(11) NULL AFTER `days_adjust2`,
	   ADD COLUMN `status_changed_by` VARCHAR(62) NULL AFTER `worked2`;
	"""

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)
		if 'users' not in kwargs:
			# Looks like default value isnt being set
			self.usernames = ''
			self._usernames_debug = 'before_insert 0'


	code = sq.Column(sq.Unicode(2048))

	step        = sq.Column(sq.String(32), default='')
	status      = sq.Column(sq.String(10), default='') # need to count empty, so not null
	status_changed = sq.Column(sq.DateTime, nullable=True, info={'no_events': True})
	status_changed_by = sq.Column(sq.String(62), info={'no_events': True})

	# todo: is this really unicode
	usernames   = sq.Column(sq.Unicode(128), default=u'')
	start_date  = sq.Column(sq.DateTime, nullable=True)
	due_date    = sq.Column(sq.DateTime, nullable=True)

	bid_days    = sq.Column(sq.Float, nullable=True)
	days_adjust = sq.Column(sq.Float, nullable=True)
	worked      = sq.Column(sq.Float, nullable=True)
	remaining   = sq.Column(sq.Float, nullable=True)

	bid2         = sq.Column(sq.Float, default=0)
	bid_adjust2  = sq.Column(sq.Float, default=0)
	worked2      = sq.Column(sq.Float, default=0)
	remaining2   = sq.Column(sq.Float, default=0)

	priority    = sq.Column(sq.Integer, default=0)
	link_type   = sq.Column(sq.String(32), default='')
	asset_type  = sq.Column(sq.String(32), default='')
	custom_task = sq.Column(sq.Boolean, default=0)
	master_task = sq.Column(sq.Boolean)

	duration    = _DEFERRED(sq.Column(sq.Float, nullable=True))
	duration_str= _DEFERRED(sq.Column(sq.String(32)))

##	_thumbnail  = sq.Column(sq.VARCHAR(1500), info={'no_events': True})
##	_thumbnail2 = sq.Column(sq.VARCHAR(1500), info={'no_events': True})
	_note_count = sq.Column(sq.Integer, nullable=True, info={'no_events': True})
	_metadata   = sq.Column(sq.VARCHAR(9000), info={'no_events': True})

	#duration_str=sq.Column(sq.String(32))            # delete column
	#duration    = sq.Column(sq.Float, nullable=True) # delete column


	@property
	def note_count(self):
		if self._note_count:
			try:
				return eval(self._note_count)
			except:
				return{}
		else:
			return {}

	@sq.orm.validates('asset_id', 'shot_id', 'sequence_id')
	def _set_linktype(self, key, value):
		entity_type = key.split('_')[0].capitalize()
		if not value and self.link_type==entity_type:
			self.link_type = ''
		elif value:
			self.link_type = entity_type
		return value

	@sq.orm.validates('bid_days', 'days_adjust', 'worked')
	def _set_days(self, key, value):
		value = self._validate_float(value)
		bid_days    = value if key=='bid_days'    else (self.bid_days or 0)
		days_adjust = value if key=='days_adjust' else (self.days_adjust or 0)
		worked      = value if key=='worked'      else (self.worked or 0)
		self.remaining = (bid_days + days_adjust) - worked
		return value

	@sq.orm.validates('step')
	def _validate_step(self, key, value):
		if value:
			if not isinstance(value, basestring):
				if isinstance(value, dict):
					value = value['code']
				elif hasattr(value, 'code'):
					value = value.code
				else:
					raise TypeError('step - expected string')
			value = value.lower()
		return value

	def _set_usernames(self, caller):# test 938328
		# Validators on list-like attributes are called once per item in list,
		# so can't use that for auto-setting username

		if self.link_type=='Sequence' or self.step=='shoot':
			# Shit, this bug took 3 hours to fix! We don't necessarily have
			# User relations on Sequence tasks!
			return

		_usernames_debug = caller + ' NONE'
		if self.users==[] and self.usernames != '':
			self.usernames = ''
			_usernames_debug = caller+' 2'
		elif self.users:
			self.usernames = ','.join([x.shortname for x in self.users])
			_usernames_debug = caller+' 3'
		if self.usernames is None:
			# todo: need this on all not_null columns
			self.usernames = ''
			_usernames_debug = caller+' 1'

		if hasattr(self, '_usernames_debug'):
			self._usernames_debug = _usernames_debug

	@property
	def entity(self):
		if self.link_type == 'stupid_tasknote_hack':
			return None
		for k in [x.__tablename__ for x in TASKABLE_ENTITIES]:
			if getattr(self, k.lower()+'_id'):
				return getattr(self, k.lower())


	@sq.orm.validates('status')
	def _validate_status(self, key, value):
		if (value or self.status)\
		   and value != self.status:
			self.status_changed = dt.datetime.now()
			self.status_changed_by = qshot.LoggedInUser.name
		return value

	@sq.orm.validates('asset')
	def validate_asset(self, key, value):
		self.asset_type = value.type if value else ''
		return value

	# Validators on list-like attributes are called once per item in list, so can't
	# use this for auto-setting username
	##def validate_users(self, key, value):
	##	#self.usernames = ','.join([x.shortname for x in value])
	##	return value


# ==============================================================================

class Movie(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin,
            _b.Thumbnail_mixin):
	__tablename__ =  cap('Movie')
	_force_sequence = True

	step       = sq.Column(sq.String(32), info={'no_events': True})
	status     = sq.Column(sq.String(32))
	is_master  = sq.Column(sq.Boolean,    default=False)
	link_type  = sq.Column(sq.String(32), info={'no_events': True})
	file_date  = sq.Column(sq.DateTime)
	file_exists= sq.Column(sq.Boolean)
	age        = sq.Column(sq.Integer, info={'no_events': True})
	path_root  = sq.Column(sq.String(64))
	path_base  = sq.Column(sq.String(256))
	size_bytes = sq.Column(sq.BigInteger) # long enough?
	_info      = sq.Column(sq.Unicode(9999), info={'no_events': True})
	info_date  = sq.Column(sq.DateTime, info={'no_events': True})
##	_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##	_thumbnail2= sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	version_id = sq.Column(sq.Integer, sq.ForeignKey('Version.id'))
	version    = sq.relationship("Version",
	                             backref=sq.backref("movie", uselist=False))

	width      = sq.Column(sq.Integer)
	height     = sq.Column(sq.Integer)
	ratio      = sq.Column(sq.String(16))
	khz        = sq.Column(sq.String(16))


	@property
	def size(self):
		if self.size_bytes:
			import qshot.lib.qpath.pathstr as pathstr
			return pathstr.size_pretty(None, self.size_bytes)

	def extract(self):
		data = super(Movie, self).extract()
		data['size_pretty'] = self.size
		return data

# FileLog?
# FileSave?
# FileCommit?
# ChangeSet?
# ALTER TABLE `qshot4`.`publishevent` CHANGE `retired` `retired` TINYINT(1) DEFAULT 0 NOT NULL, CHANGE `publish` `publish` TINYINT(1) DEFAULT 0 NULL, CHANGE `master` `master` TINYINT(1) DEFAULT 0 NULL, CHANGE `release` `release` TINYINT(1) DEFAULT 0 NULL, CHANGE `public` `public` TINYINT(1) DEFAULT 0 NULL, ADD COLUMN `snapshot` TINYINT(1) DEFAULT 0 NULL AFTER `project_id`;
# ALTER TABLE `qshot4`.`publishevent` ADD COLUMN `snapshot_file` VARCHAR(256) NULL AFTER `snapshot`;
class PublishEvent(_b.EntityBase, DeclarativeBase,
                   _b.ProjectLink_mixin,
                   _b.Thumbnail_mixin):
	__tablename__ =  'PublishEvent'

	name       = sq.Column(sq.String(256))

	path_base  = sq.Column(sq.String(256))
	link_type  = sq.Column(sq.Unicode(32))
	link_code      = sq.Column(sq.Unicode(256),
                              info={'no_events': True},
                              doc = ('Helper column - this uses actual entity names (at the time the'
                                     'connection is made). Should not be used in production'))

	# pipeline stuff
	publish        = sq.Column(sq.Boolean,       default=False)
	master         = sq.Column(sq.Boolean,       default=False)
	release        = sq.Column(sq.Boolean,       default=False)
	public         = sq.Column(sq.Boolean,       default=False)
	snapshot       = sq.Column(sq.Boolean,       default=False)
	snapshot_file  = sq.Column(sq.String(256),   default=False)
	step           = sq.Column(sq.String(256),   default='')
	tagstr         = sq.Column(sq.String(2048),  default='')
	message        = sq.Column(sq.Unicode(9999), default=u'')
	data           = sq.Column(sq.PickleType,    info={'no_events': True})
	audit          = sq.Column(sq.String(256),   info={'no_events': True})
	data           = sq.Column(sq.PickleType,    info={'no_events': True})
##	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##	_thumbnail2    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	@sq.orm.validates('message')
	def _validate_data(self, key, value):
		if value:
			return value.strip()
		return u''

# many2many link to same table
# http://docs.sqlalchemy.org/en/latest/orm/join_conditions.html#self-referential-many-to-many-relationship
prfile_2_prfile = sq.Table('x_projectfile_self', DeclarativeBase.metadata,
                       sq.Column("parent_id", sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True),
                       sq.Column("child_id",  sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True))


class ProjectFile(_b.EntityBase, DeclarativeBase,
                  _b.ProjectLink_mixin,
                  _b.Thumbnail_mixin):
	__tablename__ =  'ProjectFile'
	def __init__(self, *args, **kwargs):
		# Set project first; since we will need in order to remove project path root from file path
		if 'project' not in kwargs:
			raise qshot.ArgumentError("'project' must be passed when initializing ProjectFile records")
		if kwargs.get('path_base'):
			# We normally extract path_base from code, unless it's passed explicitely
			self.path_base = kwargs.pop('path_base')
		super(ProjectFile, self).__init__(*args, **kwargs)


	id = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})
	name           = sq.Column(sq.Unicode(256),
                               doc = ('Friendly representation of the file path. '
                                      'Usually just the file name, '
                                      'or parent folder/file name'))
	name        = sq.Column(sq.Unicode(256))

	# code is absolute path to file; path_base is project relative
	path_base     = sq.Column(sq.String(256))
	master        = sq.Column(sq.Boolean)

	link_type       = sq.Column(sq.Unicode(32))
	link_code       = sq.Column(sq.Unicode(256),
                                info={'no_events': True},
                                doc = ('Helper column - this uses actual entity names (at the time the'
                                       'connection is made). Should not be used in production'))
	published       = sq.Column(sq.Boolean,default=False)
	version         = sq.Column(sq.Integer)
	step            = sq.Column(sq.String(256))
	category        = sq.Column(sq.String(64))
	tagstr          = sq.Column(sq.String(2048))

	file_name       = sq.Column(sq.Unicode(256))
	file_created    = sq.Column(sq.DateTime)
	file_modified   = sq.Column(sq.DateTime)
	file_exists     = sq.Column(sq.Boolean)
	file_last_seen  = sq.Column(sq.DateTime)
	file_size_bytes = sq.Column(sq.BigInteger) # long enough?
	file_size_mb    = sq.Column(sq.Float, info={'no_events': True})
	file_ext        = sq.Column(sq.String(16))
	comments        = sq.Column(sq.String(9999))

	data            = sq.Column(sq.PickleType, info={'no_events': True})
	audit           = sq.Column(sq.String(256))
##	_thumbnail      = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##	_thumbnail2     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	# children - Downstream PublishFile records ( ma > mb )
	# parents - Upstream PublishFile records ( mb > ma )
	children = sq.relationship('ProjectFile',
                                secondary     = prfile_2_prfile,
                                primaryjoin   = (id == prfile_2_prfile.c.parent_id),
                                secondaryjoin = (id == prfile_2_prfile.c.child_id),
                                backref       = 'parents')
	publish_event = None

	@sq.orm.validates('code')
	def _validate_data(self, key, value):
		# code is usually the entire absolute path.
		# We extract path_base from it, unless it already has been set
		value = str(value).replace('\\','/')
		if not self.path_base:
			import qshot.projectpaths.resolve_path as resolve_path
			self.path_base = resolve_path.chop_project(value, self.project.path_root)
		return value


# Shot>PublishEvent needs to be m2m, since one file may contain multiple shots
# It is perhaps overkill for Sequence and Asset, but we'll use m2m there as well for consistency
sqh.setup_many_to_many(Asset,    PublishEvent,  print_=False, second_attr='publish_events', lazy='select')
sqh.setup_many_to_many(Sequence, PublishEvent,  print_=False, second_attr='publish_events', lazy='select')
sqh.setup_many_to_many(Shot,     PublishEvent,  print_=False, second_attr='publish_events', lazy='select')

sqh.setup_many_to_many(Asset,    ProjectFile, print_=False, second_attr='project_files', lazy='select')
sqh.setup_many_to_many(Sequence, ProjectFile, print_=False, second_attr='project_files', lazy='select')
sqh.setup_many_to_many(Shot,     ProjectFile, print_=False, second_attr='project_files', lazy='select')

# PublishEvent > ProjectFile must be m2m, since the public mb file may be
# published multiple times, and with a single-file workflow, we will publish
# the same master workfile over and over again.
sqh.setup_many_to_many(PublishEvent, ProjectFile, print_=False, first_attr='publish_events', second_attr='files', lazy='select')




class Media(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin):
	__tablename__ =  cap('Media')

	path_root  = sq.Column(sq.String(256))
	path_base = sq.Column(sq.String(256))
	type      = sq.Column(sq.String(16), nullable=False)
	start     = sq.Column(sq.Integer)
	end       = sq.Column(sq.Integer)
	length    = sq.Column(sq.Integer)
	padding   = sq.Column(sq.Integer)

	#step      = sq.Column(sq.String(8))
	status    = sq.Column(sq.String(16))

	oldest    = sq.Column(sq.DateTime)
	newest    = sq.Column(sq.DateTime)
	workdays      = sq.Column(sq.Integer)
	#checked   = sq.Column(sq.DateTime)
	#changed   = sq.Column(sq.DateTime)
	age_difference= sq.Column(sq.Integer) # timedelta

	size      = sq.Column(sq.Integer)
	path_full = sq.Column(sq.String(256))

	missing_frameranges = sq.Column(sq.String(2048))
	_errors         = sq.Column(sq.Unicode(512), info={'join': '\n'})


# Shot > MattePaint > Media
# Shot.tasks = sq.orm.relationship(cap('Task'), back_populates=cap('Shot'), lazy='subquery')


Shot.media = sq.orm.relationship(cap('Media'), back_populates='shot', lazy=_config.lazy_load['Shot.media'])
Media.shot = sq.orm.relationship(cap('Shot'), back_populates='media', lazy=_config.lazy_load['Media.shot'])
Media.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))

Version.media = sq.orm.relationship(cap('Media'),
                                    back_populates='version',
                                    lazy=_config.lazy_load['Version.media'],
                                    cascade='delete')
Media.version = sq.orm.relationship(cap('Version'), back_populates='media', lazy=_config.lazy_load['Media.version'])
Media.version_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Version.id')))



##class Versionfiles(DeclarativeBase):
##	__tablename__ = 'Versionfiles'
##	id = sq.Column(sq.Integer, primary_key=True)
##	path_root = sq.Column(sq.String(128), default='')
##	path_base = sq.Column(sq.String(256), default='')
##	code      = sq.Column(sq.String(128), default='')
##	created   = sq.Column(sq.DateTime)
##	modified  = sq.Column(sq.DateTime)
##	filetype  = sq.Column(sq.String(16), default='')
##	size      = sq.Column(sq.Integer)
##	size_mb   = sq.Column(sq.Float)
##	last_seen = sq.Column(sq.DateTime)
##
##sqh.setup_one_to_many(Version,  Versionfiles, print_=False, backref='files')


class Retired(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'retired'
	entity_type     = sq.Column(sq.String(16), default='')
	projectname     = sq.Column(sq.String(256), default='')
	code            = sq.Column(sq.Unicode(256), default=u'')
	restored        = sq.Column(sq.Boolean, default=False)
	entity_id       = sq.Column(sq.Integer, nullable=True)
	data            = sq.Column(sq.PickleType, nullable=True)

class Activity(_b.EntityBase, DeclarativeBase,
               _b.Thumbnail_mixin):
	__tablename__ = 'Activity'
	##_thumbnail  = sq.Column(sq.String(2048), default='', info={'no_events': True})
	code        = sq.Column(sq.String(2048), default='', info={'no_events': True})
	name        = sq.Column(sq.String(2048), default='', info={'no_events': True})

	projectname = sq.Column(sq.String(64),   default='', info={'no_events': True})
	project_id  = sq.Column(sq.Integer,                  info={'no_events': True})

	entity_type = sq.Column(sq.String(16),               info={'no_events': True})
	entity_code = sq.Column(sq.String(256),  default='', info={'no_events': True})
	entity_id   = sq.Column(sq.Integer,                  info={'no_events': True})

	#asset_code= sq.Column(sq.String(64),  default='')
	asset_id  = sq.Column(sq.Integer,     nullable=True)
	sequence_code= sq.Column(sq.String(64),  default='')
	sequence_id  = sq.Column(sq.Integer,     nullable=True)
	shotname    = sq.Column(sq.String(256),  default='',  info={'no_events': True})
	shot_code   = sq.Column(sq.String(256),  default='',  info={'no_events': True})
	shot_id      = sq.Column(sq.Integer,                  info={'no_events': True})
	take_code    = sq.Column(sq.String(64),   default='', info={'no_events': True})
	take_id      = sq.Column(sq.Integer,                  info={'no_events': True})
	version_code = sq.Column(sq.String(256),  default='', info={'no_events': True})
	version_id   = sq.Column(sq.Integer,                  info={'no_events': True})
	event_id     = sq.Column(sq.Integer,                  info={'no_events': True})

	group        = sq.Column(sq.String(256),              info={'no_events': True})
	text         = sq.Column(sq.Unicode(6666),            info={'no_events': True})
	data         = sq.Column(sq.PickleType,               info={'no_events': True})
	date1        = sq.Column(sq.DateTime,                 info={'no_events': True})

	@sq.orm.validates('data')
	def _validate_data(self, key, value):
		# Can't pickle <class 'qshot.lib.qpath.qpath.Path'>: it's not the same object as qshot.lib.qpath.qpath.Path)
		try:
			from qshot.lib.qpath.qpath import path2str
			return path2str(value)
		except:
			return value

	def _set_stupid_shotdata(self, shot):
		"""Activity shot names will be refactored, so until then we use this to makle sure we fill everything"""
		self.entity_type = 'Shot'
		self.entity_code = shot['code']
		self.entity_id   = shot['id']
		self.project_id  = shot['project_id']
		self.projectname = shot['projectname']
		self.shot_code   = shot['code']
		self.shotname    = shot['code']
		self.shot_id     = shot['id']

#kw = {'info': {'no_events': True}}
class Thumbnail(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'Thumbnail'
	#id = sq.Column(sq.Integer, primary_key=True)
	entity_type          = sq.Column(sq.String(16), default='')
	ext                  = sq.Column(sq.String(12), default='')
	moved                = sq.Column(sq.Boolean)
	ext                  = sq.Column(sq.String(12), default='')
	movie                = sq.Column(sq.String(256), default='')

	source               = sq.Column(sq.String(256), default='')
	source_in            = sq.Column(sq.Integer, default=0)
	source_out           = sq.Column(sq.Integer, default=0)

	t_created_at = sq.Column(sq.DateTime)
	t_date       = sq.Column(sq.DateTime)
	t_path       = sq.Column(sq.String(256), default='')
	t_fit        = sq.Column(sq.String(16), default='')
	t_origin     = sq.Column(sq.String(256), default='')
	#t_error      = sq.Column(sq.String(1000), default='')
	#t_framenums  = sq.Column(sq.String(2048), default='')
	#t_frames     = sq.Column(sq.Integer, default=0)
	#t_gapsize    = sq.Column(sq.Integer, default=0)
	t_sizes       = sq.Column(sq.String(64), default='')
	t_source      = sq.Column(sq.String(256), default='')
	t_source_date = sq.Column(sq.DateTime)
	t_source_dimensions = sq.Column(sq.String(16), default='')
	t_source_filesize   = sq.Column(sq.Float, default=0)
	t_sourceframe       = sq.Column(sq.Integer, default=0)
	t_frames            = sq.Column(sq.Integer, default=0)

	f_created_at = sq.Column(sq.DateTime)
	f_path       = sq.Column(sq.String(256), default='')
	f_error      = sq.Column(sq.String(1000), default='')
	f_framenums  = sq.Column(sq.String(2048), default='')
	f_frames     = sq.Column(sq.Integer, default=0)
	f_gapsize    = sq.Column(sq.Integer, default=0)
	f_sizes      = sq.Column(sq.Integer, default=0)

	data         = sq.Column(sq.PickleType)

	parent_project_id  = sq.Column(sq.Integer)
	project_id         = sq.Column(sq.Integer, sq.ForeignKey('Project.id'))
	user_id            = sq.Column(sq.Integer)#, sq.ForeignKey('User.id'))
	asset_id           = sq.Column(sq.Integer, sq.ForeignKey('Asset.id'))
	sequence_id        = sq.Column(sq.Integer, sq.ForeignKey('Sequence.id'))
	shot_id            = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))
	version_id         = sq.Column(sq.Integer, sq.ForeignKey('Version.id'))
	gallery_id         = sq.Column(sq.Integer, sq.ForeignKey('Assetfile.id'))

	##Project._thumbnail_data  = sq.orm.relationship("Thumbnail", uselist=False, backref="project")
	##User._thumbnail_data     = sq.orm.relationship("Thumbnail", uselist=False, backref="user")
	Asset._thumbnail_data    = sq.orm.relationship("Thumbnail", uselist=False, backref="asset")
	Sequence._thumbnail_data = sq.orm.relationship("Thumbnail", uselist=False, backref="sequence")
	Shot._thumbnail_data     = sq.orm.relationship("Thumbnail", uselist=False, backref="shot")
	Version._thumbnail_data  = sq.orm.relationship("Thumbnail", uselist=False, backref="version")

	def __init__(self, **kwargs):
		self.DATA = self.__dict__
		for k, v in kwargs.items():
			if hasattr(self, k):
				setattr(self, k, v)

	def add_to_session(self):
		self.session.add(self)
# ALTER TABLE `qshot4`.`thumbnail` CHANGE `created_by_str` `created_by_str` VARCHAR(64) CHARSET utf8 COLLATE utf8_general_ci NULL AFTER `f_sizes`, CHANGE `updated_by_str` `updated_by_str` VARCHAR(64) CHARSET utf8 COLLATE utf8_general_ci NULL AFTER `created_by_str`, CHANGE `created_at` `created_at` DATETIME NULL AFTER `updated_by_str`, CHANGE `updated_at` `updated_at` DATETIME NULL AFTER `created_at`;


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
def __relations():pass

# Version/Shot
Shot.versions = sq.orm.relationship(cap('Version'),     back_populates='shot',     lazy=_config.lazy_load['Shot.versions'])
Version.shot  = sq.orm.relationship(cap('Shot'),        back_populates='versions', lazy=_config.lazy_load['Version.shot'])
Version.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))

# Version/Sequence
Sequence.versions = sq.orm.relationship(cap('Version'), back_populates='sequence', lazy =_config.lazy_load['Sequence.versions'])
Version.sequence = sq.orm.relationship(cap('Sequence'), back_populates='versions', lazy =_config.lazy_load['Version.sequence'])
Version.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Sequence.id')))

# Version/Take
Take.versions = sq.orm.relationship(cap('Version'),     back_populates='take',     lazy=_config.lazy_load['Take.versions'])
Version.take  = sq.orm.relationship(cap('Take'),        back_populates='versions', lazy=_config.lazy_load['Version.take'])
Version.take_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Take.id')))

#sqh.setup_one_to_many(Take,  Version)

sqh.setup_one_to_many(Sequence, Shot)
sqh.setup_one_to_many(Scene,    Shot)

x_Shot_Asset      = sqh.setup_many_to_many(Shot,     Asset,    lazy='select')
x_Sequence_Asset  = sqh.setup_many_to_many(Sequence, Asset,    lazy='select')
x_Scene_Asset     = sqh.setup_many_to_many(Scene,    Asset,    lazy='select')
x_Shot_Playlist      = sqh.setup_many_to_many(Shot, Playlist, lazy='select')
x_Project_User   = sqh.setup_many_to_many(Project,  User,     lazy='select')
x_Task_User      = sqh.setup_many_to_many(Task,     User,     lazy_first='subquery', lazy_second='select')
x_Shot_Take      = sqh.setup_many_to_many(Shot,     Take,     lazy='select')

x_Note_Asset      = sqh.setup_many_to_many(Note,      Asset,    lazy='select')
x_Note_Sequence   = sqh.setup_many_to_many(Note,      Sequence, lazy='select')
x_Note_Scene      = sqh.setup_many_to_many(Note,      Scene,    lazy='select')
x_Note_Shot       = sqh.setup_many_to_many(Note,      Shot,     lazy='select')
x_Note_Take       = sqh.setup_many_to_many(Note,      Take,      lazy='select')
x_Note_Movie      = sqh.setup_many_to_many(Note,      Movie,     lazy='select')
x_Note_Playlist   = sqh.setup_many_to_many(Note,      Playlist,  lazy='select')
x_Note_Version    = sqh.setup_many_to_many(Note,      Version,  lazy='select')
x_Note_Assetfile  = sqh.setup_many_to_many(Note,      Assetfile, lazy='select')
x_Note_Task       = sqh.setup_many_to_many(Note,      Task,     lazy='select')
# ..............................................................................

# Gallery > Asset
# The Asset.files, Sequence.files, Shot.files columns will be renamed,
# so use qshot.GALLERY_FILES constant for naming
# TODO: Why aren't we just using helper function here?
setattr(Asset, qshot.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'asset',
                            lazy=True,
                            doc = 'Relationship between and Asset.files and Assetfile.asset'))
Assetfile.asset = sq.orm.relationship(cap('Asset'),
                                      back_populates=qshot.GALLERY_FILES,
                                      primaryjoin='Assetfile.asset_id==Asset.id',
                                      lazy=True,
                                      doc = 'Relationship between and Asset.files and Assetfile.asset')
Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Asset.id')))



# Gallery > Sequence
setattr(Sequence, qshot.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'sequence',
                            lazy=True))
Assetfile.sequence = sq.orm.relationship(cap('Sequence'),
                                         back_populates=qshot.GALLERY_FILES,
                                         primaryjoin='Assetfile.sequence_id==Sequence.id',
                                         lazy=True)
Assetfile.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Sequence.id')))


# Gallery > Shot
setattr(Shot, qshot.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'shot',
                            lazy=True))
Assetfile.shot = sq.orm.relationship(cap('Shot'),
                                     back_populates=qshot.GALLERY_FILES,
                                     primaryjoin='Assetfile.shot_id==Shot.id',
                                     lazy=True)
Assetfile.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))


# Gallery > Take
setattr(Take, qshot.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'take',
                            lazy=True))
Assetfile.take = sq.orm.relationship(cap('Take'),
                                     back_populates=qshot.GALLERY_FILES,
                                     primaryjoin='Assetfile.take_id==Take.id',
                                     lazy=True)
Assetfile.take_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Take.id')))

##if _INCLUDE_DEPRECATED:
##	Assetfile.user = sq.orm.relationship(cap('User'),
##		                                 back_populates='files',
##		                                 primaryjoin='Assetfile.user_id==User.id',
##		                                 lazy=True)
##	Assetfile.user_id = sq.Column(sq.Integer, sq.ForeignKey(cap('User.id')))


# ------------------------------------------------------------------------------


TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
for table in TASKABLE_ENTITIES:
	#sqh.setup_one_to_many(Task, table)
	Name = cap(table.__tablename__)
	name = table.__tablename__.lower()
	table.tasks = sq.orm.relationship(cap('Task'), back_populates=name, lazy='select')
	setattr(Task, name+'_id', sq.Column(sq.Integer, sq.ForeignKey(Name+'.id')))
	setattr(Task, name,       sq.orm.relationship(Name, back_populates='tasks', lazy='select'))
del(Name, name, table)


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


TABLES = {
    'Project': Project,
	'User': User,
	'Candidate': Candidate,
    'Asset': Asset,
    'Assetfile': Assetfile,
    'Config': Config,
    'Computer': Computer,
    'Sequence': Sequence,
    'Scene': Scene,
    'Shot': Shot,
    'Shotgroup':  Shotgroup,
    'Audiofile': Audiofile,
    'Note':  Note,
    'Recipient': Recipient,
    'Reply': Reply,
    'Playlist': Playlist,
    'Playlistentry': Playlistentry,
    'Take': Take,
    'Task': Task,
    'Thumbnail': Thumbnail,
    'Movie': Movie,
    'ProjectFile': ProjectFile,
    'PublishEvent': PublishEvent,
    'Media':  Media,
    'Version': Version,
    #'Versionfiles': Versionfiles,
    'Retired': Retired,
    'Activity': Activity,
}

TABLE_IDS = {
    'Project':        1,
    'User':           2,
    'Asset':          3,
    'Assetfile':      4,
    'Config':         5,
    'Computer':       6,
    'Sequence':       7,
    'Scene':          8,
    'Shot':           9,
    'Shotgroup':     10,
    'Note':          11,
    'Recipient':     12,
    'Reply':         13,
    'Playlist':      14,
    'Playlistentry': 15,
    'Take':          16,
    'Task':          17,
    'Audiofile':     18,
    'Movie':         19,
    'Media':         20,
    'Version':       21,
    'Versionfiles':  22,
    'Retired':       23,
    'Activity':      24,
    'ProjectFile':   25,
    'PublishEvent':  26
}

##_TABLES_WITH_NOTES = [Asset,
##                      Sequence,
##                      Scene,
##                      Shot,
##                      Take,
##                      Version,
##                      Playlist,
##                      Movie,
##                      Assetfile,
##                      Task,]


# ------------------------------------------------------------------------------
if not qshot._SQLITE and not _b.FLASK_SQA_HACK:
	import session
	_events._install_table_events(TABLES)

_PROJECTABLE = [t for t in TABLES.values() if issubclass(t, _b.ProjectLink_mixin)]

_HAS_THUMBNAIL = dict((t.__tablename__,t)
                      for t in TABLES.values() if issubclass(t, _b.Thumbnail_mixin))

"""
UPDATE Task SET retired=1 WHERE shot_id is NULL and asset_id is null and sequence_id is null and project_id IS NULL and retired=0;
UPDATE Task SET retired=1 WHERE shot_id IS NULL AND asset_id IS NULL AND sequence_id IS NULL AND retired=0 AND projectname!='solan';
SELECT * FROM Task WHERE asset_id IS NOT NULL AND link_type IS NULL OR lionk_type
UPDATE Task SET link_type='Sequence'  WHERE link_type ='' AND sequence_id IS NOT NULL
UPDATE Task SET link_type=''  WHERE link_type IS NULL


UPDATE Project SET path_root = '' WHERE path_root IS  NULL;
SELECT * FROM Project WHERE path_root LIKE '%/';

UPDATE Activity SET `group` = 'version_purge'  WHERE CODE LIKE '%purged_version%' OR CODE LIKE '%version_already_purged%';
UPDATE Activity SET `group` = 'xsheet_create'  WHERE CODE LIKE '%Created Xsheet%';
UPDATE Activity SET `group` = 'audio_create'   WHERE CODE LIKE '%Exported audio%';
UPDATE Activity SET `group` = 'version_move'   WHERE CODE LIKE '%moved_version%';
UPDATE Activity SET `group` = 'shot_create'    WHERE CODE LIKE '%Created Shot%';
UPDATE Activity SET `group` = 'version_create' WHERE CODE LIKE '%Created version%';
UPDATE Activity SET `group` = 'take_create'    WHERE CODE LIKE '%Created Take%';
UPDATE Activity SET `group` = 'editorial_change_shot_length' WHERE CODE LIKE 'Changed length%';
UPDATE Activity SET `group` = 'schedule_week'  WHERE CODE LIKE '%schedule_week%';
UPDATE Activity SET `group` = 'sequence_tasks_update'  WHERE CODE LIKE 'update_sequence_tasks%';
"""
