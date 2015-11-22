# -*- coding: utf-8-*-
__all__ = ['AND', 'Activity', 'Asset', 'Assetfile', 'Audiofile', 'Base',
           'Config', 'Cut', 'DeclarativeBase', 'Element', 'Media', 'Movie', 'NOT',
           'Note', 'OR', 'Playlist', 'Playlistentry', 'Project', 'Recipient', 'Reply',
           'Retired', 'Scene', 'Sequence', 'Shot', 'Shotgroup', 'TABLES',
           'TASKABLE_ENTITIES', 'Tag', 'Take', 'Task', 'User', 'Version',
           'Versionfiles'] + ['commit', 'unicode_hell']
# import qshot.sql.model as xx; print [x for x in dir(xx) if any([x.startswith(c) for c in list('ABCDEFGHIHJKLMNOPQRSTUVWXYZ')])]

# ------------------------------------------------------------------------------
import os, time
import datetime
import datetime as dt
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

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

def _local_paths_hack(key, data):
	return data	 # oh man
	if os.getenv('USERDOMAIN', '').lower() == 'knut': # joju at home hack
		from qshot.config import FEATURE, COMMERCIAL
		if data[key]:
			data[key] = data[key].replace('N:/', FEATURE)
			data[key] = data[key].replace('n:/', FEATURE)
			data[key] = data[key].replace('P:/', COMMERCIAL)
			data[key] = data[key].replace('p:/', COMMERCIAL)
	return data


class Project(_b.EntityBase, DeclarativeBase):
	"""
	The Project entity is the center of the pipeline. Almost all entities except
	``User`` are children of projects.
	"""
	__tablename__ =  cap('Project')

	agency      = sq.Column(sq.Unicode(256), nullable=True)    #uc
	client      = sq.Column(sq.Unicode(256), nullable=True)    #uc
	description = sq.Column(sq.Unicode(2000), nullable=True)   #uc
	status      = sq.Column(sq.String(32), nullable=True)      #make lc
	pitch       = sq.Column(sq.Boolean, nullable=True)
	due         = sq.Column(sq.Date, nullable=True)
	name        = sq.Column(sq.Unicode(256), nullable=True)    #uc
	resolution  = sq.Column(sq.String(32), nullable=True)      #lc
	fps         = sq.Column(sq.Integer, nullable=True)
	shortname   = sq.Column(sq.String(256), nullable=True)     #lc
	start_date  = sq.Column(sq.Date, nullable=True)
	due_date    = sq.Column(sq.Date, nullable=True)
	year        = sq.Column(sq.Integer,    nullable=True)
	technique   = sq.Column(sq.String(32), nullable=True)      #make lc
	project_type= sq.Column(sq.String(32), nullable=True)      #make lc
	pitch       = sq.Column(sq.Boolean, nullable=True)

	credits       = sq.Column(sq.Unicode(2345), nullable=True)  #uc
	crew_director = sq.Column(sq.Unicode(64), nullable=True)    #uc
	crew_art_director = sq.Column(sq.Unicode(64), nullable=True)#uc
	crew_producer = sq.Column(sq.Unicode(64), nullable=True)    #uc
	crew_supervisor = sq.Column(sq.Unicode(64), nullable=True)  #uc
	crew_production_manager = sq.Column(sq.Unicode(64), nullable=True) #uc

	project_id     = sq.Column(sq.Integer)
	#timetracker_id = sq.Column(sq.Integer)#_DEFERRED(sq.Column(sq.Integer))
	#timetracker_active = sq.Column(sq.Boolean)#_DEFERRED(sq.Column(sq.Integer))

	path_root      = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_movie     = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_online    = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_offline   = sq.Column(sq.Unicode(256), default=u'') #uc - nonull

	path_archive = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_tape     = sq.Column(sq.Unicode(256), default=u'') #uc - nonull

	path_root_exists    = sq.Column(sq.Boolean, default=False)
	path_movie_exists   = sq.Column(sq.Boolean, default=False)
	path_online_exists  = sq.Column(sq.Boolean, default=False)
	path_offline_exists = sq.Column(sq.Boolean, default=False)
	_thumbnail_source_exists = sq.Column(sq.Boolean, default=False)

	online_verified=sq.Column(sq.Boolean, default=False)
	tag_str        = sq.Column(sq.Unicode(512), default=u'') #uc
	_thumbnail     = sq.Column(sq.VARCHAR(2048), doc='silly monkey fucker')

	# still in use (Overview)
	path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer

	youtube        = sq.Column(sq.String(256),  nullable=True) #lc
	vimeo          = sq.Column(sq.String(256), nullable=True)  #lc
	report         = sq.Column(sq.String(256), nullable=True)
	size           = sq.Column(sq.Integer, nullable=True)
	file_count     = sq.Column(sq.Integer, nullable=True)
	tape           = sq.Column(sq.String(32), nullable=True)   #force lc

	if _INCLUDE_DEPRECATED:
		timetracker_active = _DEFERRED(sq.Column(sq.Integer))
		timetracker_id = _DEFERRED(sq.Column(sq.Integer))


	def __repr__(self):
		return "%s(name='%s', code='%s', id=%s)" \
				   % (self.__class__.__name__, self.name, self.code, self.id)

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		_local_paths_hack('path_root', data)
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
	if _INCLUDE_DEPRECATED:
		bookmarks  = _DEFERRED(sq.Column(sq.PickleType))
		intern     = _DEFERRED(sq.Column(sq.Integer))
		poweruser  = _DEFERRED(sq.Column(sq.Integer))
		superuser  = _DEFERRED(sq.Column(sq.Integer))
		tagstr     = _DEFERRED(sq.Column(sq.String(256)))
		timetracker_id = _DEFERRED(sq.Column(sq.Integer))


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

	status      = sq.Column(sq.String(16), nullable=True,
		                    doc = ('Takes a standard list of ``status``es '
		                           '(in Progress, To Approval, etc). Not in use in gui'))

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

	if _INCLUDE_DEPRECATED:
