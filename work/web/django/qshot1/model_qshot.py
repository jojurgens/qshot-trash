from datetime import datetime as dtm
from django.db import models as m
import django.utils.timezone
"""
(self, verbose_name=None, name=None, primary_key=False,
            max_length=None, unique=False, blank=False, null=False,
            db_index=False, rel=None, default=NOT_PROVIDED, editable=True,
            serialize=True, unique_for_date=None, unique_for_month=None,
            unique_for_year=None, choices=None, help_text='', db_column=None,
            db_tablespace=None, auto_created=False, validators=[],
            error_messages=None):
"""


class _BaseClass(object):
	reversion_enable = True

	def __str__(self):
		return self.code

	def __getitem__(self, key):
		return self.__dict__[key]


class Post(m.Model, _BaseClass):
	title = m.CharField(max_length=50)
	content = m.TextField()
	created_time = m.DateTimeField(auto_now_add=True)
	update_time = m.DateTimeField(auto_now=True)

	def __unicode__(self):
		return self.title
		
class Project(m.Model, _BaseClass):
	def __str__(self):
		return str(self.name)

	_list_display  = ['name', 'code', 'agency', 'client', 'project_type',
		              'technique', 'status', 'year', 'due']
	_fieldsets = [
		('Main',               {'fields': ['name', 'code',
		                                   'client', 'project_type', 'technique',
		                                   'status', 'due', 'agency', 'pitch', 'description', ]}),
		('Paths',              {'fields': [('path_root', 'path_root_exists'),
		                                   'path_movie', 'path_online', 'path_offline'
		                                   ],}),
		('Tech Specs', {'fields': ['resolution', 'fps'], 'classes': ['collapse']}),
		('Auditing', {'fields': ['created_at'], 'classes': ['collapse']}),
	]
	__tablename__ =  cap('Project')

	agency      = m.CharField(max_length=256, blank=True)    #uc
	client      = m.CharField(max_length=256, blank=True)    #uc
	description = m.CharField(max_length=2000, blank=True)   #uc
	status      = m.CharField(max_length=32, blank=True)      #make lc
	pitch       = m.BooleanField(blank=True, default=False)
	due         = sq.Column(sq.Date, blank=True)
	name        = m.CharField(max_length=256, blank=True)    #uc
	resolution  = m.CharField(max_length=32, blank=True)      #lc
	fps         = m.IntegerField(default=0, blank=True)
	shortname   = m.CharField(max_length=256, blank=True)     #lc
	start_date  = sq.Column(sq.Date, blank=True)
	due_date    = sq.Column(sq.Date, blank=True)
	year        = m.IntegerField(default=0, blank=True)
	technique   = m.CharField(max_length=32, blank=True)      #make lc
	project_type= m.CharField(max_length=32, blank=True)      #make lc
	pitch       = m.BooleanField(blank=True, default=False)

	credits       = m.CharField(max_length=2345, blank=True)  #uc
	crew_director = m.CharField(max_length=64, blank=True)    #uc
	crew_art_director = m.CharField(max_length=64, blank=True)#uc
	crew_producer = m.CharField(max_length=64, blank=True)    #uc
	crew_supervisor = m.CharField(max_length=64, blank=True)  #uc
	crew_production_manager = m.CharField(max_length=64, blank=True) #uc

	project_id     = m.IntegerField(blank=True, default=0)
	#timetracker_id = m.IntegerField(blank=True, default=0)#_DEFERRED(m.IntegerField(blank=True, default=0))
	#timetracker_active = m.BooleanField(blank=True, default=False)#_DEFERRED(m.IntegerField(blank=True, default=0))

	path_root      = m.CharField(max_length=256, default=u'') #uc - nonull
	path_movie     = m.CharField(max_length=256, default=u'') #uc - nonull
	path_online    = m.CharField(max_length=256, default=u'') #uc - nonull
	path_offline   = m.CharField(max_length=256, default=u'') #uc - nonull

	path_archive = m.CharField(max_length=256), default=u'') #uc - nonull
	path_tape     = m.CharField(max_length=256), default=u'') #uc - nonull

	path_root_exists    = m.BooleanField(blank=True, default=False)
	path_movie_exists   = m.BooleanField(blank=True, default=False)
	path_online_exists  = m.BooleanField(blank=True, default=False)
	path_offline_exists = m.BooleanField(blank=True, default=False)
	_thumbnail_source_exists = m.BooleanField(blank=True, default=False)

	online_verified=m.BooleanField(blank=True, default=False)
	tag_str        = m.CharField(max_length=512), default=u'') #uc
	_thumbnail     = m.CharField(max_length=2048), doc='silly monkey fucker')

	# still in use (Overview)
	path_thumbnail = m.CharField(max_length=256),  blank=True)
	path_thumbnail_source = m.CharField(max_length=256, blank=True) # defer

	youtube        = m.CharField(max_length=256),  blank=True) #lc
	vimeo          = m.CharField(max_length=256, blank=True)  #lc
	report         = m.CharField(max_length=256, blank=True)
	size           = m.IntegerField(default=0, blank=True)
	file_count     = m.IntegerField(default=0, blank=True)
	tape           = m.CharField(max_length=32, blank=True)   #force lc


