# -*- coding: utf-8-*-

import os, time
import datetime
# ------------------------------------------------------------------------------
# set sys.path
import imp,sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot
# Make sure that *our* version of SqlALchemy is imported
if 'sqlalchemy' not in sys.path[0]:
	sys.path.insert(0, qshot.ROOT_EXTERNAL + '/sqlalchemy')
# ------------------------------------------------------------------------------

import datetime as dt
from qshot.lib.helpers import str_safe as _str_safe
import qshot.lib.qpath as _qpath

import sqlalchemy
from qshot.sql import capitalize as cap
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql._sqlalchemy_imports import not_, or_, and_, or_
func = sq.expression.func

import qshot.sql.config as _config
import qshot.sql.base as _b
# need to import Base for backw compatibility
from qshot.sql.base import DeclarativeBase, Base
import qshot.sql.events as _events
import qshot.sql.helpers as sqh

from qshot.entities.version.model import Version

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

	agency      = models.CharField(max_length=256, default=None)    #uc
	client      = models.CharField(max_length=256, default=None)    #uc
	description = models.CharField(max_length=2000, default=None)   #uc
	status      = models.CharField(max_length=32, default=None)      #make lc
	pitch       = models.BooleanField(default=None)
	due         = model.DateField(default=None)
	name        = models.CharField(max_length=256, default=None)    #uc
	resolution  = models.CharField(max_length=32, default=None)      #lc
	fps         = model.IntegerField(default=None)
	shortname   = models.CharField(max_length=256, default=None)     #lc
	start_date  = model.DateField(default=None)
	due_date    = model.DateField(default=None)
	year        = model.IntegerField(   nullable=True)
	technique   = models.CharField(max_length=32, default=None)      #make lc
	project_type= models.CharField(max_length=32, default=None)      #make lc
	pitch       = models.BooleanField(default=None)

	credits       = models.CharField(max_length=2345, default=None)  #uc
	crew_director = models.CharField(max_length=64, default=None)    #uc
	crew_art_director = models.CharField(max_length=64, default=None)#uc
	crew_producer = models.CharField(max_length=64, default=None)    #uc
	crew_supervisor = models.CharField(max_length=64, default=None)  #uc
	crew_production_manager = models.CharField(max_length=64, default=None) #uc

	project_id     = model.IntegerField(default=None)
	#timetracker_id = model.IntegerField(default=None)#sq.deferred(model.IntegerField(default=None))
	#timetracker_active = models.BooleanField( )#sq.deferred(model.IntegerField(default=None))

	path_root      = models.CharField(max_length=256, default=None) #uc
	path_movie     = models.CharField(max_length=256, default=None) #uc
	path_online    = models.CharField(max_length=256, default=None) #uc
	path_offline   = models.CharField(max_length=256, default=None) #uc

	path_root_exists    = models.BooleanField(default=None)
	path_movie_exists   = models.BooleanField(default=None)
	path_online_exists  = models.BooleanField(default=None)
	path_offline_exists = models.BooleanField(default=None)
	_thumbnail_source_exists = models.BooleanField(default=None)

	online_verified=models.BooleanField(default=None)
	tag_str        = models.CharField(max_length=512, default=None) #uc
	_thumbnail     = sq.Column(sq.VARCHAR(2048), doc='silly monkey fucker')

	# still in use (Overview)
	path_thumbnail = models.CharField(max_length=256),  nullable=True)
	path_thumbnail_source = models.CharField(max_length=256, default=None) # defer

	youtube        = models.CharField(max_length=256),  nullable=True) #lc
	vimeo          = models.CharField(max_length=256, default=None)  #lc
	report         = models.CharField(max_length=256, default=None)
	size           = model.IntegerField(default=None)
	file_count     = model.IntegerField(default=None)
	tape           = models.CharField(max_length=32, default=None)   #force lc

	def __repr__(self):
		return "%s(name='%s', code='%s', id=%s)" \
				   % (self.__class__.__name__, self.name, self.code, self.id)

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		_local_paths_hack('path_root', data)
		return data

# ==============================================================================

