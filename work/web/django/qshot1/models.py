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
"""

DROP TABLE `dildo`.`asset`;
DROP TABLE `dildo`.`note`;
DROP TABLE `dildo`.`qshot1_post`;
DROP TABLE `dildo`.`take`;
DROP TABLE `dildo`.`task`;
DROP TABLE `dildo`.`shot`;
DROP TABLE `dildo`.`sequence`;
DROP TABLE `dildo`.`project`;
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
		try:
			return str(self.name)
		except:
			return str(self.code)

	_list_display  = ['name', 'code', 'agency', 'client', 'project_type',
		              'technique', 'status', 'year', 'due']
	_fieldsets = [
		('KUK',        {'fields': ['name', 'code', 'year',
	                                'client', 'project_type', 'technique',
	                                'status', 'due', 'agency', 'pitch',
	                                'description', 'tag_str']}),
		('Paths',       {'fields': [('path_root', 'path_root_exists'),
	                                ('path_movie', 'path_movie_exists'),
	                                ('path_online', 'path_online_exists'),
	                                ('path_offline', 'path_offline_exists'),
	                                'online_verified'

	                                ]}),
		('Tech Specs',  {'fields': ['resolution', 'fps']}),
		('Files',       {'fields': ['size', 'file_count', 'tape']}),
		('Credits',     {'fields': ['credits', 'crew_director', 'crew_art_director',
	                                'crew_supervisor','crew_production_manager']}),
		('Auditing',    {'fields': ['created_at'], 'classes': ['collapse']}),
	]


	# main data
	code             = m.CharField(max_length=200, help_text="The project's internal name. This must be unique and can not be changed once the project is created")
	name             = m.CharField(max_length=200, help_text="The project's display name. This can contain any spaces and all characters")
	client           = m.CharField(max_length=256, blank=True, default='')
	project_type     = m.CharField(max_length=32,  blank=True, default='')
	technique        = m.CharField(max_length=32,  blank=True, default='')
	status           = m.CharField(max_length=32,  blank=True, default='')
	#shortname        = m.CharField(max_length=256, blank=True)
	description      = m.CharField(max_length=2000,blank=True, default='')
	tag_str          = m.CharField(max_length=512, blank=True, default='')

	start_date       = m.DateField(blank=True,  default=None)
	due              = m.DateField(blank=True,  default=None)
	year             = m.IntegerField(blank=True, default=2016)
	pitch            = m.BooleanField(blank=True, default=False)
	agency           = m.CharField(max_length=256,  blank=True, default='')

	# tech
	resolution       = m.CharField(max_length=32, blank=True)
	fps              = m.IntegerField(blank=True, default=0)

	# credits
	credits           = m.CharField(max_length=2345, blank=True, default=u'')
	crew_director     = m.CharField(max_length=64,   blank=True, default=u'')
	crew_art_director = m.CharField(max_length=64,   blank=True, default=u'')
	crew_producer     = m.CharField(max_length=64,   blank=True, default=u'')
	crew_supervisor   = m.CharField(max_length=64,   blank=True, default=u'')
	crew_production_manager = m.CharField(max_length=64, blank=True, default=u'')

	# files
	size             = m.IntegerField(blank=True, default=0)
	file_count       = m.IntegerField(blank=True, default=0)
	tape             = m.CharField(max_length=32,   blank=True, default=u'')

	# paths
	path_root        = m.CharField(max_length=256, blank=True, default='')
	path_movie       = m.CharField(max_length=256, blank=True, default='')
	path_online      = m.CharField(max_length=256, blank=True, default='')
	path_offline     = m.CharField(max_length=256, blank=True, default='')
	online_verified     = m.BooleanField(blank=True,  default=False)

	path_root_exists    = m.BooleanField(blank=True,  default=False)
	path_movie_exists   = m.BooleanField(blank=True,  default=False)
	path_online_exists  = m.BooleanField(blank=True,  default=False)
	path_offline_exists = m.BooleanField(blank=True,  default=False)

	retired        = m.IntegerField(default=0,     blank=True)
	created_at     = m.DateTimeField('Created on', blank=True, default=django.utils.timezone.now)
	created_by_str = m.CharField('Created by',     blank=True, max_length=200, )
	updated_at     = m.DateTimeField('Updated on', blank=True, default=django.utils.timezone.now)
	updated_by_str = m.CharField('Updated by',     blank=True, max_length=200,)

	_thumbnail = m.CharField(max_length=2000, blank=True)

	class Meta:
		db_table = "project"

# ==============================================================================

class User(m.Model, _BaseClass):
	firstname        = m.CharField(max_length=256, default='')
	lastname         = m.CharField(max_length=256, default='')
	shortname        = m.CharField(max_length=256, default='')
	name             = m.CharField(max_length=64,  default=u'')
	email            = m.CharField(max_length=64,  default=u'')
	email_private    = m.CharField(max_length=64,  default=u'')
	location         = m.CharField(max_length=64,  default=u'')
	phone            = m.CharField(max_length=64,  default=u'')
	_thumbnail       = m.CharField(max_length=2000, blank=True)

	class Meta:
		db_table = "user"
# ==============================================================================

class Config(m.Model, _BaseClass):
	projectname      = m.CharField(max_length=256,  default='')  #lc
	category         = m.CharField(max_length=256,  default='')  #uc
	#key              = m.CharField(max_length=256,  default='')  #uc
	code             = m.CharField(max_length=256,  default='')  #uc
	value            = m.CharField(max_length=9999,default=u'') #uc
	datatype         = m.CharField(max_length=16,  default=u'') #uc
	qshot            = m.BooleanField(blank=True, default=False)
	project_config   = m.BooleanField(blank=True, default=False)
	environment      = m.BooleanField(blank=True, default=False)
	protected        = m.BooleanField(blank=True, default=False)
	retired          = m.BooleanField(blank=True, default=False)
	type             = m.CharField(max_length=64,  default=u'') #uc
	username         = m.CharField(max_length=64,  default=u'') #uc
	description      = m.CharField(max_length=9999,default=u'') #uc

	class Meta:
		db_table = "config"

# ==============================================================================

class Computer(m.Model, _BaseClass):
	code                = m.CharField(max_length=72,  default='')  #lc
	device_type         = m.CharField(max_length=72,  default='')  #lc
	primary_owner_name  = m.CharField(max_length=128, default='')  #lc
	location            = m.CharField(max_length=128, default='')  #lc
	manufacturer        = m.CharField(max_length=128, default='')  #lc
	raw_model           = m.CharField(max_length=128, default='')  #lc
	human_readable_memory = m.CharField(max_length=128, default='')  #lc
	number_of_processors= m.IntegerField(default=0, blank=True)
	processor_type      = m.CharField(max_length=128, default='')  #lc
	ip_address          = m.CharField(max_length=128, default='')  #lc
	last_boot_up_time   = m.DateField(blank=True, default=django.utils.timezone.now)
	spiceworks_id       = m.IntegerField(default=0, blank=True)
	spiceworks_sync     = m.DateField(blank=True, default=django.utils.timezone.now)

	class Meta:
		db_table = "computer"

# ==============================================================================

class Asset(m.Model, _BaseClass):
	project     = m.ForeignKey(Project)
	code        = m.CharField('Code', max_length=200)
	type        = m.CharField('Type', max_length=200)
	tagstr      = m.CharField('Tags', max_length=2000, blank=True)
	projectname = m.CharField('Project Code', max_length=64, blank=True)
	path_root   = m.CharField('Root Path',
		                      max_length=256, blank=True,
		                      help_text = 'The path to the main asset folder')
	path_ref    = m.CharField('Master File',
		                      max_length=256, blank=True,
		                      help_text =('The path to the main Maya scene that is '
		                                  'referenced into animation scenes')) # defer

	retired  = m.IntegerField(default=0)
	_thumbnail = m.CharField(max_length=2000, blank=True)

	def __str__(self):
		return self.code

	class Meta:
		db_table = "asset"

# ==============================================================================


class Sequence(m.Model, _BaseClass):
	_fieldsets = [[None, {'fields': ['project', 'code', 'title', 'description',
		                             'status', 'location', 'time_of_day', 'shot_count',
		                             'length', 'seconds', 'path_root', 'projectname']}]]
	project     = m.ForeignKey(Project)
	code        = m.CharField(max_length=200)

	title       = m.CharField(max_length=256, blank=True)
	description = m.CharField(max_length=4000, blank=True)
	status      = m.CharField(max_length=16, blank=True)

	location    = m.CharField(max_length=64, blank=True)
	time_of_day = m.CharField(max_length=256, blank=True)

	shot_count  = m.IntegerField(default=0)
	#length      = m.IntegerField(default=0)
	seconds     = m.IntegerField(default=0)
	path_root   = m.CharField(max_length=256, blank=True) # defer
	projectname = m.CharField(max_length=64, blank=True)

	retired  = m.IntegerField(default=0)
	_thumbnail = m.CharField(max_length=2000, blank=True)

	def __str__(self):
		return self.code

	class Meta:
		db_table = "sequence"

# ==============================================================================

class Shot(m.Model, _BaseClass):
	project = m.ForeignKey(Project)
	sequence = m.ForeignKey(Sequence, blank=True)

	code = m.CharField(max_length=64)
	projectname = m.CharField(max_length=64, blank=True)
	seqname     = m.CharField(max_length=64, blank=True)
	scenename   = m.CharField(max_length=256, blank=True)
	shortname   = m.CharField(max_length=16, blank=True)
	old_name    = m.CharField(max_length=32, blank=True)
	_color      = m.CharField(max_length=16, blank=True)

	title       = m.CharField(max_length=256, blank=True)
	description = m.CharField(max_length=2000, blank=True)
	tagstr      = m.CharField(max_length=2000, blank=True)
	#status      = m.CharField(max_length=64, blank=True)
	#priority    = m.IntegerField(blank=True)

	# solan
	time_of_day  = m.CharField(max_length=64, blank=True)
	location     = m.CharField(max_length=64, blank=True)
	#int_ext      = m.CharField(max_length=64, blank=True)
	#screenplay  = m.CharField(max_length=6666, blank=True)
	#movie_date  = m.DateField(blank=True)
	has_dialogue = m.BooleanField(blank=True, default=False)

	cut_duration = m.IntegerField(default=0, blank=True)
	cut_in       = m.IntegerField(default=0, blank=True)
	cut_order    = m.IntegerField(default=0, blank=True)
	cut_out      = m.IntegerField(default=0, blank=True)
	edit_in      = m.IntegerField(default=0, blank=True)
	edit_out     = m.IntegerField(default=0, blank=True)
	fps          = m.IntegerField(default=24, blank=True)


	retired  = m.IntegerField(default=0)
	_thumbnail = m.CharField(max_length=2000, blank=True)

	def __str__(self):
		return self.code

	class Meta:
		db_table = "shot"

# ==============================================================================

class Note(m.Model, _BaseClass):
	project = m.ForeignKey(Project)
	#shot = m.ForeignKey(Shot, blank=True)
	#asset = m.ForeignKey(Asset, blank=True)

	author         = m.CharField(max_length=64, blank=True)
	#written_by     = m.CharField(max_length=10, blank=True)
	link_code      = m.CharField(max_length=256, blank=True)
	step           = m.CharField(max_length=16, blank=True)
	subject        = m.CharField(max_length=256, blank=True)
	content        = m.TextField(max_length=4444, blank=True)
	#status         = m.CharField(max_length=16, blank=True)
	closed         = m.BooleanField(blank=True, default=False)
	type           = m.CharField(max_length=16, blank=True)
	linked_entity_type = m.CharField(max_length=16, blank=True)
	#data           = m.CharField(max_length=6000, blank=True)
	#attachment     = m.CharField(max_length=6000, blank=True)
	#priority       = m.IntegerField(blank=True)
	#_thumbnail     = sq.Column(sq.VARCHAR(2048), info={'no_events': True})

	retired        = m.IntegerField(default=0)
	created_at     = m.DateTimeField('Created on', blank=True, default=django.utils.timezone.now)
	created_by_str = m.CharField('Created by',     blank=True, max_length=200)
	updated_at     = m.DateTimeField('Updated on', blank=True)
	updated_by_str = m.CharField('Updated by',     max_length=200, blank=True)


	def __str__(self):
		return self.subject

	class Meta:
		db_table = "note"

# ==============================================================================

class Task(m.Model, _BaseClass):
	project      = m.ForeignKey(Project)
	code         = m.CharField('Code', max_length=265, blank=False)
	projectname  = m.CharField('Project Code', max_length=265, blank=False)
	step         = m.CharField('Step', max_length=32, blank=False)
	status       = m.CharField('Status', max_length=10, blank=False) # need to count empty, so not nul
	usernames    = m.CharField('Users', max_length=128, blank=False)
	start_date   = m.DateField('Start', blank=True)
	due_date     = m.DateField('Deadline', blank=True)
	duration     = m.FloatField('Duration', blank=True)
	duration_str = m.CharField('Duration Text', max_length=32, blank=True)
	bid_days     = m.FloatField('Bid Days', blank=True)
	remaining    = m.FloatField('Remaining', blank=True)
	worked       = m.FloatField('Worked', blank=True)
	link_type    = m.CharField('Link Type', max_length=32)

	retired        = m.IntegerField(default=0)
	created_at     = m.DateTimeField('Created on', blank=True)
	created_by_str = m.CharField('Created by', max_length=200, blank=True)
	updated_at     = m.DateTimeField('Updated on', blank=True)
	updated_by_str = m.CharField('Updated by', max_length=200, blank=True)

	class Meta:
		db_table = "task"

# ==============================================================================

class Take(m.Model, _BaseClass):
	project       = m.ForeignKey(Project, default=None)
	shot          = m.ForeignKey(Shot, default=None)
	code          = m.CharField('Code', max_length=265, blank=False)
	status        = m.CharField(max_length=32)

	started       = m.DateField(blank=True)
	finished      = m.DateField(blank=True)
	projectname   = m.CharField('Project Code', max_length=265, blank=False)
	#synced       = m.DateField(blank=True)
	#sequence = m.CharField(max_length=32)
	seqname       = m.CharField(max_length=32, blank=True, default='')
	shotname      = m.CharField(max_length=32, blank=True, default='')
	layer         = m.CharField(max_length=32, blank=True, default='')
	#take         = m.CharField(max_length=32)
	takenum       = m.IntegerField(blank=True)
	#exposure = m.CharField(max_length=32)
	#exposure_num = m.IntegerField(blank=True)
	exposures     = m.IntegerField(blank=True)
	#image_quality = m.CharField(max_length=16))

	length_full   = m.IntegerField(blank=True) # 'cache_frameCount_total',
	length_real   = m.IntegerField(blank=True)
	length_xsheet = m.IntegerField(blank=True)
##    head          = m.IntegerField(blank=True)
##    tail          = m.IntegerField(blank=True)
##    cut_in        = m.IntegerField(blank=True)
##    cut_out       = m.IntegerField(blank=True)
	audio         = m.CharField(max_length=256) # 'filePath_audio',
	audio_offset  = m.IntegerField(blank=True) # 'filePath_audio',

	animator      = m.CharField(max_length=32, blank=True, default='')
	lighting_camera = m.CharField(max_length=32, blank=True, default='') # 'lightingCameraman',
	camera_assistant = m.CharField(max_length=32, blank=True, default='') # 'cameraAssistant',
	camera        = m.CharField(max_length=32, blank=True, default='')
	lens          = m.CharField(max_length=32, blank=True, default='')
	#iso           = m.CharField(max_length=32)
	aperture      = m.CharField(max_length=32, blank=True, default='')
	shutter       = m.CharField(max_length=32, blank=True, default='') # 'shutterSpeed',
	camera_motion = m.CharField(max_length=32, blank=True, default='') # 'cameraMotion',
	aspect        = m.FloatField()
	#rotate        = m.IntegerField(blank=True)
	#pushin       = m.FloatField() # 'pushIn',
	#fps          = m.IntegerField(blank=True)
	#omit         = m.IntegerField(blank=True)
	#comment       = m.CharField(max_length=2048))
	#path_base    = m.CharField(max_length=256) # 'filePath_audio',
	#path_base     = m.CharField(max_length=256) # 'filePath_audio',
	#_thumbnail    = sq.Column(sq.VARCHAR(2048), info={'no_events': True})
	#created       = m.BooleanField( )
	local_shoot   = m.BooleanField(blank=True)
	local_purged  = m.BooleanField(blank=True)
	moved         = m.BooleanField(blank=True)
	machine       = m.CharField(max_length=32, blank=True, default='')
	main          = m.BooleanField(blank=True)
	#_overrides    = m.CharField(max_length=256), info={'join': ','})
	#tagstr        = m.CharField(max_length=2000, blank=True)
	#xml          = sq.Column(sq.VARCHAR(256))

	retired        = m.IntegerField(blank=True, default=0)
	created_at     = m.DateTimeField('Created on', blank=True)
	created_by_str = m.CharField('Created by', max_length=200, blank=True)
	updated_at     = m.DateTimeField('Updated on', blank=True)
	updated_by_str = m.CharField('Updated by', max_length=200, blank=True)

	class Meta:
		db_table = "take"