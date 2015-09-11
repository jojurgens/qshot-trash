# -*- coding: utf-8-*-
"""
DEPRECATE COLUMNS

Activity.projectname, project_id
Asset.set_reuse

Movie.date
Movie.exists

Projecdt.timetracker_id, timetracker_active
"""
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
from qshot.sql import cap as _cap
import qshot.sql._sqlalchemy_imports as sq
from sqlalchemy import not_ as _not, or_ as _or, and_ as _and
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

class Config(_b.EntityBase, DeclarativeBase):
	__tablename__ =  _cap('Config')

	entity_id        = sq.Column(sq.Integer)
	projectname      = sq.Column(sq.String(256), default='')    #lc
	username         = sq.Column(sq.String(256), default='')    #lc
	type             = sq.Column(sq.String(256), default='')    #uc
	category         = sq.Column(sq.String(256), default='')    #uc
	key              = sq.Column(sq.String(256), default='')    #uc
	code             = sq.Column(sq.String(256), default='')    #uc
	value            = sq.Column(sq.Unicode(9999), default=u'') #uc
	datatype         = sq.Column(sq.String(16), default='')    #lc
	retired          = sq.Column(sq.Boolean, default=False)
	description      = sq.Column(sq.Unicode(9999), default=u'') #uc

	@sq.orm.validates('code')
	def _validate_firstname(self, key, value):
		self.key = value
		return value

class Project(_b.EntityBase, DeclarativeBase):
	"""
	The Project entity is the center of the pipeline. Almost all entities except
	``User`` are children of projects.
	"""
	__tablename__ =  _cap('Project')

	agency      = sq.Column(sq.Unicode(256), nullable=True)    #uc
	client      = sq.Column(sq.Unicode(256), nullable=True)    #uc
	description = sq.deferred(sq.Column(sq.Unicode(2000), nullable=True))  #uc
	status      = sq.Column(sq.String(32), nullable=True)      #make lc
	pitch       = sq.deferred(sq.Column(sq.Boolean, nullable=True))
	due         = sq.Column(sq.Date, nullable=True)
	name        = sq.Column(sq.Unicode(256), nullable=True)    #uc
	resolution  = sq.Column(sq.String(32), nullable=True)      #lc
	fps         = sq.Column(sq.Integer, nullable=True)
	shortname   = sq.deferred(sq.Column(sq.String(256), nullable=True))     #lc
	start_date  = sq.deferred(sq.Column(sq.Date, nullable=True))
	due_date    = sq.deferred(sq.Column(sq.Date, nullable=True))
	year        = sq.Column(sq.Integer,    nullable=True)
	technique   = sq.Column(sq.String(32), nullable=True)      #make lc
	project_type= sq.Column(sq.String(32), nullable=True)      #make lc
	pitch       = sq.deferred(sq.Column(sq.Boolean, nullable=True))

	credits           = sq.deferred(sq.Column(sq.Unicode(2345), nullable=True))  #uc
	crew_director     = sq.deferred(sq.Column(sq.Unicode(64), nullable=True))    #uc
	crew_art_director = sq.deferred(sq.Column(sq.Unicode(64), nullable=True))    #uc
	crew_producer     = sq.deferred(sq.Column(sq.Unicode(64), nullable=True))    #uc
	crew_supervisor   = sq.deferred(sq.Column(sq.Unicode(64), nullable=True))    #uc
	crew_production_manager = sq.deferred(sq.Column(sq.Unicode(64), nullable=True)) #uc

	#project_id     = sq.Column(sq.Integer) you idiot
	#timetracker_id = sq.Column(sq.Integer)#sq.deferred(sq.Column(sq.Integer))
	#timetracker_active = sq.Column(sq.Boolean)#sq.deferred(sq.Column(sq.Integer))

	path_root      = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_movie     = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_online    = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_offline   = sq.Column(sq.Unicode(256), default=u'') #uc - nonull

	path_archive = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_tape     = sq.Column(sq.Unicode(256), default=u'') #uc - nonull

	path_root_exists    = sq.deferred(sq.Column(sq.Boolean, nullable=True))
	path_movie_exists   = sq.deferred(sq.Column(sq.Boolean, nullable=True))
	path_online_exists  = sq.deferred(sq.Column(sq.Boolean, nullable=True))
	path_offline_exists = sq.deferred(sq.Column(sq.Boolean, nullable=True))
	_thumbnail_source_exists = sq.deferred(sq.Column(sq.Boolean, nullable=True))

##	online_verified=sq.Column(sq.Boolean, nullable=True)
	tag_str        = sq.deferred(sq.Column(sq.Unicode(512), nullable=True)) #uc
	_thumbnail     = sq.Column(sq.VARCHAR(2048), doc='silly monkey fucker')

##	# still in use (Overview)
##	path_thumbnail = sq.Column(sq.String(256),  nullable=True)
##	path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer

	youtube        = sq.deferred(sq.Column(sq.String(256),  nullable=True)) #lc
	vimeo          = sq.deferred(sq.Column(sq.String(256), nullable=True))  #lc
	report         = sq.deferred(sq.Column(sq.String(256), nullable=True))
	size           = sq.deferred(sq.Column(sq.Integer, nullable=True))
	file_count     = sq.deferred(sq.Column(sq.Integer, nullable=True))
	tape           = sq.deferred(sq.Column(sq.String(32), nullable=True))  #force lc

