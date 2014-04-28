# @sx
import os
from qshot.lib.helpers import str_safe as _str_safe
import qshot.lib.qpath as _qpath

import sqlalchemy
from sqlalchemy import not_, or_, and_, or_
import qshot.sql._sqlalchemy_imports as sq

import qshot.sql.config as _config
import qshot.sql.base as _base
import qshot.sql.events as _events
import qshot.sql.helpers as sqh


from qshot.entities.version.model import Version

class Project(_base.EntityBase, _base.DeclarativeBase):
	__tablename__ = 'Project'

	agency      = sq.Column(sq.Unicode(256), nullable=True)
	client      = sq.Column(sq.Unicode(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	status      = sq.Column(sq.String(32), nullable=True)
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

	crew_director = sq.Column(sq.Unicode(64), nullable=True)
	crew_art_director = sq.Column(sq.Unicode(64), nullable=True)
	crew_production_manager = sq.deferred(sq.Column(sq.Unicode(64), nullable=True))

	project_id     = sq.Column(sq.Integer)
	timetracker_id = sq.deferred(sq.Column(sq.Integer))

	path_root      = sq.Column(sq.Unicode(256), nullable=True)
	path_asset     = sq.deferred(sq.Column(sq.Unicode(256), nullable=True))
	path_design    = sq.deferred(sq.Column(sq.Unicode(256), nullable=True))
	path_footage   = sq.deferred(sq.Column(sq.Unicode(256), nullable=True))
	path_movie     = sq.Column(sq.Unicode(256), nullable=True)
	path_online    = sq.Column(sq.Unicode(256), nullable=True)
	path_thumbnail = sq.Column(sq.String(256),  nullable=True)
	path_thumbnail_source = sq.Column(sq.Unicode(256), nullable=True) # defer
	thumbnail_date = sq.deferred(sq.Column(sq.Unicode(256), nullable=True))

	tag_str        = sq.Column(sq.Unicode(512), nullable=True)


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



class User(_base.EntityBase, _base.DeclarativeBase):
	__tablename__ = 'User'

	firstname     = sq.Column(sq.Unicode(256), nullable=True)
	lastname      = sq.Column(sq.Unicode(256), nullable=True)
	login         = sq.deferred(sq.Column(sq.String(256), nullable=True))
	name          = sq.Column(sq.Unicode(256), nullable=True)
	active        = sq.Column(sq.Boolean, nullable=True)
	email         = sq.Column(sq.String(64), nullable=True)
	email_private = sq.Column(sq.String(64), nullable=True)
	shotgun_status= sq.deferred(sq.Column(sq.String(16), nullable=True))
	retired       = sq.Column(sq.Boolean)
	info          = sq.Column(sq.String(256), nullable=True)
	phone         = sq.Column(sq.String(16), nullable=True)
	long_gone     = sq.Column(sq.Boolean, nullable=True)
	timetracker_id = sq.deferred(sq.Column(sq.Integer))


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


	def extract(self, projects=True):
		data = {}
		for key in self.columns():
			data[key] = getattr(self, key)
		data['projects'] = [p.extract() for p in self.projects]

		if data and 'id' not in data:
			# Data may be incomplete if in the middle of a save:
			# Gotta figure out this - it's completely fucked up
			print 'incomplete data', self, id(self)
			return self.extract(projects)
		return data


class Asset(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = 'Asset'

	type        = sq.Column(sq.Unicode(256), nullable=True)
	subtype     = sq.Column(sq.Unicode(2000), nullable=True)
	projectname = sq.Column(sq.Unicode(64), nullable=True)
	status      = sq.Column(sq.String(16), nullable=True)

	#shots = sq.orm.relationship('Shot', backref='sequence')



class Sequence(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = 'Sequence'

	title       = sq.Column(sq.Unicode(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	projectname = sq.Column(sq.Unicode(64), nullable=True)
	status      = sq.Column(sq.String(16), nullable=True)
	location    = sq.Column(sq.String(64), nullable=True)
	time_of_day = sq.Column(sq.Unicode(64), nullable=True)


##	@sq.orm.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value and value.code or None
##		return value


class Scene(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = 'Scene'

	description = sq.Column(sq.Unicode(2000), nullable=True)
	projectname = sq.Column(sq.String(64), nullable=True)
	seqname = sq.Column(sq.String(64), nullable=True)

##	@sq.orm.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value and value.code or None
##		return value
##
	@sq.orm.validates('sequence')
	def _validate_sequence(self, key, value):
		self.seqname = value and value.code or None
		return value



class Shot(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = 'Shot'

	projectname = sq.Column(sq.String(64), nullable=True, info={'abcde':1234})
	seqname     = sq.Column(sq.String(64), nullable=True)
	scenename   = sq.Column(sq.String(256), nullable=True)

	title       = sq.Column(sq.String(256), nullable=True)
	description = sq.Column(sq.Unicode(2000), nullable=True)
	status      = sq.Column(sq.String(8), nullable=True)
	comments    = sq.Column(sq.Unicode(2000), nullable=True)
	comments_cleanup = sq.Column(sq.Unicode(2000), nullable=True)
	comments_editorial = sq.Column(sq.Unicode(2000), nullable=True)
	time_of_day = sq.Column(sq.String(64), nullable=True)

	cut_duration = sq.Column(sq.Integer, nullable=True)
	cut_in    = sq.Column(sq.Integer, nullable=True)
	cut_order = sq.Column(sq.Integer, nullable=True)
	cut_out   = sq.Column(sq.Integer, nullable=True)
	edit_in   = sq.Column(sq.Integer, nullable=True)
	edit_out  = sq.Column(sq.Integer, nullable=True)

	aspect_ratio = sq.Column(sq.Float, nullable=True)
	scale        = sq.Column(sq.Float, nullable=True)
	published    = sq.Column(sq.String(128), nullable=True)


	@sq.orm.validates('project')
	def _validate_sequence(self, key, value):
		self.seqname = value and value.code or None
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

##def get_validators(someobject):
##	from sqlalchemy.orm import object_mapper
##	_validators = {}
##	mapper = object_mapper(someobject)
##	if mapper in _validators:
##		return _validators[mapper]
##	_validators[mapper] = v = []
##	for prop in mapper.iterate_properties():
##		if hasattr(prop, "columns"):
##			col = prop.columns[0]
##			if not col.nullable:
##				v.append(notnull(prop.key))
##			# ... ad nauesum, i.e.
##			#  if <something else about the column>:
##			#      v.append(<some other kind of validation function>)
##	return v
##
##get_validators(Shot())


class Task(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = 'Task'

	step       = sq.Column(sq.String(32), nullable=True)
	status     = sq.Column(sq.String(10), nullable=True)
	# todo: is this really unicode
	usernames  = sq.Column(sq.Unicode(128), nullable=True)
	comment    = sq.Column(sq.Unicode(256), nullable=True)
	comment_status = sq.Column(sq.String(16), nullable=True, default='open')
	start_date = sq.Column(sq.Date, nullable=True)
	due_date   = sq.Column(sq.Date, nullable=True)
	duration   = sq.Column(sq.Integer, nullable=True)
	meta       = sq.Column(sq.PickleType, nullable=True)
	priority   = sq.Column(sq.Integer, nullable=True)
	link_type  = sq.Column(sq.String(32))


taskable_entity_classes = [Shot]

Shot.tasks = sq.orm.relationship('Task', back_populates='shot', lazy='subquery')
Task.shot_id = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))
Task.shot = sq.orm.relationship('Shot', back_populates='tasks', lazy='subquery')


class Tag(_base.EntityBase, _base.DeclarativeBase):
	__tablename__ = 'Tag'
	code = sq.Column(sq.Unicode(256), nullable=True)


class Media(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = "Media"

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
# Shot.tasks = sq.orm.relationship('Task', back_populates='shot', lazy='subquery')
Shot.media = sq.orm.relationship('Media', back_populates='shot')# not subquery down
Media.shot_id = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))
Media.shot = sq.orm.relationship('Shot', back_populates='media', lazy='subquery')# not subquery up???

Version.media = sq.orm.relationship('Media', back_populates='version', cascade='delete')# not subquery down
Media.version_id = sq.Column(sq.Integer, sq.ForeignKey('Version.id'))
Media.version = sq.orm.relationship('Version', back_populates='media', lazy='subquery')# not subquery up???

Shot.versions = sq.orm.relationship('Version', back_populates='shot', lazy='subquery')
Version.shot_id = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'))
Version.shot = sq.orm.relationship('Shot', back_populates='versions', lazy='subquery')# not subquery up???



class Take(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = "Take"

	askim_id = sq.Column(sq.Integer)
	code     = sq.Column(sq.String(64)) # name
	started  = sq.Column(sq.DateTime) # 'timeInserted',
	finished = sq.Column(sq.DateTime) # 'timeFinished',
	synced   = sq.Column(sq.DateTime)
	sequence = sq.Column(sq.String(32))
	shotname = sq.Column(sq.String(32))
	layer    = sq.Column(sq.String(32))
	take     = sq.Column(sq.String(32))
	status   = sq.Column(sq.String(32))
	frames   = sq.Column(sq.Integer) # 'cache_frameCount_total',
	animator = sq.Column(sq.Unicode(32))
	lighting_camera = sq.Column(sq.Unicode(32)) # 'lightingCameraman',
	camera_assistant = sq.Column(sq.Unicode(32)) # 'cameraAssistant',
	camera   = sq.Column(sq.String(32))
	lens     = sq.Column(sq.String(32))
	iso      = sq.Column(sq.String(32))
	aperture = sq.Column(sq.String(32))
	shutter  = sq.Column(sq.String(32)) # 'shutterSpeed',
	camera_motion = sq.Column(sq.String(32)) # 'cameraMotion',
	aspect   = sq.Column(sq.Float)
	pushin   = sq.Column(sq.Float) # 'pushIn',
	fps      = sq.Column(sq.Integer)
	omit     = sq.Column(sq.Integer)
	notes    = sq.Column(sq.Unicode(2048))
	audio    = sq.Column(sq.String(512)) # 'filePath_audio',

	# one to one: Take - TakeImseq
	imseq = sq.orm.relationship("TakeImseq", uselist=False, backref="Take", lazy='subquery')

	@classmethod
	def find(cls, *args, **kwargs):
		import qshot.sql.find as find
		return find.find_takes(*args, **kwargs)


class TakeImseq(_base.DeclarativeBase):
	__tablename__ = "TakeImseq"

	id  = sq.Column(sq.Integer, primary_key = True)
	code         = sq.Column(sq.String(256))
	takename     = sq.Column(sq.String(64))
	status       = sq.Column(sq.String(16))
	framecount   = sq.Column(sq.Integer)
	start        = sq.Column(sq.Integer)
	end          = sq.Column(sq.Integer)
	location     = sq.Column(sq.String(64))
	missing_frames = sq.Column(sq.String(2048))
	missing_frames_count = sq.Column(sq.Integer)
	modified     = sq.Column(sq.DateTime)
	updated      = sq.Column(sq.DateTime)
	path         = sq.Column(sq.String(256))
	take_num     = sq.Column(sq.Integer)
	layer        = sq.Column(sq.String(16))
	version      = sq.Column(sq.String(16))
	custom       = sq.Column(sq.String(8))

	# one to one: Take - TakeImseq
	take_id = sq.Column(sq.Integer, sq.ForeignKey('Take.id'))

	@property
	def code(self):
		return self.path



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

class WorkDay(_base.EntityBase, _base.DeclarativeBase):
	__tablename__ = 'WorkDay'

	date     = sq.Column(sq.Date, nullable=False)
	username = sq.Column(sq.Unicode(64), nullable=True)

	def __init__(self, date=None, user=None, **kwargs):
		kwargs['code'] = '%s/%s' % (user.code, date)
		super(WorkDay, self).__init__(date=date, user=user, **kwargs)



class WorkEntry(_base.EntityBase, _base.DeclarativeBase):
	__tablename__ = 'WorkEntry'

	date         = sq.Column(sq.Date, nullable=True)
	projectname  = sq.Column(sq.Unicode(64), nullable=True)
	client       = sq.Column(sq.Unicode(64), nullable=True)
	taskname     = sq.Column(sq.Unicode(64), nullable=True)
	seconds      = sq.Column(sq.Integer)
	seconds_without_timer = sq.Column(sq.Integer)
	harvest_id   = sq.Column(sq.Integer)
	username     = sq.Column(sq.Unicode(64), nullable=True)
	timetracker_id = sq.Column(sq.Integer)

	def __init__(self, date=None, project=None, user=None, **kwargs):
		projectname = kwargs.pop('projectname', None) \
		    or (project and project.code or '')
		username = kwargs.pop('username', None) \
		    or (user and user.code or '')
		code = '%s/%s/%s' % (projectname, username, date)
		super(WorkEntry, self).__init__(code=code,
		                               date=date,
		                               project=project,
		                               projectname=projectname,
		                               user=user,
		                               username=username,
		                               **kwargs)


WorkDay.work = sq.orm.relationship('WorkEntry', back_populates='day', lazy='subquery')
WorkEntry.day_id = sq.Column(sq.Integer, sq.ForeignKey('WorkDay.id'))
WorkEntry.day    = sq.orm.relationship('WorkDay',
                                  #primaryjoin='WorkEntry.user_id==User.id',
                                  back_populates='work',
                                  lazy='subquery')

# ------------------------------------

# WorkEntry < > Project
# Note: Project only relates to WorkEntry, not WorkDay, since you may work on
# several projects in one day


Project.work = sq.orm.relationship('WorkEntry',
                                  primaryjoin='WorkEntry.project_id==Project.id',
                                  back_populates='project')

WorkEntry.project_id = sq.Column(sq.Integer, sq.ForeignKey('Project.id'))
WorkEntry.project    = sq.orm.relationship('Project',
                                  primaryjoin='WorkEntry.project_id==Project.id',
                                  back_populates='work',
                                  lazy='subquery')

# ------------------------------------# user relations

# WorkEntry < > User
User.work = sq.orm.relationship('WorkEntry',
                                primaryjoin='WorkEntry.user_id==User.id',
                                back_populates='user')

WorkEntry.user_id = sq.Column(sq.Integer, sq.ForeignKey('User.id'))
WorkEntry.user    = sq.orm.relationship('User',
                                        primaryjoin='WorkEntry.user_id==User.id',
                                        back_populates='work',
                                        lazy='subquery')

# WorkDay < > User
User.workdays = sq.orm.relationship('WorkDay',
                                    primaryjoin='WorkDay.user_id==User.id',
                                    back_populates='user')
WorkDay.user_id = sq.Column(sq.Integer, sq.ForeignKey('User.id'))
WorkDay.user    = sq.orm.relationship('User',
                                      primaryjoin='WorkDay.user_id==User.id',
                                      back_populates='workdays',
                                      lazy='subquery')



# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------

sqh.setup_one_to_many(Sequence, Shot)

### many to many
x_Project_User = sqh.setup_many_to_many(Project, User,  lazy=None)
#x_Project_Crew = sqh.setup_many_to_many(Project, Crew,  lazy=None)

##x_Project_Director = sqh.setup_many_to_many(Project, User,
##                                    'director', 'projects_director',
##                                    'x_Project_Director', lazy=None)
##x_Project_ArtDirector = sqh.setup_many_to_many(Project, User,
##                                    'art_director', 'projects_art_director',
##                                    'x_Project_ArtDirector', lazy=None)
##x_Project_ProductionManager = sqh.setup_many_to_many(Project, User,
##                                            'project_manager', 'projects_project_manager',
##                                            'x_Project_ProductionManager', lazy=None)
x_Shot_Take    = sqh.setup_many_to_many(Shot, Take,     lazy=None)


x_Tag_Project = sqh.setup_many_to_many(Tag, Project,  lazy=None)
x_Tag_User    = sqh.setup_many_to_many(Tag, User,     lazy=None)
x_Tag_Asset   = sqh.setup_many_to_many(Tag, Asset,    lazy=None)
x_Tag_Sequence= sqh.setup_many_to_many(Tag, Sequence, lazy=None)
x_Tag_Scene   = sqh.setup_many_to_many(Tag, Scene,    lazy=None)
x_Tag_Shot    = sqh.setup_many_to_many(Tag, Shot,     lazy=None)
x_Tag_Take    = sqh.setup_many_to_many(Tag, Take,     lazy=None)
x_Tag_Task    = sqh.setup_many_to_many(Tag, Task,     lazy=None)
x_Tag_Version = sqh.setup_many_to_many(Tag, Version,  lazy=None)


def set_sqlite_session(database = 'sqlite',
                       in_memory = True,
                       dbpath = _config.SQLITE_PATH,
                       echo=True, create=True, test_db=False):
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
		table._SESSION = SESSION

	# EventLog usually has its own session, but use same session when testing with sqlite
	# TODOTODOTODO: Events MUST work with sqlite unittesting
	_events.NO_EVENTS = True

	return SESSION


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------


TABLES = {
    'Project': Project,
    'User': User,
    'WorkDay': WorkDay,
    'WorkEntry': WorkEntry,
    'Asset': Asset,
    'Sequence': Sequence,
    'Scene': Scene,
    'Shot': Shot,
    'Task': Task,
    'Tag': Tag,
    'Media': Media,
    'Version': Version,
    'Take': Take
}


# install events
for cls in (TABLES.values()):
	for k in cls.__table__._columns._data.keys():
		sqlalchemy.event.listen(getattr(cls, k), 'set', _events.set,
	                            retval=True, active_history=False, propagate=True)


if __name__=='__main__':
	seq = Sequence('sq1')
	scn = Scene('sc1')
	scn.sequence = seq
	seq