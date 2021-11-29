# -*- coding: utf-8-*-
from __future__ import print_function
from qsix import *
Str2 = Unicode
from six import integer_types

__all__ = ['Activity', 'Asset', 'Assetfile', 'Audiofile', 'Candidate', 'Computer',
           'Config', 'Media', 'Movie', 'Note', 'Project', 'ProjectFile', 'PublishEvent',
           'Reply', 'Retired', 'Scene', 'Sequence', 'Shot', 'Shotgroup', 'Take', 'Task',
           'Thumbnail', 'User', 'Version', 'CustomColumn', 'ColumnSchema', 'ProcessedEvent',
           'TABLES', 'TASKABLE_ENTITIES', 'TABLE_IDS']

# -----------------------------------------------------------------------------
import os, time, sys
import datetime as dt
import warnings

import sqlalchemy
import qshot
from qshot.lib.helpers import str_safe as _str_safe
import qshot.lib.qpath as _qpath
import qshot.gui.tooltips as tooltips

from qshot.sql import capitalize as cap
from qshot.sql import lowercase as low
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql._sqlalchemy_imports import not_, and_, or_, NOT, AND, OR
from sqlalchemy import DECIMAL, Date, TIMESTAMP
_DEFERRED = sq.deferred

from qshot.sql import LAZYLOAD as _LAZYLOAD
import qshot.sql.base as _b
from base import DeclarativeBase, Base
import events as _events
import helpers as sqh
from qshot.entities.version.model import Version

_noevents = {'no_events': True}

import warnings as _warnings
_warnings.filterwarnings('ignore',
                         '^Unicode type received non-unicode bind param value',
                         sqlalchemy.exc.SAWarning)

# -----------------------------------------------------------------------------

def commit(events=None):
	_b.EntityBase.commit(events)

class Project(_b.EntityBase, DeclarativeBase,
              _b.Thumbnail_mixin):
	"""
	The Project entity is the center of the pipeline. Almost all entities except
	``User`` are children of projects.
	"""
	__tablename__ =  cap('Project')
	_cache_columns = ('code', 'name', 'id', 'technique', 'project_type', 'path_root', 'status',
					  'fps', 'resolution', '_thumbnail', 'properties', 'path_unc', 'maya_version')

	# main data
	name         = sq.Column(sq.Unicode(256),   nullable=True)
	client       = sq.Column(sq.Unicode(256),   nullable=True)
	project_type = sq.Column(sq.String(32),     default='')
	technique    = sq.Column(sq.String(32),     default='')
	status       = sq.Column(sq.String(32),     default='')
	description  = sq.Column(sq.Unicode(2000))
	tag_str      = sq.Column(sq.Unicode(512),   default=u'')
	properties   = sq.Column(sq.Unicode(2048),  default=u'')
	fm           = sq.Column(sq.Integer,        nullable=True, doc='ID of corresponding entry in FileNaker')

	# production info
	start_date   = sq.Column(sq.Date) # default can't be '' because SqLite will fail
	due_date     = sq.Column(sq.Date) # default can't be '' because SqLite will fail
	year         = sq.Column(sq.Integer,         default=dt.datetime.now().year)
	agency       = sq.Column(sq.Unicode(256),    nullable=True)
	pitch        = sq.Column(sq.Boolean,         nullable=True)

	# tech
	resolution   = sq.Column(sq.String(32))
	fps          = sq.Column(sq.Integer,         nullable=True)

	# credits - deprecating most of these
	credits           = sq.Column(sq.Unicode(2345))
	crew_director     = sq.Column(sq.Unicode(64),   nullable=True)
	crew_art_director = sq.Column(sq.Unicode(64),   nullable=True)
	crew_producer     = sq.Column(sq.Unicode(64),   nullable=True)
	crew_supervisor   = sq.Column(sq.Unicode(64),   nullable=True)
	crew_production_manager = sq.Column(sq.Unicode(64))

	# paths
	path_root           = sq.Column(sq.Unicode(256), default=u'',
									doc=tooltips.ProjectColumns.path_root.replace('\n', ' '))
	path_unc            = sq.Column(sq.Unicode(256), default=u'',
									doc=tooltips.ProjectColumns.path_unc.replace('\n', ' '))

	path_movie          = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_online         = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_offline        = sq.Column(sq.Unicode(256), default=u'') #uc - nonull
	path_root_exists    = sq.Column(sq.Boolean, default=False)
	path_movie_exists   = sq.Column(sq.Boolean, default=False)

	maya_version         = sq.Column(sq.String(16), default='',
									 doc=tooltips.ProjectColumns.maya_version.replace('\n', ' '))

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
		"""Update ``projectname`` value on all entitities that are linked to this project"""
		# This is quite risky, but should work. Here's some code to do the same thing manually:
		"""
		from qshot.sql.model import Project, _PROJECTABLE
		OLD_NAME = 'qshot_test_project'
		NEW_NAME = 'fleskekaninen'
		project = Project.find_one(Project.code==OLD_NAME)

		#count =
		for tbl in sorted(_PROJECTABLE, key=lambda x: str(x)):
			records = tbl.find(tbl.project_id==project.id,
							   tbl.projectname==OLD_NAME,
							   precommit=False,
							   include_retired=True)
			if records:
				print('Fuckup projectname on %i %ss' % (len(records), tbl.__tablename__.lower()))
			for rec in records:
				rec.projectname = NEW_NAME
		print('')
		project.code = NEW_NAME
		project.commit()
		"""
		if value=='default':
			raise qshot.exc.ArgumentError("A project's code cannot be 'default'")
		old_value = self.code
		if not self.id:
			if not value:
				raise qshot.exc.SchemaError('Project code is empty')
			if not self.name:
				self.name = value

		from qshot.sql.schema import SCHEMA
		import qshot.sql.events as ev
		projectschema = SCHEMA['Project']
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

# =============================================================================