# ==============================================================================

class User(m.Model, _BaseClass):
	__tablename__ =  cap('User')

	#_lazy_load = ['tasks']

	created_by_str = m.CharField(max_length=64, blank=True)
	updated_by_str = m.CharField(max_length=64, blank=True)

	firstname     = m.CharField(max_length=64, blank=True)
	lastname      = m.CharField(max_length=64, blank=True)
	shortname     = m.CharField(max_length=64, blank=True)
	name          = m.CharField(max_length=77, blank=True)
	active        = sq.Column(sq.Boolean, default=1)
	email         = m.CharField(max_length=64, blank=True)
	email_private = m.CharField(max_length=64, blank=True)
	retired       = sq.Column(sq.Boolean, default=0)
	info          = m.CharField(max_length=256, blank=True)
	location      = m.CharField(max_length=64, blank=True)
	phone         = m.CharField(max_length=16, blank=True)
	long_gone     = sq.Column(sq.Boolean, default=0)
	_read_notes     = m.CharField(max_length=777, blank=True)
	_thumbnail     = m.CharField(max_length=2048)

# ==============================================================================


class Asset(m.Model, _BaseClass, _b.ProjectLink_mixin):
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

	shortname   = m.CharField(max_length=16, blank=True)
	type        = m.CharField(max_length=256), default=u'',
		                    doc=('Distinguish between diferent asset categories, '
		                         'such as *char, prop, set, vehicle* and *setdress*'))
	subtype     = m.CharField(max_length=2000, blank=True,
		                    doc=('This will  probably be deprecated in favour of using *tags*.'))

	tagstr      = m.CharField(max_length=2000), default=u'')

	projectname = m.CharField(max_length=64, blank=True,
		                    doc = 'Same as project.code')
	technique   = m.CharField(max_length=32, blank=True,
		                    doc='3d, 3d rig, stop motion, etc')

	status      = m.CharField(max_length=16, blank=True,
		                      doc = ('Takes a standard list of ``status``es '
		                           '(in Progress, To Approval, etc). Not in use in gui'))

	description = m.CharField(max_length=4000, blank=True)

	path_root      = m.CharField(max_length=256, blank=True,
		                         doc = 'The path to the main asset folder') # defer
	path_ref       = m.CharField(max_length=256, blank=True,
		                         doc =('The path to the main Maya scene that is '
		                             'referenced into animation scenes')) # defer
	url            = m.CharField(max_length=256, blank=True,
		                         doc=('Link to web page.')) # defer
	_thumbnail     = m.CharField(max_length=2048))
	_path_meta     = m.CharField(max_length=2048), doc='Decrepating')
	animatable     = m.CharField(max_length=256), default=False)
	track_shots    = sq.Column(sq.Boolean, default=True)


# ==============================================================================