##		_x_parents               = _DEFERRED(sq.Column(sq.Unicode(64), nullable=True))
##		_x_path_thumbnail        = _DEFERRED(sq.Column(sq.String(256), nullable=True))
##		_x_path_thumbnail_source = _DEFERRED(sq.Column(sq.String(256), nullable=True))
##		_x_sub_assets            = _DEFERRED(sq.Column(sq.String(256), nullable=True))
##		_x_path_master           = _DEFERRED(sq.Column(sq.String(256), nullable=True))
		set_reuse                = _DEFERRED(sq.Column(sq.Boolean, default=False))
##	sub_assets  = sq.Column(sq.Unicode(4000), nullable=True)
##	path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
##	int_ext     = sq.Column(sq.Unicode(16), nullable=True,
##	                        doc = "Used on sets to denote if it's an interior or exterior set")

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
	show_in_project_gallery = sq.Column(sq.Boolean, default=0)
	link_code      = sq.Column(sq.Unicode(256))
	frame          = sq.Column(sq.Integer, nullable=True)
	version        = sq.Column(sq.Unicode(256), nullable=True)
	data           = sq.Column(sq.PickleType)

	if _INCLUDE_DEPRECATED:
		path_thumbnail  = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		path_root       = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		path_base       = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		user_id         = _DEFERRED(sq.Column(sq.Integer))
		path_thumbnail_source  =_DEFERRED(sq.Column(sq.Unicode(256), nullable=True))

	def extract(self, extract_thumbnails=True):
		data = super(Assetfile, self).extract(extract_thumbnails)
		if data.get('asset'):
			data['asset'] = self.asset.extract(extract_thumbnails)
		return data

##	@sq.orm.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value.code
##		return value



##Project.files = sq.orm.relationship(cap('Assetfile'),
##                                  back_populates = 'asset',
##                                  lazy=True)
##Assetfile.asset = sq.orm.relationship(cap('Asset'),
##                                      back_populates='files',
##                                      primaryjoin='Assetfile.asset_id==Asset.id',
##                                      lazy=False)
##Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Asset.id')))