##	_columns = {
##	    'main': [id, code, name, status, project_type, technique, path_root],
##	    'extra': [_thumbnail, resolution, fps, year, crew_director]}


#  too many unicode problems with Project.name
##	def __repr__(self):
##		#import qshot.lib.helpers as h
##		#name = h.unicode_hack(self.name)
##		#print 'repr', self.code, name
##		text = u"%s(name='%s', code='%s', id=%s)" \
##				   % (self.__class__.__name__, self.name, self.code, self.id)
##		return text
##	__str__ = __repr__

	def extract(self, extract_thumbnails=True):
		data = super(Project, self).extract(extract_thumbnails)
		_local_paths_hack('path_root', data)
		return data

# ==============================================================================

class User(_b.EntityBase, DeclarativeBase):
	__tablename__ =  _cap('User')

	#_lazy_load = ['tasks']

	created_by_str = sq.Column(sq.String(64), nullable=True)
	updated_by_str = sq.Column(sq.String(64), nullable=True)

	firstname     = sq.Column(sq.String(64), nullable=True)
	lastname      = sq.Column(sq.Unicode(64), nullable=True)
	shortname     = sq.Column(sq.Unicode(64), nullable=True)
	#login         = sq.deferred(sq.Column(sq.String(256), nullable=True))
	name          = sq.Column(sq.Unicode(77), nullable=True)
	active        = sq.Column(sq.Boolean, default=1)
	email         = sq.Column(sq.String(64), nullable=True)
	email_private = sq.Column(sq.String(64), nullable=True)
	#shotgun_status= sq.deferred(sq.Column(sq.String(16), nullable=True))
	retired       = sq.Column(sq.Boolean, default=0)
	info          = sq.Column(sq.String(256), nullable=True)
	location      = sq.Column(sq.String(64), nullable=True)
	phone         = sq.Column(sq.String(16), nullable=True)
	long_gone     = sq.Column(sq.Boolean, default=0)
	intern        = sq.Column(sq.Boolean, default=0)
	superuser     = sq.deferred(sq.Column(sq.Boolean, default=0))
	poweruser     = sq.deferred(sq.Column(sq.Boolean, default=0))
	#timetracker_id = sq.deferred(sq.Column(sq.Integer))
	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
	_read_notes   = sq.Column(sq.String(777), nullable=True)
	_thumbnail    = sq.Column(sq.VARCHAR(2048))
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


class Computer(_b.EntityBase, DeclarativeBase):
	__tablename__ = _cap('Computer')
	device_type        = sq.Column(sq.String(24), default='')
	production         = sq.Column(sq.Boolean, default=False)
	qshot              = sq.Column(sq.String(24), default='')
	qshot_beta         = sq.Column(sq.String(24), default='')
	qshot_alpha        = sq.Column(sq.String(24), default='')
	rv                 = sq.Column(sq.String(24), default='')
	primary_owner_name = sq.Column(sq.VARCHAR(128), default='')
	ip_address         = sq.Column(sq.String(64), default='')
	last_boot_up_time  = sq.Column(sq.DateTime)
	location           = sq.Column(sq.String(128), default='')
	manufacturer       = sq.Column(sq.String(128), default='')
	number_of_processors=sq.Column(sq.Integer, default=0)
	processor_type     = sq.Column(sq.String(128), default='')
	raw_model          = sq.Column(sq.String(128), default='')
	human_readable_memory = sq.Column(sq.String(16), default='')
	spiceworks_id      = sq.Column(sq.String(16), default='')
	spiceworks_sync    = sq.Column(sq.String(16), default='')
	comment            = sq.Column(sq.VARCHAR(2048), default='')

# ==============================================================================