class Assetfile(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  'Assetfile' # two caps! case sensitive pain
	name           = m.CharField(max_length=256, blank=True)
	type           = m.CharField(max_length=256, blank=True)
	step           = m.CharField(max_length=16, blank=True)
	status         = m.CharField(max_length=16, blank=True)
	link_type      = m.CharField(max_length=32, blank=True)
	format         = m.CharField(max_length=16, blank=True)
	path           = m.CharField(max_length=256, blank=True)
	path_origin    = m.CharField(max_length=256, blank=True)
	file_created   = m.DateTimeField(blank=True, default=None)
	file_modified  = m.DateTimeField(blank=True, default=None)
	file_size      = m.IntegerField(default=0, blank=True)
	file_size_pretty = m.CharField(max_length=256, blank=True)
	comment        = m.CharField(max_length=6666)
	_thumbnail     = m.CharField(max_length=2048), info={'no_events': True})
	show_in_project_gallery = sq.Column(sq.Boolean, default=0)
	link_code      = m.CharField(max_length=256)
	frame          = m.IntegerField(default=0, blank=True)
	version        = m.CharField(max_length=256, blank=True)
	data           = sq.Column(sq.PickleType)

# ==============================================================================

class Config(m.Model, _BaseClass):
	__tablename__ =  'config'

	#entity_id        = m.IntegerField(blank=True, default=0)
	#entity_type      = m.CharField(max_length=256,  default='')  #uc
	projectname      = m.CharField(max_length=256,  default='')  #lc
	category         = m.CharField(max_length=256,  default='')  #uc
	key              = m.CharField(max_length=256,  default='')  #uc
	code             = m.CharField(max_length=256,  default='')  #uc
	value            = m.CharField(max_length=9999),default=u'') #uc
	datatype         = m.CharField(max_length=16,  default=u'') #uc
	qshot            = m.BooleanField(blank=True, default=False)
	project_config   = m.BooleanField(blank=True, default=False)
	environment      = m.BooleanField(blank=True, default=False)
	protected        = m.BooleanField(blank=True, default=False)
	retired          = m.BooleanField(blank=True, default=False)
	type             = m.CharField(max_length=64,  default=u'') #uc
	username         = m.CharField(max_length=64,  default=u'') #uc
	description      = m.CharField(max_length=9999,default=u'') #uc

# ==============================================================================

class Computer(m.Model, _BaseClass):
	__tablename__ =  'Computer'
	device_type         = m.CharField(max_length=72,  default='')  #lc
	primary_owner_name  = m.CharField(max_length=128, default='')  #lc
	ip_address          = m.CharField(max_length=128, default='')  #lc
	last_boot_up_time   = m.DateField(blank=True, default=django.utils.timezone.now)
	location            = m.CharField(max_length=128, default='')  #lc
	manufacturer        = m.CharField(max_length=128, default='')  #lc
	number_of_processors= m.IntegerField(default=0, blank=True)    default=0)  #lc
	processor_type      = m.CharField(max_length=128, default='')  #lc
	raw_model           = m.CharField(max_length=128, default='')  #lc
	human_readable_memory = m.CharField(max_length=128, default='')  #lc
	spiceworks_id       = m.IntegerField(default=0, blank=True)    default=0)
	spiceworks_sync     = m.DateField(blank=True, default=django.utils.timezone.now)
	location            = m.CharField(max_length=128, default='')  #lc