# ==============================================================================

class Config(_b.EntityBase, DeclarativeBase):
	__tablename__ =  'config'

	entity_id        = sq.Column(sq.Integer)
	projectname      = sq.Column(sq.String(256), default='')    #lc
	category         = sq.Column(sq.String(256), default='')    #uc
	key              = sq.Column(sq.String(256), default='')    #uc
	code             = sq.Column(sq.String(256), default='')    #uc
	value            = sq.Column(sq.Unicode(9999), default=u'') #uc
	code             = sq.Column(sq.String(256), default='')    #lc
	retired          = sq.Column(sq.Boolean, default=False)
	description      = sq.Column(sq.Unicode(9999), default=u'') #uc

# ==============================================================================

class Element(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Element')

	type        = sq.Column(sq.Unicode(256), nullable=True)
	filename    = sq.Column(sq.Unicode(256), nullable=True)
	projectname = sq.Column(sq.Unicode(64), nullable=True)
	status      = sq.Column(sq.String(16), nullable=True)
	tag_str     = sq.Column(sq.Unicode(512), nullable=True)
	description = sq.Column(sq.Unicode(4000), nullable=True)

	#shots = sq.orm.project.id('Shot', backref='Sequence')


# ==============================================================================

"""

ALTER TABLE `qshot3`.`sequence` ADD COLUMN `int_ext` VARCHAR(16) NULL AFTER `seconds`;
ALTER TABLE `qshot3`.`sequence` ADD COLUMN `movie_date` DATETIME NULL;
ALTER TABLE `qshot3`.`sequence` ADD COLUMN `fps` VARCHAR(6666);
ALTER TABLE `qshot3`.`sequence` ADD COLUMN `screenplay` VARCHAR(6666);


"""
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

	if _INCLUDE_DEPRECATED:
		#__path_thumbnail_source  = _DEFERRED(sq.Column(sq.String(256),  nullable=True))
		#__path_thumbnail         = _DEFERRED(sq.Column(sq.String(256),  nullable=True))
		animatic_2               = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		animatic_3               = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		fps                      = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		movie_date               = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		old_code                 = _DEFERRED(sq.Column(sq.String(256),  nullable=True))

	@sq.orm.validates('audio', 'path_root')
	def _validate_sequence(self, key, value):
		return value.replace('\\','/').replace('"','')

##	animatic_2     = sq.Column(sq.VARCHAR(256))
##	animatic_3     = sq.Column(sq.VARCHAR(256))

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
	cut_order    = sq.Column(sq.Integer, nullable=True)
	cut_out      = sq.Column(sq.Integer, default=0)
	edit_in      = sq.Column(sq.Integer, default=0)
	edit_out     = sq.Column(sq.Integer, default=0)
	fps          = sq.Column(sq.Integer, nullable=True)
	rotate       = sq.Column(sq.Integer)
	audio        = sq.Column(sq.String(256), nullable=True)
	audio_offset = sq.Column(sq.Integer, nullable=True)
	path_root  = sq.Column(sq.Unicode(256), nullable=True) # only in use on knerten, but expected by shot_menu.setup_path_actions
	_thumbnail = sq.Column(sq.VARCHAR(1500))

	sm_passes          = sq.Column(sq.Unicode(800),  default=u'', info={'name': 'Layers to shoot'})
	sm_notes           = sq.Column(sq.Unicode(1000), default=u'')
	sm_anim            = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Animation notes'})
	sm_set             = sq.Column(sq.Unicode(512),  default=u'', info={'name': 'Set notes'})
	sm_prop_anim       = sq.Column(sq.Unicode(256),  default=u'')
	sm_prop_special    = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet          = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet_count    = sq.Column(sq.Integer,       default=0)
	sm_rig             = sq.Column(sq.Unicode(1600), default=u'', info={'name': 'Rig notes'})
	sm_camera          = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Camera notes'})
	sm_moco            = sq.Column(sq.Unicode(512),  default=u'', info={'name': 'Moco'})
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

	if _INCLUDE_DEPRECATED:
		#_x_path_thumbnail_source = _DEFERRED(sq.Column(sq.String(256),  nullable=True))
		#_x_path_thumbnail  = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		#_path_thumbnail   = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		_metadata         = _DEFERRED(sq.Column(sq.VARCHAR(256), nullable=True, info={'no_events': True}))
		aspect_ratio      = _DEFERRED(sq.Column(sq.Float, nullable=True))
		comments          = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		data              = _DEFERRED(sq.Column(sq.String(1), nullable=True))
		fitte             = _DEFERRED(sq.Column(sq.PickleType, nullable=True))
		ignore            = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		int_ext           = _DEFERRED(sq.Column(sq.String(64), nullable=True))
		lut               = _DEFERRED(sq.Column(sq.String(16), default=''))
		movie_date        = _DEFERRED(sq.Column(sq.Date, nullable=True))
		movie_duration    = _DEFERRED(sq.Column(sq.String(16), default=''))
		movie_path        = _DEFERRED(sq.Column(sq.String(16), default=''))
		old_name          = _DEFERRED(sq.Column(sq.String(32), nullable=True))
		priority          = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		published         = _DEFERRED(sq.Column(sq.String(128), nullable=True))
		movie_date        = _DEFERRED(sq.Column(sq.Date, nullable=True))
		sched_start       = _DEFERRED(sq.Column(sq.DateTime))
		sched_end         = _DEFERRED(sq.Column(sq.DateTime))
		shoot_approved    = _DEFERRED(sq.Column(sq.DateTime))
		screenplay        = _DEFERRED(sq.Column(sq.String(325), nullable=True))
		shotgroup_name    = _DEFERRED(sq.Column(sq.String(325), nullable=True))
		sm_anim2          = _DEFERRED(sq.Column(sq.Boolean, nullable=True))
		sm_anm_cuts       = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		sm_anm_source	  = _DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		sm_breakdown_status=_DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		sm_crop           = _DEFERRED(sq.Column(sq.String(16), default=''))
		sm_cheese         = _DEFERRED(sq.Column(sq.String(256), default=''))
		sm_exposures      = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		sm_schedule       = _DEFERRED(sq.Column(sq.Unicode(32), nullable=True))
		sm_special_props  = _DEFERRED(sq.Column(sq.Unicode(1), nullable=True))
		splitscreen       = _DEFERRED(sq.Column(sq.Unicode(64), nullable=True))
		sm_match          = _DEFERRED(sq.Column(sq.Unicode(64), nullable=True))
		sm_take_count     = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		vfx_denoise       = _DEFERRED(sq.Column(sq.Integer, nullable=True))
		#sm_unit          = _DEFERRED(sq.Column(sq.Unicode(1111), nullable=True))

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


##	@sq.orm.validates('project')
##	def _validate_sequence(self, key, value):
##		self.seqname = value and value.code or None
##		return value


##	@sq.orm.validates('shortname')
##	def _validate_shortname(self, key, value):
##		tm = time.time()
##		s2_names = [x[0] for x in
##		            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2', Shot.retired=0).all()]
##		s3_names = [x[0] for x in
##		            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2_animatic35', Shot.retired=0).all()]
##		names = s2_names + s3_names
##		print 'validate', round(time.time()-tm, 3)
##		if value in names:
##			print 'no no no'
##			return None
##		return value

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
		if self.cut_duration not in (None, '') and self.project:
			fps = self.project.fps
			import qshot.lib.helpers as h
			return h.sec2str(float(self.cut_duration) / 24, shortname=True, decimals=1)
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


##	def update_name(self):
##		shotcodes = [s.code for s in self.shots]
##		if not name:
##			name = shotcodes[0]
##			if len(shotcodes) > 1:
##				name += ' + %i more' % (len(shotcodes)-1)
##		self.name = name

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

		task_entities = [t.entity for t in all_tasks]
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
		if n.shots:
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

##	@property
##	def overrides(self):
##		return self._overrides and self._overrides.split(',') or []
##
##	@overrides.setter
##	def overrides(self, value):
##		self._name = value.title()
##		name = synonym('_name', descriptor=name)
##
##	overrides = sq.orm.synonym('_overrides', descriptor=overrides)


##	@sq.orm.validates('main')
##	def _validate_main(self, key, value):
##		import qshot.scratch
##		reload(qshot.scratch)
##		qshot.scratch.set_main_take(self)

"""
SELECT id, projectname, CODE, local_shoot, machine, moved FROM Take WHERE local_shoot IS NULL

UPDATE Take SET local_shoot=0 WHERE local_shoot IS NULL;
UPDATE Take SET moved=0 WHERE moved IS NULL;
UPDATE Take SET machine='' WHERE machine IS NULL;
"""

##	@sq.orm.validates('animator', 'lighting_camera')
##	def _validate_anm_dop(self, key, value):
##		shot = self.shots[0]
##		tasks = [t for t in self.shots[0].tasks


##	#@property
##	def xml(self, path_root=''):
##		return os.path.dirname(self.path(path_root)) + '/take.xml'
##
##	def path(self, path_root=''):
##		if not path_root:
##			path_root = self.project.path_root
##		return path_root + '/' + self.path_base
##
##
##	__metashit = {
##	    'extract': {
##	        #'properties': ['xml'],
##	        'functions': ['path']
##	    }
##	}
##
##	def extract(self, extract_thumbnails=True):
##		data = super(Take, self).extract(extract_thumbnails)
####		for k in self.__metashit['extract']['properties']:
####			data[k] = getattr(self, k)
##		for k in self.__metashit['extract']['functions']:
##			data[k] = getattr(self, k)()

##	@property
##	def thumbnail(self):
##		import datetime
##		from qshot import Path
##		if self._thumbnail:
##			return eval(self._thumbnail)
##		return {}


##class Takeframe(_b.EntityBase, DeclarativeBase):
##	__tablename__ =  cap('Takeframe')
##
##	code      = sq.Column(sq.String(64))
##	path_base = sq.Column(sq.String(256))
##	s = sq.Column(sq.String(256))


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


##	# TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
##	@sq.orm.validates('asset','asset_id')
##	def _validate_asset(self, key, value):
##		self.link_type = ('','Asset')[value not in (None,'')]
##		return value
##
##	@sq.orm.validates('shot','shot_id')
##	def _validate_shot(self, key, value):
##		self.link_type = ('','Shot')[value not in (None,'')]
##		return value
##
##	@sq.orm.validates('sequence','sequence_id')
##	def _validate_sequence(self, key, value):
##		if not value and self.link_type=='Sequence':
##			self.link_type = ''
##		elif value:
##			self.link_type = 'Sequence'
##		return value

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

##	@sq.orm.validates('start_date', 'due_date')
##	def _validate_date(self, key, value):
##		if isinstance(value, dt.date) and not isinstance(value, dt.datetime):
##			return dt.datetime.combine(value, dt.datetime.min.time())
##		return value

##	@sq.orm.validates('start_date','due_date')
##	def _validate_dates_SOLAN_HACK(self, key, value):
##		if self.projectname=='solan2':
##			if key=='due_date' and not self.start_date:
##				self.start_date = value
##			elif key=='start_date' and not self.due_date:
##				self.due_date = value
##		if value is None:
##			return ''
##		return value

	@property
	def entity(self):
		for k in [x.__tablename__ for x in TASKABLE_ENTITIES]:
			if getattr(self, k.lower()+'_id'):
				return getattr(self, k.lower())



##class Taskfile(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
##
##	step       = sq.Column(sq.String(32), info={'no_events': True})
##	status     = sq.Column(sq.String(32))
##	link_type  = sq.Column(sq.String(32), info={'no_events': True})
##	file_date  = sq.Column(sq.DateTime)
##	file_exists= sq.Column(sq.Boolean)
##	path_root  = sq.Column(sq.String(64))
##	path_base  = sq.Column(sq.String(256))
##	size_bytes = sq.Column(sq.BigInteger) # long enough for ya?
##	_info      = sq.Column(sq.Unicode(9999), info={'no_events': True})
##	info_date  = sq.Column(sq.DateTime, info={'no_events': True})
##	_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
##
##	width      = sq.Column(sq.Integer)
##	height     = sq.Column(sq.Integer)
##
##	path_root  = sq.Column(sq.String(64))
##	path_base  = sq.Column(sq.String(256))
##
##	asset      = sq.relationship("Asset", backref=sq.backref("taskfiles", uselist=True))
##	asset_id   = sq.Column(sq.Integer, sq.ForeignKey('Asset.id'))
##	sequence   = sq.relationship("Sequence", backref=sq.backref("taskfiles", uselist=True))
##	sequence_id= sq.Column(sq.Integer, sq.ForeignKey('Sequence.id'))
##	scene      = sq.relationship("Sequence", backref=sq.backref("taskfiles", uselist=True))
##	sequence   = sq.Column(sq.Integer, sq.ForeignKey('Sequence.id'))
##	shot       = sq.relationship("Shot", backref=sq.backref("taskfiles", uselist=True))
##	shot_id    = sq.Column(sq.Integer, sq.ForeignKey('Version.id'))
##
##	version    = sq.relationship("Version",
##	                             backref=sq.backref("taskfiles", uselist=True))
##	shot_id   = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))


"""
from qshot.sql.model import Shot, Task, sqh, func
from sqlalchemy.orm import aliased
a_task = aliased(Task)
shots = Shot.query(Task.step, Task.status,
                   func.count(Task.step),
                   func.count(Task.status),
                   func.sum(Shot.cut_duration))\
    .join(Task, Shot.tasks)\
    .filter(Shot.projectname=='knutsen')\
    .group_by(Task.step, Task.status)
sqh.print_query(shots)
query_result = shots.all()
result = [dict(zip(['step','status','count_step','count_status','frames'], x)) \
          for x in query_result]

for row in result:
	print row
result
"""
##class TaskStatistics(_b.Base):
##
##	link_type   = sq.Column(sq.String(32))
##	step        = sq.Column(sq.String(32), nullable=False)
##	status      = sq.Column(sq.String(10), nullable=False) # need to count empty, so not nul
##	date        = sq.Column(sq.DateTime, nullable=True)
##	week_day    = sq.Column(sq.Integer, nullable=True)
##	count_step  = sq.Column(sq.Integer)
##	count_status= sq.Column(sq.Integer)
##	change_week = sq.Column(sq.Integer)
##	change_month = sq.Column(sq.Integer)
##	frames      = sq.Column(sq.Integer)
##	snapshot    = sq.Column(sq.String(32))
##
##	@sq.orm.validates('link_type','step','status','date')
##	def _validate_asset(self, key, value):
##		link_type = key=='link_type' and value or self.link_type
##		step      = key=='step'      and value or self.step
##		status    = key=='status'    and value or self.status
##		date      = key=='date'      and value or self.date
##		self.code = '%s/%s/%s/%s' (link_type,step,status,date)
##		return value


# ==============================================================================


class Tag(_b.Base, DeclarativeBase):
	__tablename__ =  cap('Tag')
	code = sq.Column(sq.Unicode(256), nullable=True)


# ==============================================================================

# @2.4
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
	"""
	CREATE TABLE `Versionfiles` (
	    id INTEGER NOT NULL AUTO_INCREMENT,
		path_root VARCHAR(128),
		path_base VARCHAR(256),
		code VARCHAR(128),
		created DATETIME,
		modified DATETIME,
		filetype VARCHAR(16),
		size INTEGER,
		size_mb FLOAT,
		last_seen DATETIME,
		version_id INTEGER,
		PRIMARY KEY (id)
	)
	"""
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

	@sq.orm.validates('data')
	def _validate_data(self, key, value):
		# Can't pickle <class 'qshot.lib.qpath.qpath.Path'>: it's not the same object as qshot.lib.qpath.qpath.Path)
		try:
			from qshot.lib.qpath.qpath import path2str
			return path2str(value)
		except:
			return value
##	if _INCLUDE_DEPRECATED:
##		description = sq.Column(sq.Unicode(2048))

class Cut:
	"""Just trying this out"""
	shot_id =  0
	shotname = ''

	start =  0
	end =  0
	cut_in =  0
	cut_out =  0

	length =  0
	head = 0
	tail = 0

	seqStart =  0
	seqEnd =  0
	reelStart =  0
	reelEnd =  0

	seq_in =  0
	seq_out =  0
	reel_in =  0
	reel_out =  0

	movie_in =  0
	movie_out =  0

	overlap = True
	face_in = 0
	fade_out = 0
	fps = 24
	edl = 'eijdsjkdjs'
	master = True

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

x_Shot_Asset     = sqh.setup_many_to_many(Shot,     Asset,    lazy='select')
x_Sequence_Asset = sqh.setup_many_to_many(Sequence, Asset,    lazy='select')
x_Scene_Asset    = sqh.setup_many_to_many(Scene,    Asset,    lazy='select')
x_Asset_Element  = sqh.setup_many_to_many(Asset,    Element,  lazy='select') # todo: not lazy on Element side
x_Sequence_Element=sqh.setup_many_to_many(Sequence, Element,  lazy='select') # todo: not lazy on Element side
x_Scene_Element  = sqh.setup_many_to_many(Scene,    Element,  lazy='select') # todo: not lazy on Element side
x_Shot_Element   = sqh.setup_many_to_many(Shot,     Element,  lazy='select') # todo: not lazy on Element side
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
x_Note_Element    = sqh.setup_many_to_many(Note,      Element,  lazy='select')
x_Note_Playlist   = sqh.setup_many_to_many(Note,      Playlist,  lazy='select')
x_Note_Version    = sqh.setup_many_to_many(Note,      Version,  lazy='select')
#x_Note_Take       = sqh.setup_many_to_many(Note,      Take,     lazy='select')
x_Note_Task       = sqh.setup_many_to_many(Note,      Task,     lazy='select')


x_Tag_Project    = sqh.setup_many_to_many(Tag,      Project,  lazy='select')
x_Tag_User       = sqh.setup_many_to_many(Tag,      User,     lazy='select')
x_Tag_Asset      = sqh.setup_many_to_many(Tag,      Asset,    lazy='select')
x_Tag_Assetfile  = sqh.setup_many_to_many(Tag,      Assetfile,lazy='select')
x_Tag_Sequence   = sqh.setup_many_to_many(Tag,      Sequence, lazy='select')
x_Tag_Scene      = sqh.setup_many_to_many(Tag,      Scene,    lazy='select')
x_Tag_Shot       = sqh.setup_many_to_many(Tag,      Shot,     lazy='select')
#x_Tag_Take       = sqh.setup_many_to_many(Tag,      Take,     lazy='select')
x_Tag_Task       = sqh.setup_many_to_many(Tag,      Task,     lazy='select')

##x_Sequence_Playlist  = sqh.setup_many_to_many(Playlist, Sequence, lazy_first='subquery', lazy_second='select')
##x_Version_Playlist   = sqh.setup_many_to_many(Playlist, Version,  lazy_first='subquery', lazy_second='select')
##x_Take_Playlist      = sqh.setup_many_to_many(Playlist, Take,     lazy_first='subquery', lazy_second='select')

# ..............................................................................

# Gallery > Asset
Asset.files = sq.orm.relationship(cap('Assetfile'),
                                  back_populates = 'asset',
                                  lazy=True,
                                  doc = 'Relationship between and Asset.files and Assetfile.asset')
Assetfile.asset = sq.orm.relationship(cap('Asset'),
                                      back_populates='files',
                                      primaryjoin='Assetfile.asset_id==Asset.id',
                                      lazy=True,
                                      doc = 'Relationship between and Asset.files and Assetfile.asset')
Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Asset.id')))



# Gallery > Sequence
Sequence.files = sq.orm.relationship(cap('Assetfile'),
                                     back_populates = 'sequence',
                                     lazy=True)
Assetfile.sequence = sq.orm.relationship(cap('Sequence'),
                                         back_populates='files',
                                         primaryjoin='Assetfile.sequence_id==Sequence.id',
                                         lazy=True)
Assetfile.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Sequence.id')))


# Gallery > Shot
Shot.files = sq.orm.relationship(cap('Assetfile'),
                                 back_populates = 'shot',
                                 lazy=True)
Assetfile.shot = sq.orm.relationship(cap('Shot'),
                                     back_populates='files',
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

"""setattr(Task, name,       sq.orm.relationship(Name,
	                                              back_populates='tasks',
	                                              lazy=lazy,
	                                              primaryjoin='Task.{name}_id=={Name}.id'.format(**locals())))



"""


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


TABLES = {
    'Config': Config,
    'Project': Project,
    'User': User,
    'Asset': Asset,
    'Assetfile': Assetfile,
    'Element': Element,
    'Note': Note,
    'Reply': Reply,
    'Recipient': Recipient,
    'Sequence': Sequence,
    'Scene': Scene,
    'Shot': Shot,
    'Audiofile': Audiofile,
    'Playlist': Playlist,
    'Playlistentry': Playlistentry,
    'Shotgroup': Shotgroup,
    'Task': Task,
    'Tag': Tag,
    'Media': Media,
    'Movie': Movie,
    'Version': Version,
    'Take': Take
}
##TABLES = {}
##for k, v in globals().items():
##	if isinstance(v, _b.EntityBase):
##		#and k not in ('_b.Base', '_b.EntityBase', 'DeclarativeBase',
##	    #                                       '_b.ProjectLink_mixin, _b.SequenceLink_mixin'):
##		TABLES[k] = v
_PROJECTABLE = [t for t in TABLES.values() if issubclass(t, _b.ProjectLink_mixin)]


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


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------



def unicode_hell():
	X = Project

	entities = X.query()
	x = X(u'Ã¦Ã¸Ã¥Ã†Ã˜Ã…Ã¼', name=u'Ã¦Ã¸Ã¥Ã†Ã˜Ã…Ã¼')
	x.session.add(x)
	x.session.commit()

	uuuu = X.find_columns([X.id, X.name, X.code], None, X.id)[-1]

	import time
	tm = time.time()
	entities = X.query().all()
	entities = dict((x['id'], x.extract()) for x in entities)
	print 'entities full query', round(time.time()-tm, 5)

globals().pop('k',None)
globals().pop('v',None)
globals().pop('t',None)
globals().pop('cap',None)

if __name__=='__main__':
	pr = Project('aaa')
	s = Shot('s1', project=pr)
	a = Asset('a1', project=pr)
	s.assets = [a]
	s.commit()
	s


"""
DEPRECATE COLUMNS

Activity.projectname, project_id
Asset.set_reuse

Movie.date
Movie.exists

Projecdt.timetracker_id, timetracker_active

UPDATE Task SET retired=1 WHERE shot_id is NULL and asset_id is null and sequence_id is null and project_id IS NULL and retired=0;
UPDATE Task SET retired=1 WHERE shot_id IS NULL AND asset_id IS NULL AND sequence_id IS NULL AND retired=0 AND projectname!='solan';
SELECT * FROM Task WHERE asset_id IS NOT NULL AND link_type IS NULL OR lionk_type
UPDATE Task SET link_type='Sequence'  WHERE link_type ='' AND sequence_id IS NOT NULL
UPDATE Task SET link_type=''  WHERE link_type IS NULL


"""