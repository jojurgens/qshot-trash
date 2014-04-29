# -*- coding: utf-8-*-
"""
ALTER TABLE `qshot3`.`shot` DROP COLUMN `comments_cleanup`, DROP COLUMN `comments_editorial`, DROP COLUMN `path_thumbnail`, DROP COLUMN `path_thumbnail_source`;
ALTER TABLE `qshot3`.`task` DROP COLUMN `comment_status`, DROP COLUMN `meta`, DROP COLUMN `priority`, DROP COLUMN `comment_metadata`, DROP COLUMN `_metadata`, DROP COLUMN `worked`, DROP COLUMN `progress`;
ALTER TABLE `qshot3`.`asset` DROP COLUMN `path_thumbnail_source`, DROP COLUMN `int_ext`, DROP COLUMN `sub_assets`, DROP COLUMN `path_thumbnail`;
"""
import os, time
from qshot.lib.helpers import str_safe as _str_safe
import qshot.lib.qpath as _qpath

import sqlalchemy
from qshot.sql import whore
import qshot.sql._sqlalchemy_imports as sq
from sqlalchemy import not_, or_, and_, or_
func = sq.expression.func

import qshot.sql.config as _config
import qshot.sql.base as _base
from qshot.sql.base import DeclarativeBase, Base, EntityBase, DeclarativeBase, ProjectLink_mixin
import qshot.sql.events as _events
import qshot.sql.helpers as sqh

THUMBNAIL = False

from qshot.entities.version.model import Version

def commit():
	EntityBase.commit()