class User(_b.EntityBase, DeclarativeBase,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('User')

	fm            = sq.Column(sq.Integer,        nullable=True, doc='ID of corresponding entry in FileNaker')
	firstname     = sq.Column(sq.String(96),  default='')
	middlename    = sq.Column(sq.Unicode(96), default=u'')
	lastname      = sq.Column(sq.Unicode(96), default=u'')
	shortname     = sq.Column(sq.Unicode(64), default=u'')
	fm_shortname  = sq.Column(sq.Unicode(96), default=u'')
	fm_nickname   = sq.Column(sq.Unicode(96), default=u'')
	#ms_project_name=sq.Column(sq.Unicode(64))
	aliases       = sq.Column(sq.Unicode(256),
	                          default=u'', nullable=False,
	                          doc=('Alternative ways name may be written - '
	                               'to help us resolve users from text entries. '
	                               'Watch out for duplicates!'))
	name_os       = sq.Column(sq.Unicode(256),
	                          default=u'',
	                          doc=('User name in Active Directory - or similar on Linux/Mac.'))
	login         = sq.Column(sq.String(256),
	                          default='',
	                          doc=('Login name in Active Directory - or similar on Linux/Mac.'))
	employee_id   = sq.Column(sq.Integer)
	name          = sq.Column(sq.Unicode(77), default=u'')
	active        = sq.Column(sq.Boolean,     default=1)
	assign_tasks  = sq.Column(sq.Boolean,     default=1)
	qshot_user    = sq.Column(sq.Boolean,     default=1)
	email         = sq.Column(sq.String(64),  default='')
	email_private = sq.Column(sq.String(64),  default='')
	retired       = sq.Column(sq.Boolean,     default=0)
	info          = sq.Column(sq.String(256), default='')
	location      = sq.Column(sq.String(64),  default='')
	phone         = sq.Column(sq.String(16),  default='')
	long_gone     = sq.Column(sq.Boolean,     default=0)
	_read_notes   = sq.Column(sq.String(6666)) # eval
	#shotgun_status= _DEFERRED(sq.Column(sq.String(16)))
	#settings      = sq.Column(sq.PickleType)

	def __repr__(self):
		name = self.login if self.login else (self.shortname if self.shortname else self.code)
		return u"<%s(login='%s', id=%s) at %s>"\
		       % (self.__class__.__name__, self.login, self.id,
		          Str2(hex(id(self)).upper().replace('X', 'x'))[0:-1])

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

# =============================================================================

class Candidate(_b.EntityBase, DeclarativeBase,
                _b.Thumbnail_mixin):
	__tablename__ =  cap('Candidate')
	name              = sq.Column(sq.Unicode(77),     nullable=False)
	email             = sq.Column(sq.String(64),      default='')
	phone             = sq.Column(sq.String(256),      default='') # was 32 - too short for Skype etc
	retired           = sq.Column(sq.Boolean,         default=0)
	job_ad            = sq.Column(sq.Unicode(859) ,   default=u'',  doc='We currently have these positions available')
	category          = sq.Column(sq.Unicode(128) ,   default=u'')
	interest          = sq.Column(sq.Unicode(128) ,   default=u'')
	position          = sq.Column(sq.Unicode(50),     default=u'')
	tagstr            = sq.Column(sq.Unicode(256),   default=u'')
	comment           = sq.Column(sq.Unicode(100),   default=u'')
	strengths         = sq.Column(sq.Unicode(839),   default=u'', doc='Your key strengths')
	main_text         = sq.Column(sq.Text,                         doc='Application text')
	additional_info   = sq.Column(sq.Unicode(1001),  default=u'')
	url_cv            = sq.Column(sq.String(2083),   default='',   doc='Paste a link to your CV or website here')
	url_showreel      = sq.Column(sq.String(2083),   default='',   doc='Paste a separate link to your Show-reel here')
	showreel_password = sq.Column(sq.String(128),    default='',   doc='Show-reel password if necessary')
	submitted         = sq.Column(sq.DateTime)
	from_when         = sq.Column(sq.DateTime,                     doc='From when will you potentially be available?')
	interview         = sq.Column(sq.DateTime,                     doc='Date for job interview')
	nationality       = sq.Column(sq.Unicode(64),    default=u'',  doc='Paste a separate link to your Show-reel here')
	city              = sq.Column(sq.Unicode(128),   default=u'',  doc='City of residence')
	how_find          = sq.Column(sq.Unicode(256),  default=u'',  doc='Finally, please tell us how you came across Qvisten and our job openings')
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

	def __repr__(self):
		return u"%s(code='%s', email='%s', id=%s)"\
	           % (self.__class__.__name__, self.code, self.email, self.id)
	__str__ = __repr__

# ==============================================================================

class Asset(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.Thumbnail_mixin):
	# ALTER TABLE `qshot4`.`asset` DROP COLUMN `set_reuse`, DROP COLUMN `track_shots`, DROP COLUMN `__parents`,
	# DROP COLUMN `__path_thumbnail`,  DROP COLUMN `__path_thumbnail_source`, DROP COLUMN `__sub_assets`, DROP COLUMN `__path_master`;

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
	status      = sq.Column(sq.String(16), default='')
	description = sq.Column(sq.Unicode(9999))
	path_root      = sq.Column(sq.Unicode(256),
		                       doc = 'The path to the main asset folder') # defer
	path_ref       = sq.Column(sq.Unicode(256),
		                       doc =('The path to the main Maya scene that is '
		                             'referenced into animation scenes')) # defer
	url            = sq.Column(sq.String(256),
		                       doc=('Link to web page.')) # defer
	_path_meta     = sq.Column(sq.VARCHAR(666), doc='Decrepating')
	#animatable     = sq.Column(sq.String(256), default=False)

	priority       = sq.Column(sq.Integer, default=50)
	root_exists    = sq.Column(sq.Integer, default=-1, nullable=False)
	root_default   = sq.Column(sq.Integer, default=-1, nullable=False)
	rig_exists     = sq.Column(sq.Integer, default=-1, nullable=False)
	rig_default    = sq.Column(sq.Integer, default=-1, nullable=False)

	@property
	def path_meta(self):
		if self._path_meta:
			return eval(self._path_meta)
		return {'root_exists': None, 'ref_exists': None}

	def set_path_meta(self, path_root=None, path_ref=None):
		# This is stupid: Shouldnt have to look up files on disk when setting
		# Asset path values. Will remove this, but check for side effects first.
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

		self._path_meta = Str2(meta)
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

		# This is stupid: Shouldn't have to look up files on disk when setting
		# Asset path values. Will remove this, but check for side effects first.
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
		return value

# =============================================================================

class Assetfile(_b.EntityBase, DeclarativeBase,
                _b.ProjectLink_mixin,
                _b.Thumbnail_mixin):
	__tablename__ =  'Assetfile' # two caps! case sensitive pain
	name           = sq.Column(sq.Unicode(256), default=u'')
	type           = sq.Column(sq.Unicode(256), default=u'')
	step           = sq.Column(sq.Unicode(16), default=u'')
	status         = sq.Column(sq.Unicode(16), default=u'')
	link_type      = sq.Column(sq.Unicode(32), default=u'')
	format         = sq.Column(sq.Unicode(16), default=u'')
	path           = sq.Column(sq.Unicode(256), default=u'')
	path_origin    = sq.Column(sq.Unicode(256), default=u'')
	file_created   = sq.Column(sq.DateTime, nullable=True)
	file_modified  = sq.Column(sq.DateTime, nullable=True)
	status_changed = sq.Column(sq.DateTime, nullable=True)
	status_changed_by = sq.Column(sq.Unicode(128), default=u'')
	file_size      = sq.Column(sq.Integer, nullable=True)
	file_size_pretty = sq.Column(sq.Unicode(256), default=u'')
	comment        = sq.Column(sq.VARCHAR(6666), default=u'')
	link_code      = sq.Column(sq.Unicode(256), default=u'')
	frame          = sq.Column(sq.Integer, nullable=True)
	version        = sq.Column(sq.Unicode(256), default=u'')
	data           = sq.Column(sq.PickleType)
	show_in_project_gallery = sq.Column(sq.Boolean, default=0)
	tagstr         = sq.Column(sq.Unicode(512), default=u'')
	##
	##	element = sq.orm.relationship('Element',
	##								  backref='gallery_files',
	##								  primaryjoin='Assetfile.element_id==Element.id',
	##								  lazy=True)
	##	element_id = sq.Column(sq.Integer, sq.ForeignKey('Element.id'))
	####
	######	element2, element_id2 = one_to_many_2021('Assetfile', 'Element', 'gallery_files2')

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

if qshot._ELEMENTS:
	class Element(_b.EntityBase, DeclarativeBase,
				  _b.ProjectLink_mixin,
				  _b.Thumbnail_mixin):
		__tablename__ = 'Element'

		name = sq.Column(sq.Unicode(256))

		PISSETRYNE  = sq.Column(sq.Unicode(256), default=u'')
		element_type= sq.Column(sq.Unicode(256), default=u'')
		subtype     = sq.Column(sq.Unicode(2000), default=u'')
		tagstr      = sq.Column(sq.Unicode(2000), default=u'')
		status      = sq.Column(sq.String(16), default='')
		description = sq.Column(sq.Text)
		url         = sq.Column(sq.String(256),
								   doc=('Link to web page.')) # defer

		# code is absolute path to file; path_base is project relative
		#path_root      = sq.Column(sq.Unicode(256))
		path_base     = sq.Column(sq.String(256))
		#master        = sq.Column(sq.Boolean)

		source_in = sq.Column(sq.Integer)
		source_out= sq.Column(sq.Integer)
		head      = sq.Column(sq.Integer)
		tail      = sq.Column(sq.Integer)

# =============================================================================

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

# =============================================================================

class Computer(_b.EntityBase, DeclarativeBase):
	__tablename__ =  'Computer'
	name                = sq.Column(sq.String(256),   default='')
	category            = sq.Column(sq.String(32),    default='New Entry')
	device_type         = sq.Column(sq.String(72),    default='')
	primary_owner_name  = sq.Column(sq.String(128),   default='')
	last_login          = sq.Column(sq.String(128),   default='')
	comments            = sq.Column(sq.Unicode(2048), default=u'')
	site                = sq.Column(sq.VARCHAR(128),  default='')
	location            = sq.Column(sq.VARCHAR(128),  default='')
	manufacturer        = sq.Column(sq.String(128),   default='')
	raw_model           = sq.Column(sq.String(128),   default='')
	processor_type      = sq.Column(sq.String(128),   default='')
	human_readable_memory = sq.Column(sq.String(128), default='')
	ip_address          = sq.Column(sq.String(128),   default='')
	last_boot_up_time   = sq.Column(sq.DateTime, info={'no_events': True})
	number_of_processors= sq.Column(sq.Integer,       default=0)
	spiceworks_id       = sq.Column(sq.Integer,       default=0, info={'no_events': True})
	spiceworks_sync     = sq.Column(sq.DateTime)
	qshot               = sq.Column(sq.String(24),    default='')
	qshot_branch        = sq.Column(sq.String(24),    default='master')
	qshot_master             = sq.Column(sq.String(24),    default='')
	qshot_35            = sq.Column(sq.String(24),    default='')
	python              = sq.Column(sq.String(128),   default='')
	python_benchmark    = sq.Column(sq.Float,         default=0.0)
	python_deploy       = sq.Column(sq.String(128),   default='')
	#comprank_group      = sq.Column(sq.Integer,       default=0)
	tagstr              = sq.Column(sq.Unicode(2048), default=u'')
	qube_groups         = sq.Column(sq.String(128),   default='')
	qube_description    = sq.Column(sq.String(128),   default='')
	env_paths           = sq.Column(sq.Unicode(2222), default=u'')
	env_paths_main      = sq.Column(sq.Unicode(2222), default=u'')
	pythonpath          = sq.Column(sq.Unicode(2222), default=u'')
	maya2018            = sq.Column(sq.String(3),     default='')
	maya2019            = sq.Column(sq.String(3),     default='')
	maya2020            = sq.Column(sq.String(3),     default='')
	maya2022            = sq.Column(sq.String(3),     default='')
	rv                  = sq.Column(sq.String(3),     default='')
	linux               = sq.Column(sq.Boolean,       default=0)
	comprank            = sq.Column(sq.Integer,       default=0)
	fm                  = sq.Column(sq.Integer,        nullable=True, doc='ID of corresponding entry in FileNaker')
	fm_note             = sq.Column(sq.String(255),   default='')
	os                  = sq.Column(sq.String(100),   default='')
	gpu                 = sq.Column(sq.String(200),   default='')
	# DELETE FROM eventlog WHERE entity_type = 'Computer' AND attribute_name IN ('last_boot_up_time', 'spiceworks_id')

# =============================================================================

class Sequence(_b.EntityBase, DeclarativeBase,
               _b.ProjectLink_mixin,
               _b.Thumbnail_mixin):
	__tablename__ =  cap('Sequence')
	_force_project = True

	title       = sq.Column(sq.Unicode(256))
	description = sq.Column(sq.Unicode(4000))
	projectname = sq.Column(sq.Unicode(64))
	status      = sq.Column(sq.String(16), default='') # NULL damnit!

	location    = sq.Column(sq.String(888))
	char_names  = sq.Column(sq.String(888))
	tagstr      = sq.Column(sq.Unicode(512), default=u'')

	time_of_day = sq.Column(sq.Unicode(256))
	shot_count  = sq.Column(sq.Integer, nullable=True)
	cut_duration = sq.Column(sq.Integer, nullable=True)
	seconds     = sq.Column(sq.Integer, nullable=True)
	audio          = sq.Column(sq.String(256), default='')
	seq_grouping   = sq.Column(sq.String(256), default='') # hakkebakke
	production_order = sq.Column(sq.Integer, default=0)
	sequence_type = sq.Column(sq.String(32), default=True)
	_note_count = sq.Column(sq.String(256), nullable=True, info={'no_events': True})
	current_step = sq.Column(sq.String(32))


	@sq.orm.validates('audio', 'path_root')
	def _validate_audio(self, key, value):
		if value is None:
			return ''
		return value.replace('\\','/').replace('"','')

	@sq.orm.validates('tagstr')
	def _validate_audio(self, key, value):
		if Str2(value).lower()=='final':
			self.status = 'fin'
		return value

	@property
	def note_count(self):
		try:
			return eval(self._note_count)
		except:
			return {}

	@property
	def note_count(self):
		try:
			return eval(self._note_count)
		except:
			return{}

# =============================================================================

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
sqh.setup_one_to_many(Sequence, Scene)

# =============================================================================

class Shot(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Shot')
	_force_project = True

	id = sq.Column(sq.Integer, primary_key=True, doc="Primary key",
	               info={'no_events': True})

	seqname     = sq.Column(sq.String(64), default='')
	scenename   = sq.Column(sq.String(256), default='')
	title       = sq.Column(sq.String(256), default='')
	description = sq.Column(sq.Unicode(1000), default=u'')
	tagstr      = sq.Column(sq.Unicode(512), default=u'')
	status      = sq.Column(sq.String(64), default='')
	priority    = sq.Column(sq.Integer, default=500)

	# solan
	time_of_day  = sq.Column(sq.String(64), default='')
	location     = sq.Column(sq.String(64), default='')
	# has_dialogue = _DEFERRED(sq.Column(sq.Boolean, default=0)) need this as a custom column on kutoppen
	screenplay   = _DEFERRED(sq.Column(sq.Text, default=u''))

	cut_duration = sq.Column(sq.Integer, default=0)
	cut_in       = sq.Column(sq.Integer, default=0)
	cut_order    = sq.Column(sq.Integer, default=0)
	cut_out      = sq.Column(sq.Integer, default=0)

	##play_in       = sq.Column(sq.Integer, default=0)
	##play_out      = sq.Column(sq.Integer, default=0)

	edit_in      = sq.Column(sq.Integer, default=0)
	edit_out     = sq.Column(sq.Integer, default=0)
	cut_data     = _DEFERRED(sq.Column(sq.PickleType))
	fps          = _DEFERRED(sq.Column(sq.Integer, default=0))
	rotate       = _DEFERRED(sq.Column(sq.Integer, default=0))
	audio        = sq.Column(sq.String(256), default='')
	audio_offset = sq.Column(sq.Integer, default=0)

	dialogue           = sq.Column(sq.Unicode(1000), default=u'')
	dialogue_english   = sq.Column(sq.Unicode(1000), default=u'')

	# solan 3 only
	if 'dev' not in __file__.lower():
		parent_id = sq.Column(sq.Integer, sq.ForeignKey(id),
							  doc = ('Id of shot that this one is a child of.'))
		_cache_parent_child = sq.Column(sq.String(1024), default='',
							  doc = ('Cached shot/parent info. Doing joined queries on'
									 ' shot to shot relationships is exteremely slow,'
									 ' so we cache the data for display in gui.'))
		parent = sq.orm.relation('Shot', remote_side=[id], backref="children", lazy='select')

	# path_root = _DEFERRED(sq.Unicode(256)) # Only knerten_02 knerten_03 big_buck_bunny
	sec_per_day        = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled seconds per day'})

	# GODDAMN IDIOT! 2018-11-02
	##if not qshot._CUSTOM_COLUMNS:
	## The remaining are stop motion columns. We'll just hide most of them in Qshot 3
	sm_passes          = sq.Column(sq.Unicode(400),  default=u'', info={'name': 'Layers'})
	sm_notes           = sq.Column(sq.Unicode(800),  default=u'', info={'name': 'Comments'})
	sm_anim            = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Anim Comments'})
	sm_set             = sq.Column(sq.Unicode(512),  default=u'', info={'name': 'Set Notes'})
	#sm_prop_anim       = sq.Column(sq.Unicode(256),  default=u'') solan2
	##sm_puppet_count    = sq.Column(sq.Integer,       default=0)
	sm_rig             = sq.Column(sq.Unicode(1111), default=u'', info={'name': 'Rig notes'})
	sm_camera          = sq.Column(sq.Unicode(260),  default=u'', info={'name': 'Camera notes'})

	# sm_moco: used a little bit on Hakkebakke, and for storing lenses on Knerten 4.
	# Used for storing camera info from previz on Hakkebakke
	sm_moco            = sq.Column(sq.Unicode(200), default=u'', info={'name': 'Cam Move'})
	sm_framing         = sq.Column(sq.Unicode(8),   default=u'', info={'name': 'Cam Framing'})
	sm_focuspull       = sq.Column(sq.Boolean,      default=False, info={'name': 'Focus Pull'})
	sm_focallength     = sq.Column(sq.Float,        default=0, info={'name': 'Focal Length'})
	sm_cameradata      = _DEFERRED(sq.Column(sq.Text, doc='Maya camera data as json')) # Kardemommeby only

	sm_vfx             = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Vfx Notes'})
	sm_mattepaint      = sq.Column(sq.Unicode(256),  default=u'', info={'name': 'Matte Paint'})
	slatenames         = sq.Column(sq.Unicode(128),  default=u'', info={'no_events': True})
	slate_count        = sq.Column(sq.Integer,       default=0)
	var_groom          = sq.Column(sq.Unicode(2048), default=u'')
	var_look          = sq.Column(sq.Unicode(2048), default=u'')

##		sm_custom_light    = sq.Column(sq.Unicode(128),  default=u'') # hardly used at all
##		sm_shoot_comment   = _DEFERRED(sq.Column(sq.Unicode(32), default=u''))
##
	vfx_chromakey      = sq.Column(sq.Boolean, default=False)
	vfx_mattepainting  = sq.Column(sq.Boolean, default=False)
	vfx_setextension   = sq.Column(sq.Boolean, default=False)
	vfx_rigremoval     = sq.Column(sq.Boolean, default=False)
	vfx_tracking       = sq.Column(sq.Boolean, default=False)
	vfx_roto           = sq.Column(sq.Boolean, default=False)
##		vfx_backdrop       = sq.Column(sq.Boolean, default=False)
##		vfx_cg             = sq.Column(sq.Boolean, default=False)
##		vfx_prep           = sq.Column(sq.Boolean, default=False)
##		vfx_comp           = sq.Column(sq.Boolean, default=False)
##		vfx_deflicker      = sq.Column(sq.Boolean, default=False)
##		vfx_5k             = sq.Column(sq.Boolean, default=False)
##
##		sec_per_day        = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled seconds per day'})
##		#sec_per_day_layout = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled seconds per day (layout)'})
##		#sched_setup_time   = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled setup time'})
##		#sched_light_time   = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled lighting time'})
##		sched_unit         = sq.Column(sq.Integer,  info={'name': 'Scheduled unit'})
##		sched_date         = sq.Column(sq.DateTime, info={'name': 'Scheduled date'})
##		sched_anim         = sq.Column(sq.String(32), default='', info={'name': 'Scheduled anmator'})
##		sched_dop          = sq.Column(sq.String(32), default='', info={'name': 'Scheduled cinematographer'})
##		shoot_started      = sq.Column(sq.DateTime)
##		shoot_finished     = sq.Column(sq.DateTime)
##		shoot_week         = sq.Column(sq.Integer)
##		comp_week          = _DEFERRED(sq.Column(sq.Integer))
##		audio_created      = _DEFERRED(sq.Column(sq.Date))
##		xsheet_created     = _DEFERRED(sq.Column(sq.Date))
##		xsheet_audio_offset= _DEFERRED(sq.Column(sq.Integer))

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
			# Bad idea! None + 123 will fail. Should set to 0, but think about
			# side effects first
			self.cut_duration = None
		# todo: Run api.set_seq_length here (might be slow if making a lot of changes)

	@sq.orm.validates('sched_unit')
	def _validate_sched_unit(self, key, value):
		if isinstance(value, (int, Long)) and value < 0:
			value = None
		return value

	@sq.orm.validates('_cache_parent_child')
	def _validate_cache_parent_child(self, key, value):
		## print '_cache_parent_child', self, "'%s'" % value
		return value

	# Removed validators for parent/subshots from here. They're broken in
	# Qshot 3, and we don't need them at the moment. Was used a lot on Solan
	# 3, but nothing else. You can find the latest version of the code in it
	# commit 97662956447414d846aa287cbafd59374e7b8d0f

	@property
	def seconds(self):
		if self.cut_duration not in (None, '') and self.project:
			fps = self.project.fps or qshot.constants.FPS_DEFAULT
			import qshot.lib.helpers as h
			return h.seconds_to_string(float(self.cut_duration) / fps)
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
			tags = map(Unicode.lower, self.tagstr.split(qshot.constants.TAG_SEPARATOR))
			if value.lower() not in tags:
				self.tagstr += qshot.constants.TAG_SEPARATOR+value

	def add_metadata(self, key, value):
		if not key and isinstance(value, dict):
			# replace existing metadata
			for k, v in value.items():
				types = [Basestring, int, Long, float, dt.date, dt.datetime]
				#(basestring, int, float, long dt.date, dt.datetime)
				if v is not None \
				   and not isinstance(v, types):
					value[k] = Str2(v)
			self._metadata = Unicode(value)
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
		# This doens;t belog here at all!
		if self.audio:
			if ':' in self.audio:
				return self.audio
			else:
				return os.path.join(self.project.path_root, self.audio)
		return None

	@property
	def anim_days(self):
		if self.cut_duration and self.sec_per_day:
			return (self.cut_duration / self.project.fps or qshot.constants.FPS_DEFAULT) / self.sec_per_day
		return 0

class Shotgroup(_b.EntityBase, DeclarativeBase,
                _b.ProjectLink_mixin):
	__tablename__ =  cap('Shotgroup')
	name = sq.Column(sq.String(256))
	count = sq.Column(sq.Integer)
	shotnames = sq.Column(sq.String(256))
sqh.setup_one_to_many(Shotgroup,  Shot)

class Slate(_b.EntityBase, DeclarativeBase,
			_b.ProjectLink_mixin,
			_b.Thumbnail_mixin):
	__tablename__ = 'Slate'

	name = sq.Column(sq.String(256))
	shortname = sq.Column(sq.String(256))
	status    = sq.Column(sq.String(16), default='new')
	tagstr    = sq.Column(sq.Unicode(512), default=u'')
	shot_tags = sq.Column(sq.Unicode(2000), default=u'')
	comment   = sq.Column(sq.Unicode(2048))

	# unit setup
	unit = sq.Column(sq.String(32), doc='For stop motion, the studio unit where shooting was done', default='')
	setup = sq.Column(sq.String(256), doc=('For stop motion, the setup of sets and tracker cameras.'
										  'There may be multiple setups of the same set over the course of production'), default='')

	hdri        = sq.Column(sq.String(256), default='')
	moco        = sq.Column(sq.Boolean, default=False)
	time_of_day = sq.Column(sq.Unicode(64), default=u'')

	shoot_start = sq.Column(sq.DateTime) # started
	shoot_end   = sq.Column(sq.DateTime) # finished

	assetnames  = sq.Column(sq.String(1024), default='')
	seqnames    = sq.Column(sq.String(1024), default='')
	shotnames   = sq.Column(sq.String(1024), default='')
	takenames   = sq.Column(sq.String(1024), default='', info={'no_events': True})

	seqcount    = sq.Column(sq.Integer, default=0)
	shotcount   = sq.Column(sq.Integer, default=0)
	takecount   = sq.Column(sq.Integer, default=0, info={'no_events': True})

	animator         = sq.Column(sq.Unicode(32), default=u'')
	lighting_camera  = sq.Column(sq.Unicode(32), default=u'')
	camera_assistant = sq.Column(sq.Unicode(32), default=u'')

	camera        = sq.Column(sq.String(32), default='')
	lens          = sq.Column(sq.String(32), default='')
	focal_length  = sq.Column(sq.Float, default=0)
	focus_dist    = sq.Column(sq.Float, default=0)
	focus_pull    = sq.Column(sq.Boolean, default=False)
	aperture      = sq.Column(sq.String(32), default='')
	rotate        = sq.Column(sq.Integer, default=0)

	##local_shoot   = sq.Column(sq.Boolean, default=False)
	##local_purged  = sq.Column(sq.Boolean, default=False)
	##moved         = sq.Column(sq.Boolean, default=False)
	machine       = sq.Column(sq.VARCHAR(32), default='')
	naming        = sq.Column(sq.Integer, default=0)


	@sq.orm.validates('shots', 'assets', 'sequences', 'takes')
	def _validate_ass_seqs_takes(self, key, value):
		if not getattr(self, '_API_UPDATE_SLATE', None):
			raise qshot.exc.UserError('Assets, sequences and takes must be added to slate by api')
		return value

	##@sq.orm.validates('lens','lighting_camera','camera_assistant','rotate','camera','focus_dist','aperture')
	##def _validate_FUCK(self, key, value):
	##	return value


##	@sq.orm.validates('rotate')
##	def _validate_rotate(self, key, value):
##		for t in self.takes:
##			t.rotate = [0, 180][value]
##		return value

class SmUnitSetup(_b.EntityBase, DeclarativeBase,
				 _b.ProjectLink_mixin,
				 _b.Thumbnail_mixin):
	__tablename__ = 'SmUnitSetup'
	status     = sq.Column(sq.String(16), default='')
	location   = sq.Column(sq.String(128), default='')
	unit       = sq.Column(sq.Integer)
	version    = sq.Column(sq.Integer)
	comments   = sq.Column(sq.Text)
	seqnames   = sq.Column(sq.String(1024), default='')
	seqnames   = sq.Column(sq.String(256), default='')
	slatenames = sq.Column(sq.String(1024), default='')
	slate_count= sq.Column(sq.Integer)
	path       = sq.Column(sq.String(256), default='')

class SmLightSetup(_b.EntityBase, DeclarativeBase,
				   _b.ProjectLink_mixin,
				   _b.Thumbnail_mixin):
	__tablename__ = 'SmLightSetup'
	unit       = sq.Column(sq.Integer)
	status     = sq.Column(sq.String(16), default='')
	location   = sq.Column(sq.String(128), default='')
	time_of_day= sq.Column(sq.String(128), default='')
	version    = sq.Column(sq.Integer)
	comments   = sq.Column(sq.Text)
	seqnames   = sq.Column(sq.String(256), default='')
	slatenames = sq.Column(sq.String(1024), default='')
	slate_count= sq.Column(sq.Integer)
	hdri_path  = sq.Column(sq.String(256), default='')

	@sq.orm.validates('slates')
	def _validate_ass_seqs_takes(self, key, value):
		if not getattr(self, '_API_UPDATE_LIGHTSETUP', None):
			raise qshot.exc.UserError('Cannot set assets, sequences or takes directy on slate')
		return value


# =============================================================================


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
	shot_id    = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))
	shot       = sq.relationship('Shot', backref=sq.backref('audio_file', uselist=False))
	take_id    = sq.Column(sq.Integer, sq.ForeignKey('Take.id'))
	take       = sq.relationship('Take', backref=sq.backref('audio_file', uselist=False))

	@property
	def path(self):
		from qshot import Path
		return Path(os.path.normpath('%s/%s' % (self.path_root, self.path_base)))

