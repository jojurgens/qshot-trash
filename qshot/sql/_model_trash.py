
# ==============================================================================

class Config(_b.EntityBase, DeclarativeBase):
	__tablename__ =  'Config'
	username         = sq.Column(sq.Unicode(64),  default=u'') #uc
	description      = sq.Column(sq.Unicode(9999),default=u'') #uc

# $787844
#Using sqh.setup_one_to_many breaks in a strange way:
##sqh.setup_one_to_many(Project, Config, backref='dconfig', print_=True)
##sqh.setup_one_to_many(User,  Config, backref='dconfig', print_=True)
"""
--------------------------------------------------------------------------------
#setup_one_to_many
config.project_id = Column('project_id', Integer,
                            ForeignKey('Project.id', use_alter=True,
                                        name='config_Project'))
config.project = relationship(Project,
                              primaryjoin = 'config.project_id==Project.id',
                              post_update = True, uselist = False,
                              backref = 'dconfig'))

#setup_one_to_many
config.user_id = Column('user_id', Integer,
                         ForeignKey('User.id', use_alter=True,
                                     name='config_User'))
config.user = relationship(User,
                           primaryjoin = 'config.user_id==User.id',
                           post_update = True, uselist = False,
                           backref = 'dconfig'))

The following suddenly stops working

Project.find_one(Project.id==1000)
> Table has no property `code`
"""

# ==============================================================================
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
	_force_project = True

	title       = sq.Column(sq.Unicode(256))
	description = sq.Column(sq.Unicode(4000))
	projectname = sq.Column(sq.Unicode(64))
	status      = sq.Column(sq.String(16))
	##old_name    = sq.Column(sq.String(32)) # deprecate

	location    = sq.Column(sq.String(64))
	##int_ext     = sq.Column(sq.String(12)) # deprecate
	char_names  = sq.Column(sq.String(888))
	#screenplay  = sq.Column(sq.Unicode(6666))

