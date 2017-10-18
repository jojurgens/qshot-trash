class Base:

##	def _do_query(self, query):
##		try:
##			result = query.all()
##		except Exception as err:
##			# File "C:\Python2x\Lib\site-packages\sqlalchemy\orm\session.py", line 217, in _assert_is_active
##			# sqlalchemy.exc.InvalidRequestError: This Session's transaction has been
##			# rolled back by a nested rollback() call. To begin a new transaction,
##			# issue Session.rollback() first.
##
##			#StatementError('This Connection is closed (original cause: ResourceClosedError: This Connection is closed)',)
##
##			#AttributeError("'Connection' object has no attribute '_Connection__connection'",)
##
##			# InvalidRequestError('This transaction is inactive',)
##
##			# has gone away -- rollback
##
##			if 'issue Session.rollback()' in str(err):
##				if 'jj' in __file__:
##					self.widget.database_error.emit(err)
##				query.session.rollback()
##				try:
##					result = query.all()
##				except Exception as err:
##					self.widget.database_error.emit(err)
##			else:
##				self.widget.database_error.emit([err])
##
##		return result

##	@classmethod
##	def print_query(class_, query):
##			try:
##				prinxt_query(query)
##				return True
##			except Exception as err:
##				prinxt 'print_query error: ', err
##				return False
##		return None

class EntityBase(Base):
	def init_on_load(self):

##		for name, column in self.__table__._columns._data.items():
##			if column.info.get('join'):
##				value = self.__dict__[name]
##				if value:
##					setattr(self, name, value.split(column.info['join']))





	@property
	def thumbnail(self):
		import datetime
		from qshot import Path # CLEN THIS!
		if not hasattr(self, '_thumbnail_decoded'):
			if not self._thumbnail:
				self._thumbnail_decoded = None
			else:
				data = _extract_thumbnail(self)
				if ',' in data['thumbnail_sizes']:
					data['thumbnail_sizes'] = map(int, data['thumbnail_sizes'].split(','))

				data['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
			                              for k,v in data.items() if k.startswith('filmstrip_'))
				data['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
			                              for k,v in data.items() if k.startswith('thumbnail_'))
				self._thumbnail_decoded = data

		return self._thumbnail_decoded


			#self._thumbnail_decoded = data

		#return self._thumbnail_decoded

##				thumbnail =
##							value['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##			                          for k,v in value.items() if k.startswith('filmstrip_'))
##			value['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##			                          for k,v in value.items() if k.startswith('thumbnail_'))

@sq.orm.validates('project')
##	@sq.validates('project')
##	def _validate_project(self, key, value):
##		self.projectname = value and value.code or None
##		return value





class Project:



	##	def _set_id(self):
	##		self.ID = {'type': self.__tablename__, 'id': self.id}
	##		#{u'status': u'Done', u'code': u'solan', u'id': 213L, u'project_type': u'Feature Film', u'name': u'solan'}
	##
	##		if 'code' in self.columns():
	##			self.ID['code'] = self.code
	##		elif 'name' in self.columns():
	##			self.ID['name'] = self.name

class User:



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


class Scene:



	### Version/Shot
	##Asset.files = sq.orm.relationship(whore('Assetfile'),
	##                                  back_populates = 'asset',
	##                                  lazy=True)
	##Assetfile.asset = sq.orm.relationship(whore('Asset'),
	##                                      back_populates='files',
	##                                      primaryjoin='Assetfile.asset_id==Asset.id',
	##                                      lazy=False)
	##Assetfile.asset_id = sq.Column(sq.Integer, sq.ForeignKey(whore('Asset.id')))


class Shot:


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

	def extract(self):
		data = super(Shot, self).extract()
##		if self.__dict__.get('versions'):
##			data['version_latest'] = self.version_latest
##			if data['version_latest'] is not None:
##				data['version_latest'] = data['version_latest'].extract()
##				data['version_latest']['path_full'] = self.version_latest.pathXX()
		data['seconds'] = self.seconds
		return data

class Note:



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

class Recipient:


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


TASKABLE_ENTITIES ...
\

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

def __many_to_many():pass


##x_Note_Recipients = sqh.setup_many_to_many(Note, User,
##                                    first_attr = 'received_notes',
##                                    second_attr = 'recipients',
##                                    secondary_table_name = 'x_Note_Recipients',
##                                    lazy_first = 'subquery',
##                                    lazy_second = 'select',
##                                    prnt=True)


# HMMM, HOW TO NAME THESE
"""
THINGS THAT EXIST ON DISK:
Project, Asset, Assetfile, Element, Sequence, Scene, Shot, Media, Version

META SHIT:
User, Note, Reply, Recipient, Tag, Task
"""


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
#basj()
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