# =============================================================================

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
	attached_files = sq.Column(sq.Text)

	@sq.orm.validates('linked_entity_type', 'attachment')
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

	"""
	def link_tasks_to_note(self, tasks, append=False):
		'''Links a list of tasks to the current note'''
		# 2.x/3.0 versions of this method are slightly different - should combine
		if qshot.config.debug2.AUTO_LINK_NOTE_TASKS != 'duplicate_method':
			qshot.RAISE_HELL('link_tasks_to_note')
			return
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

		if hasattr(self, 'DONT_SET_THUMBNAIL'):
			self.set_thumbnail()
		return True

	"""
	def set_task_step(self, step, auto_create_tasks=None):
		if auto_create_tasks is None:
			self._auto_create_tasks = qshot.config.debug2.AUTO_LINK_NOTE_TASKS=='validator'
		else:
			self._auto_create_tasks = auto_create_tasks
		self.step = step
		if qshot.config.debug2.AUTO_LINK_NOTE_TASKS=='validator':
			del self._auto_create_tasks

	@sq.orm.validates('step')
	def _validate_step(self, key, step):
		"""
		Automatically reassign note to corresponding task when step is changed.
		Creates a new task if no task exists with that step.
		"""
		# Oh but what the fuck - linking to tasks as part of the validator broke
		# on Stasjon109, so refactored it to run as a post commit event. But now
		# it works again? We'll see how it goes...
		if (self.linked_entity_type != 'Sequence'
		    and qshot.config.debug2.AUTO_LINK_NOTE_TASKS=='validator'
		    or getattr(self, '_auto_create_tasks', False) is True):
			import qshot.sql._maintenance.set_note_tasks as set_note_tasks
			set_note_tasks.oh_my_god_what_a_mess(self, step)
		return step
		"""
		if qshot.config.debug2.AUTO_LINK_NOTE_TASKS != 'validator':
			return step

		self.DONT_SET_THUMBNAIL =  True
		if not step:
			# set Note.tasks to None if step is None. # Fixme: too much magic?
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
			                  precommit = qshot._NOCOMMIT)
		else:
			raise Exception('not implemented')

		if not linked_ids:
			warnings.warn('No linked entities found')

		if not tasks and getattr(self, '_auto_create_tasks'):
			# Since we know the note's parent entity and the step, we can create
			# any missing tasks. We currently only support creating tasks on a
			# single parent entity, but that be fixed in the future when we start
			# supporting notes with multiple entity links.
			import qshot.api.task as api_task
			task = api._create_task(linked_entities[0],
			                        step = step,
			                        status = 'wtg',
			                        project = self.project,
			                        commit=False)
			tasks = [task]

		self.tasks = tasks

		del(self.DONT_SET_THUMBNAIL)
		# Set thumbnail to same as on task or Asset/Shot
		self.set_thumbnail()
		return step
		"""

	def set_thumbnail(self, attachment=None):
		def equal(ent1, ent2):
			return ent1.thumbnail.get('thumbnail_created_at') \
			       == ent2.get('thumbnail_created_at')
		n = self
		attachment = attachment or n.attachment
		if attachment:
			try:
				from qshot import Path
				import datetime
				attached = eval(attachment)[0][0]
				note_thumb=qshot.thumbnail.extract_thumbnail(n)
				if note_thumb != attached:
					n._thumbnail = Str2(attached)
					return
			except:
				pass
		elif n.tasks and n.tasks[0]._thumbnail:
			n._thumbnail = n.tasks[0]._thumbnail
		elif n.shots:
			if n.versions:
				# This is completely stupid: Setting thumbnail to same as the FIRST
				# version. We usually won't make it this far in any case, as long as
				# auto_create task in enabled while creating note. Or at least I think
				# so... Fix later
				n._thumbnail = n.versions[0]._thumbnail
		elif n.assets:
			if n._thumbnail != n.assets[0]._thumbnail:
				n._thumbnail = n.assets[0]._thumbnail