class Shot(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Shot')
	_force_project = True

	id = sq.Column(sq.Integer, primary_key=True, doc="Primary key",
	               info={'no_events': True})

	#projectname = sq.Column(sq.String(64))
	rotate       = sq.Column(sq.Integer, default=0)
	audio        = sq.Column(sq.String(256))
	audio_offset = sq.Column(sq.Integer, default=0)

	# path_root: 39265 custom_shotdir - deprecated in sql.model
	# only in use on knerten, but expected by shot_menu.setup_path_actions
	# but some gui code still expects it
	path_root    = sq.Column(sq.Unicode(256))
	sm_passes          = sq.Column(sq.Unicode(1111),  default=u'', info={'name': 'Layers to shoot'})
	sm_notes           = sq.Column(sq.Unicode(6666), default=u'')
	sm_anim            = sq.Column(sq.Unicode(1000), default=u'', info={'name': 'Animation notes'})
	sm_set             = sq.Column(sq.Unicode(512),  default=u'', info={'name': 'Set notes'})
	sm_prop_anim       = sq.Column(sq.Unicode(256),  default=u'')
	#sm_prop_special    = sq.Column(sq.Unicode(256),  default=u'')
	#sm_puppet          = sq.Column(sq.Unicode(256),  default=u'')
	sm_puppet_count    = sq.Column(sq.Integer,       default=0)
	vfx_5k             = sq.Column(sq.Boolean, default=False)

##	vfx_fire_smoke     = sq.Column(sq.Boolean, default=False)
##	vfx_ui             = sq.Column(sq.Boolean, default=False)
##	vfx_3d_rocket      = sq.Column(sq.Boolean, default=False)
##	vfx_fishbowl       = sq.Column(sq.Boolean, default=False)


	sec_per_day        = sq.Column(sq.Float,  default=0.0, info={'name': 'Scheduled seconds per day'})
	_cache_parent_child = sq.Column(sq.String(1024), default='')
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
	                'sequence_id','sm_puppet_count',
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

	@sq.orm.validates('_cache_parent_child')
	def _validate_cache_parent_child(self, key, value):
		print '_cache_parent_child', self, "'%s'" % value
		return value




# ==============================================================================





class Audiofile(_b.EntityBase, DeclarativeBase):
	"""Represents an audio file connected to a shot"""
	__tablename__ =  cap('Audiofile')
	@property
	def path(self):
		from qshot import Path
		return Path(os.path.normpath('%s/%s' % (self.path_root, self.path_base)))


class Recipient(DeclarativeBase):
	__tablename__ =  cap('Recipient')

	id = sq.Column(sq.Integer, primary_key=True,
				   info={'no_events': True})
	user_name      = sq.Column(sq.String(256))
	user_shortname = sq.Column(sq.String(256))
	read           = sq.Column(sq.Boolean)
	auto_linked    = sq.Column(sq.Boolean, nullable=True)

	@sq.orm.validates('user') #link
	def _validate_name(self, key, value):
		self.user_name = value.name
		self.user_shortname = value.shortname
		return value




class Note(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Note')

	author         = sq.Column(sq.String(64),     default='')
	status         = sq.Column(sq.String(16),     default='')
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



# ==============================================================================

class Take(_b.EntityBase, DeclarativeBase,
           _b.ProjectLink_mixin,
           _b.SequenceLink_mixin,
           _b.Thumbnail_mixin):
	__tablename__ =  cap('Take')



		# set all master on this take's versions to same value
		for version in self.versions:
			version.master = value
		return value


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
	#published    = sq.Column(sq.String(128))
	audio        = sq.Column(sq.String(256), default='')
	audio_offset = sq.Column(sq.Integer, nullable=0)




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




class Reply(_b.EntityBase, DeclarativeBase):
	__tablename__ =  cap('Reply')

	author         = sq.Column(sq.String(64))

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
		if 'users' not in kwargs:
			# Looks like default value isnt being set
			self.usernames = ''
			self._usernames_debug = 'before_insert 0'


	code = sq.Column(sq.Unicode(2048))
	_note_count = sq.Column(sq.Integer, nullable=True, info={'no_events': True})
	_metadata   = sq.Column(sq.VARCHAR(9000), info={'no_events': True})

	#duration_str=sq.Column(sq.String(32))            # delete column
	#duration    = sq.Column(sq.Float, nullable=True) # delete column

	@sq.orm.validates('asset')
	def validate_asset(self, key, value):
		self.asset_type = value.type if value else ''
		return value

	# Validators on list-like attributes are called once per item in list, so can't
	# use this for auto-setting username
	##def validate_users(self, key, value):
	##	#self.usernames = ','.join([x.shortname for x in value])
	##	return value


# ==============================================================================

class Movie(_b.EntityBase, DeclarativeBase,
            _b.ProjectLink_mixin,
            _b.SequenceLink_mixin,
            _b.ShotLink_mixin,
            _b.Thumbnail_mixin):
	__tablename__ =  cap('Movie')
	_force_sequence = True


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
##
##sqh.setup_one_to_many(Version,  Versionfiles, print_=False, backref='files')


class Retired(_b.EntityBase, DeclarativeBase):
	__tablename__ = 'retired'
	entity_type     = sq.Column(sq.String(16), default='')
	projectname     = sq.Column(sq.String(256), default='')
	code            = sq.Column(sq.Unicode(256), default=u'')
	restored        = sq.Column(sq.Boolean, default=False)
	entity_id       = sq.Column(sq.Integer, nullable=True)
	data            = sq.Column(sq.PickleType, nullable=True)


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

##if _INCLUDE_DEPRECATED:
##	Assetfile.user = sq.orm.relationship(cap('User'),
##		                                 back_populates='files',
##		                                 primaryjoin='Assetfile.user_id==User.id',
##		                                 lazy=True)
##	Assetfile.user_id = sq.Column(sq.Integer, sq.ForeignKey(cap('User.id')))


"""
UPDATE Task SET retired=1 WHERE shot_id is NULL and asset_id is null and sequence_id is null and project_id IS NULL and retired=0;
UPDATE Task SET retired=1 WHERE shot_id IS NULL AND asset_id IS NULL AND sequence_id IS NULL AND retired=0 AND projectname!='solan';
SELECT * FROM Task WHERE asset_id IS NOT NULL AND link_type IS NULL OR lionk_type
UPDATE Task SET link_type='Sequence'  WHERE link_type ='' AND sequence_id IS NOT NULL
UPDATE Task SET link_type=''  WHERE link_type IS NULL


UPDATE Project SET path_root = '' WHERE path_root IS  NULL;
SELECT * FROM Project WHERE path_root LIKE '%/';

UPDATE Activity SET `group` = 'version_purge'  WHERE CODE LIKE '%purged_version%' OR CODE LIKE '%version_already_purged%';
UPDATE Activity SET `group` = 'xsheet_create'  WHERE CODE LIKE '%Created Xsheet%';
UPDATE Activity SET `group` = 'audio_create'   WHERE CODE LIKE '%Exported audio%';
UPDATE Activity SET `group` = 'version_move'   WHERE CODE LIKE '%moved_version%';
UPDATE Activity SET `group` = 'shot_create'    WHERE CODE LIKE '%Created Shot%';
UPDATE Activity SET `group` = 'version_create' WHERE CODE LIKE '%Created version%';
UPDATE Activity SET `group` = 'take_create'    WHERE CODE LIKE '%Created Take%';
UPDATE Activity SET `group` = 'editorial_change_shot_length' WHERE CODE LIKE 'Changed length%';
UPDATE Activity SET `group` = 'schedule_week'  WHERE CODE LIKE '%schedule_week%';
UPDATE Activity SET `group` = 'sequence_tasks_update'  WHERE CODE LIKE 'update_sequence_tasks%';
"""