class Asset(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	"""Assets are the individual entities that make up a shot; such as characters,
props and sets.

We refer to matte paintings, background plates as *elements*,
rather than assets. We do not have any definition or tracking of sub asset
components, such as individual Maya files and textures.

All new assets must be initialized with a :class:`~qshot.sql.model.Project`
link and a name (code). The name should preferably not have any spaces and
none-standard characters, but this is not an absolute requirement.

Assets can own tasks and gallery items, and can be linked to sequences, shots and scenes.

The `type` property is used to distinguish between different asset types -
such as *char, prop,set, vehicle* and *setdress*.
"""

	__tablename__ =  _cap('Asset')

	#shots2 = association_proxy('shot_links', 'shot')

	shortname   = sq.Column(sq.String(16), default='')
	type        = sq.Column(sq.Unicode(256), default=u'',
		                    doc=('Distinguish between different asset categories, '
		                         'such as *char, prop, set, vehicle* and *setdress*'))
	subtype     = sq.Column(sq.Unicode(2000), nullable=True, default=u'',
		                    doc=('This will  probably be deprecated in favour of using *tags*.'))

	tagstr      = sq.Column(sq.Unicode(2000), default=u'')

	projectname = sq.Column(sq.Unicode(64), default=u'',
		                    doc = 'Same as project.code')
	technique   = sq.Column(sq.String(32), default='',
		                    doc='3d, 3d rig, stop motion, etc')

	status      = sq.Column(sq.String(16), default='',
		                    doc = ('Takes a standard list of ``status``es '
		                           '(in Progress, To Approval, etc). Not in use in gui'))
	#tag_str     = sq.Column(sq.Unicode(512), nullable=True)
##	int_ext     = sq.Column(sq.Unicode(16), nullable=True,
##	                        doc = "Used on sets to denote if it's an interior or exterior set")
	description = sq.Column(sq.Unicode(4000), default=u'')
	#parents     = sq.Column(sq.Unicode(64), nullable=True)
	#sub_assets  = sq.Column(sq.Unicode(4000), nullable=True)

	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
	path_root      = sq.Column(sq.Unicode(256), default=u'',
		                       doc = 'The path to the main asset folder') # defer
	path_ref       = sq.Column(sq.Unicode(256), default=u'',
		                       doc =('The path to the main Maya scene that is '
		                             'referenced into animation scenes')) # defer
	url            = sq.Column(sq.String(256), default='',
		                       doc=(u'Link to web page.')) # defer
	_thumbnail     = sq.Column(sq.VARCHAR(2048))
	_path_meta     = sq.Column(sq.VARCHAR(2048), doc='Decrepating')
	animatable     = sq.Column(sq.String(256), default=False)
	track_shots    = sq.Column(sq.Boolean, default=True)
	#qvisten        = sq.Column(sq.VARCHAR(512))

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

		# self.set_path_meta(value) # uh oh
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
	show_in_project_gallery = sq.Column(sq.Boolean, nullable=False, default=0)
	link_code      = sq.Column(sq.Unicode(256))
	frame          = sq.Column(sq.Integer, nullable=True)
	version        = sq.Column(sq.Unicode(256), nullable=True)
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



##Project.files = sq.orm.relationship(_cap('Assetfile'),
##                                  back_populates = 'asset',
##                                  lazy=True)
##Assetfile.asset = sq.orm.relationship(_cap('Asset'),
##                                      back_populates='files',
##                                      primaryjoin='Assetfile.asset_id==Asset.id',
##                                      lazy=False)
##Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Asset.id')))

# ==============================================================================


class Element(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  _cap('Element')

	type        = sq.Column(sq.Unicode(256), nullable=True)
	filename   = sq.Column(sq.Unicode(256), nullable=True)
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

The Sequence table has only a limited number of unique attributes, such as
``title`` and ``path_root.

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

	__tablename__ =  _cap('Sequence')

	title       = sq.Column(sq.Unicode(256), nullable=True)
	description = sq.Column(sq.Unicode(4000), nullable=True)
	projectname = sq.Column(sq.Unicode(64), nullable=True)
	status      = sq.Column(sq.String(16), nullable=True)
	old_name    = sq.Column(sq.String(32), nullable=True)

	location    = sq.Column(sq.String(64), nullable=True)
	int_ext     = sq.Column(sq.String(12), nullable=True)
	char_names  = sq.Column(sq.String(888), nullable=True)
	screenplay  = sq.Column(sq.Unicode(6666), nullable=True)

	time_of_day = sq.Column(sq.Unicode(256), nullable=True)
	shot_count  = sq.Column(sq.Integer, nullable=True)
	cut_duration = sq.Column(sq.Integer, nullable=True)
	seconds     = sq.Column(sq.Integer, nullable=True)
	movie_date  = sq.Column(sq.Integer, nullable=True)

	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
	path_root      = sq.Column(sq.Unicode(256), nullable=True) # defer
	_thumbnail     = sq.Column(sq.VARCHAR(2048))

##	animatic_2     = sq.Column(sq.VARCHAR(256))
##	animatic_3     = sq.Column(sq.VARCHAR(256))

# ==============================================================================


class Scene(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  _cap('Scene')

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
Sequence.scenes = sq.orm.relationship(_cap('Scene'),   back_populates='sequence', lazy='select')
Scene.sequence = sq.orm.relationship(_cap('Sequence'), back_populates='scenes', lazy='subquery')
##                                     primaryjoin='Scene.sequence_id==Sequence.id',
##                                      lazy=False)
Scene.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Sequence.id')))


# ==============================================================================



class Shot(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  _cap('Shot')

	projectname = sq.Column(sq.String(64), nullable=True, info={'abcde':1234})
	seqname     = sq.Column(sq.String(64), nullable=True)
	scenename   = sq.Column(sq.String(256), nullable=True)
	shortname   = sq.Column(sq.String(16), nullable=True)
	#old_name    = sq.Column(sq.String(32), nullable=True)
	_color      = sq.Column(sq.String(16), nullable=True)

	title       = sq.Column(sq.String(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	tagstr      = sq.Column(sq.Unicode(512), default=u'')
	status      = sq.Column(sq.String(64), nullable=True)
	#priority    = sq.Column(sq.Integer, nullable=True)

	# solan
	time_of_day  = sq.Column(sq.String(64), default='')
	location     = sq.Column(sq.String(64), default='')
	#int_ext      = sq.Column(sq.String(64), nullable=True)
	#screenplay  = sq.Column(sq.Unicode(6666), nullable=True)
	#movie_date  = sq.Column(sq.Date, nullable=True)
	has_dialogue = sq.Column(sq.Boolean, nullable=True)

	cut_duration = sq.Column(sq.Integer, nullable=True)
	cut_in       = sq.Column(sq.Integer, nullable=True)
	cut_order    = sq.Column(sq.Integer, nullable=True)
	cut_out      = sq.Column(sq.Integer, nullable=True)
	edit_in      = sq.Column(sq.Integer, nullable=True)
	edit_out     = sq.Column(sq.Integer, nullable=True)
	fps          = sq.Column(sq.Integer, nullable=True)


	#aspect_ratio = sq.deferred(sq.Column(sq.Float, nullable=True))
	rotate       = sq.Column(sq.Integer)
	#scale        = sq.Column(sq.Float, nullable=True)
	#published    = sq.Column(sq.String(128), nullable=True)
	audio        = sq.Column(sq.String(256), nullable=True)
	audio_offset = sq.Column(sq.Integer, nullable=True)

	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
	#rv_strings = sq.Column(sq.PickleType)
	path_root  = sq.Column(sq.Unicode(256), nullable=True) # only in use on knerten, but expected by shot_menu.setup_path_actions
	#_thumbnail = sq.Column(sq.VARCHAR(1500))

##	sm_unit           = sq.Column(sq.Unicode(1111), nullable=True)
##	sm_shoot_date     = sq.Column(sq.Unicode(1111), nullable=True)

	#sm_crop           = sq.Column(sq.String(16), default='')
	#lut               = sq.Column(sq.String(16), default='')
	#sm_anim2          = sq.Column(sq.Boolean, nullable=True)
	#sm_exposures      = sq.Column(sq.Integer, nullable=True)
	#sm_take_count     = sq.Column(sq.Integer, nullable=True)

	sm_passes         = sq.Column(sq.Unicode(800),  default=u'')
	sm_notes          = sq.Column(sq.Unicode(1000), default=u'')
	sm_anim           = sq.Column(sq.Unicode(1000), default=u'')
	sm_set            = sq.Column(sq.Unicode(512),  default=u'')
	sm_prop_anim      = sq.Column(sq.Unicode(256),  default=u'')
	sm_prop_special   = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet         = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet_count   = sq.Column(sq.Integer,       default=0)
	sm_rig            = sq.Column(sq.Unicode(1600), default=u'')
	sm_camera         = sq.Column(sq.Unicode(1000), default=u'')
	sm_moco           = sq.Column(sq.Unicode(512),  default=u'')
	sm_vfx            = sq.Column(sq.Unicode(1000), default=u'')
	sm_mattepaint     = sq.Column(sq.Unicode(256),  default=u'')
	vfx_chromakey     = sq.Column(sq.Boolean, default=False)
	vfx_mattepainting = sq.Column(sq.Boolean, default=False)
	vfx_backdrop      = sq.Column(sq.Boolean, default=False)
	vfx_setextension  = sq.Column(sq.Boolean, default=False)
	vfx_rigremoval    = sq.Column(sq.Boolean, default=False)
	vfx_cg            = sq.Column(sq.Boolean, default=False)
	vfx_tracking      = sq.Column(sq.Boolean, default=False)
	vfx_roto          = sq.Column(sq.Boolean, default=False)
	vfx_prep          = sq.Column(sq.Boolean, default=False)
	vfx_comp          = sq.Column(sq.Boolean, default=False)
	vfx_deflicker     = sq.Column(sq.Boolean, default=False)
	vfx_5k            = sq.Column(sq.Boolean, default=False)

	"""
	UPDATE Shot SET sm_passes         = '' WHERE   sm_passes         IS NULL;
	UPDATE Shot SET sm_notes          = '' WHERE   sm_notes          IS NULL;
	UPDATE Shot SET sm_anim           = '' WHERE   sm_anim           IS NULL;
	UPDATE Shot SET sm_set            = '' WHERE   sm_set            IS NULL;
	UPDATE Shot SET sm_prop_anim      = '' WHERE   sm_prop_anim      IS NULL;
	UPDATE Shot SET sm_prop_special   = '' WHERE   sm_prop_speci     IS NULL;
	UPDATE Shot SET sm_puppet         = '' WHERE   sm_puppet         IS NULL;
	UPDATE Shot SET sm_rig            = '' WHERE   sm_rig            IS NULL;
	UPDATE Shot SET sm_camera         = '' WHERE   sm_camera         IS NULL;
	UPDATE Shot SET sm_moco           = '' WHERE   sm_moco           IS NULL;
	UPDATE Shot SET sm_vfx            = '' WHERE   sm_vfx            IS NULL;
	UPDATE Shot SET sm_mattepaint     = '' WHERE   sm_mattepaint     IS NULL;

	UPDATE Shot SET sm_puppet_count     = 0 WHERE     sm_puppet_count      IS NULL;
	UPDATE Shot SET vfx_chromakey       = 0 WHERE     vfx_chromakey        IS NULL;
	UPDATE Shot SET vfx_mattepainting   = 0 WHERE     vfx_mattepainting    IS NULL;
	UPDATE Shot SET vfx_backdrop        = 0 WHERE     vfx_backdrop         IS NULL;
	UPDATE Shot SET vfx_setextension    = 0 WHERE     vfx_setextension     IS NULL;
	UPDATE Shot SET vfx_rigremoval      = 0 WHERE     vfx_rigremoval       IS NULL;
	UPDATE Shot SET vfx_cg              = 0 WHERE     vfx_cg               IS NULL;
	UPDATE Shot SET vfx_tracking        = 0 WHERE     vfx_tracking         IS NULL;
	UPDATE Shot SET vfx_roto            = 0 WHERE     vfx_roto             IS NULL;
	UPDATE Shot SET vfx_prep            = 0 WHERE     vfx_prep             IS NULL;
	UPDATE Shot SET vfx_comp            = 0 WHERE     vfx_comp             IS NULL;
	UPDATE Shot SET vfx_deflicker       = 0 WHERE     vfx_deflicker        IS NULL;
	UPDATE Shot SET vfx_5k              = 0 WHERE     vfx_5k               IS NULL;
	"""

	#sm_match          = sq.Column(sq.Unicode(256), nullable=True)
	#sm_anm_cuts       = sq.Column(sq.Unicode(256), nullable=True)
	#sm_anm_source	  = sq.Column(sq.Unicode(256), nullable=True)
	#sm_breakdown_status = sq.Column(sq.Unicode(256), nullable=True)

	sched_unit        = sq.Column(sq.Integer)
	sched_date        = sq.Column(sq.Integer)
	#sched_start       = sq.Column(sq.DateTime)
	#sched_end         = sq.Column(sq.DateTime)
	sched_anim        = sq.Column(sq.String(32), default='')
	sched_dop         = sq.Column(sq.String(32), default='')

	shoot_started      = sq.Column(sq.DateTime)
	xsheet_created     = sq.Column(sq.Date)
	xsheet_audio_offset= sq.Column(sq.Integer)
	audio_created      = sq.Column(sq.Date)
	#shoot_approved     = sq.Column(sq.String(256))
	shoot_finished     = sq.Column(sq.DateTime)
	shoot_week         = sq.Column(sq.Integer)
	comp_week          = sq.Column(sq.Integer  )

	dialogue           = sq.Column(sq.Unicode(1000), nullable=True)
	dialogue_english   = sq.Column(sq.Unicode(1000), nullable=True)

	#splitscreen        = sq.Column(sq.String(64), default='')
	lut                = sq.Column(sq.String(16), default='')
	#_metadata          = sq.Column(sq.VARCHAR(2048), nullable=True, info={'no_events': True})

	#shotgroup_name = sq.Column(sq.Unicode(256), nullable=True)

##	@sq.orm.validates('project')
##	def _validate_sequence(self, key, value):
##		self.seqname = value and value.code or None
##		return value


##	@sq.orm.validates('shortname')
##	def _validate_shortname(self, key, value):
##		tm = time.time()
##		s2_names = [x[0] for x in
##		            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2', Shot.retired==0).all()]
##		s3_names = [x[0] for x in
##		            Shot.query(Shot.shortname).filter(Shot.projectname=='solan2_animatic35', Shot.retired==0).all()]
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
		return value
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
	__tablename__ =  _cap('Shotgroup')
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
	__tablename__ =  _cap('Audiofile')
	sourcefile = sq.Column(sq.String(256))
	#source_in  = sq.Column(sq.Integer)
	#source_out = sq.Column(sq.Integer)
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

	@property
	def path(self):
		from qshot import Path
		return Path(os.path.normpath('%s/%s' % (self.path_root, self.path_base)))

# ==============================================================================


class Note(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  _cap('Note')

	author         = sq.Column(sq.String(64), nullable=True)
	written_by     = sq.Column(sq.String(10), nullable=True)
	status         = sq.Column(sq.String(16), nullable=True)
	closed         = sq.Column(sq.Boolean, nullable=True)
	type           = sq.Column(sq.String(16), nullable=True)
	linked_entity_type = sq.Column(sq.String(16), nullable=True)
	link_code      = sq.Column(sq.String(256), nullable=True)
	step           = sq.Column(sq.String(16), nullable=True)
	subject        = sq.Column(sq.String(256), nullable=True)
	content        = sq.Column(sq.String(4444), nullable=True)
	data           = sq.Column(sq.String(6000), nullable=True)
	attachment     = sq.Column(sq.Text)
	priority       = sq.Column(sq.Integer, nullable=True)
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
		#import qshot.sql.maintenance as maint
		n = self
		attachment = attachment or n.attachment
		if attachment:
			try:
				from qshot import Path
				import datetime
				attached = eval(attachment)[0][0]
				if n._thumbnail != str(attached):
					n._thumbnail = str(attached)
					#print 'NOTE: thumb1'
					return
			except:
				pass
		elif n.tasks:
			if n.tasks[0]._thumbnail and n._thumbnail != n.tasks[0]._thumbnail:
				n._thumbnail = n.tasks[0]._thumbnail
				#print 'NOTE: thumb2'
				return
		elif n.shots and hasattr(n.shots[0], '_thumbnail'): # not sure if shots will have thumbnails
			if n._thumbnail != n.shots[0]._thumbnail:
				n._thumbnail = n.shots[0]._thumbnail
				#print 'NOTE: thumb3'
		elif n.assets:
			if n._thumbnail != n.assets[0]._thumbnail:
				n._thumbnail = n.assets[0]._thumbnail
				#print 'NOTE: thumb4'



# ==============================================================================


class Recipient(DeclarativeBase):
	__tablename__ =  _cap('Recipient')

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
	__tablename__ =  _cap('Reply')

	author         = sq.Column(sq.String(64), nullable=True)
	written_by     = sq.Column(sq.String(10), nullable=True)
	status         = sq.Column(sq.String(16), nullable=True)
	content        = sq.Column(sq.String(4444), nullable=True)

Note.replies = sq.orm.relationship(_cap('Reply'),
                                   back_populates = 'note',
                                   lazy=True)
Reply.note = sq.orm.relationship(_cap('Note'),
                                 back_populates='replies',
                                 primaryjoin='Reply.note_id==Note.id',
                                 lazy=True)
Reply.note_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Note.id')))


# ==============================================================================

class Playlist(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  _cap('Playlist')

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
	__tablename__ =  _cap('Playlistentry')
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

	#aspect_ratio = sq.deferred(sq.Column(sq.Float, default=''))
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
	__tablename__ =  _cap('Take')

	def __init__(self, *args, **kwargs):
		super(Take, self).__init__(*args, **kwargs)

	code          = sq.Column(sq.String(64))
	name          = sq.Column(sq.String(64)) # name
	description   = sq.Column(sq.Unicode(256)) # name
	started      = sq.Column(sq.DateTime) # 'timeInserted',
	finished      = sq.Column(sq.DateTime) # 'timeFinished',
	#synced       = sq.Column(sq.DateTime)
	#sequence = sq.Column(sq.String(32))
	seqname       = sq.Column(sq.String(32))
	shotname      = sq.Column(sq.String(32))
	layer         = sq.Column(sq.String(32))
	#take         = sq.Column(sq.String(32))
	takenum       = sq.Column(sq.Integer)
	#exposure = sq.Column(sq.String(32))
	#exposure_num = sq.Column(sq.Integer)
	exposures     = sq.Column(sq.Integer)
	image_quality = sq.Column(sq.String(16))
	status        = sq.Column(sq.String(32))

	length_full   = sq.Column(sq.Integer) # 'cache_frameCount_total',
	length_real   = sq.Column(sq.Integer)
	length_xsheet = sq.Column(sq.Integer)
	head          = sq.Column(sq.Integer)
	tail          = sq.Column(sq.Integer)
	cut_in        = sq.Column(sq.Integer)
	cut_out       = sq.Column(sq.Integer)
	audio         = sq.Column(sq.String(256)) # 'filePath_audio',
	audio_offset  = sq.Column(sq.Integer) # 'filePath_audio',

	animator      = sq.Column(sq.Unicode(32))
	lighting_camera = sq.Column(sq.Unicode(32)) # 'lightingCameraman',
	camera_assistant = sq.Column(sq.Unicode(32)) # 'cameraAssistant',
	camera        = sq.Column(sq.String(32))
	lens          = sq.Column(sq.String(32))
	iso           = sq.Column(sq.String(32))
	aperture      = sq.Column(sq.String(32))
	shutter       = sq.Column(sq.String(32)) # 'shutterSpeed',
	camera_motion = sq.Column(sq.String(32)) # 'cameraMotion',
	aspect        = sq.Column(sq.Float)
	rotate        = sq.Column(sq.Integer)
	#pushin       = sq.Column(sq.Float) # 'pushIn',
	#fps          = sq.Column(sq.Integer)
	#omit         = sq.Column(sq.Integer)
	comment       = sq.Column(sq.Unicode(2048))
	#path_base    = sq.Column(sq.String(256)) # 'filePath_audio',
	path_base     = sq.Column(sq.String(256)) # 'filePath_audio',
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
##	__tablename__ =  _cap('Takeframe')
##
##	code      = sq.Column(sq.String(64))
##	path_base = sq.Column(sq.String(256))
##	s = sq.Column(sq.String(256))


# ==============================================================================


class Task(_b.EntityBase,  DeclarativeBase,
           _b.ProjectLink_mixin, _b.ShitbangColumns):
	__tablename__ =  _cap('Task')

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)

	step        = sq.Column(sq.String(32), nullable=False)
	parent_step = sq.Column(sq.String(32), nullable=True)
	status      = sq.Column(sq.String(10), nullable=True) # need to count empty, so not nul
	# todo: is this really unicode
	usernames   = sq.Column(sq.Unicode(128), nullable=False)
	#comment    = sq.Column(sq.Unicode(2560), nullable=True)
	#comment_status = sq.Column(sq.String(16), nullable=True, default='open')
	#comment_metadata = sq.Column(sq.PickleType, nullable=True)
	start_date  = sq.Column(sq.DateTime, nullable=True)
	due_date    = sq.Column(sq.DateTime, nullable=True)
	duration    = sq.Column(sq.Float, nullable=True)
	bid_days    = sq.Column(sq.Float, nullable=True)
	remaining   = sq.Column(sq.Float, nullable=True)
	duration_str=sq.Column(sq.String(32))
	#estimate_str=sq.Column(sq.String(32))
	worked      = sq.Column(sq.Float, nullable=True)
	#progress    = sq.Column(sq.Integer, default=0)
	#meta       = sq.Column(sq.PickleType, nullable=True)
	#priority   = sq.Column(sq.Integer, nullable=True)
	link_type   = sq.Column(sq.String(32))
	_thumbnail  = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	_note_count = sq.Column(sq.Integer, nullable=True, info={'no_events': True})
	_metadata   = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	@property
	def note_count(self):
		if self._note_count:
			return eval(self._note_count)
		else:
			return {}

	# TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
	@sq.orm.validates('asset', 'sequence', 'scene', 'shot',
	                  'asset_id', 'sequence_id', 'scene_id', 'shot_id')
	def _validate_set_linktype__entity_id(self, key, value):
		link_type = key.split('_')[0].capitalize()
		if not value and self.link_type==link_type:
			self.link_type = ''
		elif value:
			self.link_type = link_type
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

	@sq.orm.validates('step')
	def _validate_worked(self, key, value):
		if isinstance(value, basestring) and ':' in value:
			self.parent_step = value.split(':')[0].strip()
		else:
			self.parent_step = value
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

	def get_linked(self):
		if not self.link_type:
			if self.shot_id or self.asset_id:
				raise Exception('link type not set')
			return None
		return getattr(self, self.link_type.lower())

	"""hakke_date_hack #w181: Auto update custom date when str1 is changed"""
	@sq.orm.validates('str1','str2','str3','str4','str5')
	def _validate_worked(self, key, value):
		setattr(self, 'datetime'+key[-1], dt.datetime.now())
		return value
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
	__tablename__ =  _cap('Tag')
	code = sq.Column(sq.Unicode(256), nullable=True)


# ==============================================================================

# @2.4
class Movie(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin):
	__tablename__ =  _cap('Movie')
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
	__tablename__ =  _cap('Media')

	path_root  = sq.Column(sq.String(64))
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
# Shot.tasks = sq.orm.relationship(_cap('Task'), back_populates=_cap('Shot'), lazy='subquery')


Shot.media = sq.orm.relationship(_cap('Media'), back_populates='shot', lazy=_config.lazy_load['Shot.media'])
Media.shot = sq.orm.relationship(_cap('Shot'), back_populates='media', lazy=_config.lazy_load['Media.shot'])
Media.shot_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Shot.id')))

Version.media = sq.orm.relationship(_cap('Media'),
                                    back_populates='version',
                                    lazy=_config.lazy_load['Version.media'],
                                    cascade='delete')
Media.version = sq.orm.relationship(_cap('Version'), back_populates='media', lazy=_config.lazy_load['Media.version'])
Media.version_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Version.id')))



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
sqh.setup_one_to_many(Version,  Versionfiles, print_=False, backref='files')


class Retired(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'retired'
	entity_type     = sq.Column(sq.String(16),   nullable=False)
	projectname     = sq.Column(sq.Unicode(256), nullable=False)
	code            = sq.Column(sq.Unicode(256), nullable=False)
	entity_id       = sq.Column(sq.Integer,      nullable=False)
	data            = sq.Column(sq.PickleType,   nullable=True)
	restored        = sq.Column(sq.Boolean, default=False)
	entity_id       = sq.Column(sq.Integer, nullable=False)
	data            = sq.Column(sq.PickleType, nullable=True)



class Activity(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'activity'
	code  = sq.Column(sq.String(256),         default='')
	name  = sq.Column(sq.String(256),         default='')
	group = sq.Column(sq.String(64),          default='')
	text  = sq.Column(sq.Unicode(25000),      default=u'', info={'no_events': True})
	data  = sq.Column(sq.PickleType,                       info={'no_events': True})
	description = sq.Column(sq.String(25000), default='',  info={'no_events': True})

"""
All the stupid thumbnail fields - and this is just on Version:

15208         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
 7297         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
 6522         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
 3323         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
 1689         created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
  441         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
  302 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
   47 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
   34         created_at,ext,                                                                                  moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
   31 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
   25 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
   19 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
   18         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
   13 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
    4         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_error,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
    2         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,movie,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
    1         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,shot_id,source,source_in,source_out,step,thumbnail_error,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
"""
"""

class Thumbnail(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'Thumbnail'
	entity_type = sq.Column(sq.String(256), default='')
	projectname = sq.Column(sq.String(256), default='')
	entity_code = sq.Column(sq.String(256), default='')
	missing     = sq.Column(sq.Boolean)
	t_sizes     = sq.Column(sq.String(64), default='')
	t_sourceframe = sq.Column(sq.Integer)
	t_date      = sq.Column(sq.DateTime)
	t_exists    = sq.Column(sq.Boolean, default=True)
	t_error     = sq.Column(sq.String(320), default='')
	ext         = sq.Column(sq.String(6), default='')
	f_path      = sq.Column(sq.String(256), default='')
	f_frames    = sq.Column(sq.Integer)
	f_gapsize   = sq.Column(sq.Integer)
	f_sizes     = sq.Column(sq.String(64), default='')
	f_date      = sq.Column(sq.DateTime)
	f_exists    = sq.Column(sq.Boolean, default=True)
	f_error     = sq.Column(sq.String(320), default='')
	source      = sq.Column(sq.String(320), default='')
	source_date = sq.Column(sq.DateTime)
	source_in   = sq.Column(sq.Integer)
	source_out  = sq.Column(sq.Integer)
	step        = sq.Column(sq.String(32), default='')
	location    = sq.Column(sq.Integer)
	time_convert= sq.Column(sq.Float)

	project_id  = sq.Column(sq.Integer)
	entity_id   = sq.Column(sq.Integer)
	task_id     = sq.Column(sq.Integer)
	note_id     = sq.Column(sq.Integer)
	shot_id     = sq.Column(sq.Integer)
	sequence_id = sq.Column(sq.Integer)
	take_id     = sq.Column(sq.Integer)

Version.thumb_id = sq.Column(sq.Integer, sq.ForeignKey('Thumbnail.id'))
Version.thumb    = sq.relationship("Thumbnail",
                                   backref=sq.backref("version", uselist=False))
"""

##class Cut:
##	"""Just trying this out"""
##	shot_id =  0
##	shotname = ''
##
##	start =  0
##	end =  0
##	cut_in =  0
##	cut_out =  0
##
##	length =  0
##	head = 0
##	tail = 0
##
##	seqStart =  0
##	seqEnd =  0
##	reelStart =  0
##	reelEnd =  0
##
##	seq_in =  0
##	seq_out =  0
##	reel_in =  0
##	reel_out =  0
##
##	movie_in =  0
##	movie_out =  0
##
##	overlap = True
##	face_in = 0
##	fade_out = 0
##	fps = 24
##	edl = 'eijdsjkdjs'
##	master = True

# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
def __relations():pass

# Version/Shot
Shot.versions = sq.orm.relationship(_cap('Version'),     back_populates='shot',     lazy=_config.lazy_load['Shot.versions'])
Version.shot  = sq.orm.relationship(_cap('Shot'),        back_populates='versions', lazy=_config.lazy_load['Version.shot'])
Version.shot_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Shot.id')))
# Version/Sequence
Sequence.versions = sq.orm.relationship(_cap('Version'), back_populates='sequence', lazy =_config.lazy_load['Sequence.versions'])
Version.sequence = sq.orm.relationship(_cap('Sequence'), back_populates='versions', lazy =_config.lazy_load['Version.sequence'])
Version.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Sequence.id')))
# Version/Take
Take.versions = sq.orm.relationship(_cap('Version'),     back_populates='take',     lazy=_config.lazy_load['Take.versions'])
Version.take  = sq.orm.relationship(_cap('Take'),        back_populates='versions', lazy=_config.lazy_load['Version.take'])
Version.take_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Take.id')))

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
Asset.files = sq.orm.relationship(_cap('Assetfile'),
                                  back_populates = 'asset',
                                  lazy=True,
                                  doc = 'Relationship between and Asset.files and Assetfile.asset')
Assetfile.asset = sq.orm.relationship(_cap('Asset'),
                                      back_populates='files',
                                      primaryjoin='Assetfile.asset_id==Asset.id',
                                      lazy=True,
                                      doc = 'Relationship between and Asset.files and Assetfile.asset')
Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Asset.id')))



# Gallery > Sequence
Sequence.files = sq.orm.relationship(_cap('Assetfile'),
                                     back_populates = 'sequence',
                                     lazy=True)
Assetfile.sequence = sq.orm.relationship(_cap('Sequence'),
                                         back_populates='files',
                                         primaryjoin='Assetfile.sequence_id==Sequence.id',
                                         lazy=True)
Assetfile.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Sequence.id')))


# Gallery > Shot
Shot.files = sq.orm.relationship(_cap('Assetfile'),
                                 back_populates = 'shot',
                                 lazy=True)
Assetfile.shot = sq.orm.relationship(_cap('Shot'),
                                     back_populates='files',
                                     primaryjoin='Assetfile.shot_id==Shot.id',
                                     lazy=True)
Assetfile.shot_id = sq.Column(sq.Integer, sq.ForeignKey(_cap('Shot.id')))


# ------------------------------------------------------------------------------


TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
for table in TASKABLE_ENTITIES:
	#sqh.setup_one_to_many(Task, table)
	Name = _cap(table.__tablename__)
	name = table.__tablename__.lower()
	table.tasks = sq.orm.relationship(_cap('Task'), back_populates=name, lazy='select')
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

from qshot.sql import TABLES, TABLES_JOIN

TABLES.update({
    'Config': Config,
    'Project': Project,
    'User': User,
    'Computer': Computer,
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
})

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


P = Project
U = User
A = Asset
# G = Assetfile / G = Tag, Y = Gallery
Q = Sequence
S = Shot
N = Note
K = Take
T = Task
V = Version


def unicode_hell():
	X = Project

	entities = X.query()
	x = X(u'ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¦ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¸ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¥ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¹ÃƒÆ’Ã¢â‚¬Â¦ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¦ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼', name=u'ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¦ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¸ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¥ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¹ÃƒÆ’Ã¢â‚¬Â¦ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¢ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡Ãƒâ€šÃ‚Â¬ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¦ÃƒÆ’Ã†â€™Ãƒâ€ Ã¢â‚¬â„¢ÃƒÆ’Ã¢â‚¬Â ÃƒÂ¢Ã¢â€šÂ¬Ã¢â€žÂ¢ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¼')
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
globals().pop('_cap',None)

if __name__=='__main__':
	pr = Project('aaa')
	s = Shot('s1', project=pr)
	a = Asset('a1', project=pr)
	s.assets = [a]
	s.commit()
	s