# =============================================================================

class Reply(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('Reply')

	author         = sq.Column(sq.String(64))
	written_by     = sq.Column(sq.String(10))
	status         = sq.Column(sq.String(16))
	content        = sq.Column(sq.String(4444))
sqh.setup_one_to_many(Note, Reply)

# =============================================================================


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
	oldest_frame  = _DEFERRED(sq.Column(sq.DateTime,
	                                    doc=('The oldest frame in the whole take folder, '
	                                         ' including frames removed by conform.')))
	finished      = sq.Column(sq.DateTime)

	seqname       = sq.Column(sq.String(32), default='')
	shotname      = sq.Column(sq.String(32), default='')
	slatename     = sq.Column(sq.String(32), default='')
	slate_status  = sq.Column(sq.String(32), default='')
	layer         = sq.Column(sq.String(32), default='')
	takenum       = sq.Column(sq.Integer)
	exposures     = sq.Column(sq.Integer)
	status        = sq.Column(sq.String(32), default='')

	length_full   = sq.Column(sq.Integer, doc='Ac') # move solan1 data and deprecate this
	length_real   = sq.Column(sq.Integer, doc='Actual number of frames on disk')
	length_xsheet = sq.Column(sq.Integer, doc='Number of frames in Dragonframe - including retiming')
	#head          = sq.Column(sq.Integer) deprecate 2019-04-24
	#tail          = sq.Column(sq.Integer) deprecate 2019-04-24
	cut_in        = sq.Column(sq.Integer)
	cut_out       = sq.Column(sq.Integer)
	audio         = _DEFERRED(sq.Column(sq.String(256), default=''))
	audio_offset  = _DEFERRED(sq.Column(sq.Integer))

	animator      = sq.Column(sq.Unicode(32), default=u'')
	lighting_camera  = sq.Column(sq.Unicode(32), default=u'')
	camera_assistant = sq.Column(sq.Unicode(32), default=u'')
	camera        = sq.Column(sq.String(32), default='')
	lens          = sq.Column(sq.String(32), default='')
	#iso           = sq.Column(sq.String(32), default='') deprecate 2019-04-24
	aperture      = sq.Column(sq.String(32), default='')
	shutter       = sq.Column(sq.String(32), default='')
	camera_motion = sq.Column(sq.String(32), default='')
	rotate        = sq.Column(sq.Integer, default=0)
	comment       = sq.Column(sq.Unicode(2048))
	# path_base     = sq.Column(sq.String(256), default='') deprecate 2019-04-24
	created       = sq.Column(sq.Boolean)
	local_shoot   = sq.Column(sq.Boolean, default=False)
	local_purged  = sq.Column(sq.Boolean, default=False)
	moved         = sq.Column(sq.Boolean, default=False)
	machine       = sq.Column(sq.VARCHAR(32), default='')
	main          = sq.Column(sq.Boolean)
	#_overrides    = sq.Column(sq.String(256), info={'join': ','}) deprecate 2019-04-24
	tagstr        = sq.Column(sq.Unicode(2000), default=u'')
	cut_in_tc    = _DEFERRED(sq.Column(sq.Integer))
	cut_out_tc   = _DEFERRED(sq.Column(sq.Integer))
	#shoot_day    = sq.Column(sq.Integer) deprecate 2019-04-24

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

	##@sq.orm.validates('shots')
	##def _validate_shot(self, key, value):
	##	if value:
	##		self.shotname = value[0].code
	##	else:
	##		self.shotname = ''
	##	return value

# =============================================================================

class Task(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Task')

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)
		if 'users' not in kwargs:
			# Looks like default value isnt being set
			self.usernames = ''
			self._usernames_debug = 'before_insert 0'

	code = sq.Column(sq.Unicode(2048))
	step        = sq.Column(sq.String(32), default='')
	status      = sq.Column(sq.String(10), default='wtg') # need to count empty, so not null
	status_changed = sq.Column(sq.DateTime, nullable=True, info={'no_events': True})
	status_changed_by = sq.Column(sq.String(62), info={'no_events': True})

	# fixme: is this really unicode
	usernames   = sq.Column(sq.Unicode(128), default=u'')
	start_date  = sq.Column(sq.DateTime, nullable=True)
	due_date    = sq.Column(sq.DateTime, nullable=True)

	bid_days    = sq.Column(sq.Float, nullable=True)
	days_adjust = sq.Column(sq.Float, nullable=True)
	worked      = sq.Column(sq.Float, nullable=True)
	remaining   = sq.Column(sq.Float, nullable=True)

##	bid2        = sq.Column(sq.Float, default=0) # Sylvia's old hack from Sabeltann
##	bid_adjust2  = sq.Column(sq.Float, default=0)
##	worked2      = sq.Column(sq.Float, default=0)
##	remaining2   = sq.Column(sq.Float, default=0)

	priority    = sq.Column(sq.Integer, default=0)
	link_type   = sq.Column(sq.String(32), default='')
	asset_type  = sq.Column(sq.String(32), default='')
	custom_task = sq.Column(sq.Boolean, default=0)
	master_task = sq.Column(sq.Boolean)
	comment     = sq.Column(sq.Unicode(2048))
	#int1        = sq.Column(sq.Integer) # Ms Unique Id

	#duration    = _DEFERRED(sq.Column(sq.Float, nullable=True))
	#duration_str= _DEFERRED(sq.Column(sq.String(32)))
	_note_count = sq.Column(sq.String(256), nullable=True, info={'no_events': True})
	_metadata   = sq.Column(sq.VARCHAR(9000), info={'no_events': True})

##	element = sq.orm.relationship('Element',
##								  backref='tasks',
##								  primaryjoin='Task.element_id==Element.id',
##								  lazy=True)
##	element_id = sq.Column(sq.Integer, sq.ForeignKey('Element.id'))


##	element = sq.orm.relationship('Element',
##								  backref='tasks',
##								  primaryjoin='Task.element_id==Element.id',
##								  lazy=True)
##	element_id = sq.Column(sq.Integer, sq.ForeignKey('Element.id'))


	@property
	def note_count(self):
		try:
			return eval(self._note_count)
		except:
			return {}

	@sq.orm.validates('asset_id', 'shot_id', 'sequence_id')
	def _set_linktype(self, key, value):
		entity_type = key.split('_')[0].capitalize()
		if not value and self.link_type==entity_type:
			self.link_type = ''
		elif value:
			self.link_type = entity_type
		self._log.nag("Set Task(%s).link_type = '%s'" % (self, self.link_type))
		return value

	@sq.orm.validates('bid_days', 'days_adjust', 'worked')
	def _set_days(self, key, value):
		value = self._validate_float(value) # print '%s+%s-%s' % (bid_days, days_adjust, worked)
		bid_days    = value if key=='bid_days'    else (self.bid_days or 0)
		days_adjust = value if key=='days_adjust' else (self.days_adjust or 0)
		worked      = value if key=='worked'      else (self.worked or 0)
		self.remaining = (bid_days + days_adjust) - worked
		self._log.nag("Set Task(%s).remaining: %s + %s - %s = %s  (validating %s)"
	              % (self, bid_days, days_adjust, worked, self.remaining, key))
		return value

	@sq.orm.validates('step')
	def _validate_step(self, key, value):
		if value:
			if not isinstance(value, Basestring):
				if isinstance(value, dict):
					value = value['code']
				elif hasattr(value, 'code'):
					value = value.code
				else:
					raise TypeError('step - expected string')
			value = value.lower()
		return value

	def _set_usernames(self, caller):# test 938328 - not in use
		# Validators on list-like attributes are called once per item in list,
		# so can't use that for auto-setting username
		# Called by events.before_insert(), before_update()
		if self.link_type=='Sequence' or self.step=='shoot':
			# We don't necessarily have User relations on Sequence tasks!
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
	def name(self):
		"""
		Construct a name for the task following the pattern {entity.code}_{step}.
		Will support subtask names in the future.
		"""
		return self.entity.code + '_' + self.step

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
			if not os.getenv('DONT_SET_USER'):
				if _events._FUCKING_USERNAME_HACKSHIT:
					self.status_changed_by = _events._FUCKING_USERNAME_HACKSHIT
				else:
					self.status_changed_by = qshot.LoggedInUser.name
		return value

	@sq.orm.validates('asset')
	def validate_asset(self, key, value):
		self.asset_type = value.type if value else ''
		return value

class TaskWork(_b.EntityBase, DeclarativeBase,
			   _b.ProjectLink_mixin,
			   _b.Thumbnail_mixin):
	__tablename__ = 'TaskWork'

	id = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})
	code    = sq.Column(sq.String(256), info={'no_events': True})
	name    = sq.Column(sq.String(256), info={'no_events': True})
	date    = sq.Column(sq.Date, info={'no_events': True})
	username= sq.Column(sq.String(256), info={'no_events': True})
	step    = sq.Column(sq.String(32), info={'no_events': True})
	hours   = sq.Column(sq.Float)
	comment = sq.Column(sq.Unicode(1024))
	fm      = sq.Column(sq.Integer)
	status  = sq.Column(sq.String(32))
	groupname=sq.Column(sq.String(128), info={'no_events': True})
	_metadata=sq.Column(sq.Text)

##	@sq.orm.validates('hours', 'comment')
##	def _validate_hours(self, key, value):
##		if self[key] != value:
##			self.status = 'dirty'
##		return value

sqh.setup_one_to_many(Task, TaskWork, backref='taskwork')
sqh.setup_one_to_many(User, TaskWork, backref='taskwork')