class Element(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Element')

	type        = m.CharField(max_length=256, blank=True)
	filename    = m.CharField(max_length=256, blank=True)
	projectname = m.CharField(max_length=64, blank=True)
	status      = m.CharField(max_length=16, blank=True)
	tag_str     = m.CharField(max_length=512, blank=True)
	description = m.CharField(max_length=4000, blank=True)

	#shots = sq.orm.project.id('Shot', backref='Sequence')


# ==============================================================================

class Sequence(m.Model, _BaseClass, _b.ProjectLink_mixin):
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

	title       = m.CharField(max_length=256, blank=True)
	description = m.CharField(max_length=4000, blank=True)
	projectname = m.CharField(max_length=64, blank=True)
	status      = m.CharField(max_length=16, blank=True)
	old_name    = m.CharField(max_length=32, blank=True)

	location    = m.CharField(max_length=64, blank=True)
	int_ext     = m.CharField(max_length=12, blank=True)
	char_names  = m.CharField(max_length=888, blank=True)
	#screenplay  = m.CharField(max_length=6666, blank=True)

	time_of_day = m.CharField(max_length=256, blank=True)
	shot_count  = m.IntegerField(default=0, blank=True)
	cut_duration = m.IntegerField(default=0, blank=True)
	seconds     = m.IntegerField(default=0, blank=True)

	audio          = m.CharField(max_length=256), default='')
	seq_grouping   = m.CharField(max_length=256), default='') # hakkebakke
	path_root      = m.CharField(max_length=256, blank=True) # defer
	_thumbnail     = m.CharField(max_length=2048))

	if _INCLUDE_DEPRECATED:
		#__path_thumbnail_source  = _DEFERRED(m.CharField(max_length=256),  blank=True)
		#__path_thumbnail         = _DEFERRED(m.CharField(max_length=256),  blank=True)
		animatic_2               = _DEFERRED(m.IntegerField(default=0, blank=True)
		animatic_3               = _DEFERRED(m.IntegerField(default=0, blank=True)
		fps                      = _DEFERRED(m.IntegerField(default=0, blank=True)
		movie_date               = _DEFERRED(m.IntegerField(default=0, blank=True)
		old_code                 = _DEFERRED(m.CharField(max_length=256),  blank=True)

	@sq.orm.validates('audio', 'path_root')
	def _validate_sequence(self, key, value):
		return value.replace('\\','/').replace('"','')

# ==============================================================================


class Scene(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Scene')

	description = m.CharField(max_length=2000, blank=True)
	projectname = m.CharField(max_length=64, blank=True)
	seqname = m.CharField(max_length=64, blank=True)
	path_root  = m.CharField(max_length=64))
	path_base = m.CharField(max_length=256)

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
Scene.sequence_id = m.IntegerField(default=0, blank=True)sq.ForeignKey(cap('Sequence.id')))


# ==============================================================================



class Shot(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Shot')

	projectname = m.CharField(max_length=64, blank=True, info={'abcde':1234})
	seqname     = m.CharField(max_length=64, blank=True)
	scenename   = m.CharField(max_length=256, blank=True)
	shortname   = m.CharField(max_length=16, blank=True)
	_color      = m.CharField(max_length=16, blank=True)

	title       = m.CharField(max_length=256, blank=True)
	description = m.CharField(max_length=2000, blank=True)
	tagstr      = m.CharField(max_length=512), default=u'')
	status      = m.CharField(max_length=64, blank=True)

	# solan
	time_of_day  = m.CharField(max_length=64), default='')
	location     = m.CharField(max_length=64), default='')
	has_dialogue = m.BooleanField(blank=True, default=False)

	cut_duration = m.IntegerField(default=0, blank=True)
	cut_in       = m.IntegerField(default=0, blank=True)
	cut_order    = m.IntegerField(default=0, blank=True)
	cut_out      = m.IntegerField(default=0, blank=True)
	edit_in      = m.IntegerField(default=0, blank=True)
	edit_out     = m.IntegerField(default=0, blank=True)
	fps          = m.IntegerField(default=0, blank=True)
	rotate       = m.IntegerField(blank=True, default=0)
	audio        = m.CharField(max_length=256, blank=True)
	audio_offset = m.IntegerField(default=0, blank=True)
	path_root  = m.CharField(max_length=256, blank=True) # only in use on knerten, but expected by shot_menu.setup_path_actions
	#_thumbnail = m.CharField(max_length=1500))

	sm_passes          = m.CharField(max_length=800,  default=u'', info={'name': 'Layers to shoot'})
	sm_notes           = m.CharField(max_length=1000), default=u'')
	sm_anim            = m.CharField(max_length=1000), default=u'', info={'name': 'Animation notes'})
	sm_set             = m.CharField(max_length=512,  default=u'', info={'name': 'Set notes'})
	sm_prop_anim       = m.CharField(max_length=256,  default=u'')
	sm_prop_special    = m.CharField(max_length=256,  default=u'')
	sm_puppet          = m.CharField(max_length=256,  default=u'')
	sm_puppet_count    = m.IntegerField(default=0, blank=True)      default=0)
	sm_rig             = m.CharField(max_length=1600), default=u'', info={'name': 'Rig notes'})
	sm_camera          = m.CharField(max_length=1000), default=u'', info={'name': 'Camera notes'})
	sm_moco            = m.CharField(max_length=512,  default=u'', info={'name': 'Moco'})
	sm_vfx             = m.CharField(max_length=1000), default=u'', info={'name': 'Vfx notes'})
	sm_mattepaint      = m.CharField(max_length=256,  default=u'')
	vfx_chromakey      = m.BooleanField(blank=True, default=False)
	vfx_mattepainting  = m.BooleanField(blank=True, default=False)
	vfx_backdrop       = m.BooleanField(blank=True, default=False)
	vfx_setextension   = m.BooleanField(blank=True, default=False)
	vfx_rigremoval     = m.BooleanField(blank=True, default=False)
	vfx_cg             = m.BooleanField(blank=True, default=False)
	vfx_tracking       = m.BooleanField(blank=True, default=False)
	vfx_roto           = m.BooleanField(blank=True, default=False)
	vfx_prep           = m.BooleanField(blank=True, default=False)
	vfx_comp           = m.BooleanField(blank=True, default=False)
	vfx_deflicker      = m.BooleanField(blank=True, default=False)
	vfx_5k             = m.BooleanField(blank=True, default=False)

	sched_unit         = m.IntegerField(default=0, blank=True) info={'name': 'Scheduled unit'})
	sched_date         = sq.Column(sq.DateTime, info={'name': 'Scheduled date'})
	sched_anim         = m.CharField(max_length=32), default='', info={'name': 'Scheduled anmator'})
	sched_dop          = m.CharField(max_length=32), default='', info={'name': 'Scheduled cinematographer'})

	shoot_started      = m.DateField(blank=True, default=django.utils.timezone.now)
	shoot_finished     = m.DateField(blank=True, default=django.utils.timezone.now)
	shoot_week         = m.IntegerField(blank=True, default=0)
	comp_week          = m.IntegerField(blank=True, default=0)
	audio_created      = sq.Column(sq.Date)
	xsheet_created     = sq.Column(sq.Date)
	xsheet_audio_offset= m.IntegerField(blank=True, default=0)

	dialogue           = m.CharField(max_length=1000, blank=True)
	dialogue_english   = m.CharField(max_length=1000, blank=True)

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


