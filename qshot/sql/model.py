# -*- coding: utf-8-*-
__all__ = [ 'AND' , 'Activity' , 'Asset' , 'Assetfile' , 'Audiofile' , 'Base' , 'Computer' ,
            'Config' , 'DeclarativeBase' , 'Media' , 'Movie' , 'NOT' , 'Note' , 'OR' ,
            'Playlist' , 'Playlistentry' , 'Project' , 'Recipient' , 'Reply' , 'Retired' ,
            'Scene' , 'Sequence' , 'Shot' , 'Shotgroup' , 'Take' , 'Task' , 'User' ,
            'Version' , 'TABLES' , '_PROJECTABLE', 'func' ]



_INCLUDE_DEPRECATED = False
PUBLISH_TABLE = False
import os, time, sys
import datetime
import datetime as dt
import warnings
# ------------------------------------------------------------------------------
import qshot
# Make sure that *our* version of SqlALchemy is imported
if 'sqlalchemy' not in sys.path[0]:
	sys.path.insert(0, qshot.ROOT_EXTERNAL + '/sqlalchemy')
# ------------------------------------------------------------------------------

from qshot.lib.helpers import str_safe as _str_safe
import qshot.lib.qpath as _qpath

import sqlalchemy
from qshot.sql import capitalize as cap
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql._sqlalchemy_imports import not_, or_, and_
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

def commit():
	_b.EntityBase.commit()

def _local_paths_hack(key, data):
	return data	 # oh man
	if os.getenv('USERDOMAIN', '').lower() == 'knut': # joju at home hack
		from qshot.config import drives
		if data[key]:
			data[key] = data[key].replace('N:/', drives.feature)
			data[key] = data[key].replace('n:/', drives.feature)
			data[key] = data[key].replace('P:/', drives.commercial)
			data[key] = data[key].replace('p:/', drives.commercial)
	return data


class Project(_b.EntityBase, DeclarativeBase,
              _b.Thumbnail_mixin):
	"""
	The Project entity is the center of the pipeline. Almost all entities except
	``User`` are children of projects.
	"""
	__tablename__ =  cap('Project')

	agency      = sq.Column(sq.Unicode(256),  default=u'')   #uc
	client      = sq.Column(sq.Unicode(256),  default=u'')   #uc
	description = sq.Column(sq.Unicode(2000), default=u'')   #uc
	status      = sq.Column(sq.String(32),    default='')    #make lc
	pitch       = sq.Column(sq.Boolean,       default=False)
	due         = _DEFERRED(sq.Column(sq.Date))# default can't be '' because SqLite will fail
	name        = sq.Column(sq.Unicode(256),  default=u'')   #uc
	resolution  = sq.Column(sq.String(32),    default='')    #lc
	fps         = sq.Column(sq.Integer,       default=0)
	##shortname   = sq.Column(sq.String(256),   default='')    # DEPRECATE 2019-05
	start_date  = _DEFERRED(sq.Column(sq.Date)) # default can't be '' because SqLite will fail
	due_date    = _DEFERRED(sq.Column(sq.Date)) # default can't be '' because SqLite will fail
	year        = sq.Column(sq.Integer,       default='')
	technique   = sq.Column(sq.String(32),    default='')    #make lc
	project_type= sq.Column(sq.String(32),    default='')    #make lc
	pitch       = sq.Column(sq.Boolean,       default=False)

	# credits - deprecating most of these - or make custom columns
	credits           = _DEFERRED(sq.Column(sq.Unicode(2345)))
	crew_director     = _DEFERRED(sq.Column(sq.Unicode(64),   default=u''))
	crew_art_director = _DEFERRED(sq.Column(sq.Unicode(64),   default=u''))
	crew_producer     = _DEFERRED(sq.Column(sq.Unicode(64),   default=u''))
	crew_supervisor   = _DEFERRED(sq.Column(sq.Unicode(64),   default=u''))
	crew_production_manager = _DEFERRED(sq.Column(sq.Unicode(64), default=u'')) #uc

	##project_id     = sq.Column(sq.Integer) # DEPRECATE 2019-05

	path_root      = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_movie     = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_online    = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_offline   = sq.Column(sq.Unicode(256), default=u'') #uc - nonull

	path_archive = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	##path_tape     = sq.Column(sq.Unicode(256), default=u'') # DEPRECATE 2019-05

	path_root_exists    = sq.Column(sq.Boolean, default=False)
	path_movie_exists   = sq.Column(sq.Boolean, default=False)
	path_online_exists  = sq.Column(sq.Boolean, default=False)
	path_offline_exists = sq.Column(sq.Boolean, default=False)
	_thumbnail_source_exists = sq.Column(sq.Boolean, default=False)

	## online_verified=sq.Column(sq.Boolean,        default=False)# DEPRECATE 2019-05
	tag_str        = sq.Column(sq.Unicode(512),  default=u'') #uc
	properties     = sq.Column(sq.Unicode(2048),   default=u'')
	##_thumbnail     = sq.Column(sq.VARCHAR(2048)) # DEPRECATE 2017
	##_thumbnail2    = sq.Column(sq.VARCHAR(2048)) # DEPRECATE 2017

	##youtube        = sq.Column(sq.String(256),  nullable=True) #lc
	##vimeo          = sq.Column(sq.String(256), nullable=True)  #lc
	report         = sq.Column(sq.String(256), nullable=True)
	size           = _DEFERRED(sq.Column(sq.Integer, nullable=True))
	##file_count     = sq.Column(sq.Integer, nullable=True) DEPRECATE 2019
	##tape           = sq.Column(sq.String(32), nullable=True) DEPRECATE 2019

	def __repr__(self):
		##return "%s(name='%s', code='%s', id=%s)" \
		##		   % (self.__class__.__name__, self.name, self.code, self.id)
		return "%s(code='%s', id=%s)" \
				   % (self.__class__.__name__, self.code, self.id)


	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		_local_paths_hack('path_root', data)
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

	created_by_str = sq.Column(sq.String(64), nullable=True)
	updated_by_str = sq.Column(sq.String(64), nullable=True)

	firstname     = sq.Column(sq.String(64), nullable=True)
	lastname      = sq.Column(sq.Unicode(64), nullable=True)
	shortname     = sq.Column(sq.Unicode(64), nullable=True)
	ms_project_name=sq.Column(sq.Unicode(64), nullable=True)
	name_os       = sq.Column(sq.Unicode(256),
	                          doc=('User name in Active Directory - or similar on Linux/Mac.'))
	login         = sq.Column(sq.String(256),
	                          doc=('Login name in Active Directory - or similar on Linux/Mac.'))
	employee_id   = sq.Column(sq.Integer)
	name          = sq.Column(sq.Unicode(77), nullable=True)
	active        = sq.Column(sq.Boolean, default=1)
	assign_tasks  = sq.Column(sq.Boolean, default=1)
	email         = sq.Column(sq.String(64), nullable=True)
	email_private = sq.Column(sq.String(64), nullable=True)
	shotgun_status= _DEFERRED(sq.Column(sq.String(16), nullable=True))
	retired       = sq.Column(sq.Boolean, default=0)
	info          = sq.Column(sq.String(256), nullable=True)
	location      = sq.Column(sq.String(64), nullable=True)
	phone         = sq.Column(sq.String(16), nullable=True)
	long_gone     = sq.Column(sq.Boolean, default=0)
	_read_notes     = sq.Column(sq.String(6666), nullable=True)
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