class Work(_b.EntityBase, DeclarativeBase):
	"""
	This table is holds a cached versuon of normalized data from Filemaker's
	qa_hours table. It is not actually used for anything in production - it is
	simply a placeholder to make it possible to build queries that can be used
	on filemaker.qa_hours. We'll use the standard Qshot api to construct the
	query, then we extract the clauses from the query string and pad it on to a
	DIFFERENT query that we'll run wit the FileMaker database. This is so hacky
	that words fail me, but actually it works like a charm. Good luck
	refactoring it though...

	We'll remove this eventually... I don't think we need it any longer, but
	I'll have to think about it..
	"""
	__tablename__ = 'Work'
	id           = sq.Column(sq.Integer, primary_key=True, info=_noevents)
	fm           = sq.Column(sq.Integer, info=_noevents)
	code         = sq.Column(sq.String(256), info=_noevents)
	sheet_year   = sq.Column(sq.Integer, info=_noevents)
	sheet_month  = sq.Column(sq.Integer, info=_noevents)
	day          = sq.Column(sq.Integer, info=_noevents)
	date         = sq.Column(sq.Date, info=_noevents)
	hours        = sq.Column(sq.Float)
	comment      = sq.Column(sq.Unicode(1024))
	status       = sq.Column(sq.String(32))
	user_id      = sq.Column(sq.Integer, info=_noevents)
	fm_activity_id  = sq.Column(sq.Integer, info=_noevents)
	fm_employee_id  = sq.Column(sq.Integer, info=_noevents)
	fm_project_id   = sq.Column(sq.Integer, info=_noevents)
	qs_meta      = sq.Column(sq.String(1000), info=_noevents)

	# Cached values for gui display. If activities etc are renamed in FileMaker,
	# this will go out of sync. But doesn't really matter
	fm_project_name   = sq.Column(sq.String(256), info=_noevents)
	fm_activity_label = sq.Column(sq.String(256), info=_noevents)
	fm_category_label = sq.Column(sq.String(256), info=_noevents)
	fm_project_name   = sq.Column(sq.String(1111), info=_noevents)
	fm_username       = sq.Column(sq.String(256), info=_noevents)

for i in range(1, 32):
	# Ugly hack to be able to query against Sam's shitty schema in FileMaker
	column = sq.Column('sheet_day %i' % i, DECIMAL(11, 2))
	setattr(Work, 'sheet_day_%i'%i, column)

# =============================================================================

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
	file_date  = sq.Column(sq.DateTime,
						   doc="Mov file's modified date")
	file_exists= sq.Column(sq.Boolean,
						   doc='File exists on disk. Some movs may have been registered in db but then deleted')
	age        = sq.Column(sq.Integer, info={'no_events': True})
	path_root  = sq.Column(sq.String(64), doc='projectdir')
	path_base  = sq.Column(sq.String(256),
						   doc='This is supposed to be relative path, but is usually the full path because Jo is lazy')
	size_bytes = sq.Column(sq.BigInteger) # long enough?
	_info      = sq.Column(sq.Unicode(9999), info={'no_events': True})
	info_date  = sq.Column(sq.DateTime, info={'no_events': True},
						   doc='When was mediainfo run on mov file (to extract framecount, khz, etc)')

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
			from qshot.lib.qpath import pathstr
			return pathstr.size_pretty(None, self.size_bytes)

	def extract(self):
		data = super(Movie, self).extract()
		data['size_pretty'] = self.size
		return data

"""
DROP TABLE `qsho t4`.`x_sequence_playlist`;
DROP TABLE `qsho t4`.`x_shot_playlist`;
DROP TABLE `qsho t4`.`x_version_playlist`;
DROP TABLE `qsho t4`.`x_note_playlist`;
DROP TABLE `qsho t4`.`x_version_cutlist`;
DROP TABLE `qsho t4`.`x_sequence_cutlist`;
DROP TABLE `qsho t4`.`x_shot_cutlist`;
DROP TABLE `qsho t4`.`cutitem`;
DROP TABLE `qsho t4`.`playitem`;
DROP TABLE `qsho t4`.`cutlist`;
DROP TABLE `qsho t4`.`playlist`;
DROP TABLE `qsho t4`.`scrotum`;

"""

# Doing PlayList/PlayItem and Cutlist/CutItem in parallell, so hacking
# things a bit. We're probably including way too data and relations - does
# CutItem really need a link to Playlist for example - but better safe
# than sorry. We'll remove stuff later if we decide we don't need it.

class Playlist(_b.EntityBase, DeclarativeBase,
               _b.ProjectLink_mixin,
               _b.Thumbnail_mixin):
	__tablename__  =  cap('Playlist')
	__table_args__ = {'mysql_engine': 'InnoDB'}

	name          = sq.Column(sq.Unicode(512))
	playlist_type = sq.Column(sq.String(32))
	status        = sq.Column(sq.String(16))
	description   = sq.Column(sq.Unicode(2048))
	duration      = sq.Column(sq.Integer)


class Cutlist(_b.EntityBase, DeclarativeBase,
              _b.ProjectLink_mixin,
              _b.Thumbnail_mixin):
	"""Shitgun Cut:
	['attachments',
	 'cached_display_name',
	 'code',
	 'cut_items',
	 'description',
	 'duration',
	 'element_sg_cuts_elements',
	 'entity',
	 'filmstrip_image',
	 'fps',
	 'id',
	 'image',
	 'image_source_entity',
	 'notes',
	 'open_notes',
	 'open_notes_count',
	 'project',
	 'revision_number',
	 'sg_cut_in_fr',
	 'sg_cut_in_tc',
	 'sg_cut_out_fr',
	 'sg_cut_out_tc',
	 'sg_cut_type',
	 'sg_edl_text',
	 'sg_qvisten_comments',
	 'sg_reel',
	 'sg_scene',
	 'sg_sequence',
	 'sg_shortcut_comments',
	 'sg_shot',
	 'sg_status',
	 'sg_status_list',
	 'sg_track',
	 'tags',
	 'timecode_end_text',
	 'timecode_start_text',
	 'updated_at',
	 'updated_by',
	 'version']
	"""
	__tablename__  =  cap('Cutlist')
	__table_args__ = {'mysql_engine': 'InnoDB'}

	name            = sq.Column(sq.Unicode(512))
	revision_number = sq.Column(sq.Integer)
	status          = sq.Column(sq.String(16))
	duration        = sq.Column(sq.Integer)
	description     = sq.Column(sq.Unicode(2048))
	edl             = sq.Column(sq.String(256))
	edl_date        = sq.Column(sq.DateTime)
	xml             = sq.Column(sq.String(256))
	xml_date        = sq.Column(sq.DateTime)
	movie           = sq.Column(sq.String(256))
	movie_date      = sq.Column(sq.DateTime)
	audio           = sq.Column(sq.String(256))
	audio_date      = sq.Column(sq.DateTime)
	qshot_version   = sq.Column(sq.String(16), default=qshot.__version__)
	playlist_id     = sq.Column(sq.Integer, sq.ForeignKey('Playlist.id'))
	playlist        = sq.relationship('Playlist', backref=sq.backref('cutlist', uselist=False))


class PlayItem(_b.EntityBase, DeclarativeBase,
               _b.ProjectLink_mixin,
               _b.SequenceLink_mixin,
               _b.ShotLink_mixin,
               _b.Thumbnail_mixin):
	__tablename__ =  'PlayItem'

	link_type    = sq.Column(sq.String(32))

	duration     = sq.Column(sq.Integer, default=0)
	order        = sq.Column(sq.Integer, default=0)
	cut_in       = sq.Column(sq.Integer, default=0)
	cut_out      = sq.Column(sq.Integer, default=0)
	edit_in      = sq.Column(sq.Integer, default=0)
	edit_out     = sq.Column(sq.Integer, default=0)
	source_in    = sq.Column(sq.Integer, default=0) # hmmmm
	source_out   = sq.Column(sq.Integer, default=0) # hmmmm
	audio        = sq.Column(sq.String(256))
	audio_offset = sq.Column(sq.Integer, default=0)
	data         = sq.Column(sq.String(9999), default='', info={'no_events': True})
	comment      = sq.Column(sq.Text)


class CutItem(_b.EntityBase, DeclarativeBase,
               _b.ProjectLink_mixin,
               _b.SequenceLink_mixin,
               _b.ShotLink_mixin,
               _b.Thumbnail_mixin):
	"""
	Shotgun CutItem:
	    ['cached_display_name',
	    'code',
	    'cut',
	    'cut_item_duration',
	    'cut_item_in',
	    'cut_item_out',
	    'cut_order',
	    'description',
	    'edit_in',
	    'edit_out',
	    'filmstrip_image',
	    'image',
	    'image_source_entity',
	    'sg_cut',
	    'sg_cutitem_type',
	    'shot',
	    'tags',
	    'timecode_cut_item_in_text',
	    'timecode_cut_item_out_text',
	    'timecode_edit_in_text',
	    'timecode_edit_out_text',
	    'version']
	"""
	__tablename__ =  cap('CutItem')

	duration     = sq.Column(sq.Integer, default=0)
	order        = sq.Column(sq.Integer, default=0)
	cut_in       = sq.Column(sq.Integer, default=0)
	cut_out      = sq.Column(sq.Integer, default=0)
	edit_in      = sq.Column(sq.Integer, default=0)
	edit_out     = sq.Column(sq.Integer, default=0)
	source_in    = sq.Column(sq.Integer, default=0) # hmmmm
	source_out   = sq.Column(sq.Integer, default=0) # hmmmm
	audio        = sq.Column(sq.String(256))
	audio_offset = sq.Column(sq.Integer, default=0)
	playitem_id  = sq.Column(sq.Integer, sq.ForeignKey('PlayItem.id'))
	play_item    = sq.relationship('PlayItem', backref=sq.backref('cut', uselist=False))
	data         = sq.Column(sq.String(9999), default='', info={'no_events': True})


# =============================================================================

class PublishEvent(_b.EntityBase, DeclarativeBase,
                   _b.ProjectLink_mixin,
                   _b.Thumbnail_mixin):
	__tablename__ =  'PublishEvent'

	#name       = sq.Column(sq.String(256))

	path_base  = sq.Column(sq.String(256))
	filename   = sq.Column(sq.String(256))
	path_full  = sq.Column(sq.String(256))
	link_type  = sq.Column(sq.Unicode(32))
	link_code      = sq.Column(sq.Unicode(256),
                              info={'no_events': True},
                              doc = ('Helper column - this uses actual entity names (at the time the'
                                     'connection is made). Should not be used in production'))
	publish        = sq.Column(sq.Boolean,       default=False)
	master         = sq.Column(sq.Boolean,       default=False)
	#release        = sq.Column(sq.Boolean,       default=False)
	#public         = sq.Column(sq.Boolean,       default=False)
	snapshot       = sq.Column(sq.Boolean,       default=False)
	snapshot_dir   = sq.Column(sq.String(256),   default=False)
	snapshot_file  = sq.Column(sq.String(256),   default=False)
	snapshot_date  = sq.Column(sq.DateTime)
	sourcefile_date= sq.Column(sq.DateTime)
	step           = sq.Column(sq.String(256),   default='')
	tagstr         = sq.Column(sq.String(2048),  default='')
	message        = sq.Column(sq.Unicode(9999), default=u'')
	data           = sq.Column(sq.PickleType,    info={'no_events': True})
	audit          = sq.Column(sq.String(256),   info={'no_events': True})
	data           = sq.Column(sq.PickleType,    info={'no_events': True})
	qshot_version  = sq.Column(sq.String(256),   info={'no_events': True})
	software       = sq.Column(sq.String(256),   info={'no_events': True})
	_thumbnail     = sq.Column(sq.String(128),   info={'no_events': True})

	@sq.orm.validates('message')
	def _validate_data(self, key, value):
		if value:
			return value.strip()
		return u''

# many2many link to same table
# http://docs.sqlalchemy.org/en/latest/orm/join_conditions.html#self-referential-many-to-many-relationship
_prfile_2_prfile = sq.Table('x_projectfile_self', DeclarativeBase.metadata,
                       sq.Column("parent_id", sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True),
                       sq.Column("child_id",  sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True))