class Shotgroup(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Shotgroup')
	name = m.CharField(max_length=256)
	count = m.IntegerField(blank=True, default=0)
	shotnames = m.CharField(max_length=256)

sqh.setup_one_to_many(Shotgroup,  Shot)



class Audiofile(m.Model, _BaseClass):
	"""Represents an audio file connected to a shot"""
	__tablename__ =  cap('Audiofile')
	sourcefile = m.CharField(max_length=256)
	data       = sq.Column(sq.PickleType)
	length     = m.IntegerField(blank=True, default=0)
	head       = m.IntegerField(blank=True, default=0)
	tail       = m.IntegerField(blank=True, default=0)
	fps        = m.IntegerField(blank=True, default=0)
	offset_seconds = sq.Column(sq.Float)
	offset_microseconds = m.IntegerField(blank=True, default=0)
	file_created = m.DateField(blank=True, default=django.utils.timezone.now)
	path_root  = m.CharField(max_length=256)
	path_base  = m.CharField(max_length=256)

	shot_id = m.IntegerField(default=0, blank=True)sq.ForeignKey('Shot.id'))
	shot    = sq.relationship('Shot', backref=sq.backref('audio_file', uselist=False))
	take_id = m.IntegerField(default=0, blank=True)sq.ForeignKey('Take.id'))
	take    = sq.relationship('Take', backref=sq.backref('audio_file', uselist=False))

	if _INCLUDE_DEPRECATED:
		source_in  = _DEFERRED(m.IntegerField(blank=True, default=0))
		source_out = _DEFERRED(m.IntegerField(blank=True, default=0))

	@property
	def path(self):
		from qshot import Path
		return Path(os.path.normpath('%s/%s' % (self.path_root, self.path_base)))