class Candidate(_b.EntityBase, DeclarativeBase,
                _b.Thumbnail_mixin):
	__tablename__ =  cap('Candidate')
	name              = sq.Column(sq.Unicode(77),     nullable=False)
	email             = sq.Column(sq.String(64),      default='')
	phone             = sq.Column(sq.String(256),      default='') # was 32 - too short for Skype etc
	retired           = sq.Column(sq.Boolean,         default=0)
	job_ad            = sq.Column(sq.Unicode(1024) ,  default=u'',  doc='We currently have these positions available')
	category          = sq.Column(sq.Unicode(128) ,   default=u'')
	interest          = sq.Column(sq.Unicode(128) ,   default=u'')
	position          = sq.Column(sq.Unicode(1024),   default=u'')
	#position_tags     = sq.Column(sq.Unicode(1024),   default=u'')
	#worked_at_tags    = sq.Column(sq.Unicode(1024),   default=u'')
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
	interview         = sq.Column(sq.DateTime,                     doc='Date for job interview')
	nationality       = sq.Column(sq.Unicode(64),    default=u'',  doc='Paste a separate link to your Show-reel here')
	city              = sq.Column(sq.Unicode(128),   default=u'',  doc='City of residence')
	how_find          = sq.Column(sq.Unicode(2048),  default=u'',  doc='Finally, please tell us how you came across Qvisten and our job openings')
	path_folder       = sq.Column(sq.Unicode(256),   default=u'')
	path_cv           = sq.Column(sq.Unicode(256),   default=u'')
	path_showreel     = sq.Column(sq.Unicode(256),   default=u'')
	project_id        = sq.Column(sq.Integer,        default=1188)
##	sent_mail         = sq.Column(sq.Boolean,        default=False)
	assign_to         = sq.Column(sq.String(256),    default='')

	work_permit_nor   = sq.Column(sq.Boolean, default=False)
	work_permit_eu    = sq.Column(sq.Boolean, default=False)
	language          = sq.Column(sq.Unicode(256),   default=u'')
	years_experience  = sq.Column(sq.Integer,        default=-1)
	imdb              = sq.Column(sq.String(256),    default='')
	selfie            = sq.Column(sq.String(256),    default='')
	hidden            = sq.Column(sq.Boolean, default=False)

"""ALTER TABLE `qshot4`.`candidate`
       CHANGE `work_permit_nor` `work_permit_nor` TINYINT(1) NULL,
       CHANGE `work_permit_eu` `work_permit_eu` TINYINT(1) NULL,
	   ADD COLUMN `hidden` TINYINT(1) NULL AFTER `selfie`;
	   UPDATE candidate SET hidden=0 WHERE hidden IS NULL
"""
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

	#shots2 = association_proxy('shot_links', 'shot')

	shortname   = sq.Column(sq.String(16), nullable=True)
	type        = sq.Column(sq.Unicode(256), default=u'',
		                    doc=('Distinguish between diferent asset categories, '
		                         'such as *char, prop, set, vehicle* and *setdress*'))
	subtype     = sq.Column(sq.Unicode(2000), nullable=True,
		                    doc=('This will  probably be deprecated in favour of using *tags*.'))

	tagstr      = sq.Column(sq.Unicode(2000), default=u'')

	projectname = sq.Column(sq.Unicode(64), nullable=True,
		                    doc = 'Same as project.code')
	technique   = sq.Column(sq.String(32), nullable=True,
		                    doc='3d, 3d rig, stop motion, etc')

	status      = sq.Column(sq.String(16), nullable=True)

	description = sq.Column(sq.Unicode(4000), nullable=True)

	path_root   = sq.Column(sq.Unicode(256), nullable=True,
		                    doc = 'The path to the main asset folder') # defer
	path_ref    = sq.Column(sq.Unicode(256), nullable=True,
		                    doc =('The path to the main Maya scene that is '
		                          'referenced into animation scenes')) # defer
	url         = sq.Column(sq.String(256), nullable=True,
		                    doc=('Link to web page.')) # defer
##	_thumbnail  = sq.Column(sq.VARCHAR(2048))
##	_thumbnail2 = sq.Column(sq.VARCHAR(2048))
	_path_meta  = sq.Column(sq.VARCHAR(2048), doc='Decrepating')
	animatable  = sq.Column(sq.String(256), default=False)
	priority    = sq.Column(sq.Integer, default=50)