class Project(EntityBase, DeclarativeBase):
	"""Manages project related data.

    The Project class is in the center of the Asset Management system.
    Everything starts with the Project instance.

    **Creating a Project**

    All Projects have their own folder structure in the repository. Creating a
    :class:`~qshot.sql.model.Project` instance is not enough to
    physically create the project folder structure. To make it happen the
    :meth:`~qshot.sql.model.Project.create` should be called to
    finish the creation process. This will both create the project folder and
    the general structure of the project and a ``.metadata.db`` file. Any
    Project, which has a ``.metadata.db`` file (thus a folder with a name of
    ``Project.name``) considered an existing Project and ``Project.exists``
    returns ``True``.

    A Project can not be created without a `name` or with a name which is None
    or with an invalid name. For example, a project with name "'^+'^" can not
    be created because the name will become an empty string after the name
    validation process.

    The name of the project can freely be changed, but the path of the project
    will not change after the name of the project is changed.

    :param name: The name of the project. Should be a string or unicode. Name
      can not be None, a TypeError will be raised when it is given as None,
      can not be an empty string, a ValueError will be raised when it is an
      empty string.

      The given project name is validated against the following rules:

        * The name can only have a-z, A-Z, 0-9 and "-_" characters, all the
          other characters will be filtered out.
        * The name can only start with literals, no spaces, no numbers or any
          other character is not allowed.
        * Numbers and underscores are only be allowed if they are not the first
          letter.

    :param code: The code of the project. Should be a string or unicode. If
      given as None it will be generated from the
      :attr:`~qshot.sql.model.Project.name` attribute. If it an
      empty string or become an empty string after validation a ValueError will
      be raised.

        * The name can only have A-Z and 0-9 and "_" characters, all the other
          chars are going to be filtered out.
        * The name can only start with literals, no spaces, no numbers or any
          other character is not allowed.
        * Numbers and underscores are only be allowed if they are not the first
          letter.
        * All the letters should be upper case.
        * All the minus ("-") signs will be converted to underscores ("_")
        * All the CamelCase formatting are expanded to underscore (CAMEL_CASE)

      The :attr:`~qshot.sql.model.Project.code` is a read only
      attribute.

    :param int fps: The frame rate in frame per second format. It is an
      integer. The default value is 25. It can be skipped. If set to None.
      The default value will be used.
    """
	__tablename__ =  whore('Project')

	agency      = sq.Column(sq.Unicode(256), nullable=True)
	client      = sq.Column(sq.Unicode(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	status      = sq.Column(sq.String(32), nullable=True)
	pitch       = sq.Column(sq.Boolean, nullable=True)
	due         = sq.Column(sq.Date, nullable=True)
	name        = sq.Column(sq.Unicode(256), nullable=True)
	resolution  = sq.Column(sq.String(32), nullable=True)
	fps         = sq.Column(sq.Integer, nullable=True)
	shortname   = sq.Column(sq.String(256), nullable=True)
	start_date  = sq.Column(sq.Date, nullable=True)
	due_date    = sq.Column(sq.Date, nullable=True)
	year        = sq.Column(sq.Integer,    nullable=True)
	technique   = sq.Column(sq.String(32), nullable=True)
	project_type= sq.Column(sq.String(32), nullable=True)
	pitch       = sq.Column(sq.Boolean, nullable=True)

	credits       = sq.Column(sq.Unicode(2345), nullable=True)
	crew_director = sq.Column(sq.Unicode(64), nullable=True)
	crew_art_director = sq.Column(sq.Unicode(64), nullable=True)
	crew_producer = sq.Column(sq.Unicode(64), nullable=True)
	crew_supervisor = sq.Column(sq.Unicode(64), nullable=True)
	crew_production_manager = sq.Column(sq.Unicode(64), nullable=True)

	project_id     = sq.Column(sq.Integer)
	timetracker_id = sq.Column(sq.Integer)#sq.deferred(sq.Column(sq.Integer))
	#timetracker_active = sq.Column(sq.Boolean)#sq.deferred(sq.Column(sq.Integer))

	path_root      = sq.Column(sq.Unicode(256), nullable=True)
	path_movie     = sq.Column(sq.Unicode(256), nullable=True)
	path_online    = sq.Column(sq.Unicode(256), nullable=True)
	path_offline   = sq.Column(sq.Unicode(256), nullable=True)

	path_root_exists    = sq.Column(sq.Boolean, nullable=True)
	path_movie_exists   = sq.Column(sq.Boolean, nullable=True)
	path_online_exists  = sq.Column(sq.Boolean, nullable=True)
	path_offline_exists = sq.Column(sq.Boolean, nullable=True)
	_thumbnail_source_exists = sq.Column(sq.Boolean, nullable=True)

	online_verified=sq.Column(sq.Boolean, nullable=True)
	tag_str        = sq.Column(sq.Unicode(512), nullable=True)
	_thumbnail     = sq.Column(sq.VARCHAR(2048), doc='silly monkey fucker')

	# still in use (Overview)
	path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer

	youtube        = sq.Column(sq.String(256),  nullable=True)
	vimeo          = sq.Column(sq.String(256), nullable=True)


##	def _set_id(self):
##		self.ID = {'type': self.__tablename__, 'id': self.id}
##		#{u'status': u'Done', u'code': u'solan', u'id': 213L, u'project_type': u'Feature Film', u'name': u'solan'}
##
##		if 'code' in self.columns():
##			self.ID['code'] = self.code
##		elif 'name' in self.columns():
##			self.ID['name'] = self.name

	def seconds_worked(self, *filters):
		WorkEntry.query().filter(WorkEntry.project==self).filter(*filters).all()
		query = WorkEntry.session.query(
		                    sq.func.sum(WorkEntry.seconds).label('sum')
		                    ).filter(WorkEntry.project==self)
		if filters:
			query = query.filter(*filters)
		sum = query.one().sum
		if sum is None:
			return 0
		return sum

	def days_worked(self, *filters):
		seconds = float(self.seconds_worked(*filters))
		return round((seconds / 60.0 / 60 / 24), 1)

# ==============================================================================

class User(EntityBase, DeclarativeBase):
	__tablename__ =  whore('User')

	#_lazy_load = ['tasks']

	created_by_str = sq.Column(sq.String(64), nullable=True)
	updated_by_str = sq.Column(sq.String(64), nullable=True)

	firstname     = sq.Column(sq.String(64), nullable=True)
	lastname      = sq.Column(sq.Unicode(64), nullable=True)
	shortname     = sq.Column(sq.Unicode(64), nullable=True)
	login         = sq.deferred(sq.Column(sq.String(256), nullable=True))
	name          = sq.Column(sq.Unicode(77), nullable=True)
	active        = sq.Column(sq.Boolean, default=1)
	email         = sq.Column(sq.String(64), nullable=True)
	email_private = sq.Column(sq.String(64), nullable=True)
	shotgun_status= sq.deferred(sq.Column(sq.String(16), nullable=True))
	retired       = sq.Column(sq.Boolean, default=0)
	info          = sq.Column(sq.String(256), nullable=True)
	phone         = sq.Column(sq.String(16), nullable=True)
	long_gone     = sq.Column(sq.Boolean, default=0)
	timetracker_id = sq.deferred(sq.Column(sq.Integer))
	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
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


##	def extract(self, projects=True):
##		data = {}
##		for key in self.columns():
##			data[key] = getattr(self, key)
##		data['projects'] = [p.extract(caller=self) for p in self.projects]
##
##		if data and 'id' not in data:
##			# Data may be incomplete if in the middle of a save:
##			# Gotta figure out this - it's completely fucked up
##			raise Exception('incomplete data %s %s'%(self, id(self)))
##			return self.extract(projects)
##		return data

# ==============================================================================


class Asset(EntityBase, DeclarativeBase, ProjectLink_mixin):
	"""Assets are the individual entities that make up a shot; such as characters,
	props and sets.

	We kind'a consider matte paintings, background plates and so on as elements,
	rather than assets. We do not have any definition or tracking of sub asset
	components, such as individdual Maya files and textures.

	All new assets must be initialized with a :class:`~qshot.sql.model.Project`
	link and a name (code). The name should preferably not have any spaces and
	none-standard characters, but this is not an absolute requirement.

	Assets can own tasks and gallery items, and can be linked to sequences, shots and scenes.

	The `type` property is used to distinguish between different asset types -
	such as *char, prop,set, vehicle* and *setdress*.
	"""

	__tablename__ =  whore('Asset')

	type        = sq.Column(sq.Unicode(256), nullable=True,
	                        doc=('Distinguish between diferent asset categories, '
	                             'such as *char, prop, set, vehicle* and *setdress*'))
	subtype     = sq.Column(sq.Unicode(2000), nullable=True,
	                        doc=('This will  probably be decrepated in favour of using *tags*.'))
	projectname = sq.Column(sq.Unicode(64), nullable=True,
	                        doc = 'Same as project.code')
	technique   = sq.Column(sq.String(32), nullable=True,
	                        doc='3d, 3d rig, stop motion, etc')

	status      = sq.Column(sq.String(16), nullable=True,
	                        doc = ('Takes a standard list of ``status``es '
	                               '(in Progress, To Approval, etc). Not in use in gui')),
	#tag_str     = sq.Column(sq.Unicode(512), nullable=True)
##	int_ext     = sq.Column(sq.Unicode(16), nullable=True,
##	                        doc = "Used on sets to denote if it's an interior or exterior set")
	description = sq.Column(sq.Unicode(4000), nullable=True)
	#parents     = sq.Column(sq.Unicode(64), nullable=True)
	#sub_assets  = sq.Column(sq.Unicode(4000), nullable=True)

	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
	path_root      = sq.Column(sq.Unicode(256), nullable=True,
	                           doc = 'The path to the main asset folder') # defer
	path_ref       = sq.Column(sq.Unicode(256), nullable=True,
	                           doc =('The path to the main Maya scene that is '
	                                 'referenced into animation scenes')) # defer
	url            = sq.Column(sq.String(256), nullable=True,
	                           doc=('Link to web page.')) # defer
	_thumbnail     = sq.Column(sq.VARCHAR(2048), doc='Decrepating')
	_path_meta     = sq.Column(sq.VARCHAR(2048), doc='Decrepating')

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

	def extract(self):
		data = super(Asset, self).extract()
		data['ppaths'] = self.ppaths()
		if data['projectname']=='knutsen':
			# gonna remove path_root, path_ref
			data['path_root'] = data['ppaths'].root
			data['path_ref'] = data['ppaths'].ref
		data['path_meta'] = data['ppaths']._meta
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


class Assetfile(EntityBase, DeclarativeBase, ProjectLink_mixin):
	__tablename__ =  'Assetfile' # two caps! case sensitive pain
	name           = sq.Column(sq.Unicode(256), nullable=True)
	type           = sq.Column(sq.Unicode(256), nullable=True)
	step           = sq.Column(sq.Unicode(16), nullable=True)
	status         = sq.Column(sq.Unicode(16), nullable=True)
	link_type      = sq.Column(sq.Unicode(32), nullable=True)
	format         = sq.Column(sq.Unicode(8), nullable=True)
	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True)
	path           = sq.Column(sq.Unicode(256), nullable=True)
	path_origin    = sq.Column(sq.Unicode(256), nullable=True)
	#path_root      = sq.Column(sq.Unicode(256), nullable=True)
	#path_base      = sq.Column(sq.Unicode(256), nullable=True)
	file_created   = sq.Column(sq.DateTime, nullable=True)
	file_modified  = sq.Column(sq.DateTime, nullable=True)
	file_size      = sq.Column(sq.Integer, nullable=True)
	file_size_pretty = sq.Column(sq.Unicode(256), nullable=True)
	_thumbnail     = sq.Column(sq.VARCHAR(2048))

	def extract(self):
		data = super(Assetfile, self).extract()
		if data.get('asset'):
			data['asset'] = self.asset.extract()
		return data

##	@sq.orm.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value.code
##		return value

Asset.files = sq.orm.relationship(whore('Assetfile'),
                                  back_populates = 'asset',
                                  lazy=True,
                                  doc = 'Relationship between and Asset.files and Assetfile.asset')
Assetfile.asset = sq.orm.relationship(whore('Asset'),
                                      back_populates='files',
                                      primaryjoin='Assetfile.asset_id==Asset.id',
                                      lazy=False,
                                      doc = 'Relationship between and Asset.files and Assetfile.asset')
Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Asset.id')))


##Project.files = sq.orm.relationship(whore('Assetfile'),
##                                  back_populates = 'asset',
##                                  lazy=True)
##Assetfile.asset = sq.orm.relationship(whore('Asset'),
##                                      back_populates='files',
##                                      primaryjoin='Assetfile.asset_id==Asset.id',
##                                      lazy=False)
##Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Asset.id')))

# ==============================================================================


class Element(EntityBase, DeclarativeBase, ProjectLink_mixin):
	__tablename__ =  whore('Element')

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
class Sequence(EntityBase, DeclarativeBase, ProjectLink_mixin):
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

	__tablename__ =  whore('Sequence')

	title       = sq.Column(sq.Unicode(256), nullable=True)
	description = sq.Column(sq.Unicode(4000), nullable=True)
	projectname = sq.Column(sq.Unicode(64), nullable=True)
	status      = sq.Column(sq.String(16), nullable=True)

	location    = sq.Column(sq.String(64), nullable=True)
	int_ext     = sq.Column(sq.String(12), nullable=True)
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


##	@sq.orm.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value and value.code or None
##		return value

Sequence.files = sq.orm.relationship(whore('Assetfile'),
                                     back_populates = 'sequence',
                                     lazy=True)
Assetfile.sequence = sq.orm.relationship(whore('Sequence'),
                                         back_populates='files',
                                         primaryjoin='Assetfile.sequence_id==Sequence.id',
                                         lazy=False)
Assetfile.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Sequence.id')))


# ==============================================================================


class Scene(EntityBase, DeclarativeBase, ProjectLink_mixin):
	__tablename__ =  whore('Scene')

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
Sequence.scenes = sq.orm.relationship(whore('Scene'),   back_populates='sequence', lazy='select')
Scene.sequence = sq.orm.relationship(whore('Sequence'), back_populates='scenes', lazy='subquery')
##                                     primaryjoin='Scene.sequence_id==Sequence.id',
##                                      lazy=False)
Scene.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Sequence.id')))


### Version/Shot
##Asset.files = sq.orm.relationship(whore('Assetfile'),
##                                  back_populates = 'asset',
##                                  lazy=True)
##Assetfile.asset = sq.orm.relationship(whore('Asset'),
##                                      back_populates='files',
##                                      primaryjoin='Assetfile.asset_id==Asset.id',
##                                      lazy=False)
##Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Asset.id')))


# ==============================================================================


class Shot(EntityBase, DeclarativeBase, ProjectLink_mixin):
	"""The class that enables the system to manage shot data.

    The total of the handle attributes should not be bigger then duration-1, in
    which results no frame for the real shot.

    :param sequence: The :class:`~qshot.sql.model.Sequence`
      instance that this Shot should belong to. The Sequence may not be created
      yet. Skipping it or passing None will raise TypeError, and anything
      other than a :class:`~qshot.sql.model.Sequence` will raise
      a TypeError.

    :param number: A string or integer holding the number of this shot. Can not
      be None or can not be skipped, a TypeError will be raised either way. It
      will be used to create the
      :attr:`~qshot.sql.model.Shot.code` attribute.

    :param start_frame: The start frame of this shot. Should be an integer, any
      other type will raise TypeError. The default value is 1 and skipping it
      will result the start_frame to be set to 1.

    :param end_frame: The end frame of this shot. Should be an integer, any
      other type will raise TypeError. The default value is 1 and skipping it
      will result the end_frame to be set to 1.

    :param description: A string holding the short description of this shot.
      Can be skipped.
	"""

	__tablename__ =  whore('Shot')

	#MOVIE_DATE  = sq.Column(sq.DateTime, nullable=True)

	projectname = sq.Column(sq.String(64), nullable=True, info={'abcde':1234})
	seqname     = sq.Column(sq.String(64), nullable=True)
	scenename   = sq.Column(sq.String(256), nullable=True)

	title       = sq.Column(sq.String(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	status      = sq.Column(sq.String(8), nullable=True)
	priority    = sq.Column(sq.Integer, nullable=True)
	#data        = sq.Column(sq.Unicode(6000), nullable=True)
	#comments_cleanup = sq.Column(sq.Unicode(2000), nullable=True)
	#comments_editorial = sq.Column(sq.Unicode(2000), nullable=True)

	# solan
	time_of_day = sq.Column(sq.String(64), nullable=True)
	location    = sq.Column(sq.String(64), nullable=True)
	int_ext     = sq.Column(sq.String(64), nullable=True)
	screenplay  = sq.Column(sq.Unicode(6666), nullable=True)
	movie_date  = sq.Column(sq.Date, nullable=True)

	cut_duration = sq.Column(sq.Integer, nullable=True)
	cut_in    = sq.Column(sq.Integer, nullable=True)
	cut_order = sq.Column(sq.Integer, nullable=True)
	cut_out   = sq.Column(sq.Integer, nullable=True)
	edit_in   = sq.Column(sq.Integer, nullable=True)
	edit_out  = sq.Column(sq.Integer, nullable=True)
	fps       = sq.Column(sq.Integer, nullable=True)

	aspect_ratio = sq.Column(sq.Float, nullable=True)
	#scale        = sq.Column(sq.Float, nullable=True)
	#published    = sq.Column(sq.String(128), nullable=True)
	audio        = sq.Column(sq.String(128), nullable=True)
	audio_offset = sq.Column(sq.Integer, nullable=True)

	#path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	#path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
	#rv_strings = sq.Column(sq.PickleType)
	path_root  = sq.Column(sq.Unicode(256), nullable=True) # defer
	_thumbnail = sq.Column(sq.VARCHAR(2048))

	sm_notes          = sq.Column(sq.Unicode(1111), nullable=True)
	sm_anim           = sq.Column(sq.Unicode(1111), nullable=True)
	sm_set            = sq.Column(sq.Unicode(256), nullable=True)
	sm_prop_anim      = sq.Column(sq.Unicode(256), nullable=True)
	sm_prop_special   = sq.Column(sq.Unicode(256), nullable=True)
	sm_puppet         = sq.Column(sq.Unicode(256), nullable=True)
	sm_rig            = sq.Column(sq.Unicode(1111), nullable=True)
	sm_camera         = sq.Column(sq.Unicode(256), nullable=True)
	sm_moco           = sq.Column(sq.Unicode(1111), nullable=True)
	sm_vfx            = sq.Column(sq.Unicode(1111), nullable=True)
	vfx_chromakey     = sq.Column(sq.Boolean, nullable=True)
	vfx_mattepainting = sq.Column(sq.Boolean, nullable=True)
	vfx_setextension  = sq.Column(sq.Boolean, nullable=True)
	vfx_rigremoval    = sq.Column(sq.Boolean, nullable=True)
	vfx_cg            = sq.Column(sq.Boolean, nullable=True)
	vfx_tracking      = sq.Column(sq.Boolean, nullable=True)
	vfx_cg            = sq.Column(sq.Boolean, nullable=True)

##	@sq.orm.validates('project')
##	def _validate_sequence(self, key, value):
##		self.seqname = value and value.code or None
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

##	def get_latest_version(self, step):
##		import qshot.entities.version.version as version
##		latest = version.latest_version(self.versions)
##		if latest:
##			latest.path_full = latest.pathXX()
##		return latest

##	@property
##	def version_latest(self):
##		import qshot.entities.version.version as version
##		latest = version.latest_version(self.versions)
##		if latest:
##			latest.path_full = latest.pathXX()
##		return latest

	@property
	def seconds(self):
		if self.cut_duration not in (None, '') and self.project:
			fps = self.project.fps
			import qshot.lib.helpers as h
			return h.sec2str(float(self.cut_duration) / 24, shortname=True, decimals=1)
		return ''

	def extract(self):
		data = super(Shot, self).extract()
##		if self.__dict__.get('versions'):
##			data['version_latest'] = self.version_latest
##			if data['version_latest'] is not None:
##				data['version_latest'] = data['version_latest'].extract()
##				data['version_latest']['path_full'] = self.version_latest.pathXX()
		data['seconds'] = self.seconds
		return data



# ==============================================================================


class Note(EntityBase, DeclarativeBase, ProjectLink_mixin):
	__tablename__ =  whore('Note')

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

	def link_tasks_to_note(note, tasks, append=False):
		if not tasks:
			return None
		#if not isinstance(tasks,
		all_tasks = tasks
		if append:
			#all_tasks.extend(note.tasks)
			all_tasks.extend([t for t in note.tasks if t not in tasks])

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
			note.tasks.extend([t for t in tasks if t not in note.tasks])
		else:
			note.tasks = tasks

		note.linked_entity_type = task_entity_type[0]
		note.step = task_step[0]

		return True

	def set_task_step(self, step, auto_create_tasks=False):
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
			                  Task.step == step)
		else:
			raise Exception('not implemented')
		if not linked_ids:
			raise Exception('linked')

		self.tasks = tasks
		self.step = step
		return tasks


##	@sq.orm.validates('step') #link
##	def _validate_step(self, key, value):
##		# setting step should only work as long note is linked to a single entity
##		# AND a single task
##
##		# todo: fix linked_entity_type
##		linked = self.assets
##		if not linked:
##			linked = self.shots
##		tasks = [t for t in linked[0].tasks if t.step==value]
##		# todo: remove old
##		#current_tasks
##		self.tasks = tasks
##		#self.user_name = value.name
##		#self.user_shortname = value.shortname
##		return value




# ==============================================================================


class Recipient(DeclarativeBase):
	__tablename__ =  whore('Recipient')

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

### User > Recipient
##User.received_notes = sq.orm.relationship(whore('Recipient'),
##                                          back_populates = 'user',
##                                          primaryjoin='Recipient.user_id==User.id',
##                                          lazy='select')
##Recipient.user = sq.orm.relationship(whore('User'),
##                                     back_populates='received_notes',
##                                     primaryjoin='Recipient.user_id==User.id',
##                                     lazy='select')
##Recipient.user_id = sq.Column(sq.Integer, sq.ForeignKey(whore('User.id')))
##
##
### Note > Recipient
##Note.recipients = sq.orm.relationship(whore('Recipient'),
##                                      #back_populates = 'note',
##                                      primaryjoin='Recipient.note_id==Note.id',
##                                      lazy='subquery')
##Recipient.note = sq.orm.relationship(whore('Note'),
##                                     back_populates='recipients',
##                                     primaryjoin='Recipient.note_id==Note.id',
##                                     lazy='select')
##Recipient.note_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Note.id')))



# ==============================================================================


class Reply(EntityBase, DeclarativeBase):
	__tablename__ =  whore('Reply')

	author         = sq.Column(sq.String(64), nullable=True)
	written_by     = sq.Column(sq.String(10), nullable=True)
	status         = sq.Column(sq.String(16), nullable=True)
	content        = sq.Column(sq.String(4444), nullable=True)

Note.replies = sq.orm.relationship(whore('Reply'),
                                   back_populates = 'note',
                                   lazy=False)
Reply.note = sq.orm.relationship(whore('Note'),
                                 back_populates='replies',
                                 primaryjoin='Reply.note_id==Note.id',
                                 lazy=False)
Reply.note_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Note.id')))



# ==============================================================================


class Task(EntityBase, DeclarativeBase, ProjectLink_mixin):
	__tablename__ =  whore('Task')

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)

	step        = sq.Column(sq.String(32), nullable=False)
	status      = sq.Column(sq.String(10), nullable=False) # need to count empty, so not nul
	# todo: is this really unicode
	usernames   = sq.Column(sq.Unicode(128), nullable=False)
	#comment    = sq.Column(sq.Unicode(2560), nullable=True)
	#comment_status = sq.Column(sq.String(16), nullable=True, default='open')
	#comment_metadata = sq.Column(sq.PickleType, nullable=True)
	start_date  = sq.Column(sq.Date, nullable=True)
	due_date    = sq.Column(sq.Date, nullable=True)
	duration    = sq.Column(sq.Float, nullable=True)
	duration_str=sq.Column(sq.String(32))
	#estimate_str=sq.Column(sq.String(32))
	worked      = sq.Column(sq.Float, nullable=True)
	#progress    = sq.Column(sq.Integer, default=0)
	#meta       = sq.Column(sq.PickleType, nullable=True)
	#priority   = sq.Column(sq.Integer, nullable=True)
	link_type   = sq.Column(sq.String(32))
	_thumbnail  = sq.Column(sq.VARCHAR(2048))
	_note_count = sq.Column(sq.Integer, nullable=True)
	_metadata   = sq.Column(sq.VARCHAR(2048))

	@property
	def note_count(self):
		if self._note_count:
			return eval(self._note_count)
		else:
			return {}

	# TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
	@sq.orm.validates('asset')
	def _validate_asset(self, key, value):
		self.link_type = (None,'Asset')[value is not None]
		return value

	@sq.orm.validates('worked')
	def _validate_worked(self, key, value):
		if isinstance(value, basestring) and ',' in value:
			return value.replace(',','.')
		return value

	@sq.orm.validates('shot')
	def _validate_shot(self, key, value):
		self.link_type = (None,'Shot')[value is not None]
		return value

	def get_linked(self, link_type=''):
		if link_type:
			print 'Task.get_linked got link_type'
		link_type = link_type = link_type or self.link_type
		if link_type in ('asset','sequence'):
			print 'DEBUG: Task.link_type is lowercase'
		return getattr(self, link_type.lower())


# ==============================================================================


class Tag(Base, DeclarativeBase):
	__tablename__ =  whore('Tag')
	code = sq.Column(sq.Unicode(256), nullable=True)


# ==============================================================================


class Media(EntityBase, DeclarativeBase, ProjectLink_mixin):
	__tablename__ =  whore('Media')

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
# Shot.tasks = sq.orm.relationship(whore('Task'), back_populates=whore('Shot'), lazy='subquery')


Shot.media = sq.orm.relationship(whore('Media'), back_populates='shot', lazy=_config.lazy_load['Shot.media'])
Media.shot = sq.orm.relationship(whore('Shot'), back_populates='media', lazy=_config.lazy_load['Media.shot'])
Media.shot_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Shot.id')))

Version.media = sq.orm.relationship(whore('Media'),
                                    back_populates='version',
                                    lazy=_config.lazy_load['Version.media'],
                                    cascade='delete')
Media.version = sq.orm.relationship(whore('Version'), back_populates='media', lazy=_config.lazy_load['Media.version'])
Media.version_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Version.id')))

# Version/Shot
Shot.versions = sq.orm.relationship(whore('Version'), back_populates='shot', lazy=_config.lazy_load['Shot.versions'])
Version.shot = sq.orm.relationship(whore('Shot'),
                                   back_populates='versions',
                                   lazy=_config.lazy_load['Version.shot'])
Version.shot_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Shot.id')))

# Version/Sequence
Sequence.versions = sq.orm.relationship(whore('Version'),
                                        back_populates = 'sequence',
                                        lazy =_config.lazy_load['Sequence.versions'])
Version.sequence = sq.orm.relationship(whore('Sequence'),
                                       back_populates='versions',
                                        lazy =_config.lazy_load['Version.sequence'])
Version.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Sequence.id')))

# ALTER TABLE `qshot3`.`version` ADD COLUMN `sequence_id` INT(11) NULL AFTER `path_thumbnail_source`;
# ALTER TABLE `qshot3`.`version` ADD CONSTRAINT `fk_sequence` FOREIGN KEY (`sequence_id`) REFERENCES `qshot3`.`sequence`(`id`);


# ==============================================================================


##class Take(EntityBase, DeclarativeBase, ProjectLink_mixin):
##	__tablename__ =  whore('Take')
##
##	askim_id = sq.Column(sq.Integer)
##	code     = sq.Column(sq.String(64)) # name
##	started  = sq.Column(sq.DateTime) # 'timeInserted',
##	finished = sq.Column(sq.DateTime) # 'timeFinished',
##	synced   = sq.Column(sq.DateTime)
##	sequence = sq.Column(sq.String(32))
##	shotname = sq.Column(sq.String(32))
##	layer    = sq.Column(sq.String(32))
##	take     = sq.Column(sq.String(32))
##	status   = sq.Column(sq.String(32))
##	frames   = sq.Column(sq.Integer) # 'cache_frameCount_total',
##	animator = sq.Column(sq.Unicode(32))
##	lighting_camera = sq.Column(sq.Unicode(32)) # 'lightingCameraman',
##	camera_assistant = sq.Column(sq.Unicode(32)) # 'cameraAssistant',
##	camera   = sq.Column(sq.String(32))
##	lens     = sq.Column(sq.String(32))
##	iso      = sq.Column(sq.String(32))
##	aperture = sq.Column(sq.String(32))
##	shutter  = sq.Column(sq.String(32)) # 'shutterSpeed',
##	camera_motion = sq.Column(sq.String(32)) # 'cameraMotion',
##	aspect   = sq.Column(sq.Float)
##	pushin   = sq.Column(sq.Float) # 'pushIn',
##	fps      = sq.Column(sq.Integer)
##	omit     = sq.Column(sq.Integer)
##	notes    = sq.Column(sq.Unicode(2048))
##	audio    = sq.Column(sq.String(512)) # 'filePath_audio',
##	path_thumbnail = sq.Column(sq.String(256))
##	path_thumbnail_source = sq.Column(sq.String(256))
##	_thumbnail     = sq.Column(sq.VARCHAR(2048))
##
##	# one to one: Take - TakeImseq
##	#imseq = sq.orm.relationship(whore('TakeImseq'), uselist=False, backref="Take", lazy='subquery')
##
##	@classmethod
##	def find(cls, *args, **kwargs):
##		import qshot.sql.find as find
##		return find.find_takes(*args, **kwargs)


# ==============================================================================

if THUMBNAIL:
	class Thumbnail(Base, DeclarativeBase):
		__tablename__ =  whore('Thumbnail')

		id       = sq.Column(sq.Integer, primary_key=True)
		t_path   = sq.Column(sq.Unicode(256), nullable=True)
		t_fit    = sq.Column(sq.Unicode(12), nullable=True)
		_t_sizes = sq.Column(sq.Unicode(256), nullable=True)
		t_source = sq.Column(sq.Unicode(256), nullable=True)
		t_origin = sq.Column(sq.Unicode(256), nullable=True)
		t_source_date    = sq.Column(sq.Unicode(256), nullable=True)
		t_source_width   = sq.Column(sq.Integer, nullable=True)
		t_source_height  = sq.Column(sq.Integer, nullable=True)
		t_source_size_kb = sq.Column(sq.Unicode(32), nullable=True)


		f_path     = sq.Column(sq.Unicode(256), nullable=True)
		f_frames   = sq.Column(sq.Integer, nullable=True)
		f_gap_size = sq.Column(sq.Integer, nullable=True)
		f_sizes    = sq.Column(sq.Unicode(256), nullable=True)
		f_source   = sq.Column(sq.Unicode(256), nullable=True)
		f_source_date = sq.Column(sq.Unicode(256), nullable=True)

	@property
	def t_sizes(self):
		if self._t_sizes:
			return eval(self._t_sizes)
		return []


class Retired(EntityBase):
	entity_type     = sq.Column(sq.String(16), nullable=False)
	entity_int      = sq.Column(sq.Integer, nullable=False)
	entity_code     = sq.Column(sq.Unicode(256), nullable=False)
	data            = sq.Column(sq.PickleType, nullable=True)


##	##Shot.media = sq.orm.relationship(whore('Media'), back_populates='shot', lazy=_config.lazy_load['Shot.media'])
##	##Media.shot = sq.orm.relationship(whore('Shot'), back_populates='media', lazy=_config.lazy_load['Media.shot'])
##	##Media.shot_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Shot.id')))
##
##	for shot in (Project, User, Asset, Assetfile, Sequence, Shot, Task, Version):
##		Name = shot.__tablename__
##		name = shot.__tablename__.lower()
##		shot._thumbnail2 = sq.orm.relationship(whore('Thumbnail'),
##			                                 back_populates = name,
##			                                 uselist = False,
##			                                 primaryjoin = 'Thumbnail.%s_id==%s.id' % (name, Name),
##			                                 lazy = 'subquery')
##		setattr(Thumbnail, name,
##			    sq.orm.relationship(whore(Name),
##			                        back_populates='_thumbnail2',
##			                        primaryjoin = 'Thumbnail.%s_id==%s.id' % (name, Name),
##			                        lazy='select'))
##		setattr(Thumbnail, name+'_id',
##			    sq.Column(sq.Integer, sq.ForeignKey(whore(Name+'.id'))))




##class TakeImseq(_base.DeclarativeBase):
##	__tablename__ =  whore('TakeImseq')
##
##	id  = sq.Column(sq.Integer, primary_key = True)
##	code         = sq.Column(sq.String(256))
##	takename     = sq.Column(sq.String(64))
##	status       = sq.Column(sq.String(16))
##	framecount   = sq.Column(sq.Integer)
##	start        = sq.Column(sq.Integer)
##	end          = sq.Column(sq.Integer)
##	location     = sq.Column(sq.String(64))
##	missing_frames = sq.Column(sq.String(2048))
##	missing_frames_count = sq.Column(sq.Integer)
##	modified     = sq.Column(sq.DateTime)
##	updated      = sq.Column(sq.DateTime)
##	path         = sq.Column(sq.String(256))
##	take_num     = sq.Column(sq.Integer)
##	layer        = sq.Column(sq.String(16))
##	version      = sq.Column(sq.String(16))
##	custom       = sq.Column(sq.String(8))
##
##	# one to one: Take - TakeImseq
##	take_id = sq.Column(sq.Integer, sq.ForeignKey('Take.id'))
##
##	@property
##	def code(self):
##		return self.path



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

##class WorkDay(EntityBase, DeclarativeBase):
##	__tablename__ =  whore('WorkDay')
##
##	date     = sq.Column(sq.Date, nullable=False)
##	username = sq.Column(sq.Unicode(64), nullable=True)
##
##	def __init__(self, date=None, user=None, **kwargs):
##		kwargs['code'] = '%s/%s' % (user.code, date)
##		super(WorkDay, self).__init__(date=date, user=user, **kwargs)
##
##
##
##class WorkEntry(EntityBase, DeclarativeBase):
##	__tablename__ =  whore('WorkEntry')
##
##	date         = sq.Column(sq.Date, nullable=True)
##	projectname  = sq.Column(sq.Unicode(64), nullable=True)
##	client       = sq.Column(sq.Unicode(64), nullable=True)
##	taskname     = sq.Column(sq.Unicode(64), nullable=True)
##	seconds      = sq.Column(sq.Integer)
##	seconds_without_timer = sq.Column(sq.Integer)
##	harvest_id   = sq.Column(sq.Integer)
##	username     = sq.Column(sq.Unicode(64), nullable=True)
##	timetracker_id = sq.Column(sq.Integer)
##
##	def __init__(self, date=None, project=None, user=None, **kwargs):
##		projectname = kwargs.pop('projectname', None) \
##		    or (project and project.code or '')
##		username = kwargs.pop('username', None) \
##		    or (user and user.code or '')
##		code = '%s/%s/%s' % (projectname, username, date)
##		super(WorkEntry, self).__init__(code=code,
##		                               date=date,
##		                               project=project,
##		                               projectname=projectname,
##		                               user=user,
##		                               username=username,
##		                               **kwargs)
##
##"""
##WorkDay.work = sq.orm.relationship('WorkEntry', back_populates='day', lazy='subquery')
##WorkEntry.day_id = sq.Column(sq.Integer, sq.ForeignKey('WorkDay.id'))
##WorkEntry.day    = sq.orm.relationship('WorkDay',
##                                  #primaryjoin='WorkEntry.user_id==User.id',
##                                  back_populates='work',
##                                  lazy='subquery')
##
### ------------------------------------
##
### WorkEntry < > Project
### Note: Project only relates to WorkEntry, not WorkDay, since you may work on
### several projects in one day
##
##
##Project.work = sq.orm.relationship('WorkEntry',
##                                  primaryjoin='WorkEntry.project_id==project.id',
##                                  back_populates='Project')
##
##WorkEntry.project_id = sq.Column(sq.Integer, sq.ForeignKey('project.id'))
##WorkEntry.project    = sq.orm.relationship('Project',
##                                  primaryjoin='WorkEntry.project_id==project.id',
##                                  back_populates='work',
##                                  lazy='subquery')
##
### ------------------------------------# user relations
##
### WorkEntry < > User
##User.work = sq.orm.relationship('WorkEntry',
##                                primaryjoin='WorkEntry.user_id==User.id',
##                                back_populates='User')
##
##WorkEntry.user_id = sq.Column(sq.Integer, sq.ForeignKey('User.id'))
##WorkEntry.user    = sq.orm.relationship('User',
##                                        primaryjoin='WorkEntry.user_id==User.id',
##                                        back_populates='work',
##                                        lazy='subquery')
##
### WorkDay < > User
##User.WorkDays = sq.orm.relationship('WorkDay',
##                                    primaryjoin='WorkDay.user_id==User.id',
##                                    back_populates='User')
##WorkDay.user_id = sq.Column(sq.Integer, sq.ForeignKey('User.id'))
##WorkDay.user    = sq.orm.relationship('User',
##                                      primaryjoin='WorkDay.user_id==User.id',
##                                      back_populates='WorkDays',
##                                      lazy='subquery')
##"""

# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
def __many_to_many():pass

##class x_Shot_Asset(DeclarativeBase):
##	__tablename__ = 'x_Shot_Asset'
##	Shot_id = sq.Column(sq.Integer)
##	Asset_id = sq.Column(sq.Integer)

from sqlalchemy.ext.associationproxy import association_proxy

class Shot2(EntityBase, DeclarativeBase):
	__tablename__ = 'Shot2'
	#id = sq.Column(sq.Integer, primary_key=True)
	#code = sq.Column(sq.String(64))

	# association proxy of "ShotAssetLinks" collection
	# to "asset" attribute
	assets = association_proxy('asset_links', 'asset')

	def __init__(self, code):
		self.code = code

	def __repr__(self):
		return 'Shot2(%s)' % repr(self.code)


class Asset2(EntityBase, DeclarativeBase):
	__tablename__ = 'Asset2'
	#id = sq.Column(sq.Integer, primary_key=True)
	#code = sq.Column(sq.String(64))
	shots = association_proxy('shot_links', 'shot')

	def __init__(self, code):
		self.code = code

	def __repr__(self):
		return 'Asset(%s)' % repr(self.code)



class ShotAssetLink(DeclarativeBase):
	__tablename__ = 'ShotAssetLink'
	shot_id = sq.Column(sq.Integer, sq.ForeignKey('Shot2.id'), primary_key=True)
	asset_id = sq.Column(sq.Integer, sq.ForeignKey('Asset2.id'), primary_key=True)

	special_key = sq.Column(sq.String(50))

	# bidirectional attribute/collection of "user"/"ShotAssetLinks"
	shot = sq.relationship(Shot2,
	                       backref=sq.backref("asset_links",
	                                          cascade="all, delete-orphan")
	                       )

	# reference to the "Asset" object
	asset = sq.relationship(Asset2,
	                        backref=sq.backref("shot_links",
	                                           cascade="all, delete-orphan")
	                        )

	def __init__(self, asset=None, user=None, special_key=None):
		self.user = user
		self.asset = asset
		self.special_key = special_key



# whore whore whore
x_Shot_Asset     = sqh.setup_many_to_many(Shot,     Asset,    lazy='select')
#                                          jointable=x_Shot_Asset)
x_Sequence_Shot  = sqh.setup_one_to_many(Sequence,  Shot)
x_Scene_Shot     = sqh.setup_one_to_many(Scene,     Shot)
x_Sequence_Asset = sqh.setup_many_to_many(Sequence, Asset,    lazy='select')
x_Scene_Asset    = sqh.setup_many_to_many(Scene,    Asset,    lazy='select')
x_Asset_Element  = sqh.setup_many_to_many(Asset,    Element,  lazy='select') # todo: not lazy on Element side
x_Sequence_Element=sqh.setup_many_to_many(Sequence, Element,  lazy='select') # todo: not lazy on Element side
x_Scene_Element  = sqh.setup_many_to_many(Scene,    Element,  lazy='select') # todo: not lazy on Element side
x_Shot_Element   = sqh.setup_many_to_many(Shot,     Element,  lazy='select') # todo: not lazy on Element side
x_Project_User   = sqh.setup_many_to_many(Project,  User,     lazy='select')
x_Task_User      = sqh.setup_many_to_many(Task,     User,     lazy_first='subquery', lazy_second='select')
#x_Shot_Take      = sqh.setup_many_to_many(Shot,     Take,     lazy='select')

##x_Note_Project    = sqh.setup_many_to_many(Tag,      Project,  lazy='select')
#x_Note_Recipient  = sqh.setup_many_to_many(Note,      Recipient, lazy='subquery')
x_Note_Asset      = sqh.setup_many_to_many(Note,      Asset,    lazy='select')
x_Note_Sequence   = sqh.setup_many_to_many(Note,      Sequence, lazy='select')
x_Note_Scene      = sqh.setup_many_to_many(Note,      Scene,    lazy='select')
x_Note_Shot       = sqh.setup_many_to_many(Note,      Shot,     lazy='select')
x_Note_Element    = sqh.setup_many_to_many(Note,      Element,  lazy='select')
#x_Note_Take       = sqh.setup_many_to_many(Note,      Take,     lazy='select')
x_Note_Task       = sqh.setup_many_to_many(Note,      Task,     lazy='select')
##x_Note_Recipients = sqh.setup_many_to_many(Note, User,
##                                    first_attr = 'received_notes',
##                                    second_attr = 'recipients',
##                                    secondary_table_name = 'x_Note_Recipients',
##                                    lazy_first = 'subquery',
##                                    lazy_second = 'select',
##                                    prnt=True)


x_Tag_Project    = sqh.setup_many_to_many(Tag,      Project,  lazy='select')
x_Tag_User       = sqh.setup_many_to_many(Tag,      User,     lazy='select')
x_Tag_Asset      = sqh.setup_many_to_many(Tag,      Asset,    lazy='select')
x_Tag_Assetfile  = sqh.setup_many_to_many(Tag,      Assetfile,lazy='select')
x_Tag_Sequence   = sqh.setup_many_to_many(Tag,      Sequence, lazy='select')
x_Tag_Scene      = sqh.setup_many_to_many(Tag,      Scene,    lazy='select')
x_Tag_Shot       = sqh.setup_many_to_many(Tag,      Shot,     lazy='select')
#x_Tag_Take       = sqh.setup_many_to_many(Tag,      Take,     lazy='select')
x_Tag_Task       = sqh.setup_many_to_many(Tag,      Task,     lazy='select')
#x_Tag_Version    = sqh.setup_many_to_many(Tag,      Version,  lazy='select')

#x_Project_Crew = sqh.setup_many_to_many(Project, Crew,  lazy='select')

##x_Project_Director = sqh.setup_many_to_many(Project, User,
##                                    'director', 'projects_director',
##                                    'x_Project_Director', lazy='select')
##x_Project_ArtDirector = sqh.setup_many_to_many(Project, User,
##                                    'art_director', 'projects_art_director',
##                                    'x_Project_ArtDirector', lazy='select')
##x_Project_ProductionManager = sqh.setup_many_to_many(Project, User,
##                                            'project_manager', 'projects_project_manager',
##                                            'x_Project_ProductionManager', lazy='select')

# ------------------------------------------------------------------------------

TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset]
# Project,
for table in TASKABLE_ENTITIES:
	#sqh.setup_one_to_many(Task, table)
	Name = whore(table.__tablename__)
	name = table.__tablename__.lower()
	#lazy = ('select','subquery')[name in ('shot', 'asset')]
	lazy = 'select'
	table.tasks = sq.orm.relationship(whore('Task'), back_populates=name, lazy=lazy)
	setattr(Task, name+'_id', sq.Column(sq.Integer, sq.ForeignKey(Name+'.id')))
	setattr(Task, name,       sq.orm.relationship(Name, back_populates='tasks', lazy=lazy))

