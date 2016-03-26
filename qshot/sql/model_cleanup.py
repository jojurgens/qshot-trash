# -*- coding: utf-8-*-
__all__ = ['commit',
           'Project',
           'User',
           'Asset',
           'Assetfile',
           'Note',
           'Reply',
           'Recipient',
           'Sequence',
           'Scene',
           'Shot',
           'Audiofile',
           'Playlist',
           'Playlistentry',
           'Shotgroup',
           'Task',
           'Media',
           'Movie',
           'Version',
           'Take',
           'TABLES'
        ]
"""
UPDATE Task SET retired=1 WHERE shot_id is NULL and asset_id is null and sequence_id is null and project_id IS NULL and retired=0;
UPDATE Task SET retired=1 WHERE shot_id IS NULL AND asset_id IS NULL AND sequence_id IS NULL AND retired=0 AND projectname!='solan';
SELECT * FROM Task WHERE asset_id IS NOT NULL AND link_type IS NULL OR lionk_type
UPDATE Task SET link_type='Sequence'  WHERE link_type ='' AND sequence_id IS NOT NULL
UPDATE Task SET link_type=''  WHERE link_type IS NULL
"""
_INCLUDE_DEPRECATED = False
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



	tape           = sq.Column(sq.String(32), nullable=True)   #force lc
	
	if _INCLUDE_DEPRECATED:
		# still in use (Overview)
		path_thumbnail = sq.Column(sq.String(256),  nullable=True)
		path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
		timetracker_active = _DEFERRED(sq.Column(sq.Integer))
		timetracker_id = _DEFERRED(sq.Column(sq.Integer))

	def __repr__(self):

# ==============================================================================

class User(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('User')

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
# ==============================================================================


class Asset(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):

	animatable     = sq.Column(sq.String(256), default=False)
	track_shots    = sq.Column(sq.Boolean, default=True)

	if INCLUDE_DEPRECATED:
##		_x_parents               = DEFERRED(sq.Column(sq.Unicode(64), nullable=True))
##		_x_path_thumbnail        = DEFERRED(sq.Column(sq.String(256), nullable=True))
##		_x_path_thumbnail_source = DEFERRED(sq.Column(sq.String(256), nullable=True))
##		_x_sub_assets            = DEFERRED(sq.Column(sq.String(256), nullable=True))
##		_x_path_master           = DEFERRED(sq.Column(sq.String(256), nullable=True))
		set_reuse                = DEFERRED(sq.Column(sq.Boolean, default=False))
##	sub_assets  = sq.Column(sq.Unicode(4000), nullable=True)
##	path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
##	int_ext     = sq.Column(sq.Unicode(16), nullable=True,
##	                        doc = "Used on sets to denote if it's an interior or exterior set")

	def ppaths(self):
		from qshot import Path
		class AssetPath(object):
			def __init__(self, asset):
# ==============================================================================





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
	show_in_project_gallery = sq.Column(sq.Boolean, default=0)

	if INCLUDE_DEPRECATED:
		path_thumbnail  = DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		path_root       = DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		path_base       = DEFERRED(sq.Column(sq.Unicode(256), nullable=True))
		user_id         = DEFERRED(sq.Column(sq.Integer))
		path_thumbnail_source  =DEFERRED(sq.Column(sq.Unicode(256), nullable=True))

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



# ==============================================================================

class Computer(_b.EntityBase, DeclarativeBase):


##class Element(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
##	__tablename__ =  cap('Element')
##
##	type        = sq.Column(sq.Unicode(256), nullable=True)
##	filename    = sq.Column(sq.Unicode(256), nullable=True)
##	projectname = sq.Column(sq.Unicode(64), nullable=True)
##	status      = sq.Column(sq.String(16), nullable=True)
##	tag_str     = sq.Column(sq.Unicode(512), nullable=True)
##	description = sq.Column(sq.Unicode(4000), nullable=True)
##



# ==============================================================================

class Sequence(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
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

# ==============================================================================



class Shot(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Shot')
	projectname = sq.Column(sq.String(64), nullable=True, info={'abcde':1234})
	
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


class Shotgroup(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Shotgroup')


##	def update_name(self):
##		shotcodes = [s.code for s in self.shots]
##		if not name:
##			name = shotcodes[0]
##			if len(shotcodes) > 1:
##				name += ' + %i more' % (len(shotcodes)-1)
##		self.name = name

sqh.setup_one_to_many(Shotgroup,  Shot)


class Audiofile(_b.EntityBase, DeclarativeBase):


# ==============================================================================


class Note(_b.EntityBase, DeclarativeBase, _b.ProjectLink_mixin):
	__tablename__ =  cap('Note')
	_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	if _INCLUDE_DEPRECATED:
		data       = _DEFERRED(sq.Column(sq.String(6000), nullable=True))
		written_by = _DEFERRED(sq.Column(sq.String(10), nullable=True))
		priority   = _DEFERRED(sq.Column(sq.Integer, nullable=True))


	@sq.orm.validates('linked_entity_type', 'step', 'attachment')
	def _validate_set_thumbnail(self, key, value):
sqh.setup_one_to_many(Playlist, Playlistentry)
sqh.setup_one_to_many(Shot,     Playlistentry)
sqh.setup_one_to_many(Version,  Playlistentry)


# ==============================================================================

class Take(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin, _b.SequenceLink_mixin):
	__tablename__ =  cap('Take')

	def __init__(self, *args, **kwargs):
		super(Take, self).__init__(*args, **kwargs)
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

	def get_linked(self, link_type=''):
		if link_type:
			print 'Task.get_linked got link_type'
		link_type = link_type = link_type or self.link_type
		if link_type in ('asset','sequence'):
			print 'DEBUG: Task.link_type is lowercase'
		return getattr(self, link_type.lower())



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


##class Tag(_b.Base, DeclarativeBase):
##	__tablename__ =  cap('Tag')
##	code = sq.Column(sq.Unicode(256), nullable=True)


# @2.4
class Movie(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin):
	__tablename__ =  cap('Movie')
	_force_sequence = True

	step       = sq.Column(sq.String(32), info={'no_events': True})

class Activity(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'activity'

	text        = sq.Column(sq.Unicode(6666), info={'no_events': True})
	data        = sq.Column(sq.PickleType,    info={'no_events': True})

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


##TABLES = {}
##for k, v in globals().items():
##	if isinstance(v, _b.EntityBase):
##		#and k not in ('_b.Base', '_b.EntityBase', 'DeclarativeBase',
##	    #                                       '_b.ProjectLink_mixin, _b.SequenceLink_mixin'):
##		TABLES[k] = v
_PROJECTABLE = [t for t in TABLES.values() if issubclass(t, _b.ProjectLink_mixin)]



##def unicode_hell():
##	X = Project
##
##	entities = X.query()
##	x = X(u'æøåÆØÅü', name=u'æøåÆØÅü')
##	x.session.add(x)
##	x.session.commit()
##
##	uuuu = X.find_columns([X.id, X.name, X.code], None, X.id)[-1]
##
##	import time
##	tm = time.time()
##	entities = X.query().all()
##	entities = dict((x['id'], x.extract()) for x in entities)
##	print 'entities full query', round(time.time()-tm, 5)

##for _k in ('k','v','t','cap','x'):
##	globals().pop(_k,None)
##del(k)