class User(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('User')

	#_lazy_load = ['tasks']

	created_by_str = models.CharField(max_length=64, default=None)
	updated_by_str = models.CharField(max_length=64, default=None)

	firstname     = models.CharField(max_length=64, default=None)
	lastname      = models.CharField(max_length=64, default=None)
	shortname     = models.CharField(max_length=64, default=None)
	login         = sq.deferred(models.CharField(max_length=256, default=None))
	name          = models.CharField(max_length=77, default=None)
	active        = models.BooleanField(default=1)
	email         = models.CharField(max_length=64, default=None)
	email_private = models.CharField(max_length=64, default=None)
	shotgun_status= sq.deferred(models.CharField(max_length=16, default=None))
	retired       = models.BooleanField(default=0)
	info          = models.CharField(max_length=256, default=None)
	location      = models.CharField(max_length=64, default=None)
	phone         = models.CharField(max_length=16, default=None)
	long_gone     = models.BooleanField(default=0)
	#timetracker_id = sq.deferred(model.IntegerField(default=None))
	#path_thumbnail = models.CharField(max_length=256),  nullable=True)
	#path_thumbnail_source = models.CharField(max_length=256, default=None) # defer
	_read_notes     = models.CharField(max_length=777, default=None)
	_thumbnail     = sq.Column(sq.VARCHAR(2048))
	#bookmarks      = sq.deferred(sq.Column(sq.PickleType))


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
rather than assets. We do not have any definition or tracking of sub asset
components, such as individdual Maya files and textures.

All new assets must be initialized with a :class:`~qshot.sql.model.Project`
link and a name (code). The name should preferably not have any spaces and
none-standard characters, but this is not an absolute requirement.

Assets can own tasks and gallery items, and can be linked to sequences, shots and scenes.

The `type` property is used to distinguish between different asset types -
such as *char, prop,set, vehicle* and *setdress*.
"""

	__tablename__ =  cap('Asset')

	#shots2 = association_proxy('shot_links', 'shot')

	shortname   = models.CharField(max_length=16, default=None)
	type        = models.CharField(max_length=256), nullable=True,
		                    doc=('Distinguish between diferent asset categories, '
		                         'such as *char, prop, set, vehicle* and *setdress*'))
	subtype     = models.CharField(max_length=2000), nullable=True,
		                    doc=('This will  probably be deprecated in favour of using *tags*.'))

	tagstr      = models.CharField(max_length=2000, default=None)

	projectname = models.CharField(max_length=64), nullable=True,
		                    doc = 'Same as project.code')
	technique   = models.CharField(max_length=32), nullable=True,
		                    doc='3d, 3d rig, stop motion, etc')

	status      = models.CharField(max_length=16), nullable=True,
		                    doc = ('Takes a standard list of ``status``es '
		                           '(in Progress, To Approval, etc). Not in use in gui'))
	#tag_str     = models.CharField(max_length=512, default=None)
##	int_ext     = models.CharField(max_length=16), nullable=True,
##	                        doc = "Used on sets to denote if it's an interior or exterior set")
	description = models.CharField(max_length=4000, default=None)
	#parents     = models.CharField(max_length=64, default=None)
	#sub_assets  = models.CharField(max_length=4000, default=None)

	#path_thumbnail = models.CharField(max_length=256),  nullable=True)
	#path_thumbnail_source = models.CharField(max_length=256, default=None) # defer
	path_root      = models.CharField(max_length=256), nullable=True,
		                       doc = 'The path to the main asset folder') # defer
	path_ref       = models.CharField(max_length=256), nullable=True,
		                       doc =('The path to the main Maya scene that is '
		                             'referenced into animation scenes')) # defer
	url            = models.CharField(max_length=256), nullable=True,
		                       doc=('Link to web page.')) # defer
	_thumbnail     = sq.Column(sq.VARCHAR(2048))
	_path_meta     = sq.Column(sq.VARCHAR(2048), doc='Decrepating')
##	set_reuse      = sq.Column(sq.VARCHAR(512))

	def ppaths(self):
		from qshot import Path
		class AssetPath(object):
			def __init__(self, asset):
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
		return AssetPath(self)

	def extract(self, extract_thumbnails=True):
		data = super(Asset, self).extract(extract_thumbnails)
		data['ppaths'] = self.ppaths()
		if data['projectname']=='knutsen':
			# gonna remove path_root, path_ref
			data['path_root'] = data['ppaths'].root
			data['path_ref'] = data['ppaths'].ref
		data['path_meta'] = data['ppaths']._meta
		_local_paths_hack('path_root', data)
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
	name           = models.CharField(max_length=256, default=None)
	type           = models.CharField(max_length=256, default=None)
	step           = models.CharField(max_length=16, default=None)
	status         = models.CharField(max_length=16, default=None)
	link_type      = models.CharField(max_length=32, default=None)
	format         = models.CharField(max_length=8, default=None)
	path           = models.CharField(max_length=256, default=None)
	path_origin    = models.CharField(max_length=256, default=None)
	file_created   = models.DateField( Time, default=None)
	file_modified  = models.DateField( Time, default=None)
	file_size      = model.IntegerField(default=None)
	file_size_pretty = models.CharField(max_length=256, default=None)
	comment        = sq.Column(sq.VARCHAR(6666))
	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	show_in_project_gallery = models.BooleanField(nullable=False, default=0)
	link_code      = models.CharField(max_length=256))
	frame          = model.IntegerField(default=None)
	version        = models.CharField(max_length=256, default=None)
	data           = sq.Column(sq.PickleType)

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
##Assetfile.asset_id = model.IntegerField(sq.ForeignKey(cap('Asset.id')))

# ==============================================================================


class Element(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Element')

	type        = models.CharField(max_length=256, default=None)
	filename   = models.CharField(max_length=256, default=None)
	projectname = models.CharField(max_length=64, default=None)
	status      = models.CharField(max_length=16, default=None)
	tag_str     = models.CharField(max_length=512, default=None)
	description = models.CharField(max_length=4000, default=None)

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

	title       = models.CharField(max_length=256, default=None)
	description = models.CharField(max_length=4000, default=None)
	projectname = models.CharField(max_length=64, default=None)
	status      = models.CharField(max_length=16, default=None)
	old_name    = models.CharField(max_length=32, default=None)

	location    = models.CharField(max_length=64, default=None)
	int_ext     = models.CharField(max_length=12, default=None)
	char_names  = models.CharField(max_length=888, default=None)
	screenplay  = models.CharField(max_length=6666, default=None)

	time_of_day = models.CharField(max_length=256, default=None)
	shot_count  = model.IntegerField(default=None)
	cut_duration = model.IntegerField(default=None)
	seconds     = model.IntegerField(default=None)
	movie_date  = model.IntegerField(default=None)

	#path_thumbnail = models.CharField(max_length=256),  nullable=True)
	#path_thumbnail_source = models.CharField(max_length=256, default=None) # defer
	path_root      = models.CharField(max_length=256, default=None) # defer
	_thumbnail     = sq.Column(sq.VARCHAR(2048))

##	animatic_2     = sq.Column(sq.VARCHAR(256))
##	animatic_3     = sq.Column(sq.VARCHAR(256))

# ==============================================================================


class Scene(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Scene')

	description = models.CharField(max_length=2000, default=None)
	projectname = models.CharField(max_length=64, default=None)
	seqname = models.CharField(max_length=64, default=None)
	path_root  = models.CharField(max_length=64))
	path_base = models.CharField(max_length=256))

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
Scene.sequence_id = model.IntegerField(sq.ForeignKey(cap('Sequence.id')))


# ==============================================================================



class Shot(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Shot')

	projectname = models.CharField(max_length=64), nullable=True, info={'abcde':1234})
	seqname     = models.CharField(max_length=64, default=None)
	scenename   = models.CharField(max_length=256, default=None)
	shortname   = models.CharField(max_length=16, default=None)
	old_name    = models.CharField(max_length=32, default=None)
	_color      = models.CharField(max_length=16, default=None)

	title       = models.CharField(max_length=256, default=None)
	description = models.CharField(max_length=2000, default=None)
	tagstr      = models.CharField(max_length=2000, default=None)
	#status      = models.CharField(max_length=64, default=None)
	#priority    = model.IntegerField(default=None)

	# solan
	time_of_day  = models.CharField(max_length=64), default='')
	location     = models.CharField(max_length=64), default='')
	int_ext      = models.CharField(max_length=64, default=None)
	#screenplay  = models.CharField(max_length=6666, default=None)
	#movie_date  = model.DateField(default=None)
	has_dialogue = models.BooleanField(default=None)

	cut_duration = model.IntegerField(default=None)
	cut_in       = model.IntegerField(default=None)
	cut_order    = model.IntegerField(default=None)
	cut_out      = model.IntegerField(default=None)
	edit_in      = model.IntegerField(default=None)
	edit_out     = model.IntegerField(default=None)
	fps          = model.IntegerField(default=None)


	aspect_ratio = sq.deferred(sq.Column(sq.Float, default=None)
	rotate       = model.IntegerField(default=None)
	#scale        = sq.Column(sq.Float, default=None)
	#published    = models.CharField(max_length=128, default=None)
	audio        = models.CharField(max_length=128, default=None)
	audio_offset = model.IntegerField(default=None)

	#path_thumbnail = models.CharField(max_length=256),  nullable=True)
	#path_thumbnail_source = models.CharField(max_length=256, default=None) # defer
	#rv_strings = sq.Column(sq.PickleType)
	path_root  = models.CharField(max_length=256, default=None) # defer
	_thumbnail = sq.Column(sq.VARCHAR(2048))

##	sm_unit           = models.CharField(max_length=1111, default=None)
##	sm_shoot_date     = models.CharField(max_length=1111, default=None)
	sm_crop           = models.CharField(max_length=16), default='')
	lut               = models.CharField(max_length=16), default='')
	sm_anim2          = models.BooleanField(default=None)
	sm_exposures      = model.IntegerField(default=None)
	sm_take_count     = model.IntegerField(default=None)

	sm_passes         = models.CharField(max_length=1111, default=None)
	sm_notes          = models.CharField(max_length=1111, default=None)
	sm_anim           = models.CharField(max_length=1111, default=None)
	sm_set            = models.CharField(max_length=256),  nullable=True)
	sm_prop_anim      = models.CharField(max_length=256),  default=u'')
	sm_prop_special   = models.CharField(max_length=256, default=None)
	sm_puppet         = models.CharField(max_length=256),  default=u'')
	sm_puppet_count   = model.IntegerField(      default=0)
	sm_rig            = models.CharField(max_length=1111, default=None)
	sm_camera         = models.CharField(max_length=256),  nullable=True)
	sm_moco           = models.CharField(max_length=1111, default=None)
	sm_vfx            = models.CharField(max_length=1111, default=None)
	#sm_cheese         = models.CharField(max_length=256),  nullable=True)
	sm_mattepaint     = models.CharField(max_length=256),  nullable=True)
	vfx_chromakey     = models.BooleanField(default=None)
	vfx_mattepainting = models.BooleanField(default=None)
	vfx_setextension  = models.BooleanField(default=None)
	vfx_rigremoval    = models.BooleanField(default=None)
	vfx_cg            = models.BooleanField(default=None)
	vfx_tracking      = models.BooleanField(default=None)
	vfx_roto          = models.BooleanField(default=None)
	vfx_prep          = models.BooleanField(default=None)
	vfx_comp          = models.BooleanField(default=None)
	vfx_deflicker     = models.BooleanField(default=None)
	vfx_5k            = models.BooleanField(default=None)

	sm_match          = models.CharField(max_length=256, default=None)
	sm_anm_cuts       = models.CharField(max_length=256, default=None)
	sm_anm_source	  = models.CharField(max_length=256, default=None)
	sm_breakdown_status = models.CharField(max_length=256, default=None)

	sched_unit        = model.IntegerField(default=None)
	sched_date        = model.IntegerField(default=None)
	#sched_start       = models.DateField( Time)
	#sched_end         = models.DateField( Time)
	sched_anim        = models.CharField(max_length=32), default='')
	sched_dop         = models.CharField(max_length=32), default='')

	shoot_started      = models.DateField( Time)
	xsheet_created     = models.DateField( )
	xsheet_audio_offset= model.IntegerField(default=None)
	audio_created      = models.DateField( )
	#shoot_approved     = models.CharField(max_length=256))
	shoot_finished     = models.DateField( Time)
	shoot_week         = model.IntegerField(default=None)
	comp_week          = model.IntegerField  )

	dialogue           = models.CharField(max_length=512, default=None)
	dialogue_english   = models.CharField(max_length=512, default=None)

	splitscreen        = models.CharField(max_length=64), default='')
	_metadata          = sq.Column(sq.VARCHAR(6666), nullable=True, info={'no_events': True})

	#shotgroup_name = models.CharField(max_length=256, default=None)

##	@sq.orm.validates('project')
##	def _validate_sequence(self, key, value):
##		self.seqname = value and value.code or None
##		return value


##	@sq.orm.validates('shortname')
##	def _validate_shortname(self, key, value):
##		tm = time.time()
##		s2_names = [x[0] for x in
##		            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2', Shot.retired!=1).all()]
##		s3_names = [x[0] for x in
##		            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2_animatic35', Shot.retired!=1).all()]
##		names = s2_names + s3_names
##		print 'validate', round(time.time()-tm, 3)
##		if value in names:
##			print 'no no no'
##			return None
##		return value

	@sq.orm.validates('sequence')
	def _validate_sequence(self, key, value):
		self.seqname = value and value.code or None
		return value

	@sq.orm.validates('scene')
	def _validate_scene(self, key, value):
		self.scenename = value and value.code or None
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

class Shotgroup(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Shotgroup')
	name = models.CharField(max_length=256))
	count = model.IntegerField(default=None)
	shotnames = models.CharField(max_length=256))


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
	sourcefile = models.CharField(max_length=256))
	#source_in  = model.IntegerField(default=None)
	#source_out = model.IntegerField(default=None)
	data       = sq.Column(sq.PickleType)
	length     = model.IntegerField(default=None)
	head       = model.IntegerField(default=None)
	tail       = model.IntegerField(default=None)
	fps        = model.IntegerField(default=None)
	offset_seconds = sq.Column(sq.Float)
	offset_microseconds = model.IntegerField(default=None)
	file_created = models.DateField( Time)
	path_root  = models.CharField(max_length=256))
	path_base  = models.CharField(max_length=256))

	shot_id = model.IntegerField(sq.ForeignKey('Shot.id'))
	shot    = sq.relationship('Shot', backref=sq.backref('audio_file', uselist=False))
	take_id = model.IntegerField(sq.ForeignKey('Take.id'))
	take    = sq.relationship('Take', backref=sq.backref('audio_file', uselist=False))

	@property
	def path(self):
		from qshot import Path
		return Path(os.path.normpath('%s/%s' % (self.path_root, self.path_base)))

# ==============================================================================


class Note(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Note')

	author         = models.CharField(max_length=64, default=None)
	written_by     = models.CharField(max_length=10, default=None)
	status         = models.CharField(max_length=16, default=None)
	closed         = models.BooleanField(default=None)
	type           = models.CharField(max_length=16, default=None)
	linked_entity_type = models.CharField(max_length=16, default=None)
	link_code      = models.CharField(max_length=256, default=None)
	step           = models.CharField(max_length=16, default=None)
	subject        = models.CharField(max_length=256, default=None)
	content        = models.CharField(max_length=4444, default=None)
	data           = models.CharField(max_length=6000, default=None)
	attachment     = sq.Column(sq.Text)
	priority       = model.IntegerField(default=None)
	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})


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

	id = model.IntegerField(primary_key=True)
	user_name      = models.CharField(max_length=256, default=None)
	user_shortname = models.CharField(max_length=256, default=None)
	read           = models.BooleanField( )
	auto_linked    = models.BooleanField(default=None)

	@sq.orm.validates('user') #link
	def _validate_name(self, key, value):
		self.user_name = value.name
		self.user_shortname = value.shortname
		return value



# ==============================================================================


class Reply(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('Reply')

	author         = models.CharField(max_length=64, default=None)
	written_by     = models.CharField(max_length=10, default=None)
	status         = models.CharField(max_length=16, default=None)
	content        = models.CharField(max_length=4444, default=None)

Note.replies = sq.orm.relationship(cap('Reply'),
                                   back_populates = 'note',
                                   lazy=False)
Reply.note = sq.orm.relationship(cap('Note'),
                                 back_populates='replies',
                                 primaryjoin='Reply.note_id==Note.id',
                                 lazy=False)
Reply.note_id = model.IntegerField(sq.ForeignKey(cap('Note.id')))


# ==============================================================================

class Playlist(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Playlist')

	name         = models.CharField(max_length=128))
	#seqname      = models.CharField(max_length=32))
	type         = models.CharField(max_length=32))
	link_type    = models.CharField(max_length=16))
	description  = sq.Column(sq.VARCHAR(2048))
	length       = model.IntegerField(default=0)
	count        = model.IntegerField(default=0)
	_thumbnail   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})


class Playlistentry(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Playlistentry')
	order  = model.IntegerField(default=None)
	length = model.IntegerField(default=None)
	link_type    = models.CharField(max_length=16))
	link_code    = models.CharField(max_length=256))

sqh.setup_one_to_many(Playlist, Playlistentry)
sqh.setup_one_to_many(Shot,     Playlistentry)
sqh.setup_one_to_many(Version,  Playlistentry)


# ==============================================================================

class Take(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin, _b.SequenceLink_mixin):
	__tablename__ =  cap('Take')

	def __init__(self, *args, **kwargs):
		super(Take, self).__init__(*args, **kwargs)

	code          = models.CharField(max_length=64))
	name          = models.CharField(max_length=64)) # name
	description   = models.CharField(max_length=256)) # name
	started      = models.DateField( Time) # 'timeInserted',
	finished      = models.DateField( Time) # 'timeFinished',
	#synced       = models.DateField( Time)
	#sequence = models.CharField(max_length=32))
	seqname       = models.CharField(max_length=32))
	shotname      = models.CharField(max_length=32))
	layer         = models.CharField(max_length=32))
	#take         = models.CharField(max_length=32))
	takenum       = model.IntegerField(default=None)
	#exposure = models.CharField(max_length=32))
	#exposure_num = model.IntegerField(default=None)
	exposures     = model.IntegerField(default=None)
	image_quality = models.CharField(max_length=16))
	status        = models.CharField(max_length=32))

	length_full   = model.IntegerField(default=None) # 'cache_frameCount_total',
	length_real   = model.IntegerField(default=None)
	length_xsheet = model.IntegerField(default=None)
	head          = model.IntegerField(default=None)
	tail          = model.IntegerField(default=None)
	cut_in        = model.IntegerField(default=None)
	cut_out       = model.IntegerField(default=None)
	audio         = models.CharField(max_length=256)) # 'filePath_audio',
	audio_offset  = model.IntegerField(default=None) # 'filePath_audio',

	animator      = models.CharField(max_length=32))
	lighting_camera = models.CharField(max_length=32)) # 'lightingCameraman',
	camera_assistant = models.CharField(max_length=32)) # 'cameraAssistant',
	camera        = models.CharField(max_length=32))
	lens          = models.CharField(max_length=32))
	iso           = models.CharField(max_length=32))
	aperture      = models.CharField(max_length=32))
	shutter       = models.CharField(max_length=32)) # 'shutterSpeed',
	camera_motion = models.CharField(max_length=32)) # 'cameraMotion',
	aspect        = sq.Column(sq.Float)
	rotate        = model.IntegerField(default=None)
	#pushin       = sq.Column(sq.Float) # 'pushIn',
	#fps          = model.IntegerField(default=None)
	#omit         = model.IntegerField(default=None)
	comment       = models.CharField(max_length=2048))
	#path_base    = models.CharField(max_length=256)) # 'filePath_audio',
	path_base     = models.CharField(max_length=256)) # 'filePath_audio',
	_thumbnail    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	created       = models.BooleanField( )
	local_shoot   = models.BooleanField(default=False)
	local_purged  = models.BooleanField(default=False)
	moved         = models.BooleanField(default=False)
	machine       = sq.Column(sq.VARCHAR(32), default='')
	main          = models.BooleanField( )
	_overrides    = models.CharField(max_length=256), info={'join': ','})
	tagstr        = models.CharField(max_length=2000, default=None)
	#xml          = sq.Column(sq.VARCHAR(256))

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
##	code      = models.CharField(max_length=64))
##	path_base = models.CharField(max_length=256))
##	s = models.CharField(max_length=256))


# ==============================================================================


class Task(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Task')

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)

	step        = models.CharField(max_length=32), nullable=False)
	status      = models.CharField(max_length=10), nullable=False) # need to count empty, so not nul
	# todo: is this really unicode
	usernames   = models.CharField(max_length=128), nullable=False)
	#comment    = models.CharField(max_length=2560, default=None)
	#comment_status = models.CharField(max_length=16), nullable=True, default='open')
	#comment_metadata = sq.Column(sq.PickleType, default=None)
	start_date  = models.DateField( Time, default=None)
	due_date    = models.DateField( Time, default=None)
	duration    = sq.Column(sq.Float, default=None)
	bid_days    = sq.Column(sq.Float, default=None)
	remaining   = sq.Column(sq.Float, default=None)
	duration_str=models.CharField(max_length=32))
	#estimate_str=models.CharField(max_length=32))
	worked      = sq.Column(sq.Float, default=None)
	#progress    = model.IntegerField(default=0)
	#meta       = sq.Column(sq.PickleType, default=None)
	#priority   = model.IntegerField(default=None)
	link_type   = models.CharField(max_length=32))
	_thumbnail  = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	_note_count = model.IntegerField(nullable=True, info={'no_events': True})
	_metadata   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	@property
	def note_count(self):
		if self._note_count:
			return eval(self._note_count)
		else:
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

	def get_linked(self, link_type=''):
		if link_type:
			print 'Task.get_linked got link_type'
		link_type = link_type = link_type or self.link_type
		if link_type in ('asset','sequence'):
			print 'DEBUG: Task.link_type is lowercase'
		return getattr(self, link_type.lower())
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
##	link_type   = models.CharField(max_length=32))
##	step        = models.CharField(max_length=32), nullable=False)
##	status      = models.CharField(max_length=10), nullable=False) # need to count empty, so not nul
##	date        = models.DateField( Time, default=None)
##	week_day    = model.IntegerField(default=None)
##	count_step  = model.IntegerField(default=None)
##	count_status= model.IntegerField(default=None)
##	change_week = model.IntegerField(default=None)
##	change_month = model.IntegerField(default=None)
##	frames      = model.IntegerField(default=None)
##	snapshot    = models.CharField(max_length=32))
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
	code = models.CharField(max_length=256, default=None)


# ==============================================================================

# @2.4
class Movie(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin):
	__tablename__ =  cap('Movie')
	_force_sequence = True

	step       = models.CharField(max_length=32), info={'no_events': True})
	status     = models.CharField(max_length=32))
	link_type  = models.CharField(max_length=32), info={'no_events': True})
	file_date  = models.DateField( Time)
	file_exists= models.BooleanField( )
	age        = model.IntegerField(info={'no_events': True})
	path_root  = models.CharField(max_length=64))
	path_base  = models.CharField(max_length=256))
	size_bytes = model.IntegerField(default=None) # long enough?
	_info      = models.CharField(max_length=9999), info={'no_events': True})
	info_date  = models.DateField( Time, info={'no_events': True})
	_thumbnail = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	version_id = model.IntegerField(sq.ForeignKey('Version.id'))
	version    = sq.relationship("Version",
	                             backref=sq.backref("movie", uselist=False))

	width      = model.IntegerField(default=None)
	height     = model.IntegerField(default=None)
	ratio      = models.CharField(max_length=16))
	khz        = models.CharField(max_length=16))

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

	path_root  = models.CharField(max_length=64))
	path_base = models.CharField(max_length=256))
	type      = models.CharField(max_length=16), nullable=False)
	start     = model.IntegerField(default=None)
	end       = model.IntegerField(default=None)
	length    = model.IntegerField(default=None)
	padding   = model.IntegerField(default=None)

	#step      = models.CharField(max_length=8))
	status    = models.CharField(max_length=16))

	oldest    = models.DateField( Time)
	newest    = models.DateField( Time)
	workdays      = model.IntegerField(default=None)
	#checked   = models.DateField( Time)
	#changed   = models.DateField( Time)
	age_difference= model.IntegerField(default=None) # timedelta

	size      = model.IntegerField(default=None)
	path_full = models.CharField(max_length=256))

	missing_frameranges = models.CharField(max_length=2048))
	_errors         = models.CharField(max_length=512), info={'join': '\n'})


# Shot > MattePaint > Media
# Shot.tasks = sq.orm.relationship(cap('Task'), back_populates=cap('Shot'), lazy='subquery')


Shot.media = sq.orm.relationship(cap('Media'), back_populates='shot', lazy=_config.lazy_load['Shot.media'])
Media.shot = sq.orm.relationship(cap('Shot'), back_populates='media', lazy=_config.lazy_load['Media.shot'])
Media.shot_id = model.IntegerField(sq.ForeignKey(cap('Shot.id')))

Version.media = sq.orm.relationship(cap('Media'),
                                    back_populates='version',
                                    lazy=_config.lazy_load['Version.media'],
                                    cascade='delete')
Media.version = sq.orm.relationship(cap('Version'), back_populates='media', lazy=_config.lazy_load['Media.version'])
Media.version_id = model.IntegerField(sq.ForeignKey(cap('Version.id')))




class Retired(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'retired'
	entity_type     = models.CharField(max_length=16), nullable=False)
	projectname     = models.CharField(max_length=256), nullable=False)
	code            = models.CharField(max_length=256), nullable=False)
	entity_id       = model.IntegerField(nullable=False)
	data            = sq.Column(sq.PickleType, default=None)



class Activity(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'activity'
	code  = models.CharField(max_length=256), nullable=False)
	name  = models.CharField(max_length=256), nullable=False)
	group = models.CharField(max_length=64))
	text  = models.CharField(max_length=2048))
	data  = sq.Column(sq.PickleType)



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
Version.shot_id = model.IntegerField(sq.ForeignKey(cap('Shot.id')))
# Version/Sequence
Sequence.versions = sq.orm.relationship(cap('Version'), back_populates='sequence', lazy =_config.lazy_load['Sequence.versions'])
Version.sequence = sq.orm.relationship(cap('Sequence'), back_populates='versions', lazy =_config.lazy_load['Version.sequence'])
Version.sequence_id = model.IntegerField(sq.ForeignKey(cap('Sequence.id')))
# Version/Take
Take.versions = sq.orm.relationship(cap('Version'),     back_populates='take',     lazy=_config.lazy_load['Take.versions'])
Version.take  = sq.orm.relationship(cap('Take'),        back_populates='versions', lazy=_config.lazy_load['Version.take'])
Version.take_id = model.IntegerField(sq.ForeignKey(cap('Take.id')))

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
Assetfile.asset_id = model.IntegerField(sq.ForeignKey(cap('Asset.id')))



# Gallery > Sequence
Sequence.files = sq.orm.relationship(cap('Assetfile'),
                                     back_populates = 'sequence',
                                     lazy=True)
Assetfile.sequence = sq.orm.relationship(cap('Sequence'),
                                         back_populates='files',
                                         primaryjoin='Assetfile.sequence_id==Sequence.id',
                                         lazy=True)
Assetfile.sequence_id = model.IntegerField(sq.ForeignKey(cap('Sequence.id')))


# Gallery > Shot
Shot.files = sq.orm.relationship(cap('Assetfile'),
                                 back_populates = 'shot',
                                 lazy=True)
Assetfile.shot = sq.orm.relationship(cap('Shot'),
                                     back_populates='files',
                                     primaryjoin='Assetfile.shot_id==Shot.id',
                                     lazy=True)
Assetfile.shot_id = model.IntegerField(sq.ForeignKey(cap('Shot.id')))


# ------------------------------------------------------------------------------


TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
for table in TASKABLE_ENTITIES:
	#sqh.setup_one_to_many(Task, table)
	Name = cap(table.__tablename__)
	name = table.__tablename__.lower()
	table.tasks = sq.orm.relationship(cap('Task'), back_populates=name, lazy='select')
	setattr(Task, name+'_id', model.IntegerField(sq.ForeignKey(Name+'.id')))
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
	x = X(u'æøåÆØÅü', name=u'æøåÆØÅü')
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