### one to many
##NOTABLE_ENTITIES = [Scene, Shot, Task]
### Project,
##for table in NOTABLE_ENTITIES:
##	Name = whore(table.__tablename__)
##	name = table.__tablename__.lower()
##	lazy = 'select'
##	#if table==Task:
##	#	lazy = 'subquery'
##	table.notes2 = sq.orm.relationship(whore('Note'), back_populates=name+'2', lazy=lazy)
##	setattr(Note, name+'_id2', sq.Column(sq.Integer, sq.ForeignKey(Name+'.id')))
##	setattr(Note, name+'2',   sq.orm.relationship(Name, back_populates='notes2', lazy=lazy))


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


TABLES = {
    'Project': Project,
    'User': User,
    #'WorkDay': WorkDay,
    #'WorkEntry': WorkEntry,
    'Asset': Asset,
    'Assetfile': Assetfile,
    'Element': Element,
    'Note': Note,
    'Reply': Reply,
    'Recipient': Recipient,
    'Sequence': Sequence,
    'Scene': Scene,
    'Shot': Shot,
    'Task': Task,
    'Tag': Tag,
    'Media': Media,
    'Version': Version,
    #'Take': Take
}

_PROJECTABLE = [t for t in TABLES.values() if issubclass(t, ProjectLink_mixin)]