# ==============================================================================


class Note(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Note')

	author         = m.CharField(max_length=64, blank=True)
	status         = m.CharField(max_length=16, blank=True)
	closed         = m.BooleanField(blank=True, default=False)
	type           = m.CharField(max_length=16, blank=True)
	linked_entity_type = m.CharField(max_length=16, blank=True)
	link_code      = m.CharField(max_length=256, blank=True)
	step           = m.CharField(max_length=16, blank=True)
	subject        = m.CharField(max_length=256, blank=True)
	content        = m.CharField(max_length=4444, blank=True)
	attachment     = sq.Column(sq.Text)



# ==============================================================================


class Recipient(DeclarativeBase):
	__tablename__ =  cap('Recipient')

	id = m.IntegerField(default=0, blank=True)primary_key=True)
	user_name      = m.CharField(max_length=256, blank=True)
	user_shortname = m.CharField(max_length=256, blank=True)
	read           = m.BooleanField(blank=True, default=False)
	auto_linked    = m.BooleanField(blank=True, default=False)

	@sq.orm.validates('user') #link
	def _validate_name(self, key, value):
		self.user_name = value.name
		self.user_shortname = value.shortname
		return value



# ==============================================================================


class Reply(m.Model, _BaseClass):
	__tablename__ =  cap('Reply')

	author         = m.CharField(max_length=64, blank=True)
	written_by     = m.CharField(max_length=10, blank=True)
	status         = m.CharField(max_length=16, blank=True)
	content        = m.CharField(max_length=4444, blank=True)

Note.replies = sq.orm.relationship(cap('Reply'),
                                   back_populates = 'note',
                                   lazy=False)
Reply.note = sq.orm.relationship(cap('Note'),
                                 back_populates='replies',
                                 primaryjoin='Reply.note_id==Note.id',
                                 lazy=False)
Reply.note_id = m.IntegerField(default=0, blank=True)sq.ForeignKey(cap('Note.id')))


# ==============================================================================

class Playlist(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Playlist')

	name         = m.CharField(max_length=128))
	#seqname      = m.CharField(max_length=32))
	type         = m.CharField(max_length=32))
	link_type    = m.CharField(max_length=16)
	status       = m.CharField(max_length=16)
	description  = m.CharField(max_length=2048)
	length       = m.IntegerField(default=0, blank=True)
	count        = m.IntegerField(default=0, blank=True)
	edl          = m.CharField(max_length=256)
	_thumbnail   = m.CharField(max_length=2048), info={'no_events': True})


class Playlistentry(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Playlistentry')
	#order  = m.IntegerField(blank=True, default=0)
	length = m.IntegerField(blank=True, default=0)
	link_type    = m.CharField(max_length=16)
	link_code    = m.CharField(max_length=256)
	length       = m.IntegerField(default=0, blank=True)
	cut_in       = m.IntegerField(default=0, blank=True)
	cut_order    = m.IntegerField(default=0, blank=True)
	cut_out      = m.IntegerField(default=0, blank=True)
	edit_in      = m.IntegerField(default=0, blank=True)
	edit_out     = m.IntegerField(default=0, blank=True)
	#source_in    = m.IntegerField(default=0, blank=True)
	#source_out   = m.IntegerField(default=0, blank=True)
	#fps          = m.IntegerField(default=0, blank=True)

	#aspect_ratio = _DEFERRED(sq.Column(sq.Float, default=''))
	#rotate       = m.IntegerField(blank=True, default=0)
	#published    = m.CharField(max_length=128, blank=True)
	audio        = m.CharField(max_length=256), default='')
	audio_offset = m.IntegerField(default=0, blank=True)nullable=0)


sqh.setup_one_to_many(Playlist, Playlistentry)
sqh.setup_one_to_many(Shot,     Playlistentry)
sqh.setup_one_to_many(Version,  Playlistentry)


# ==============================================================================

