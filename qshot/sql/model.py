# -*- coding: utf-8-*-
__all__ = ['AND', 'Activity', 'Asset', 'Assetfile', 'Audiofile', 'Base',
           'Config',  'DeclarativeBase', 'Media', 'Movie', 'NOT',
           'Note', 'OR', 'Playlist', 'Playlistentry', 'Project', 'Recipient',
           'Reply',  'Retired', 'Scene', 'Sequence', 'Shot', 'Shotgroup',
           'TABLES', 'TASKABLE_ENTITIES', 'Take', 'Task', 'User', 'Version',
           'Versionfiles', 'commit']


# ------------------------------------------------------------------------------
_INCLUDE_DEPRECATED = False
PUBLISH_TABLE = True
SINGLE_FILE_TABLE = True
import os, time, sys
import datetime
import datetime as dt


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
_INCLUDE_DEPRECATED = False

# ------------------------------------------------------------------------------

def commit():
	_b.EntityBase.commit()


class Project(_b.EntityBase, DeclarativeBase):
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
	description  = sq.Column(sq.Unicode(2000), nullable=True)
	tag_str      = sq.Column(sq.Unicode(512),  default=u'')

	# production info
	start_date  = sq.Column(sq.Date,          nullable=True)
	due         = sq.Column(sq.Date,          nullable=True) # shotgun calls it due, due_date might be better
##	due_date    = sq.Column(sq.Date,          nullable=True) # delete
	year        = sq.Column(sq.Integer,       nullable=True)
	agency      = sq.Column(sq.Unicode(256),  nullable=True)
	pitch       = sq.Column(sq.Boolean,       nullable=True)

	# tech
	resolution  = sq.Column(sq.String(32), nullable=True)
	fps         = sq.Column(sq.Integer,       nullable=True)

	# credits
	credits           = sq.Column(sq.Unicode(2345), nullable=True)
	crew_director     = sq.Column(sq.Unicode(64),   nullable=True)
	crew_art_director = sq.Column(sq.Unicode(64),   nullable=True)
	crew_producer     = sq.Column(sq.Unicode(64),   nullable=True)
	crew_supervisor   = sq.Column(sq.Unicode(64),   nullable=True)
	crew_production_manager = sq.Column(sq.Unicode(64), nullable=True)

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

	youtube        = sq.Column(sq.String(256),  nullable=True) #lc
	vimeo          = sq.Column(sq.String(256), nullable=True)  #lc
	report         = sq.Column(sq.String(256), nullable=True)
	size           = sq.Column(sq.Integer, nullable=True)
	file_count     = sq.Column(sq.Integer, nullable=True)
	tape           = sq.Column(sq.String(32), nullable=True)   #force lc
	_thumbnail     = sq.Column(sq.VARCHAR(2048), doc='silly monkey fucker')

	def __repr__(self):
		return "%s(name='%s', code='%s', id=%s)" \
				   % (self.__class__.__name__, self.name, self.code, self.id)

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		#_local_paths_hack('path_root', data)
		return data

	@sq.orm.validates('path_tape')
	def _validate_lastname(self, key, value):
		if value and '/' in value:
			value = value.split('/')[-1]
		if value and '\\' in value:
			value = value.split('\\')[-1]
		if value:
			value = value.replace('Tape_','')
		return value

# ==============================================================================