# HMMM, HOW TO NAME THESE
"""
THINGS THAT EXIST ON DISK:
Project, Asset, Assetfile, Element, Sequence, Scene, Shot, Media, Version

META SHIT:
User, Note, Reply, Recipient, Tag, Task
"""
# ------------------------------------------------------------------------------

# install events
for cls in (TABLES.values()):
	for k in cls.__table__._columns._data.keys():
		sqlalchemy.event.listen(getattr(cls, k), 'set', _events.set,
	                            retval=True, active_history=False, propagate=True)



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


def set_sqlite_session(database = 'sqlite',
                       in_memory = True,
                       dbpath = _config.SQLITE_PATH,
                       echo = True,
                       create = True,
                       test_db = False,
                       events = False):
	'''Creates a new SqlALchemy session that will be used by all model classes.
	This is mainly for unit testing.'''

	if _config.PRINT_SESSION_ID:
		print 'current', str(Project._SESSION).split(' ')[-1][:-1]

	import qshot.sql.session
	SESSION = qshot.sql.session.setup_database(
	    database, in_memory, dbpath, echo, create, test_db)

	if _config.PRINT_SESSION_ID:
		print '\n\nset', str(SESSION).split(' ')[-1][:-1]

	for table in TABLES.values():
		table._SESSION = [SESSION]

	# EventLog usually has its own session, but use same session when testing with sqlite
	# TODOTODOTODO: Events MUST work with sqlite unittesting
	_events.NO_EVENTS = events

	return SESSION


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

	tm