##	track_shots = _DEFERRED(sq.Column(sq.Boolean, default=True))

	def ppaths(self):
		from qshot import Path
		class AssetPath(object):
			def __init__(self, asset):
				#if not asset.project:
				#	return 'UNKNOWN PROJECT'
				if asset.project.code!='PIKKEN':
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
	name           = sq.Column(sq.Unicode(256), nullable=True)
	type           = sq.Column(sq.Unicode(256), nullable=True)
	step           = sq.Column(sq.Unicode(16), nullable=True)
	status         = sq.Column(sq.Unicode(16), nullable=True)
	link_type      = sq.Column(sq.Unicode(32), nullable=True)
	format         = sq.Column(sq.Unicode(16), nullable=True)
	path           = sq.Column(sq.Unicode(256), nullable=True)
	path_origin    = sq.Column(sq.Unicode(256), nullable=True)
	file_created   = sq.Column(sq.DateTime, nullable=True)
	file_modified  = sq.Column(sq.DateTime, nullable=True)
	status_changed = sq.Column(sq.DateTime, nullable=True)
	file_size      = sq.Column(sq.Integer, nullable=True)
	file_size_pretty = sq.Column(sq.Unicode(256), nullable=True)
	comment        = sq.Column(sq.VARCHAR(6666))
	link_code      = sq.Column(sq.Unicode(256))
	frame          = sq.Column(sq.Integer, nullable=True)
	version        = sq.Column(sq.Unicode(256), nullable=True)
	data           = sq.Column(sq.PickleType)
	show_in_project_gallery = sq.Column(sq.Boolean, default=0)
	tagstr         = sq.Column(sq.Unicode(512), default=u'')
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

	@sq.orm.validates('step')
	def _set_task_from_step(self, key, step):
		"""Connect record to the corresponding task assigned to parent entity"""
		if self.asset_id:
			task = Task.find(Task.asset_id==self.asset_id, Task.step==step, precommit=False)
		elif self.shot_id:
			task = Task.find(Task.shot_id==self.shot_id, Task.step==step, precommit=False)
		else:
			return step
		if task:
			self.task = task[0] # multitask
		return step

# ==============================================================================

class Config(_b.EntityBase, DeclarativeBase):
	__tablename__ =  'config'

	#entity_id        = sq.Column(sq.Integer)

	projectname      = sq.Column(sq.String(256),  default='')  #lc
	category         = sq.Column(sq.String(256),  default='')  #uc
	key              = sq.Column(sq.String(256),  default='')  #uc
	code             = sq.Column(sq.String(256),  default='')  #uc
	value            = sq.Column(sq.Unicode(9999),default=u'') #uc
	datatype         = sq.Column(sq.Unicode(16),  default=u'') #uc
	qshot            = sq.Column(sq.Boolean,      default=False)
	project_config   = sq.Column(sq.Boolean,      default=False)
	environment      = sq.Column(sq.Boolean,      default=False)
	protected        = sq.Column(sq.Boolean,      default=False)
	retired          = sq.Column(sq.Boolean,      default=False)
	type             = sq.Column(sq.Unicode(64),  default=u'') #uc
	username         = sq.Column(sq.Unicode(64),  default=u'') #uc
	description      = sq.Column(sq.Unicode(9999),default=u'') #uc
	#ALTER TABLE `qshot3`.`config` ADD COLUMN `qshot` TINYINT(1) DEFAULT 0 NULL AFTER `username`,
	#ADD COLUMN `project_config` TINYINT(1) DEFAULT 0 NULL AFTER `qshot`,
	#ADD COLUMN `environment` TINYINT(1) DEFAULT 0 NULL AFTER `project_config`;


##class Preferences(_b.EntityBase, DeclarativeBase):
##	__tablename__ =  'Preferences'
##
##	projectname      = sq.Column(sq.String(256), default='')
##	widgetname       = sq.Column(sq.String(256), default='')
##	datatype         = sq.Column(sq.String(16),  default='')
##	key              = sq.Column(sq.String(256), default='')
##	value            = sq.Column(sq.PickleType)
##	user_id          = sq.Column(sq.Integer)
##	version          = sq.Column(sq.String(16))

# ==============================================================================

class Computer(_b.EntityBase, DeclarativeBase):
	__tablename__ =  'Computer'
	device_type         = sq.Column(sq.String(72),  default='')  #lc
	primary_owner_name  = sq.Column(sq.String(128),  default='')  #lc
	location            = sq.Column(sq.VARCHAR(128),  default='')  #lc
	manufacturer        = sq.Column(sq.String(128),  default='')  #lc
	raw_model           = sq.Column(sq.String(128),  default='')  #lc
	processor_type      = sq.Column(sq.String(128),  default='')  #lc
	human_readable_memory = sq.Column(sq.String(128),  default='')  #lc
	location            = sq.Column(sq.String(128),  default='')  #lc
	ip_address          = sq.Column(sq.String(128),  default='')  #lc
	last_boot_up_time   = sq.Column(sq.DateTime)
	number_of_processors= sq.Column(sq.Integer,     default=0)
	spiceworks_id       = sq.Column(sq.Integer,     default=0)
	spiceworks_sync     = sq.Column(sq.DateTime)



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

	title       = sq.Column(sq.Unicode(256), nullable=True)
	description = sq.Column(sq.Unicode(4000), nullable=True)
	projectname = sq.Column(sq.Unicode(64), nullable=True)
	status      = sq.Column(sq.String(16), nullable=True)
	#old_name    = sq.Column(sq.String(32), nullable=True) # DEPRECATE 2019

	location    = sq.Column(sq.String(64), nullable=True)
	#int_ext     = sq.Column(sq.String(12), nullable=True) # DEPRECATE 2019
	char_names  = sq.Column(sq.String(888), nullable=True)
	#screenplay  = sq.Column(sq.Unicode(6666), nullable=True)

	time_of_day = sq.Column(sq.Unicode(256), nullable=True)
	shot_count  = sq.Column(sq.Integer, nullable=True)
	cut_duration = sq.Column(sq.Integer, nullable=True)
	seconds     = sq.Column(sq.Integer, nullable=True)

	audio          = sq.Column(sq.String(256), default='')
	seq_grouping   = _DEFERRED(sq.Column(sq.String(256), default='')) # hakkebakke, solan
	##path_root      = sq.Column(sq.Unicode(256), nullable=True) # DEPRECATE 2019
	production_order = sq.Column(sq.Integer, default=0)
	# ALTER TABLE `qshot4`.`sequence` ADD COLUMN `sequence_type` VARCHAR(32) NULL AFTER `_note_count`;
	# UPDATE sequence SET sequence_type='production';
	sequence_type = sq.Column(sq.String(64), default='production')
	_note_count = sq.Column(sq.Integer, nullable=True, info={'no_events': True})


	@sq.orm.validates('audio', 'path_root')
	def _validate_sequence(self, key, value):
		return value.replace('\\','/').replace('"','')

	@property
	def note_count(self):
		try:
			return eval(self._note_count)
		except:
			return {}

# ==============================================================================