# =============================================================================

class ProjectFile(_b.EntityBase, DeclarativeBase,
                  _b.ProjectLink_mixin,
                  _b.Thumbnail_mixin):
	__tablename__ =  'ProjectFile'
	def __init__(self, *args, **kwargs):
		# Set project first; since we will need in order to remove project path root from file path
		if 'project' not in kwargs:
			raise qshot.exc.ArgumentError("'project' must be passed when initializing ProjectFile records")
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

	# children - Downstream PublishFile records ( ma > mb )
	# parents - Upstream PublishFile records ( mb > ma )
	children = sq.relationship('ProjectFile',
                                secondary     = _prfile_2_prfile,
                                primaryjoin   = (id == _prfile_2_prfile.c.parent_id),
                                secondaryjoin = (id == _prfile_2_prfile.c.child_id),
                                backref       = 'parents')

	@sq.orm.validates('code')
	def _validate_data(self, key, value):
		# code is usually the entire absolute path.
		# We extract path_base from it, unless it already has been set
		value = Str2(value).replace('\\','/')
		if not self.path_base:
			import qshot.projectpaths.resolve_path as resolve_path
			self.path_base = resolve_path.chop_project(value, self.project.path_root)
		return value

# Shot>PublishEvent needs to be m2m, since one file may contain multiple shots
# It is perhaps overkill for Sequence and Asset, but we'll use m2m there as well for consistency
sqh.setup_many_to_many(Asset,    PublishEvent,  print_=False, second_attr='publish_events', lazy='select')
sqh.setup_many_to_many(Sequence, PublishEvent,  print_=False, second_attr='publish_events', lazy='select')
sqh.setup_many_to_many(Scene,    PublishEvent,  print_=False, second_attr='publish_events', lazy='select')
sqh.setup_many_to_many(Shot,     PublishEvent,  print_=False, second_attr='publish_events', lazy='select')

sqh.setup_many_to_many(Asset,    ProjectFile, print_=False, second_attr='project_files', lazy='select')
sqh.setup_many_to_many(Sequence, ProjectFile, print_=False, second_attr='project_files', lazy='select')
sqh.setup_many_to_many(Scene,    ProjectFile, print_=False, second_attr='project_files', lazy='select')
sqh.setup_many_to_many(Shot,     ProjectFile, print_=False, second_attr='project_files', lazy='select')

# PublishEvent > ProjectFile must be m2m, since the public mb file may be
# published multiple times, and with a single-file workflow, we will publish
# the same master workfile over and over again.
sqh.setup_many_to_many(PublishEvent, ProjectFile, print_=False,
                       first_attr='publish_events', second_attr='files', lazy='select')

# =============================================================================

class Renderjob(_b.EntityBase, DeclarativeBase,
              _b.Thumbnail_mixin):
	__tablename__ = 'Renderjob'

	id                = sq.Column(sq.Integer, primary_key=True)
	name              = sq.Column(sq.String(255), default='')
	status            = sq.Column(sq.String(16), default='')
	status_override   = sq.Column(sq.String(16), default='')
	rendertype        = sq.Column(sq.String(32), default='')
	rendertype_override=sq.Column(sq.String(32), default='')
	peak              = sq.Column(sq.Integer)
	cpu_use           = sq.Column(sq.Integer)
	deleted           = sq.Column(sq.Integer, default=0)
	projectname       = sq.Column(sq.String(32), default='')
	user              = sq.Column(sq.String(64), default='')
	groups            = sq.Column(sq.Text)
	timesubmit        = sq.Column(sq.DateTime)
	timestart         = sq.Column(sq.DateTime)
	timecomplete      = sq.Column(sq.DateTime)
	waiting           = sq.Column(sq.Integer, default=0)
	fucked            = sq.Column(sq.Integer, default=0)
	running           = sq.Column(sq.Integer, default=0)
	complete          = sq.Column(sq.Integer, index=True, default=0)
	chunks            = sq.Column(sq.Integer, default=0)
	api               = sq.Column(sq.Integer, default=0)
	arnold_log        = sq.Column(sq.Integer, default=0)
	dirty             = sq.Column(sq.Integer, default=0)
	project_id        = sq.Column(sq.Integer)
	tm_timesubmit     = sq.Column(sq.Integer)
	tm_timestart      = sq.Column(sq.Integer)
	tm_timecomplete   = sq.Column(sq.Integer)
	project_done      = sq.Column(sq.Integer, index=True, default=0)
	lastupdate        = sq.Column(sq.Integer)
	priority          = sq.Column(sq.Integer, default=-1)


# =============================================================================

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
Shot.media = sq.orm.relationship(cap('Media'), back_populates='shot', lazy=_LAZYLOAD['Shot.media'])
Media.shot = sq.orm.relationship(cap('Shot'), back_populates='media', lazy=_LAZYLOAD['Media.shot'])
Media.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))

Version.media = sq.orm.relationship(cap('Media'),
                                    back_populates='version',
                                    lazy=_LAZYLOAD['Version.media'],
                                    cascade='delete')
Media.version = sq.orm.relationship(cap('Version'), back_populates='media', lazy=_LAZYLOAD['Media.version'])
Media.version_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Version.id')))

# =============================================================================

class Retired(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'retired'
	entity_type     = sq.Column(sq.String(16), default='')
	projectname     = sq.Column(sq.String(256), default='')
	code            = sq.Column(sq.Unicode(256), default=u'')
	restored        = sq.Column(sq.Boolean, default=False)
	entity_id       = sq.Column(sq.Integer, nullable=True)
	data            = sq.Column(sq.PickleType, nullable=True)

# =============================================================================

class Activity(_b.EntityBase, DeclarativeBase,
               _b.Thumbnail_mixin):
	__tablename__ = 'Activity'
	code        = sq.Column(sq.Text, default='', info={'no_events': True})
	name        = sq.Column(sq.Text, default='', info={'no_events': True})

	projectname = sq.Column(sq.String(64),  default='', info={'no_events': True})
	project_id  = sq.Column(sq.Integer,                  info={'no_events': True})

	entity_type = sq.Column(sq.String(32),               info={'no_events': True})
	entity_code = sq.Column(sq.String(255),  default='', info={'no_events': True})
	entity_id   = sq.Column(sq.Integer,                  info={'no_events': True})

	#asset_code= sq.Column(sq.String(64),  default='')
	asset_id  = sq.Column(sq.Integer,     nullable=True,  info={'no_events': True})
	sequence_code= sq.Column(sq.String(255),  default='',  info={'no_events': True})
	sequence_id  = sq.Column(sq.Integer,     nullable=True,  info={'no_events': True})
	shotname    = sq.Column(sq.String(256),  default='',  info={'no_events': True})
	shot_code   = sq.Column(sq.String(256),  default='',  info={'no_events': True})
	shot_id      = sq.Column(sq.Integer,                  info={'no_events': True})
	take_code    = sq.Column(sq.String(256),   default='', info={'no_events': True})
	take_id      = sq.Column(sq.Integer,                  info={'no_events': True})
	version_code = sq.Column(sq.String(256),  default='', info={'no_events': True})
	version_id   = sq.Column(sq.Integer,                  info={'no_events': True})
	publishevent_id = sq.Column(sq.Integer,              info={'no_events': True})
	event_id     = sq.Column(sq.Integer,                  info={'no_events': True})

	cutlist_id     = sq.Column(sq.Integer,                  info={'no_events': True})
	playlist_id     = sq.Column(sq.Integer,                  info={'no_events': True})

	group        = sq.Column(sq.String(64),               info={'no_events': True})
	text         = sq.Column(sq.Text,                     info={'no_events': True})
	data         = sq.Column(sq.PickleType,               info={'no_events': True})
	date1        = sq.Column(sq.DateTime,                 info={'no_events': True})

	# delete db columns: sg, description, gallery_code, gallery_id, note_id, Playlist_id, task_id
	#                    user_id, user_name, version_code
	@sq.orm.validates('data')
	def _validate_data(self, key, value):
		try:
			from qshot.lib.qpath import path2str
			return path2str(value)
		except:
			return value

# =============================================================================


class ProcessedEvent(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'ProcessedEvent'
	entity_type        = sq.Column(sq.String(32), info={'no_events': True})
	entity_id          = sq.Column(sq.Integer, info={'no_events': True})
	project_id         = sq.Column(sq.Integer, info={'no_events': True})
	action             = sq.Column(sq.Unicode(256), info={'no_events': True})
	reason             = sq.Column(sq.Unicode(256), info={'no_events': True})
	data               = sq.Column(sq.PickleType, info={'no_events': True})


class Thumbnail(_b.EntityBase, DeclarativeBase):
	"""Not in use yet, but should be"""
	__tablename__ = 'Thumbnail'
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

# =============================================================================

class ColumnSchema(Base, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  'ColumnSchema'
	ColumnSchema = None

	id = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})
	name            = sq.Column(sq.String(256),   nullable=False)
	link_type       = sq.Column(sq.String(16),    nullable=False)
	datatype        = sq.Column(sq.String(16),    nullable=False)
	description     = sq.Column(sq.Unicode(2048), default=u'')
	category        = sq.Column(sq.Unicode(666),  default=u'')
	default_value   = sq.Column(sq.Unicode(666),  default=u'')
	default_visible = sq.Column(sq.Boolean, default=False)
	gui_visible     = sq.Column(sq.Boolean, default=True)

	def __repr__(self):
		return Str2("%s('%s', id=%s)"  % (self.__tablename__, self.code, self.id))


class CustomColumn(Base, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  'CustomColumn'

	id               = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})
	code             = sq.Column(sq.String(256), default='')
	#datatype        = sq.Column(sq.String(16), nullable=False)
	value            = sq.Column(sq.Unicode(9999))
	int_value        = sq.Column(sq.Integer)
	float_value      = sq.Column(sq.Float)
	bool_value       = sq.Column(sq.Boolean)
	date_value       = sq.Column(sq.Date, nullable=True)
	datetime_value   = sq.Column(sq.DateTime, nullable=True)

	def __init__(self, schema, value, shot=None, asset=None, project=None):
		super(CustomColumn, self).__init__()
		for etype, entity in (('shot', shot), ('asset',asset),
	                          ('project',project)):
			if isinstance(entity, integer_types):
				setattr(self, etype+'_id', entity)
			else:
				setattr(self, etype, entity)

		self.schema   = schema
		self.code     = schema.code
		self.value    = value

	def __repr__(self):
		try:
			return Str2("%s('%s'='%s')" \
		               % (self.__tablename__, self.code, self.value))
		except UnicodeEncodeError:
			return ("%s('%s'=<unicode>)" \
		            % (self.__class__.__name__, self.code))

	@sq.orm.validates('value')
	def validate_value(self, key, value):
		if self.schema.datatype=='int':
			self.int_value = value
		elif self.schema.datatype=='float':
			self.float_value = value
		elif self.schema.datatype=='bool':
			self.bool_value = value
		elif self.schema.datatype=='date':
			self.date_value = value
		elif self.schema.datatype=='datetime':
			self.datetime_value = value
		elif self.schema.datatype=='assetlist':
			if isinstance(value, (list, tuple)):
				value = ','.join(map(Str2, value))
			elif isinstance(value, integer_types):
				value = Str2(value)
			elif not isinstance(value, Basestring):
				raise TypeError('assetlist')
		elif self.schema.datatype!='str':
			raise qshot.exc.SchemaError("Unknown datatype '%s'" % self.schema.datatype)
		return Unicode(value)

sqh.setup_one_to_many(ColumnSchema, CustomColumn, one_attr='schema')
sqh.setup_one_to_many(Shot, CustomColumn)
##sqh.setup_one_to_many(Asset, CustomColumn)