def basj():

	#Task.find(Task.projectname==u'solan', Task.step=='comp')

	lazyload = sq.orm.lazyload
	joinedload = sq.orm.joinedload
##	tm = time.time()
##	projects = Project.query().all()
##	projects = dict((e.code, e) for e in projects)
##	prinxt '%04d PROJECTS'%len(projects), time.time()-tm

##	tm = time.time()
##	shots1 = Shot.find(Shot.project==projects['big_buck_bunny'])
##	prinxt '%04d SHOTS bunny'%len(shots1), time.time()-tm

	tm = time.time()
	shots2 = Shot.find(Shot.projectname=='solan')
	print '%04d SHOTS solan'%len(shots2), time.time()-tm
	shots2x = [s.extract() for s in shots2]

	tm = time.time()
	shots3 = Shot.find(Shot.project==projects['pelle2'])
	print '%04d SHOTs pelle'%len(shots3), time.time()-tm

	tm = time.time()
	shots4 = Shot.find(Shot.project==projects['solan'],
	                   joinedload=['tasks','versions'])
	print '%04d SHOTS solan +v'%len(shots4), time.time()-tm



	tm = time.time()
	users_default = dict((u.name, u)  for u in User.query().all())
	print '%04d USERS'%len(users_default), time.time()-tm
	#users_default['Are Austnes'].tasks

	tm = time.time()
	tasks1 = Task.query().filter(Task.projectname==u'solan', Task.step=='comp').all()
	print '%04d TASKS'%len(tasks1), time.time()-tm