class Scene(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin):
	__tablename__ =  cap('Scene')

	description = sq.Column(sq.Unicode(2000), nullable=True)
	projectname = sq.Column(sq.String(64), nullable=True)
	seqname = sq.Column(sq.String(64), nullable=True)
	path_root  = sq.Column(sq.String(64))
	path_base = sq.Column(sq.String(256))

##	@sq.orm.validates('project')
##	def _validate_sequence(self, key, value):
##		self.seqname = value and value.code or None
##		return value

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
	id = sq.Column(sq.Integer, primary_key=True, doc="Primary key", info={'no_events': True})


	#projectname = sq.Column(sq.String(64), nullable=True)
	seqname     = sq.Column(sq.String(64), nullable=True)
	scenename   = sq.Column(sq.String(256),nullable=True)
	shortname   = sq.Column(sq.String(16), nullable=True)
	_color      = _DEFERRED(sq.Column(sq.String(16), nullable=True))

	title       = sq.Column(sq.String(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	tagstr      = sq.Column(sq.Unicode(512), default=u'')
	status      = sq.Column(sq.String(64), default='')
	priority    = sq.Column(sq.Integer, default=500)

	# solan
	time_of_day  = sq.Column(sq.String(64), default='')
	location     = sq.Column(sq.String(64), default='')
	# has_dialogue = _DEFERRED(sq.Column(sq.Boolean, default=0)) # DEPRECATED 2019 need this as a custom column on kutoppen
	##screenplay   = _DEFERRED(sq.Column(sq.Unicode(9999), default=u'')) # DEPRECATED 2019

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
	audio        = sq.Column(sq.String(256), nullable=True)
	audio_offset = sq.Column(sq.Integer, default=0)
	## path_root: 39265 custom_shotdir - deprecated in sql.model
	## only in use on knerten, but expected by shot_menu.setup_path_actions
	## but some gui code still expects it
	# Only knerten_02 knerten_03 big_buck_bunny
	##path_root    = sq.Column(sq.Unicode(256), nullable=True) # DEPRECATED 2019
##	_thumbnail   = sq.Column(sq.VARCHAR(1500)) # DEPRECATED 2017
##	_thumbnail2  = sq.Column(sq.VARCHAR(1500)) # DEPRECATED 2017

	sm_passes          = sq.Column(sq.Unicode(1111),  default=u'', info={'name': 'Layers to shoot'})
	sm_notes           = sq.Column(sq.Unicode(6666), default=u'')
	sm_anim            = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Animation notes'})
	sm_set             = sq.Column(sq.Unicode(512),  default=u'', info={'name': 'Set notes'})
	sm_prop_anim       = sq.Column(sq.Unicode(256),  default=u'')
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


	sec_per_day        = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled seconds per day (anim)'})
	#sec_per_day_layout = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled seconds per day (layout)'})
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

	dialogue           = sq.Column(sq.Unicode(1000), nullable=True)
	dialogue_english   = sq.Column(sq.Unicode(1000), nullable=True)

	parent_id = sq.Column(sq.Integer, sq.ForeignKey(id),
	                      doc = ('Id of shot that this one is a child of.'))
	_cache_parent_child = sq.Column(sq.String(1024), default='',
	                      doc = ('Cached shot/parent info. Doing joined queries on'
	                             ' shot to shot relationships is exteremely slow,'
	                             ' so we cache the data for display in gui.'))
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
	                'sequence_id','sm_prop_anim','sm_puppet_count',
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
	def _validate_cut_in(self, key, value):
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
		cut_in  = cut_in  or self.cut_in
		cut_out = cut_out or self.cut_out

		if cut_in is not None and cut_out is not None:
			if (cut_in, cut_out) == (0,0):
				duration = 0
			else:
				duration = cut_out - cut_in + 1
			if self.cut_duration != duration:
				self.cut_duration = duration
		else:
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

# FixMe: Cached attrs aren't emptied when no relationships exist any longer
##shots = Shot.find(Shot.projectname=='solan3')#, joinedload=['parent','children'])#.in_([28565, 34332, 28571, 28572]))
##orphans = []
##for s in shots:
##	print 'check',s.code
##	if not s.parent and not s.children and s._cache_parent_child:
##		orphans.append(s)
##		print s
##		print '                 parent:',s.parent
##		print '              parent_id:',s.parent_id
##		print '               children:',s.children
##		print '    _cache_parent_child:',s._cache_parent_child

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


##	@sq.orm.validates('shotgroup_id')
##	def _validate_shots(self, key, value):
##		import qshot.scratch
##		reload(qshot.scratch)
##		return qshot.scratch.shotgroup_name_hack(self, key, value)
##
##
##	def shotgroup_name_hack(self, key, value):
##		import qshot.sql.model as m
##		if value:
##			group = m.Shotgroup.find_one(m.Shotgroup.id==value)
##			self.shotgroup_name = group.name
##		else:
##			self.shotgroup_name = None
##		return value

##	@sq.orm.validates('tagstr')
##	def _validate_sequence(self, key, value):
##		if value:
##			if not value.endswith(','):
##				value += ','
##			value = value.replace(', ',',')
##		return value

	@property
	def seconds(self):
		#if self.cut_duration < 0:
		#	return 'ERROR'
		if self.cut_duration not in (None, '') and self.project:
			fps = self.project.fps or qshot.constants.FPS_DEFAULT
			import qshot.lib.helpers as h
			return h.seconds_to_string(float(self.cut_duration) / fps)
		return ''

	def extract(self, extract_thumbnails=True):
		data = super(Shot, self).extract(extract_thumbnails)
		data['seconds'] = self.seconds
		_local_paths_hack('audio', data)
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

	def add_data(self, key, value):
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

	shot_id = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))
	shot    = sq.relationship('Shot', backref=sq.backref('audio_file', uselist=False))
	take_id = sq.Column(sq.Integer, sq.ForeignKey('Take.id'))
	take    = sq.relationship('Take', backref=sq.backref('audio_file', uselist=False))

	if _INCLUDE_DEPRECATED:
		source_in  = _DEFERRED(sq.Column(sq.Integer))
		source_out = _DEFERRED(sq.Column(sq.Integer))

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
##	if _INCLUDE_DEPRECATED:
##		data       = _DEFERRED(sq.Column(sq.String(6000), nullable=True))
##		written_by = _DEFERRED(sq.Column(sq.String(10), nullable=True))
##		priority   = _DEFERRED(sq.Column(sq.Integer, nullable=True))


	# taskbranch
	@sq.orm.validates('subject','content')
	def _validate_subject_content(self, key, value):
		if hasattr(self, '_CHECK_NOTEWIDGET_BUG')\
			and getattr(self, key) and value in (None,''):
			raise Exception('pikkefaen')
		return value

	# hm, shouldnt thumbnail be set when setting shots, assets, etc as well?
	@sq.orm.validates('linked_entity_type', 'step', 'attachment')
	def _validate_set_thumbnail(self, key, value):
		if not hasattr(self, 'DONT_SET_THUMBNAIL'):
			if key=='attachment':
				self.set_thumbnail(value)
			else:
				self.set_thumbnail()
		return value

	# taskbranch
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
		# 2.x/3.0 versions of this method are slightly different - should combine
		self.DONT_SET_THUMBNAIL =  True
		if not tasks:
			return None
		#if not isinstance(tasks,
		all_tasks = tasks
		if append:
			#all_tasks.extend(note.tasks)
			all_tasks.extend([t for t in self.tasks if t not in tasks])

		task_step = [t.step for t in all_tasks]
		task_step = list(set(task_step))
		if len(task_step) != 1:
			raise Exception('tasks with different step')

		task_entities = [t.get_linked() for t in all_tasks]
		task_entities = list(set(task_entities))
		task_entity_type = [t.__tablename__ for t in task_entities]
		task_entity_type = list(set(task_entity_type))
		if len(task_entity_type) != 1:
			raise Exception('tasks connected to different types')

		if not tasks:
			raise Exception('no matching tasks')

		if append:
			self.tasks.extend([t for t in tasks if t not in self.tasks])
		else:
			self.tasks = tasks

		self.linked_entity_type = task_entity_type[0]
		self.step = task_step[0]

		if hasattr(self, 'DONT_SET_THUMBNAIL'):
			self.set_thumbnail()
		return True

	def set_task_step(self, step, auto_create_tasks):
		self._auto_create_tasks = auto_create_tasks
		self.step = step
		del self._auto_create_tasks

	@sq.orm.validates('step')
	def _validate_step(self, key, step):
		"""
		Automatically reassign note to corresponding task when step is changed.
		Creates a new task if no task exists with that step.
		"""
		self.DONT_SET_THUMBNAIL =  True
		if not step:
			self.tasks = []
			return step

		if self.linked_entity_type=='Asset':
			linked_entities = self.assets
			linked_ids = [x.id for x in self.assets]
			tasks = Task.find(Task.asset_id.in_(linked_ids),
						      Task.step == step)
		elif self.linked_entity_type=='Shot':
			linked_entities = self.shots
			linked_ids = [x.id for x in self.shots]
			tasks = Task.find(Task.shot_id.in_(linked_ids),
						      Task.step == step,
			                  precommit = False)
		else:
			raise Exception('not implemented')
			##self.step = step
			##del(self.DONT_SET_THUMBNAIL)
			##self.set_thumbnail()
			##return

		if not linked_ids:
			warnings.warn('No linked entities found')

		if not tasks and getattr(self, '_auto_create_tasks') is False:
			# Since we know the note's parent entity and the step, we can create
			# any missing tasks. We currently only support creating tasks on a
			# single parent entity, but that be fixed in the future when we start
			# supporting notes with multiple entity links.
			import qshot.api.task as api_task
			task = api_task.create(linked_entities[0], step=step, project=self.project,
			                       allow_no_artist=True,
			                       commit=False)
			tasks = [task]

		self.tasks = tasks

		del(self.DONT_SET_THUMBNAIL)
		# Set thumbnail to same as on task or Asset/Shot
		self.set_thumbnail()
		return step

	def set_thumbnail(self, attachment=None):
		import qshot.sql.maintenance as maint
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
		elif n.tasks and n.tasks[0]._thumbnail: # taskbranch
			n._thumbnail = n.tasks[0]._thumbnail
		elif n.shots:# taskbranch
			if n.versions:
				# This is completely stupid: Setting thumbnail to same as the FIRST
				# version. We usually won't make it this far in any case, as long as
				# auto_create task in enabled while creating note. Or at least I think
				# so... Fix later
				n._thumbnail = n.versions[0]._thumbnail
			elif n.shots[0]._thumbnail:
				n._thumbnail = n.shots[0]._thumbnail
		elif n.assets:
			if n._thumbnail != n.assets[0]._thumbnail:
				n._thumbnail = n.assets[0]._thumbnail