class User(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('User')

	#_lazy_load = ['tasks']

	created_by_str = sq.Column(sq.String(64), nullable=True)
	updated_by_str = sq.Column(sq.String(64), nullable=True)

	firstname     = sq.Column(sq.String(64), nullable=True)
	lastname      = sq.Column(sq.Unicode(64), nullable=True)
	shortname     = sq.Column(sq.Unicode(64), nullable=True)
	login         = _DEFERRED(sq.Column(sq.String(256), nullable=True))
	name          = sq.Column(sq.Unicode(77), nullable=True)
	active        = sq.Column(sq.Boolean, default=1)
	email         = sq.Column(sq.String(64), nullable=True)
	email_private = sq.Column(sq.String(64), nullable=True)
	shotgun_status= _DEFERRED(sq.Column(sq.String(16), nullable=True))
	retired       = sq.Column(sq.Boolean, default=0)
	info          = sq.Column(sq.String(256), nullable=True)
	location      = sq.Column(sq.String(64), nullable=True)
	phone         = sq.Column(sq.String(16), nullable=True)
	long_gone     = sq.Column(sq.Boolean, default=0)
	_read_notes     = sq.Column(sq.String(777), nullable=True)
	_thumbnail     = sq.Column(sq.VARCHAR(2048))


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

# ==============================================================================


class Asset(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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

	path_root      = sq.Column(sq.Unicode(256), nullable=True,
		                       doc = 'The path to the main asset folder') # defer
	path_ref       = sq.Column(sq.Unicode(256), nullable=True,
		                       doc =('The path to the main Maya scene that is '
		                             'referenced into animation scenes')) # defer
	url            = sq.Column(sq.String(256), nullable=True,
		                       doc=('Link to web page.')) # defer
	_thumbnail     = sq.Column(sq.VARCHAR(2048))
	_path_meta     = sq.Column(sq.VARCHAR(2048), doc='Decrepating')
	animatable     = sq.Column(sq.String(256), default=False)
	track_shots    = sq.Column(sq.Boolean, default=True)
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
		return value.lower().capitalize()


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
		import os
		value = os.path.basename(value)
		self.set_path_meta(path_ref=value)

		return value


# ==============================================================================


class Assetfile(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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
	file_size      = sq.Column(sq.Integer, nullable=True)
	file_size_pretty = sq.Column(sq.Unicode(256), nullable=True)
	comment        = sq.Column(sq.VARCHAR(6666))
	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	link_code      = sq.Column(sq.Unicode(256))
	frame          = sq.Column(sq.Integer, nullable=True)
	version        = sq.Column(sq.Unicode(256), nullable=True)
	data           = sq.Column(sq.PickleType)
	show_in_project_gallery = sq.Column(sq.Boolean, default=0)

	def extract(self, extract_thumbnails=True):
		data = super(Assetfile, self).extract(extract_thumbnails)
		if data.get('asset'):
			data['asset'] = self.asset.extract(extract_thumbnails)
		return data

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

# ==============================================================================

"""
create table `computer` (
	`id` int (11),
	`code` varchar (768),
	`created_by_str` varchar (192),
	`updated_by_str` varchar (192),
	`created_at` datetime ,
	`updated_at` datetime ,
	`retired` tinyint (1),
	`device_type` varchar (72),
	`production` tinyint (1),
	`qshot` varchar (72),
	`qshot_beta` varchar (72),
	`qshot_alpha` varchar (72),
	`rv` varchar (72),
	`primary_owner_name` varchar (384),
	`ip_address` varchar (192),
	`last_boot_up_time` datetime ,
	`location` varchar (384),
	`manufacturer` varchar (384),
	`number_of_processors` int (11),
	`processor_type` varchar (384),
	`raw_model` varchar (384),
	`human_readable_memory` varchar (48),
	`spiceworks_id` varchar (48),
	`spiceworks_sync` varchar (48),
	`comment` varchar (6144),
	`updated_by_id` int (11),
	`created_by_id` int (11)
);
"""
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

class Sequence(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	"""Sequences are made up of shots, and (optionally) scenes.

	The Sequence table has only a limited number of unique attributes, including
	``screenplay`` and ``title``.

	It also has a number of attributes that *can* be set on a sequence basis,
	but where it may be preferable to set them on each individdual shot. These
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
	old_name    = sq.Column(sq.String(32), nullable=True)

	location    = sq.Column(sq.String(64), nullable=True)
	int_ext     = sq.Column(sq.String(12), nullable=True)
	char_names  = sq.Column(sq.String(888), nullable=True)
	#screenplay  = sq.Column(sq.Unicode(6666), nullable=True)

	time_of_day = sq.Column(sq.Unicode(256), nullable=True)
	shot_count  = sq.Column(sq.Integer, nullable=True)
	cut_duration = sq.Column(sq.Integer, nullable=True)
	seconds     = sq.Column(sq.Integer, nullable=True)

	audio          = sq.Column(sq.String(256), default='')
	seq_grouping   = sq.Column(sq.String(256), default='') # hakkebakke
	path_root      = sq.Column(sq.Unicode(256), nullable=True) # defer
	_thumbnail     = sq.Column(sq.VARCHAR(2048))

	@sq.orm.validates('audio', 'path_root')
	def _validate_sequence(self, key, value):
		return value.replace('\\','/').replace('"','')


# ==============================================================================


class Scene(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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



class Shot(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Shot')

	projectname = sq.Column(sq.String(64), nullable=True, info={'abcde':1234})
	seqname     = sq.Column(sq.String(64), nullable=True)
	scenename   = sq.Column(sq.String(256), nullable=True)
	shortname   = sq.Column(sq.String(16), nullable=True)
	_color      = sq.Column(sq.String(16), nullable=True)

	title       = sq.Column(sq.String(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	tagstr      = sq.Column(sq.Unicode(512), default=u'')
	status      = sq.Column(sq.String(64), nullable=True)

	# solan
	time_of_day  = sq.Column(sq.String(64), default='')
	location     = sq.Column(sq.String(64), default='')
	has_dialogue = sq.Column(sq.Boolean, nullable=True)

	cut_duration = sq.Column(sq.Integer, default=0)
	cut_in       = sq.Column(sq.Integer, default=0)
	cut_order    = sq.Column(sq.Integer, default=0)
	cut_out      = sq.Column(sq.Integer, default=0)
	edit_in      = sq.Column(sq.Integer, default=0)
	edit_out     = sq.Column(sq.Integer, default=0)
	fps          = sq.Column(sq.Integer, default=0)
	rotate       = sq.Column(sq.Integer, default=0)
	audio        = sq.Column(sq.String(256), nullable=True)
	audio_offset = sq.Column(sq.Integer, default=0)
	path_root  = sq.Column(sq.Unicode(256), nullable=True) # only in use on knerten, but expected by shot_menu.setup_path_actions
	#_thumbnail = sq.Column(sq.VARCHAR(1500))

	# SELECT sm_prop_anim, sm_prop_special, sm_puppet, sm_puppet_count FROM Shot WHERE projectname='hakkebakke'
	sm_passes          = sq.Column(sq.Unicode(1111),  default=u'', info={'name': 'Layers to shoot'})
	sm_notes           = sq.Column(sq.Unicode(6666), default=u'')
	sm_anim            = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Animation notes'})
	sm_set             = sq.Column(sq.Unicode(512),  default=u'', info={'name': 'Set notes'})
	sm_prop_anim       = sq.Column(sq.Unicode(256),  default=u'')
	sm_prop_special    = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet          = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet_count    = sq.Column(sq.Integer,       default=0)
	sm_rig             = sq.Column(sq.Unicode(1600), default=u'', info={'name': 'Rig notes'})
	sm_camera          = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Camera notes'})
	sm_moco            = sq.Column(sq.Unicode(1111), default=u'', info={'name': 'Moco'})
	sm_vfx             = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Vfx notes'})
	sm_mattepaint      = sq.Column(sq.Unicode(256),  default=u'')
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

	sched_unit         = sq.Column(sq.Integer,  info={'name': 'Scheduled unit'})
	sched_date         = sq.Column(sq.DateTime, info={'name': 'Scheduled date'})
	sched_anim         = sq.Column(sq.String(32), default='', info={'name': 'Scheduled anmator'})
	sched_dop          = sq.Column(sq.String(32), default='', info={'name': 'Scheduled cinematographer'})

	shoot_started      = sq.Column(sq.DateTime)
	shoot_finished     = sq.Column(sq.DateTime)
	shoot_week         = sq.Column(sq.Integer)
	comp_week          = sq.Column(sq.Integer)
	audio_created      = sq.Column(sq.Date)
	xsheet_created     = sq.Column(sq.Date)
	xsheet_audio_offset= sq.Column(sq.Integer)

	dialogue           = sq.Column(sq.Unicode(1000), nullable=True)
	dialogue_english   = sq.Column(sq.Unicode(1000), nullable=True)

	_duplicate = {
	    'exclude': ['_thumbnail','code','created_at','created_by_id','created_by_str',
	               'cut_duration','cut_in','cut_order','cut_out', 'edit_in','edit_out',
	               'id','project_id','projectname','retired','shortname','seqname',
	               'sequence_id','sm_prop_anim','sm_prop_special','sm_puppet','sm_puppet_count',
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
			value = value.replace('\\','/').replace('"','')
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


class Shotgroup(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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


class Note(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Note')

	author         = sq.Column(sq.String(64), nullable=True)
	status         = sq.Column(sq.String(16), nullable=True)
	closed         = sq.Column(sq.Boolean, nullable=True)
	type           = sq.Column(sq.String(16), nullable=True)
	linked_entity_type = sq.Column(sq.String(16), nullable=True)
	link_code      = sq.Column(sq.String(256), nullable=True)
	step           = sq.Column(sq.String(16), nullable=True)
	subject        = sq.Column(sq.String(256), nullable=True)
	content        = sq.Column(sq.String(4444), nullable=True)
	attachment     = sq.Column(sq.Text)
	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	if _INCLUDE_DEPRECATED:
		data       = _DEFERRED(sq.Column(sq.String(6000), nullable=True))
		written_by = _DEFERRED(sq.Column(sq.String(10), nullable=True))
		priority   = _DEFERRED(sq.Column(sq.Integer, nullable=True))


	@sq.orm.validates('linked_entity_type', 'step', 'attachment')
	def _validate_set_thumbnail(self, key, value):
		if not hasattr(self, 'DONT_SET_THUMBNAIL'):
			if key=='attachment':
				self.set_thumbnail(value)
			else:
				self.set_thumbnail()
		return value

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
			raise Exception('not implemented')
		if not linked_ids:
			raise Exception('linked')

		self.tasks = tasks
		self.step = step

		del(self.DONT_SET_THUMBNAIL)
		self.set_thumbnail()
		return tasks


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
		elif n.tasks:
			if n._thumbnail and n._thumbnail != n.tasks[0]._thumbnail:
				n._thumbnail = n.tasks[0]._thumbnail
				return
		# Shots dont have thumbnails at the moment
		if n.shots and '_thumbnail' in Shot.columns():
			if n._thumbnail != n.shots[0]._thumbnail:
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

class Playlist(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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
	_thumbnail   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})


class Playlistentry(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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
           _b.ProjectLink_mixin, _b.SequenceLink_mixin):
	__tablename__ =  cap('Take')

	def __init__(self, *args, **kwargs):
		super(Take, self).__init__(*args, **kwargs)

	code          = sq.Column(sq.String(64))
	name          = sq.Column(sq.String(64)) # name
	description   = sq.Column(sq.Unicode(256)) # name
	started      = sq.Column(sq.DateTime) # 'timeInserted',
	finished      = sq.Column(sq.DateTime) # 'timeFinished',
	seqname       = sq.Column(sq.String(32))
	shotname      = sq.Column(sq.String(32))
	layer         = sq.Column(sq.String(32))
	#take         = sq.Column(sq.String(32))
	takenum       = sq.Column(sq.Integer)
	exposures     = sq.Column(sq.Integer)
	image_quality = sq.Column(sq.String(16))
	status        = sq.Column(sq.String(32))

	length_full   = sq.Column(sq.Integer)
	length_real   = sq.Column(sq.Integer)
	length_xsheet = sq.Column(sq.Integer)
	head          = sq.Column(sq.Integer)
	tail          = sq.Column(sq.Integer)
	cut_in        = sq.Column(sq.Integer)
	cut_out       = sq.Column(sq.Integer)
	audio         = sq.Column(sq.String(256))
	audio_offset  = sq.Column(sq.Integer)

	animator      = sq.Column(sq.Unicode(32))
	lighting_camera = sq.Column(sq.Unicode(32))
	camera_assistant = sq.Column(sq.Unicode(32))
	camera        = sq.Column(sq.String(32))
	lens          = sq.Column(sq.String(32))
	iso           = sq.Column(sq.String(32))
	aperture      = sq.Column(sq.String(32))
	shutter       = sq.Column(sq.String(32))
	camera_motion = sq.Column(sq.String(32))
	aspect        = sq.Column(sq.Float)
	rotate        = sq.Column(sq.Integer)
	comment       = sq.Column(sq.Unicode(2048))
	path_base     = sq.Column(sq.String(256))
	_thumbnail    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	created       = sq.Column(sq.Boolean)
	local_shoot   = sq.Column(sq.Boolean, default=False)
	local_purged  = sq.Column(sq.Boolean, default=False)
	moved         = sq.Column(sq.Boolean, default=False)
	machine       = sq.Column(sq.VARCHAR(32), default='')
	main          = sq.Column(sq.Boolean)
	_overrides    = sq.Column(sq.String(256), info={'join': ','})
	tagstr        = sq.Column(sq.Unicode(2000), default=u'')
	#xml          = sq.Column(sq.VARCHAR(256))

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

	@sq.orm.validates('main')
	def _validate_main(self, key, value):
		if hasattr(self, 'NO_VALIDATION'):
			return value
		if not self.id:
			return value
		parent_shot = self.shots[0]
		for take in parent_shot.takes:
			if take is not self:
				take.NO_VALIDATION = True
				take.main = False
				del(take.NO_VALIDATION)
				for version in take.versions:
					version.master = False
			else:
				for version in self.versions:
					version.master = True
		return value


# ==============================================================================


class Task(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Task')

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)

	step        = sq.Column(sq.String(32), nullable=False)
	status      = sq.Column(sq.String(10), nullable=False) # need to count empty, so not nul
	# todo: is this really unicode
	usernames   = sq.Column(sq.Unicode(128), nullable=False)
	start_date  = sq.Column(sq.DateTime, nullable=True)
	due_date    = sq.Column(sq.DateTime, nullable=True)
	duration    = sq.Column(sq.Float, nullable=True)
	bid_days    = sq.Column(sq.Float, nullable=True)
	remaining   = sq.Column(sq.Float, nullable=True)
	duration_str=sq.Column(sq.String(32))
	worked      = sq.Column(sq.Float, nullable=True)
	link_type   = sq.Column(sq.String(32))
	_thumbnail  = sq.Column(sq.VARCHAR(1500), info={'no_events': True})
	_note_count = sq.Column(sq.Integer, nullable=True, info={'no_events': True})
	_metadata   = sq.Column(sq.VARCHAR(9000), info={'no_events': True})

	if _INCLUDE_DEPRECATED:
		comment      = sq.Column(sq.Unicode(750), nullable=True) # solan 1 takes (i think)
		estimate_str = sq.Column(sq.String(32))
		parent_step  = sq.Column(sq.String(32))
		progress     = sq.Column(sq.Integer, default=0)

		date1 = _DEFERRED(sq.Column(sq.DateTime))
		date2 = _DEFERRED(sq.Column(sq.DateTime))
		date3 = _DEFERRED(sq.Column(sq.DateTime))
		date4 = _DEFERRED(sq.Column(sq.DateTime))
		date5 = _DEFERRED(sq.Column(sq.DateTime))
		date6 = _DEFERRED(sq.Column(sq.DateTime))
		date7 = _DEFERRED(sq.Column(sq.DateTime))
		date8 = _DEFERRED(sq.Column(sq.DateTime))
		date9 = _DEFERRED(sq.Column(sq.DateTime))
		date10= _DEFERRED(sq.Column(sq.DateTime))

		str1 = _DEFERRED(sq.Column(sq.String(32)))
		str2 = _DEFERRED(sq.Column(sq.String(32)))
		str3 = _DEFERRED(sq.Column(sq.String(32)))
		str4 = _DEFERRED(sq.Column(sq.String(32)))
		str5 = _DEFERRED(sq.Column(sq.String(32)))
		str6 = _DEFERRED(sq.Column(sq.String(32)))
		str7 = _DEFERRED(sq.Column(sq.String(32)))
		str8 = _DEFERRED(sq.Column(sq.String(32)))
		str9 = _DEFERRED(sq.Column(sq.String(32)))
		str10= _DEFERRED(sq.Column(sq.String(32)))

		text1 = _DEFERRED(sq.Column(sq.VARCHAR(2048)))
		text2 = _DEFERRED(sq.Column(sq.VARCHAR(2048)))
		text3 = _DEFERRED(sq.Column(sq.VARCHAR(2048)))
		text4 = _DEFERRED(sq.Column(sq.VARCHAR(2048)))
		text5 = _DEFERRED(sq.Column(sq.VARCHAR(2048)))
		text6 = _DEFERRED(sq.Column(sq.VARCHAR(1)))
		text7 = _DEFERRED(sq.Column(sq.VARCHAR(1)))
		text8 = _DEFERRED(sq.Column(sq.VARCHAR(1)))
		text9 = _DEFERRED(sq.Column(sq.VARCHAR(1)))
		text10= _DEFERRED(sq.Column(sq.VARCHAR(1)))


	@property
	def note_count(self):
		if self._note_count:
			return eval(self._note_count)
		else:
			return {}

	@sq.orm.validates('asset_id', 'shot_id', 'sequence_id')
	def _set_linktype(self, key, value):
		if not value:
			self.link_type = ''
		else:
			self.link_type = key.split('_')[0].capitalize()
		return value
	@sq.orm.validates('duration', 'bid_days', 'worked')
	def _validate_worked(self, key, value):
		if isinstance(value, basestring) and ',' in value:
			return value.replace(',','.')
		return value

	@sq.orm.validates('')
	def _validate_worked(self, key, value):
		if isinstance(value, basestring) and ',' in value:
			return value.replace(',','.')
		return value

	@property
	def entity(self):
		for k in [x.__tablename__ for x in TASKABLE_ENTITIES]:
			if getattr(self, k.lower()+'_id'):
				return getattr(self, k.lower())


# ==============================================================================

class Movie(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin):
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
	_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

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

if PUBLISH_TABLE:
	def __publish_sheeet(): pass
	"""
	DROP TABLE `qshot4`.`x_asset_publishfile`;
	DROP TABLE `qshot4`.`x_published_self`;
	DROP TABLE `qshot4`.`x_publishevent_publishfile`;
	DROP TABLE `qshot4`.`x_sequence_publishfile`;
	DROP TABLE `qshot4`.`x_shot_publishfile`;
	DROP TABLE `qshot4`.`publishfile`;
	DROP TABLE `qshot4`.`publishevent`;
	"""


	class PublishEvent(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
		#__tablename__ =  'PublishEvent')
		__tablename__ =  'PublishEvent'

		name       = sq.Column(sq.String(256))

		path_base  = sq.Column(sq.String(256))
		link_type  = sq.Column(sq.Unicode(32))
		link_code      = sq.Column(sq.Unicode(256),
		                          info={'no_events': True},
		                          doc = ('Helper column - this uses actual entity names (at the time the'
		                                 'connection is made). Should not be used in production'))

		# pipeline stuff
		#release        = sq.Column(sq.String(256))
		#anim_release  = sq.Column(sq.Integer)
		#render_release = sq.Column(sq.Integer)
		step           = sq.Column(sq.String(256))
		tagstr         = sq.Column(sq.String(2048))
		comments       = sq.Column(sq.String(9999))
		data           = sq.Column(sq.PickleType, info={'no_events': True})
		audit    = sq.Column(sq.String(256))
		data     = sq.Column(sq.PickleType, info={'no_events': True})
		_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})


##		snapshot_files  = sq.relationship("ProjectFile",
##			                              primaryjoin=("and_(PublishEvent.id==ProjectFile.publishevent_id, "
##			                                           "ProjectFile.category=='workfile')"))
##		release_files  = sq.relationship("ProjectFile",
##			                             primaryjoin=("and_(PublishEvent.id==ProjectFile.publishevent_id, "
##			                                          "ProjectFile.category=='release')"))
##		public_files   = sq.relationship("ProjectFile",
##			                             primaryjoin=("and_(PublishEvent.id==ProjectFile.publishevent_id, "
##			                                          "ProjectFile.category=='public')"))



	if SINGLE_FILE_TABLE:
		# many2many link to same table
		# http://docs.sqlalchemy.org/en/latest/orm/join_conditions.html#self-referential-many-to-many-relationship
		pub2pub = sq.Table('x_published_self', DeclarativeBase.metadata,
		                   sq.Column("parent_id", sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True),
		                   sq.Column("child_id",  sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True))


		class ProjectFile(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
			__tablename__ =  'ProjectFile'
			#publishevent_id = sq.Column(sq.Integer)

			id = sq.Column(sq.Integer, primary_key=True)
			name           = sq.Column(sq.Unicode(256),
				                       doc = ('Friendly representation of the file path. '
				                              'Usually just the file name, '
				                              'or parent folder/file name'))

			#path_base  = sq.Column(sq.String(256))
			master        = sq.Column(sq.Boolean)

			link_type  = sq.Column(sq.Unicode(32))
			link_code     = sq.Column(sq.Unicode(256),
				                      info={'no_events': True},
				                      doc = ('Helper column - this uses actual entity names (at the time the'
				                             'connection is made). Should not be used in production'))
			published     = sq.Column(sq.Boolean,default=False)
			step          = sq.Column(sq.String(256))
			category      = sq.Column(sq.String(64))
			tagstr        = sq.Column(sq.String(2048))

			file_created    = sq.Column(sq.DateTime)
			file_modified   = sq.Column(sq.DateTime)
			file_exists     = sq.Column(sq.Boolean)
			file_last_seen  = sq.Column(sq.DateTime)
			file_size_bytes = sq.Column(sq.BigInteger) # long enough?
			file_size_mb    = sq.Column(sq.Float, info={'no_events': True})
			file_ext        = sq.Column(sq.String(16))
			comments      = sq.Column(sq.String(9999))

			data     = sq.Column(sq.PickleType, info={'no_events': True})
			audit    = sq.Column(sq.String(256))
			_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

			# children - Downstream PublishFile records ( ma > mb )
			# parents - Upstream PublishFile records ( mb > ma )
			children = sq.relationship('ProjectFile',
			                            secondary     = pub2pub,
			                            primaryjoin   = (id == pub2pub.c.parent_id),
			                            secondaryjoin = (id == pub2pub.c.child_id),
			                            backref       = 'parents')
			publish_event = None


		class SnapShot(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
			__tablename__ =  'SnapShot'
			#publishevent_id = sq.Column(sq.Integer)

			#id = sq.Column(sq.Integer, primary_key=True)
			name           = sq.Column(sq.Unicode(256),
				                       doc = ('Friendly representation of the file path. '
				                              'Usually just the file name, '
				                              'or parent folder/file name'))

			path_base  = sq.Column(sq.String(256))
			master        = sq.Column(sq.Boolean)

			link_type  = sq.Column(sq.Unicode(32))
			link_code     = sq.Column(sq.Unicode(256),
				                      info={'no_events': True},
				                      doc = ('Helper column - this uses actual entity names (at the time the'
				                             'connection is made). Should not be used in production'))
			step          = sq.Column(sq.String(256))
			category      = sq.Column(sq.String(64))
			tagstr        = sq.Column(sq.String(2048))

			file_created    = sq.Column(sq.DateTime)
			file_modified   = sq.Column(sq.DateTime)
			file_exists     = sq.Column(sq.Boolean)
			file_last_seen  = sq.Column(sq.DateTime)
			file_size_bytes = sq.Column(sq.BigInteger) # long enough?
			file_size_mb    = sq.Column(sq.Float, info={'no_events': True})
			file_ext        = sq.Column(sq.String(16))
			comments      = sq.Column(sq.String(9999))

			backup   = sq.Column(sq.String(256))
			data     = sq.Column(sq.PickleType, info={'no_events': True})
			audit    = sq.Column(sq.String(256))
			_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})


		# Shot>PublishEvent needs to be m2m, since one file may contain multiple shots
		# It is perhaps overkill for Sequence and Asset, but we'll use m2m there as well for consistency
		sqh.setup_many_to_many(Asset,    PublishEvent,  print_=True, second_attr='publish_events')
		sqh.setup_many_to_many(Sequence, PublishEvent,  print_=True, second_attr='publish_events')
		sqh.setup_many_to_many(Shot,     PublishEvent,  print_=True, second_attr='publish_events')

		sqh.setup_many_to_many(Asset,    ProjectFile, print_=True, second_attr='project_files')
		sqh.setup_many_to_many(Sequence, ProjectFile, print_=True, second_attr='project_files')
		sqh.setup_many_to_many(Shot,     ProjectFile, print_=True, second_attr='project_files')

		# PublishEvent > ProjectFile must be m2m, sineecv the public mb file may be published multiple times
		# Also, with the Qvisten ppeline up til now, we onoly have one workfile and will publish it several times
		sqh.setup_many_to_many(PublishEvent, ProjectFile, first_attr='files', second_attr='publish_events')
##		sqh.setup_many_to_many(ProjectFile,  SnapShot,    one_attr='source_file')
##		sqh.setup_many_to_many(PublishEvent, SnapShot,    one_attr='publish_event')


	else:
		class _File(object):
				id = sq.Column(sq.Integer, primary_key=True)
				name           = sq.Column(sq.Unicode(256),
					                       doc = ('Friendly representation of the file path. '
					                              'Usually just the file name, '
					                              'or parent folder/file name'))

				path_base  = sq.Column(sq.String(256))
				master        = sq.Column(sq.Boolean)

				link_type  = sq.Column(sq.Unicode(32))
				link_code     = sq.Column(sq.Unicode(256),
					                      info={'no_events': True},
					                      doc = ('Helper column - this uses actual entity names (at the time the'
					                             'connection is made). Should not be used in production'))
				step          = sq.Column(sq.String(256))
				category      = sq.Column(sq.String(64))
				tagstr        = sq.Column(sq.String(2048))

				file_created    = sq.Column(sq.DateTime)
				file_modified   = sq.Column(sq.DateTime)
				file_exists     = sq.Column(sq.Boolean)
				file_last_seen  = sq.Column(sq.DateTime)
				file_size_bytes = sq.Column(sq.BigInteger) # long enough?
				file_size_mb    = sq.Column(sq.Float, info={'no_events': True})
				file_ext        = sq.Column(sq.String(16))
				comments      = sq.Column(sq.String(9999))

				data     = sq.Column(sq.PickleType, info={'no_events': True})
				audit    = sq.Column(sq.String(256))
				_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

		class WorkFile(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin, _File):
			__tablename__ =  'WorkFile'


		class PublishFile(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin, _File):
			__tablename__ =  'PublishFile'


		##		# children # Downstream PublishFile records ( ma > mb )
		##		# parents # Upstream PublishFile records ( mb > ma )
		##		children = sq.relationship("PublishFile",
		##			                       secondary     = pub2pub,
		##			                       primaryjoin   = (id == pub2pub.c.parent_id),
		##			                       secondaryjoin = (id == pub2pub.c.child_id),
		##			                       backref       = "parents")

		##	def __setattr__(self, k, v):
		##		self


class Media(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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



class Versionfiles(DeclarativeBase):
	__tablename__ = 'Versionfiles'
	id = sq.Column(sq.Integer, primary_key=True)
	path_root = sq.Column(sq.String(128), default='')
	path_base = sq.Column(sq.String(256), default='')
	code      = sq.Column(sq.String(128), default='')
	created   = sq.Column(sq.DateTime)
	modified  = sq.Column(sq.DateTime)
	filetype  = sq.Column(sq.String(16), default='')
	size      = sq.Column(sq.Integer)
	size_mb   = sq.Column(sq.Float)
	last_seen = sq.Column(sq.DateTime)
	if _INCLUDE_DEPRECATED:
		seqname = _DEFERRED(sq.Column(sq.String(44)))
sqh.setup_one_to_many(Version,  Versionfiles, print_=False, backref='files')


class Retired(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'retired'
	entity_type     = sq.Column(sq.String(16), default='')
	projectname     = sq.Column(sq.String(256), default='')
	code            = sq.Column(sq.Unicode(256), default=u'')
	restored        = sq.Column(sq.Boolean, default=False)
	entity_id       = sq.Column(sq.Integer, nullable=True)
	data            = sq.Column(sq.PickleType, nullable=True)



class Activity(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'activity'
	_thumbnail  = sq.Column(sq.String(2048), default='', info={'no_events': True})
	code        = sq.Column(sq.String(2048), default='', info={'no_events': True})
	name        = sq.Column(sq.String(2048), default='', info={'no_events': True})

	projectname = sq.Column(sq.String(64),   default='', info={'no_events': True})
	project_id  = sq.Column(sq.Integer,                  info={'no_events': True})

	entity_type = sq.Column(sq.String(16),               info={'no_events': True})
	entity_code = sq.Column(sq.String(256),  default='', info={'no_events': True})
	entity_id   = sq.Column(sq.Integer,                  info={'no_events': True})

	sequence_code= sq.Column(sq.String(64),  default='')
	sequence_id  = sq.Column(sq.Integer,     nullable=True)
	shotname    = sq.Column(sq.String(64),   default='', info={'no_events': True})
	shot_id     = sq.Column(sq.Integer,                  info={'no_events': True})
	take_code   = sq.Column(sq.String(64),   default='', info={'no_events': True})
	take_id     = sq.Column(sq.Integer,                  info={'no_events': True})
	version_code= sq.Column(sq.String(256),  default='', info={'no_events': True})
	version_id  = sq.Column(sq.Integer,                  info={'no_events': True})
	event_id    = sq.Column(sq.Integer,                  info={'no_events': True})

	group       = sq.Column(sq.String(256),              info={'no_events': True})
	text        = sq.Column(sq.Unicode(6666),            info={'no_events': True})
	data        = sq.Column(sq.PickleType,               info={'no_events': True})

	if _INCLUDE_DEPRECATED:
		description = sq.Column(sq.Unicode(2048))

	@sq.orm.validates('data')
	def _validate_data(self, key, value):
		# Can't pickle <class 'qshot.lib.qpath.qpath.Path'>: it's not the same object as qshot.lib.qpath.qpath.Path)
		try:
			from qshot.lib.qpath.qpath import path2str
			return path2str(value)
		except:
			return value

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
x_Note_Asset      = sqh.setup_many_to_many(Note,      Asset,    lazy='select')
x_Note_Sequence   = sqh.setup_many_to_many(Note,      Sequence, lazy='select')
x_Note_Scene      = sqh.setup_many_to_many(Note,      Scene,    lazy='select')
x_Note_Shot       = sqh.setup_many_to_many(Note,      Shot,     lazy='select')
##x_Note_Element    = sqh.setup_many_to_many(Note,      Element,  lazy='select')
x_Note_Playlist   = sqh.setup_many_to_many(Note,      Playlist,  lazy='select')
x_Note_Version    = sqh.setup_many_to_many(Note,      Version,  lazy='select')
#x_Note_Take       = sqh.setup_many_to_many(Note,      Take,     lazy='select')
x_Note_Task       = sqh.setup_many_to_many(Note,      Task,     lazy='select')

if PUBLISH_TABLE:
	def __publish_relations():pass
	#x_Asset_Pevent    = sqh.setup_many_to_many(Asset,    PublishEvent,   second_attr='publish_events', lazy='select')
	#x_Sequence_Pevent = sqh.setup_many_to_many(Sequence, PublishEvent,   second_attr='publish_events', lazy='select')
	#x_Shot_Pevent     = sqh.setup_many_to_many(Shot,     PublishEvent,   second_attr='publish_events', lazy='select')
##	if SINGLE_FILE_TABLE:
##		x_PubEvent_Projectfile   = sqh.setup_many_to_many(PublishEvent, ProjectFile,
##		                                                  first_attr='publish_events',
##		                                                  second_attr='files',
##		                                                  lazy='select')
##	else:
##		x_Pevent_Pfile   = sqh.setup_many_to_many(PublishEvent, PublishFile, first_attr='publish_events', second_attr='published_files', lazy='select')
##		x_Asset_Pfile    = sqh.setup_many_to_many(Asset,        PublishFile,                             second_attr='published_files', lazy='select')
##		#x_Sequence_Pfile = sqh.setup_many_to_many(Sequence,     PublishFile,                             second_attr='published_files', lazy='select')
##		#x_Shot_Pfile     = sqh.setup_many_to_many(Shot,         PublishFile,                             second_attr='published_files', lazy='select')

	#sqh.setup_one_to_many(WorkFile, PublishFile,  many_attr='publish_event')
	#sqh.setup_one_to_many(PublishEvent, Snapshot)
	#sqh.setup_one_to_many(WorkFile,     Snapshot)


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
                            doc = 'Relationship between and Asset.files and Assetfile.asset'))
Assetfile.asset = sq.orm.relationship(cap('Asset'),
                                      back_populates=qshot.GALLERY,
                                      primaryjoin='Assetfile.asset_id==Asset.id',
                                      lazy=True,
                                      doc = 'Relationship between and Asset.files and Assetfile.asset')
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
    'Config':      Config,
    'Project':     Project,
    'User':        User,
    'Asset':       Asset,
    'Assetfile':   Assetfile,
##    'Element':   Element,
    'Note':        Note,
    'Reply':       Reply,
    'Recipient':   Recipient,
    'Sequence':    Sequence,
    'Scene':       Scene,
    'Shot':        Shot,
    'Audiofile':   Audiofile,
    'Playlist':    Playlist,
    'Playlistentry': Playlistentry,
    'Shotgroup':   Shotgroup,
    'Task':        Task,
##    'Tag': Tag,
    'Media':       Media,
    'Movie':       Movie,
    'Version':     Version,
    'Take':        Take,
    'ProjectFile':  ProjectFile,
    'PublishEvent': PublishEvent
}
_PROJECTABLE = [t for t in TABLES.values() if issubclass(t, _b.ProjectLink_mixin)]


# ------------------------------------------------------------------------------

def __events(): pass

def _install_events():
	for cls in (TABLES.values()):
		for k in cls.__table__._columns._data.keys():
			col = getattr(cls, k)
			if not hasattr(col, 'info') or col.info.get('no_events') is not True:
				sqlalchemy.event.listen(col, 'set', _events.set,
				                        retval=True, active_history=False, propagate=True)

_install_events()

_PROJECTABLE = [t for t in TABLES.values() if issubclass(t, _b.ProjectLink_mixin)]

"""
UPDATE Task SET retired=1 WHERE shot_id is NULL and asset_id is null and sequence_id is null and project_id IS NULL and retired=0;
UPDATE Task SET retired=1 WHERE shot_id IS NULL AND asset_id IS NULL AND sequence_id IS NULL AND retired=0 AND projectname!='solan';
SELECT * FROM Task WHERE asset_id IS NOT NULL AND link_type IS NULL OR lionk_type
UPDATE Task SET link_type='Sequence'  WHERE link_type ='' AND sequence_id IS NOT NULL
UPDATE Task SET link_type=''  WHERE link_type IS NULL


"""