##	tm = time.time()
##	tasks2 = Task.query().filter(Task.projectname==u'solan', Task.step=='comp')\
##	    .options(joinedload('users')).options(joinedload('Shot')).all()
##	prinxt '%04d TASKS'%len(tasks1), time.time()-tm
##	tm


##	tasks2 = Task.query().filter(Task.projectname=='solan', Task.step=='comp')\
##	    .options(joinedload('users')).all()
##
##	tasks = Task.find(Task.projectname=='solan', Task.step=='comp')
##	userss = dict((u.name, u) for u in users)
##	tasks = dict((u.name, u) for u in users)
##	users

if __name__=='__main__':
	basj()
	#users = User.find()
##	Task.find(Task.projectname=='big_buck_bunny')
##	prj = Project.find_one(Project.code=='pelle2')
##	prjx = prj.extract()
##	projects = Project.query().all()
##	users = User.query().all()
##
##	U = User
##	uuuu = User.find_columns([U.id, U.name, U.code], None, U.id)
##
##	projects = [x.extract() for x in projects]
##	users = [x.extract() for x in users]
##
##	#from qshot.lib
##	#filter(User.id==12)
##
##	u = User(u'æøåÆØÅü', firstname=u'sdsdsdd')
##	u.session.add(u)
##	u.session.commit()
##
##	uuuu = User.find_columns([U.id, U.name, U.code], None, U.id)
##	uuuuuuuu = uuuu[-1]
##
##	import time
##	tm = time.time()
##	users = User.query().all()
##	users = dict((u['id'], u.extract()) for u in users)
##	prinxt 'users full query', round(time.time()-tm, 5)
##
##	usr
####	seq = Sequence('sq1')
####	scn = Scene('sc1')
####	scn.sequence = seq
####	seq