class SchemaColumnDefault(Base, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  'SchemaColumnDefault'
	id          = sq.Column(sq.Integer, primary_key=True, info={'no_events': True})
	entity_type = sq.Column(sq.String(32))
	column_name = sq.Column(sq.String(64))
	datatype    = sq.Column(sq.String(64))
	values      = sq.Column(sq.Text)


class Qa_activities(Base, DeclarativeBase):
	__tablename__ = 'Qa_activities'
	"""
	ALTER TABLE `qshot4`.`qa_activities` ADD COLUMN `qs_projectname` VARCHAR(123) NULL AFTER `payment_type`;
	ALTER TABLE `qshot4`.`qa_activities` ADD COLUMN `fm_projectname` VARCHAR(123) NULL AFTER `qs_projectname`;
	ALTER TABLE `qshot4`.`qa_activities` ADD COLUMN `fm` INT(11) NULL AFTER `fm_projectname`;
	ALTER TABLE `qshot4`.`qa_activities` ADD COLUMN `code` VARCHAR(666) NULL AFTER `fm`;
	"""

	id                  = sq.Column(sq.Integer, primary_key=True)
	fm                  = sq.Column(sq.Integer)
	created             = sq.Column(TIMESTAMP, nullable=False) # , server_default=text("current_timestamp()")
	project_id          = sq.Column(sq.Integer)
	code                = sq.Column(sq.String(1000))
	Name                = sq.Column(sq.String(1000))
	Number              = sq.Column(sq.Integer)
	#Starting_date       = sq.Column('Starting date', Date, comment=u'Not used in any part yet')
	#Ending_date         = sq.Column('Ending date', Date, comment=u'Not used in any part yet')
	Billable            = sq.Column(sq.Integer)
	ended_task          = sq.Column(sq.Integer)
	Hours               = sq.Column(sq.Integer)
	#Hours_price         = sq.Column('Hours price', sq.Integer, comment=u'deprecated')
	#Hours_cost          = sq.Column('Hours cost', sq.Integer, comment=u'deprecated')
	#Hours_total_fixed   = sq.Column('Hours total fixed', DECIMAL(11, 2), comment=u'Static field to store the hours of a project')
	imported_hours      = sq.Column(DECIMAL(11, 2))
	activitiesstudio_id = sq.Column(sq.Integer)
	description         = sq.Column(sq.String(64))
	category_label      = sq.Column(sq.String(24))
	label               = sq.Column(sq.String(64))
	fm_projectname      = sq.Column(sq.String(256))
	qs_projectname      = sq.Column(sq.String(128))
	qs_entity_type      = sq.Column(sq.String(32))
	qs_asset_type       = sq.Column(sq.String(32))
	qs_step             = sq.Column(sq.String(16))

class Qa_hours(Base, DeclarativeBase):
	__tablename__ = 'Qa_hours'
	"""
	ALTER TABLE `qshot4`.`qa_hours` ADD COLUMN `username` VARCHAR(123) NULL AFTER `payment_type`;
	ALTER TABLE `qshot4`.`qa_hours` ADD COLUMN `category_label` VARCHAR(123) NULL AFTER `username`;
	ALTER TABLE `qshot4`.`qa_hours` ADD COLUMN `fm` INT(11) NULL AFTER `category_label`;
	ALTER TABLE `qshot4`.`qa_hours` ADD COLUMN `code` VARCHAR(123) NULL AFTER `fm`;
	ALTER TABLE `qshot4`.`qa_hours` ADD COLUMN `created_at` DATETIME NULL AFTER `code`, ADD COLUMN `updated_at` DATETIME NULL AFTER `created_at`, ADD COLUMN `created_by` INT NULL AFTER `updated_at`, ADD COLUMN `updated_by` INT NULL AFTER `created_by`, ADD COLUMN `created_by_str` VARCHAR(123) NULL AFTER `updated_by`, ADD COLUMN `retired` TINYINT(1) DEFAULT 0 NULL AFTER `created_by_str`;
	"""

	id                = sq.Column(sq.Integer, primary_key=True, info=_noevents)
	fm                = sq.Column(sq.Integer, info=_noevents)
	code              = sq.Column(sq.Unicode(256), info=_noevents)
	created           = sq.Column(TIMESTAMP, nullable=False, info=_noevents)#, server_default=text("current_timestamp()"))
	sheet_month       = sq.Column(sq.Integer, info=_noevents)
	sheet_activity_id = sq.Column(sq.Integer, info=_noevents)
	sheet_employee_id = sq.Column(sq.Integer, info=_noevents)
	sheet_year        = sq.Column(sq.Integer, info=_noevents)
	activity_name     = sq.Column(sq.Text, info=_noevents)
	project_name      = sq.Column(sq.Text, info=_noevents)
	imported_hours    = sq.Column(DECIMAL(11, 2), info=_noevents)
	approve_hr        = sq.Column(sq.Integer, info=_noevents)
	approve_pm        = sq.Column(sq.Integer, info=_noevents)
	days_locked       = sq.Column(sq.String(1000), info=_noevents)
	billable          = sq.Column(sq.Integer)
	project_id        = sq.Column(sq.Integer, info=_noevents)
	sheet_flag        = sq.Column(sq.Boolean)
	username          = sq.Column(sq.String(32), info=_noevents)
	category_label    = sq.Column(sq.Unicode(128), info=_noevents)
	activity_label    = sq.Column(sq.Unicode(128), info=_noevents)
	created_at        = sq.Column(sq.DateTime, info=_noevents)
	updated_at        = sq.Column(sq.DateTime, info=_noevents)
	qs_meta           = sq.Column(sq.String(1000), info=_noevents)
	activity_type     = sq.Column(sq.Integer, info=_noevents)


for i in range(1, 32):
	column = sq.Column('sheet_day_%i' % i, DECIMAL(11, 2))
	setattr(Qa_hours, 'sheet_day_%i'%i, column)

	column = sq.Column('sheet_day_%i_text' % i, sq.Text)
	setattr(Qa_hours, 'sheet_day_%i_text'%i, column)

	##column = sq.Column('sheet_day_%i_flag' % i, sq.Integer)
	##setattr(Qa_hours, 'sheet_day_%i_flag' % i, column)
del i, column



ELEMENTS = False
if ELEMENTS:
	class Element(_b.EntityBase, DeclarativeBase,
				  _b.ProjectLink_mixin,
				  _b.Thumbnail_mixin):
		__tablename__ = 'Element'

		name = sq.Column(sq.Unicode(256))

		# code is absolute path to file; path_base is project relative
		path_base     = sq.Column(sq.String(256))
		#master        = sq.Column(sq.Boolean)

		source_in = sq.Column(sq.Integer)
		source_out= sq.Column(sq.Integer)
		head      = sq.Column(sq.Integer)
		tail      = sq.Column(sq.Integer)

	Assetfile.element = sq.orm.relationship('Element',
											back_populates=qshot.constants.GALLERY_FILES,
											primaryjoin='Assetfile.element_id==Element.id',
											lazy=True)
	Assetfile.element_id = sq.Column(sq.Integer, sq.ForeignKey('Slate.id'))

	Task.element = sq.orm.relationship('Element',
									   back_populates='tasks',
									   primaryjoin='task.element_id==Element.id',
									   lazy=True)
	Task.element_id = sq.Column(sq.Integer, sq.ForeignKey('Element.id'))

	sqh.setup_many_to_many(Asset,    Element,    lazy='select')
	sqh.setup_many_to_many(Sequence, Element,    lazy='select')
	sqh.setup_many_to_many(Scene,    Element,    lazy='select')
	sqh.setup_many_to_many(Shot,     Element,    lazy='select')
	sqh.setup_many_to_many(Note,     Element,    lazy='select')
	sqh.setup_many_to_many(PublishEvent,Element, lazy='select')


if 0:
	pass
	# ProjectFile

	"""
	#link_type       = sq.Column(sq.Unicode(32))
	#link_code       = sq.Column(sq.Unicode(256),
    #                            info={'no_events': True},
    #                            doc = ('Helper column - this uses actual entity names (at the time the'
    #                                   'connection is made). Should not be used in production'))
	#published       = sq.Column(sq.Boolean,default=False)
	version         = sq.Column(sq.Integer)
	#estep            = sq.Column(sq.String(256))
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

	# children - Downstream PublishFile records ( ma > mb )
	# parents - Upstream PublishFile records ( mb > ma )
	children = sq.relationship('ProjectFile',
                                secondary     = _prfile_2_prfile,
                                primaryjoin   = (id == _prfile_2_prfile.c.parent_id),
                                secondaryjoin = (id == _prfile_2_prfile.c.child_id),
                                backref       = 'parents')


	# Version

	source_in = sq.Column(sq.Integer)
	source_out= sq.Column(sq.Integer)
	head      = sq.Column(sq.Integer)
	tail      = sq.Column(sq.Integer)

	# todo: why isnt't this unicode
	name      = sq.Column(sq.VARCHAR(64))
	shotname  = sq.Column(sq.VARCHAR(64), info={'no_events': True})
	seqname   = sq.Column(sq.VARCHAR(64), info={'no_events': True})
	step      = sq.Column(sq.String(16), default='')
	version_number =sq.Column(sq.Integer, default=0)
	master    = sq.Column(sq.Boolean, default=False, info={'no_events': True})
	layer     = sq.Column(sq.String(64), default='')
	status    = sq.Column(sq.String(16), default='')
	current   = _DEFERRED(sq.Column(sq.Boolean))
	length    = sq.Column(sq.Integer)
	rotate    = sq.Column(sq.Integer)
	#movie_path = sq.Column(sq.VARCHAR(320), info={'no_events': True}, default='') # same old thing

	path_root = sq.Column(sq.VARCHAR(256))
	path_base = sq.Column(sq.VARCHAR(256))
	path_movie = sq.Column(sq.VARCHAR(256))
	audio        = sq.Column(sq.String(128))
	audio_offset = sq.Column(sq.Integer, nullable=True)

	oldest    = sq.Column(sq.DateTime)
	newest    = sq.Column(sq.DateTime)
	size      = sq.Column(sq.Integer)# defer

	# Tooo much of a good thing:
	date_proxy   = sq.Column(sq.DateTime)
	date_fullres = sq.Column(sq.DateTime)
	date_dnxhd   = sq.Column(sq.DateTime)
	date_h264    = sq.Column(sq.DateTime)
	movie_date   = sq.Column(sq.DateTime)
	has_proxy    = sq.Column(sq.Boolean)
	has_fullres  = sq.Column(sq.Boolean)
	has_dnxhd    = sq.Column(sq.Boolean)
	has_h264     = sq.Column(sq.Boolean)
	blast_version= sq.Column(sq.Integer)
	movie_outdated = sq.Column(sq.Boolean)

	#equal_length = _DEFERRED(sq.Column(sq.Boolean))
	#overshoot    = _DEFERRED(sq.Column(sq.Boolean))

	comment    = sq.Column(sq.VARCHAR(2048))
	tagstr     = sq.Column(sq.Unicode(512), default=u'')
	_filetypes      = sq.Column(sq.String(32),  info={'join':   ','})
	#_id_passes      = sq.Column(sq.VARCHAR(512), info={'join':  ',', 'no_events': True})
	_render_passes  = sq.Column(sq.VARCHAR(512), info={'join':  ',', 'no_events': True})
	_errors         = sq.Column(sq.VARCHAR(512), info={'join': ';;', 'no_events': True})
	_metadata       = sq.Column(sq.VARCHAR(6666), info={'no_events': True, 'eval': 'dict'})
	missing_frameranges = sq.Column(sq.String(1000))
	blast_version   = sq.Column(sq.Integer, default=0)
	"""




# *****************************************************************************
# *****************************************************************************

def __relations():pass

Shot.renderjobs   = sq.orm.relationship(cap('Renderjob'),  back_populates='shot', lazy=True)
Renderjob.shot    = sq.orm.relationship(cap('Shot'),       back_populates='renderjobs',  lazy=True)
Renderjob.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))
Version.renderjobs   = sq.orm.relationship(cap('Renderjob'),  back_populates='version', lazy=True)
Renderjob.version    = sq.orm.relationship(cap('Version'),    back_populates='renderjobs',  lazy=True)
Renderjob.version_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Version.id')))
# Version/Shot
Shot.versions = sq.orm.relationship(cap('Version'),     back_populates='shot',     lazy=_LAZYLOAD['Shot.versions'])
Version.shot  = sq.orm.relationship(cap('Shot'),        back_populates='versions', lazy=_LAZYLOAD['Version.shot'])
Version.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))