# ==============================================================================


class Recipient(DeclarativeBase):
	__tablename__ =  cap('Recipient')

	id = sq.Column(sq.Integer, primary_key=True)
	user_name      = sq.Column(sq.String(256), nullable=True)
	user_shortname = sq.Column(sq.String(256), nullable=True)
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

	author         = sq.Column(sq.String(64), nullable=True)
	written_by     = sq.Column(sq.String(10), nullable=True)
	status         = sq.Column(sq.String(16), nullable=True)
	content        = sq.Column(sq.String(4444), nullable=True)

Note.replies = sq.orm.relationship(cap('Reply'),
                                   back_populates = 'note',
                                   lazy=False)
Reply.note = sq.orm.relationship(cap('Note'),
                                 back_populates='replies',
                                 primaryjoin='Reply.note_id==Note.id',
                                 lazy=False)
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
	#published    = sq.Column(sq.String(128), nullable=True)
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
	#take         = sq.Column(sq.String(32))
	takenum       = sq.Column(sq.Integer)
	exposures     = sq.Column(sq.Integer)
	image_quality = sq.Column(sq.String(16), default='')
	status        = sq.Column(sq.String(32), default='')

	length_full   = sq.Column(sq.Integer)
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

	# new knerten columns
	#comment_shot = sq.Column(sq.Unicode(2000), default=u'')
	cut_in_tc    = sq.Column(sq.Integer)
	cut_out_tc   = sq.Column(sq.Integer)
	shoot_day    = sq.Column(sq.Integer)