class Take(m.Model, _BaseClass,
           _b.ProjectLink_mixin, _b.SequenceLink_mixin):
	__tablename__ =  cap('Take')

	def __init__(self, *args, **kwargs):
		super(Take, self).__init__(*args, **kwargs)

	code          = m.CharField(max_length=64))
	name          = m.CharField(max_length=64)) # name
	description   = m.CharField(max_length=256) # name
	started      = m.DateField(blank=True, default=django.utils.timezone.now) # 'timeInserted',
	finished      = m.DateField(blank=True, default=django.utils.timezone.now) # 'timeFinished',
	seqname       = m.CharField(max_length=32))
	shotname      = m.CharField(max_length=32))
	layer         = m.CharField(max_length=32))
	#take         = m.CharField(max_length=32))
	takenum       = m.IntegerField(blank=True, default=0)
	exposures     = m.IntegerField(blank=True, default=0)
	image_quality = m.CharField(max_length=16)
	status        = m.CharField(max_length=32))

	length_full   = m.IntegerField(blank=True, default=0)
	length_real   = m.IntegerField(blank=True, default=0)
	length_xsheet = m.IntegerField(blank=True, default=0)
	head          = m.IntegerField(blank=True, default=0)
	tail          = m.IntegerField(blank=True, default=0)
	cut_in        = m.IntegerField(blank=True, default=0)
	cut_out       = m.IntegerField(blank=True, default=0)
	audio         = m.CharField(max_length=256)
	audio_offset  = m.IntegerField(blank=True, default=0)

	animator      = m.CharField(max_length=32))
	lighting_camera = m.CharField(max_length=32))
	camera_assistant = m.CharField(max_length=32))
	camera        = m.CharField(max_length=32))
	lens          = m.CharField(max_length=32))
	iso           = m.CharField(max_length=32))
	aperture      = m.CharField(max_length=32))
	shutter       = m.CharField(max_length=32))
	camera_motion = m.CharField(max_length=32))
	aspect        = sq.Column(sq.Float)
	rotate        = m.IntegerField(blank=True, default=0)
	comment       = m.CharField(max_length=2048))
	path_base     = m.CharField(max_length=256)
	_thumbnail    = m.CharField(max_length=2048), info={'no_events': True})
	created       = m.BooleanField(blank=True, default=False)
	local_shoot   = m.BooleanField(blank=True, default=False)
	local_purged  = m.BooleanField(blank=True, default=False)
	moved         = m.BooleanField(blank=True, default=False)
	machine       = m.CharField(max_length=32), default='')
	main          = m.BooleanField(blank=True, default=False)
	_overrides    = m.CharField(max_length=256), info={'join': ','})
	tagstr        = m.CharField(max_length=2000), default=u'')


# ==============================================================================


class Task(m.Model, _BaseClass, _b.ProjectLink_mixin):
	__tablename__ =  cap('Task')

	def __init__(self, *args, **kwargs):
		super(Task, self).__init__(*args, **kwargs)

	step        = m.CharField(max_length=32), nullable=False)
	status      = m.CharField(max_length=10), nullable=False) # need to count empty, so not nul
	# todo: is this really unicode
	usernames   = m.CharField(max_length=128), nullable=False)
	start_date  = m.DateTimeField(blank=True, default=None)
	due_date    = m.DateTimeField(blank=True, default=None)
	duration    = sq.Column(sq.Float, blank=True)
	bid_days    = sq.Column(sq.Float, blank=True)
	remaining   = sq.Column(sq.Float, blank=True)
	duration_str=m.CharField(max_length=32))
	worked      = sq.Column(sq.Float, blank=True)
	link_type   = m.CharField(max_length=32))
	_thumbnail  = m.CharField(max_length=1500), info={'no_events': True})
	_note_count = m.IntegerField(default=0, blank=True)blank=True, info={'no_events': True})
	_metadata   = m.CharField(max_length=9000), info={'no_events': True})
# ==============================================================================


class Tag(_b.Base, DeclarativeBase):
	__tablename__ =  cap('Tag')
	code = m.CharField(max_length=256, blank=True)


# ==============================================================================