# Version/Sequence
Sequence.versions = sq.orm.relationship(cap('Version'), back_populates='sequence', lazy =_LAZYLOAD['Sequence.versions'])
Version.sequence = sq.orm.relationship(cap('Sequence'), back_populates='versions', lazy =_LAZYLOAD['Version.sequence'])
Version.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Sequence.id')))

# Version/Take
Take.versions = sq.orm.relationship(cap('Version'),     back_populates='take',     lazy=_LAZYLOAD['Take.versions'])
Version.take  = sq.orm.relationship(cap('Take'),        back_populates='versions', lazy=_LAZYLOAD['Version.take'])
Version.take_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Take.id')))

sqh.setup_one_to_many(Sequence, Shot)
sqh.setup_one_to_many(Scene,    Shot)

# PlayItem
sqh.setup_one_to_many(Playlist, PlayItem, backref='play_items')
sqh.setup_one_to_many(Playlist, CutItem,  backref='cut_items')

sqh.setup_one_to_many(Cutlist, PlayItem, backref='play_items')
sqh.setup_one_to_many(Cutlist, CutItem,  backref='cut_items')

sqh.setup_one_to_many(Version, PlayItem, backref='play_items')
sqh.setup_one_to_many(Version, CutItem,  backref='cut_items')

x_Shot_Asset      = sqh.setup_many_to_many(Shot,      Asset,     lazy='select')
x_Sequence_Asset  = sqh.setup_many_to_many(Sequence,  Asset,     lazy='select')
x_Scene_Asset     = sqh.setup_many_to_many(Scene,     Asset,     lazy='select')
x_Project_User    = sqh.setup_many_to_many(Project,   User,      lazy='select')
x_Task_User       = sqh.setup_many_to_many(Task,      User,      lazy_first='subquery', lazy_second='select')
x_Shot_Take       = sqh.setup_many_to_many(Shot,      Take,      lazy='select')
x_Note_Asset      = sqh.setup_many_to_many(Note,      Asset,     lazy='select')
x_Note_Sequence   = sqh.setup_many_to_many(Note,      Sequence,  lazy='select')
x_Note_Scene      = sqh.setup_many_to_many(Note,      Scene,     lazy='select')
x_Note_Shot       = sqh.setup_many_to_many(Note,      Shot,      lazy='select')
x_Note_Take       = sqh.setup_many_to_many(Note,      Take,      lazy='select')
x_Note_Movie      = sqh.setup_many_to_many(Note,      Movie,     lazy='select')
x_Note_Version    = sqh.setup_many_to_many(Note,      Version,   lazy='select')
x_Note_Assetfile  = sqh.setup_many_to_many(Note,      Assetfile, lazy='select')
x_Note_Task       = sqh.setup_many_to_many(Note,      Task,      lazy='select')

# Playlist/PlayItem, Playlist/CutItem
x_Sequence_Playlist  = sqh.setup_many_to_many(Sequence, Playlist, lazy='select')
x_Shot_Playlist      = sqh.setup_many_to_many(Shot,     Playlist, lazy='select')
x_Version_Playlist   = sqh.setup_many_to_many(Version,  Playlist, lazy='select')
x_Sequence_Cutlist   = sqh.setup_many_to_many(Sequence, Cutlist,  lazy='select')
x_Shot_Playlist      = sqh.setup_many_to_many(Shot,     Cutlist,  lazy='select')
x_Version_Playlist   = sqh.setup_many_to_many(Version,  Cutlist,  lazy='select')
x_User_Computer      = sqh.setup_many_to_many(User,     Computer,  lazy='select')

# Slates
x_Slate_Asset    = sqh.setup_many_to_many(Slate, Asset, lazy='select')
x_Slate_Sequence = sqh.setup_many_to_many(Slate, Sequence, lazy='select')
x_Slate_Shot     = sqh.setup_many_to_many(Slate, Shot, lazy='select')
#x_Slate_Take     = sqh.setup_many_to_many(Slate, Take, lazy='select')
x_Slate_Note     = sqh.setup_many_to_many(Slate, Note, lazy='select')
sqh.setup_one_to_many(Slate, Shotgroup)
sqh.setup_one_to_many(Slate, Take)
sqh.setup_one_to_many(SmUnitSetup, Slate)
sqh.setup_one_to_many(SmLightSetup, Slate)
#sqh.setup_one_to_many(StudioSetup, Slate)
x_UnitSetup_Asset  = sqh.setup_many_to_many(SmUnitSetup, Asset, lazy='select')


# ..............................................................................

# Gallery > Asset
# The Asset.files, Sequence.files, Shot.files columns will be renamed, so use
# qshot.constants.GALLERY_FILES constant for naming
setattr(Asset, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'asset',
                            lazy=True,
                            doc = 'Relationship between Asset.files and Assetfile.asset'))
Assetfile.asset = sq.orm.relationship(cap('Asset'),
                                      back_populates=qshot.constants.GALLERY_FILES,
                                      primaryjoin='Assetfile.asset_id==Asset.id',
                                      lazy=True,
                                      doc = 'Relationship between Asset.files and Assetfile.asset')
Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Asset.id')))


# Gallery > Sequence
setattr(Sequence, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'sequence',
                            lazy=True))
Assetfile.sequence = sq.orm.relationship(cap('Sequence'),
                                         back_populates=qshot.constants.GALLERY_FILES,
                                         primaryjoin='Assetfile.sequence_id==Sequence.id',
                                         lazy=True)
Assetfile.sequence_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Sequence.id')))


# Gallery > Shot
setattr(Shot, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'shot',
                            lazy=True))
Assetfile.shot = sq.orm.relationship(cap('Shot'),
                                     back_populates=qshot.constants.GALLERY_FILES,
                                     primaryjoin='Assetfile.shot_id==Shot.id',
                                     lazy=True)
Assetfile.shot_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Shot.id')))


# Gallery > Take
setattr(Take, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'take',
                            lazy=True))
Assetfile.take = sq.orm.relationship(cap('Take'),
                                     back_populates=qshot.constants.GALLERY_FILES,
                                     primaryjoin='Assetfile.take_id==Take.id',
                                     lazy=True)
Assetfile.take_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Take.id')))

# Gallery > Slate
setattr(Slate, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'slate',
                            lazy=True))
Assetfile.slate = sq.orm.relationship(cap('Slate'),
                                     back_populates=qshot.constants.GALLERY_FILES,
                                     primaryjoin='Assetfile.slate_id==Slate.id',
                                     lazy=True)
Assetfile.slate_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Slate.id')))

# Gallery > SmUnitSetup
setattr(SmUnitSetup, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'unitsetup',
                            lazy=True))
Assetfile.unitsetup = sq.orm.relationship('SmUnitSetup',
                                     back_populates=qshot.constants.GALLERY_FILES,
                                     primaryjoin='Assetfile.smunitsetup_id==SmUnitSetup.id',
                                     lazy=True)
Assetfile.smunitsetup_id = sq.Column(sq.Integer, sq.ForeignKey('SmUnitSetup.id'))

# Gallery > SmLightSetup
setattr(SmLightSetup, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'lightsetup',
                            lazy=True))
Assetfile.lightsetup = sq.orm.relationship('SmLightSetup',
                                     back_populates=qshot.constants.GALLERY_FILES,
                                     primaryjoin='Assetfile.smlightsetup_id==SmLightSetup.id',
                                     lazy=True)
Assetfile.smlightsetup_id = sq.Column(sq.Integer, sq.ForeignKey('SmLightSetup.id'))

# Gallery > Candidate
setattr(Candidate, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'candidate',
                            lazy=True))
Assetfile.candidate = sq.orm.relationship(cap('Candidate'),
                                           back_populates=qshot.constants.GALLERY_FILES,
                                           primaryjoin='Assetfile.candidate_id==Candidate.id',
                                           lazy=True)
Assetfile.candidate_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Candidate.id')))

setattr(Task, qshot.constants.GALLERY_FILES,
        sq.orm.relationship(cap('Assetfile'),
                            back_populates = 'task',
                            lazy=True,
                            doc = 'Relationship between Task.files and Assetfile.task'))
Assetfile.task = sq.orm.relationship(cap('Task'),
                                     back_populates=qshot.constants.GALLERY_FILES,
                                     primaryjoin='Assetfile.task_id==Task.id',
                                     lazy=True,
                                     doc = 'Relationship between Task.files and Assetfile.task')
Assetfile.task_id = sq.Column(sq.Integer, sq.ForeignKey(cap('Task.id')))

# -----------------------------------------------------------------------------

# Changing how we do this - set attrs explicitely on both tables. This makes
# code completion and help() work without running the code


# Element
##Asset.elements, Element.assets = \
##	sqh.setup_many_to_many(Asset,    Element,    lazy='select',
##						   return_attrs=True, print_=True)

if qshot._ELEMENTS:
	Asset.elements, Element.assets = \
		sqh.setup_many_to_many(Asset,    Element,    lazy='select', return_attrs=True)
	Sequence.elements, Element.sequences = \
		sqh.setup_many_to_many(Sequence, Element,    lazy='select', return_attrs=True)
	Scene.elements, Element.scenes = \
		sqh.setup_many_to_many(Scene,    Element,    lazy='select', return_attrs=True)
	Shot.elements, Element.shots = \
		sqh.setup_many_to_many(Shot,     Element,    lazy='select', return_attrs=True)
	Note.elements, Element.notes = \
		sqh.setup_many_to_many(Note,     Element,    lazy='select', return_attrs=True)

	##PublishEvent.elements, Element.publish_events = \
	##	sqh.setup_many_to_many(PublishEvent, Element,
	##						   lazy='select', return_attrs=True,
	##						   first_attr='publish_events')
    ##
	ProjectFile.elements, Element.project_files = \
		sqh.setup_many_to_many(ProjectFile, Element,
							   lazy='select', return_attrs=True,
							   first_attr='project_files')
# -----------------------------------------------------------------------------

# Setup many to one relatonships between various entity types and tasks
# This saves us some typing, but won't work with IDE completion on static code,
# so maybe it's better to do it explicitely
TASKABLE_ENTITIES = [Sequence, Scene, Shot, Asset, Slate]
if qshot._ELEMENTS:
	TASKABLE_ENTITIES.append(Element)

for table in TASKABLE_ENTITIES:
	#sqh.setup_one_to_many(Task, table)
	Name = cap(table.__tablename__)
	name = table.__tablename__.lower()
	table.tasks = sq.orm.relationship(cap('Task'), back_populates=name, lazy='select')
	setattr(Task, name+'_id', sq.Column(sq.Integer, sq.ForeignKey(Name+'.id')))
	setattr(Task, name,       sq.orm.relationship(Name, back_populates='tasks', lazy='select'))
del(Name, name, table)

# -----------------------------------------------------------------------------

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
	'Renderjob':     12,
    'Reply':         13,
	'Slate':         14,
	'Thumbnail':     15,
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
    'PublishEvent':  26,

	'Candidate':     27,
	'ColumnSchema':  28,
	'CustomColumn':  29,
	'CutItem':       30,
	'Cutlist':       31,
	'PlayItem':      32,
	'Playlist':      33,
	'ProcessedEvent':34,
	'SchemaColumnDefault': 35,
	'SmLightSetup':  36,
	'SmUnitSetup':   37,
   }

# -----------------------------------------------------------------------------

TABLES = {}
for k, v in viewitems(locals().copy()):
	if hasattr(v, '__tablename__'):
		TABLES[k] = v

_PROJECTABLE = [t for t in viewvalues(TABLES) if issubclass(t, _b.ProjectLink_mixin)]

_HAS_THUMBNAIL = dict((t.__tablename__,t)
                      for t in viewvalues(TABLES) if issubclass(t, _b.Thumbnail_mixin))
_HAS_THUMBNAIL['PublishEvent'] = PublishEvent
_HAS_CUSTOM_COLUMNS = ['Shot']
# -----------------------------------------------------------------------------

_dbconf = qshot.database_config
if not qshot.sql.FLASK_SQA_HACK\
   and not (_dbconf.sqlite is True and _dbconf._sqlite_events is False):
	import session
	_events._install_table_events(TABLES)
del cap, t, k, v