##	_thumbnail    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##	_thumbnail2   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	if _INCLUDE_DEPRECATED:
		exposure_num  = _DEFERRED(sq.Column(sq.Integer))
		fps           = _DEFERRED(sq.Column(sq.Integer))
		length        = _DEFERRED(sq.Column(sq.Integer))
		main_layer    = _DEFERRED(sq.Column(sq.Integer))
		notes         = _DEFERRED(sq.Column(sq.String(32)))
		omit          = _DEFERRED(sq.Column(sq.Integer))
		path_exposure = _DEFERRED(sq.Column(sq.String(32)))
		path_root     = _DEFERRED(sq.Column(sq.String(32)))
		pushin        = _DEFERRED(sq.Column(sq.Float))
		take          = _DEFERRED(sq.Column(sq.String(32)))
		xml           = _DEFERRED(sq.Column(sq.String(32)))
		audio_offset_dragon = _DEFERRED(sq.Column(sq.Integer))
		#xml          = sq.Column(sq.VARCHAR(256))

	@sq.orm.validates('main')
	def _validate_main(self, key, value):
		if hasattr(self, 'NO_VALIDATION'):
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

	'''
	I am FINALLY fixing it so that anim1 takes are set to main automatically. Sorry this has taken so long

	Would it make sense to only set it to main after, say, one second has been shot, so it's not just a single frame flashing by

	Morten suggested continuing to play the animatic when Rv runs out of shoot frajmes to play, but this is actually fairly complicated to do, so will have to wait

	There could also be an option to continue playing

	@sq.orm.validates('layer')
	def _validate_layer(self, key, value):
		"""Set Take.main to True on anim1 takes automatically"""

		if value=='anim1' and not self.main:
			self.main = True
		return value

	'''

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
	if qshot._SYLVIAS_HACK:
		bid2        = sq.Column(sq.Float, default=0)
##	bid_adjust2 = sq.Column(sq.Float, default=0)
##	worked2     = sq.Column(sq.Float, default=0)
##	remaining2  = sq.Column(sq.Float, default=0)

	priority    = sq.Column(sq.Integer, default=0)
	link_type   = sq.Column(sq.String(32), default='')
	asset_type  = sq.Column(sq.String(32), default='')
	custom_task = sq.Column(sq.Boolean, default=0)
##	_thumbnail  = sq.Column(sq.VARCHAR(1500), info={'no_events': True})
##	_thumbnail2 = sq.Column(sq.VARCHAR(1500), info={'no_events': True})
	_note_count = sq.Column(sq.Integer, nullable=True, info={'no_events': True})
	_metadata   = sq.Column(sq.VARCHAR(9000), info={'no_events': True})

	duration_str=sq.Column(sq.String(32))            # 48471 deprecate Task.duration/duration_str
	duration    = sq.Column(sq.Float, nullable=True) # 48471 deprecate Task.duration/duration_str

	if _INCLUDE_DEPRECATED:
		comment      = sq.Column(sq.Unicode(750), nullable=True) # solan 1 takes (i think)
		estimate_str = sq.Column(sq.String(32))
		parent_step  = sq.Column(sq.String(32))
		progress     = sq.Column(sq.Integer, default=0)

		date1 = _DEFERRED(sq.Column(sq.DateTime))

	@property
	def note_count(self):
		try:
			return eval(self._note_count)
		except:
			return {}

	# TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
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

	def get_linked(self, link_type=''):
		if link_type == 'stupid_tasknote_hack':
			return None
		if link_type:
			print 'Task.get_linked got link_type'
		link_type = link_type = link_type or self.link_type
		if link_type in ('asset','sequence'):
			print 'DEBUG: Task.link_type is lowercase'
		return getattr(self, link_type.lower())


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


# ==============================================================================

# @2.4
class Movie(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin,
            _b.Thumbnail_mixin):
	__tablename__ =  cap('Movie')
	_force_sequence = True

	step       = sq.Column(sq.String(32), info={'no_events': True})
	status     = sq.Column(sq.String(32))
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


	id = sq.Column(sq.Integer, primary_key=True)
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
sqh.setup_many_to_many(Asset,    PublishEvent,  second_attr='publish_events', lazy='select')
sqh.setup_many_to_many(Sequence, PublishEvent,  second_attr='publish_events', lazy='select')
sqh.setup_many_to_many(Shot,     PublishEvent,  second_attr='publish_events', lazy='select')

sqh.setup_many_to_many(Asset,    ProjectFile,  second_attr='project_files', lazy='select')
sqh.setup_many_to_many(Sequence, ProjectFile,  second_attr='project_files', lazy='select')
sqh.setup_many_to_many(Shot,     ProjectFile,  second_attr='project_files', lazy='select')

# PublishEvent > ProjectFile must be m2m, since the public mb file may be
# published multiple times, and with a single-file workflow, we will publish
# the same master workfile over and over again.
sqh.setup_many_to_many(PublishEvent, ProjectFile, first_attr='publish_events', second_attr='files', lazy='select')