class Movie(m.Model, _BaseClass,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin):
	__tablename__ =  cap('Movie')
	_force_sequence = True

	step       = m.CharField(max_length=32), info={'no_events': True})
	status     = m.CharField(max_length=32))
	is_master  = sq.Column(sq.Boolean,    default=False)
	link_type  = m.CharField(max_length=32), info={'no_events': True})
	file_date  = m.DateField(blank=True, default=django.utils.timezone.now)
	file_exists= m.BooleanField(blank=True, default=False)
	age        = m.IntegerField(default=0, blank=True)info={'no_events': True})
	path_root  = m.CharField(max_length=64))
	path_base  = m.CharField(max_length=256)
	size_bytes = m.IntegerField(blank=True, default=0) # long enough?
	_info      = m.CharField(max_length=9999), info={'no_events': True})
	info_date  = sq.Column(sq.DateTime)
	_thumbnail = m.CharField(max_length=2048), info={'no_events': True})

	version_id = sq.ForeignKey('Version.id'))
	version    = sq.relationship("Version",
	                             backref=sq.backref("movie", uselist=False))

	width      = m.IntegerField(blank=True, default=0)
	height     = m.IntegerField(blank=True, default=0)
	ratio      = m.CharField(max_length=16)
	khz        = m.CharField(max_length=16)

class Versionfiles(DeclarativeBase):
	__tablename__ = 'Versionfiles'
	id = m.IntegerField(default=0, blank=True)primary_key=True)
	path_root = m.CharField(max_length=128), default='')
	path_base = m.CharField(max_length=256), default='')
	code      = m.CharField(max_length=128), default='')
	created   = m.DateField(blank=True, default=django.utils.timezone.now)
	modified  = m.DateField(blank=True, default=django.utils.timezone.now)
	filetype  = m.CharField(max_length=16), default='')
	size      = m.IntegerField(blank=True, default=0)
	size_mb   = sq.Column(sq.Float)
	last_seen = m.DateField(blank=True, default=django.utils.timezone.now)
	if _INCLUDE_DEPRECATED:
		seqname = _DEFERRED(m.CharField(max_length=44)))
sqh.setup_one_to_many(Version,  Versionfiles, print_=False, backref='files')


class Retired(m.Model, _BaseClass):
	__tablename__ = 'retired'
	entity_type     = m.CharField(max_length=16), default='')
	projectname     = m.CharField(max_length=256), default='')
	code            = m.CharField(max_length=256), default=u'')
	restored        = m.BooleanField(blank=True, default=False)
	entity_id       = m.IntegerField(default=0, blank=True)
	data            = sq.Column(sq.PickleType, blank=True)



class Activity(m.Model, _BaseClass):
	__tablename__ = 'activity'
	_thumbnail  = m.CharField(max_length=2048, default='', info={'no_events': True})
	code        = m.CharField(max_length=2048, default='', info={'no_events': True})
	name        = m.CharField(max_length=2048, default='', info={'no_events': True})

	projectname = m.CharField(max_length=64,   default='', info={'no_events': True})
	project_id  = m.IntegerField(default=0, blank=True)                 info={'no_events': True})

	entity_type = m.CharField(max_length=16,               info={'no_events': True})
	entity_code = m.CharField(max_length=256,  default='', info={'no_events': True})
	entity_id   = m.IntegerField(default=0, blank=True)                 info={'no_events': True})

	sequence_code= m.CharField(max_length=64,  default='')
	sequence_id  = m.IntegerField(default=0, blank=True)    blank=True)
	shotname    = m.CharField(max_length=64,   default='', info={'no_events': True})
	shot_id     = m.IntegerField(default=0, blank=True)                 info={'no_events': True})
	take_code   = m.CharField(max_length=64,   default='', info={'no_events': True})
	take_id     = m.IntegerField(default=0, blank=True)                 info={'no_events': True})
	version_code= m.CharField(max_length=256,  default='', info={'no_events': True})
	version_id  = m.IntegerField(default=0, blank=True)                 info={'no_events': True})
	event_id    = m.IntegerField(default=0, blank=True)                 info={'no_events': True})

	group       = m.CharField(max_length=256,              info={'no_events': True})
	text        = m.CharField(max_length=6666,            info={'no_events': True})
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
##		description = m.CharField(max_length=2048))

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