class Renderjob(Base, DeclarativeBase):
	__tablename__ = 'Renderjob'

	id              = sq.Column(sq.Integer, primary_key=True, unique=True)
	name            = sq.Column(sq.String(255), default='')
	status          = sq.Column(sq.String(16), default='')
	status_override = sq.Column(sq.String(16), default='')
	rendertype      = sq.Column(sq.String(32), default='')
	peak            = sq.Column(sq.Integer)
	cpu_use         = sq.Column(sq.Integer)
	deleted         = sq.Column(sq.Integer, default=0)
	projectname     = sq.Column(sq.String(32), default='')
	user            = sq.Column(sq.String(64), default='')
	groups          = sq.Column(sq.Text)
	timesubmit      = sq.Column(sq.DateTime)
	timestart       = sq.Column(sq.DateTime)
	timecomplete    = sq.Column(sq.DateTime)
	waiting         = sq.Column(sq.Integer, default=0)
	fucked          = sq.Column(sq.Integer, default=0)
	running         = sq.Column(sq.Integer, default=0)
	complete        = sq.Column(sq.Integer, index=True, default=0)
	chunks          = sq.Column(sq.Integer, default=0)
	api             = sq.Column(sq.Integer, default=0)
	arnold_log      = sq.Column(sq.Integer, default=0)
	dirty           = sq.Column(sq.Integer, default=0)
	shot_id         = sq.Column(sq.Integer)
	project_id      = sq.Column(sq.Integer)
	tm_timesubmit   = sq.Column(sq.Integer)
	tm_timestart    = sq.Column(sq.Integer)
	tm_timecomplete = sq.Column(sq.Integer)
	project_done    = sq.Column(sq.Integer, index=True, default=0)
	retired         = sq.Column(sq.Boolean)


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
##	if _INCLUDE_DEPRECATED:
##		seqname = _DEFERRED(sq.Column(sq.String(44)))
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
	__tablename__ = 'activity'
	"""
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.project_id` (`project_id`);
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.shot_id` (`shot_id`);
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.sequence_id` (`sequence_id`);
	/*
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.version_id` (`version_id`);
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.task_id` (`task_id`);
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.take_id` (`take_id`);

	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.gallery_id` (`gallery_id`);
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.user_id` (`user_id`);
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.asset_id` (`asset_id`);
	ALTER TABLE `qshot4`.`activity` ADD INDEX `activity.created_by_id` (`created_by_id`);

	*/
	"""
	code        = sq.Column(sq.String(2048), default='', info={'no_events': True})
	name        = sq.Column(sq.String(2048), default='', info={'no_events': True})

	projectname = sq.Column(sq.String(64),   default='', info={'no_events': True})
	project_id  = sq.Column(sq.Integer,                  info={'no_events': True})

	entity_type = sq.Column(sq.String(16),               info={'no_events': True})
	entity_code = sq.Column(sq.String(256),  default='', info={'no_events': True})
	entity_id   = sq.Column(sq.Integer,                  info={'no_events': True})

	asset_id     = sq.Column(sq.Integer, nullable=True)
	#sequence_code= sq.Column(sq.String(64), default='') # DEPRECATED 2019
	sequence_id  = sq.Column(sq.Integer, nullable=True)
	#shotname    = sq.Column(sq.String(256),  default='', info={'no_events': True}) # DEPRECATED 2019
	#shot_code   = sq.Column(sq.String(256),  default='', info={'no_events': True}) # DEPRECATED 2019
	shot_id     = sq.Column(sq.Integer,                  info={'no_events': True})
	#take_code   = sq.Column(sq.String(64),  default='',  info={'no_events': True}) # DEPRECATED 2019
	take_id     = sq.Column(sq.Integer,                  info={'no_events': True})
	#version_code= sq.Column(sq.String(256), default='',  info={'no_events': True}) # DEPRECATED 2019
	version_id  = sq.Column(sq.Integer,                  info={'no_events': True})
	publishevent_id = sq.Column(sq.Integer,              info={'no_events': True})
	event_id    = sq.Column(sq.Integer,                  info={'no_events': True})

	group       = sq.Column(sq.String(256),   info={'no_events': True})
	text        = sq.Column(sq.Unicode(6666), info={'no_events': True})
	data        = sq.Column(sq.PickleType,    info={'no_events': True})
	date1       = sq.Column(sq.DateTime,      info={'no_events': True})
##	_thumbnail  = sq.Column(sq.String(2048), default='', info={'no_events': True})
##	_thumbnail2 = sq.Column(sq.String(2048), default='', info={'no_events': True})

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

sqh.setup_one_to_many(Sequence,  Shot)#,  lazy='select')
sqh.setup_one_to_many(Scene,     Shot)#,  lazy='select')

x_Shot_Asset      = sqh.setup_many_to_many(Shot,     Asset,    lazy='select')
x_Sequence_Asset  = sqh.setup_many_to_many(Sequence, Asset,    lazy='select')
x_Scene_Asset     = sqh.setup_many_to_many(Scene,    Asset,    lazy='select')
##x_Asset_Element  = sqh.setup_many_to_many(Asset,    Element,  lazy='select') # todo: not lazy on Element side
##x_Sequence_Element=sqh.setup_many_to_many(Sequence, Element,  lazy='select') # todo: not lazy on Element side
##x_Scene_Element  = sqh.setup_many_to_many(Scene,    Element,  lazy='select') # todo: not lazy on Element side
##x_Shot_Element   = sqh.setup_many_to_many(Shot,     Element,  lazy='select') # todo: not lazy on Element side
x_Shot_Playlist      = sqh.setup_many_to_many(Shot, Playlist, lazy='select')
x_Project_User   = sqh.setup_many_to_many(Project,  User,     lazy='select')
x_Task_User      = sqh.setup_many_to_many(Task,     User,     lazy_first='subquery', lazy_second='select')
x_Shot_Take      = sqh.setup_many_to_many(Shot,     Take,     lazy='select')
#x_Sequence_Take  = sqh.setup_many_to_many(Sequence, Take,     lazy='select')

##x_Note_Project    = sqh.setup_many_to_many(Tag,      Project,  lazy='select')
##x_Note_Recipient  = sqh.setup_many_to_many(Note,      Recipient, lazy='subquery')
x_Note_Asset      = sqh.setup_many_to_many(Note,      Asset,     lazy='select')
x_Note_Sequence   = sqh.setup_many_to_many(Note,      Sequence,  lazy='select')
x_Note_Scene      = sqh.setup_many_to_many(Note,      Scene,     lazy='select')
x_Note_Shot       = sqh.setup_many_to_many(Note,      Shot,      lazy='select')
x_Note_Take       = sqh.setup_many_to_many(Note,      Take,      lazy='select')
x_Note_Version    = sqh.setup_many_to_many(Note,      Version,   lazy='select')
x_Note_Playlist   = sqh.setup_many_to_many(Note,      Playlist,  lazy='select')
x_Note_Movie      = sqh.setup_many_to_many(Note,      Movie,     lazy='select')
x_Note_Assetfile  = sqh.setup_many_to_many(Note,      Assetfile, lazy='select')
x_Note_Task       = sqh.setup_many_to_many(Note,      Task,      lazy='select')

if PUBLISH_TABLE:
	#x_Asset_Pevent    = sqh.setup_many_to_many(Asset,    PublishEvent,   second_attr='publish_events', lazy='select')
	#x_Sequence_Pevent = sqh.setup_many_to_many(Sequence, PublishEvent,   second_attr='publish_events', lazy='select')
	#x_Shot_Pevent     = sqh.setup_many_to_many(Shot,     PublishEvent,   second_attr='publish_events', lazy='select')
	x_Pevent_Pfile   = sqh.setup_many_to_many(PublishEvent, PublishFile,first_attr='publish_events', second_attr='published_files', lazy='select')
	x_Asset_Pfile    = sqh.setup_many_to_many(Asset,        PublishFile,                             second_attr='published_files', lazy='select')
	x_Sequence_Pfile = sqh.setup_many_to_many(Sequence,     PublishFile,                             second_attr='published_files', lazy='select')
	x_Shot_Pfile     = sqh.setup_many_to_many(Shot,         PublishFile,                             second_attr='published_files', lazy='select')

	sqh.setup_one_to_many(Asset,    PublishEvent, many_attr='publish_events')
	sqh.setup_one_to_many(Sequence, PublishEvent, many_attr='publish_events')
	sqh.setup_one_to_many(Shot,     PublishEvent, many_attr='publish_events')


##x_Tag_Project    = sqh.setup_many_to_many(Tag,      Project,  lazy='select')
##x_Tag_User       = sqh.setup_many_to_many(Tag,      User,     lazy='select')
##x_Tag_Asset      = sqh.setup_many_to_many(Tag,      Asset,    lazy='select')
##x_Tag_Assetfile  = sqh.setup_many_to_many(Tag,      Assetfile,lazy='select')
##x_Tag_Sequence   = sqh.setup_many_to_many(Tag,      Sequence, lazy='select')
##x_Tag_Scene      = sqh.setup_many_to_many(Tag,      Scene,    lazy='select')
##x_Tag_Shot       = sqh.setup_many_to_many(Tag,      Shot,     lazy='select')
###x_Tag_Take       = sqh.setup_many_to_many(Tag,      Take,     lazy='select')
##x_Tag_Task       = sqh.setup_many_to_many(Tag,      Task,     lazy='select')

##x_Sequence_Playlist  = sqh.setup_many_to_many(Playlist, Sequence, lazy_first='subquery', lazy_second='select')
##x_Version_Playlist   = sqh.setup_many_to_many(Playlist, Version,  lazy_first='subquery', lazy_second='select')
##x_Take_Playlist      = sqh.setup_many_to_many(Playlist, Take,     lazy_first='subquery', lazy_second='select')

# ..............................................................................

# Gallery > Asset
# The Asset.files, Sequence.files, Shot.files column are being renamed,
# so use qshot.GALLERY constant for naming
# TODO: Why aren't we just using helper function here?
setattr(Asset, qshot.GALLERY,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'asset',
                            lazy=True,
                            doc = 'Relationship between Asset.files and Assetfile.asset'))
Assetfile.asset = sq.orm.relationship(cap('Asset'),
                                      back_populates=qshot.GALLERY,
                                      primaryjoin='Assetfile.asset_id==Asset.id',
                                      lazy=True,
                                      doc = 'Relationship between Asset.files and Assetfile.asset')
Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Asset.id')))



# Gallery > Sequence
setattr(Sequence, qshot.GALLERY,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'sequence',
                            lazy=True))
Assetfile.sequence = sq.orm.relationship(cap('Sequence'),
                                         back_populates=qshot.GALLERY,
                                         primaryjoin='Assetfile.sequence_id==Sequence.id',
                                         lazy=True)
Assetfile.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Sequence.id')))


# Gallery > Shot
setattr(Shot, qshot.GALLERY,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'shot',
                            lazy=True))
Assetfile.shot = sq.orm.relationship(cap('Shot'),
                                     back_populates=qshot.GALLERY,
                                     primaryjoin='Assetfile.shot_id==Shot.id',
                                     lazy=True)
Assetfile.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))


# Gallery > Take
setattr(Take, qshot.GALLERY,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'take',
                            lazy=True))
Assetfile.take = sq.orm.relationship(cap('Take'),
                                     back_populates=qshot.GALLERY,
                                     primaryjoin='Assetfile.take_id==Take.id',
                                     lazy=True)
Assetfile.take_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Take.id')))

# Gallery > Candidate
setattr(Candidate, qshot.GALLERY,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'candidate',
                            lazy=True))
Assetfile.candidate = sq.orm.relationship(cap('Candidate'),
                                           back_populates=qshot.GALLERY,
                                           primaryjoin='Assetfile.candidate_id==Candidate.id',
                                           lazy=True)
Assetfile.candidate_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Candidate.id')))

setattr(Task, qshot.GALLERY,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'task',
                            lazy=True,
                            doc = 'Relationship between Task.files and Assetfile.task'))
Assetfile.task = sq.orm.relationship(cap('Task'),
                                      back_populates=qshot.GALLERY,
                                      primaryjoin='Assetfile.task_id==Task.id',
                                      lazy=True,
                                      doc = 'Relationship between Task.files and Assetfile.task')
Assetfile.task_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Task.id')))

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

"""setattr(Task, name,       sq.orm.relationship(Name,
	                                              back_populates='tasks',
	                                              lazy=lazy,
	                                              primaryjoin='Task.{name}_id=={Name}.id'.format(**locals())))



"""


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


TABLES = {
    'Project': Project,
	'User': User,
	'Candidate': Candidate,
    'Asset': Asset,
    'Assetfile': Assetfile,
    'Config':     Config,
    'Computer':   Computer,
    'Sequence': Sequence,
    'Scene': Scene,
    'Shot': Shot,
    'Shotgroup':  Shotgroup,
    'Audiofile': Audiofile,
    'Note':       Note,
    'Recipient':  Recipient,
    'Reply':      Reply,
    'Playlist': Playlist,
    'Playlistentry': Playlistentry,
    'Take':       Take,
    'Task': Task,
    'Thumbnail': Thumbnail,
    'Movie': Movie,
    'Media':      Media,
    'Version': Version,
    #'Versionfiles': Versionfiles,
    'Retired':    Retired,
    'Renderjob':  Renderjob,
    'Activity':   Activity,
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
    #'Versionfiles':  22,
    'Retired':       23,
    'Activity':      24,
}



# ------------------------------------------------------------------------------

def __events(): pass
# install events
def _install_events():
	for cls in (TABLES.values()):
		for k in cls.__table__._columns._data.keys():
			col = getattr(cls, k)
			if not hasattr(col, 'info') or col.info.get('no_events') is not True:
				sqlalchemy.event.listen(col, 'set', _events.set,
				                        retval=True, active_history=False, propagate=True)
##			if hasattr(col, 'info') and col.info.get('no_events') is True:
##				print 'No events', col

_install_events()
_PROJECTABLE = [t for t in TABLES.values() if issubclass(t, _b.ProjectLink_mixin)]

_HAS_THUMBNAIL = dict((t.__tablename__,t)
                      for t in TABLES.values() if issubclass(t, _b.Thumbnail_mixin))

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
