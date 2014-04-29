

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


##	@orm.validates('project_id')
##	def _validate_project_id(self, key, value):
##		events.set(self, value, self.project_id, 'project_id')
##		return value



class Take(EntityBase, DeclarativeBase, ProjectLink_mixin):

	# --------------------------------------------------------------------------

##	# one to many: Shot/Take
##	shot_id = Column('shot_id', Integer,
##		              ForeignKey('Shot.id', use_alter=True, name='take_shot_ik'))
##
##	shot = relationship('Shot',
##	                    backref='takes',
##	                    primaryjoin='Take.shot_id==Shot.id',
##	                    post_update=True, uselist=False,
##	                    extension = events.ChildrenAttributeExtension(),
##	                    lazy='subquery')

	# --------------------------------------------------------------------------

	# one to one: Take - TakeImseq
	imseq = relationship("TakeImseq", uselist=False, backref="Take", lazy='subquery')
	#shot_id = Column(Integer, ForeignKey('Shot.id'))
	# --------------------------------------------------------------------------
##
##	# one to one: Take - TakeImseq
##	imseq = relationship("TakeImseq", uselist=False, backref="take", lazy='subquery')
##	shot_id = Column(Integer, ForeignKey('Shot.id'))

##	# one to many: Shot > Takes
##	shot_id = Column('shot_id', Integer,
##	                 ForeignKey('Shot.id', use_alter=True, name='shot_take_ik'))
##
##	shot = relationship('Shot', primaryjoin='Take.shot_id==Shot.id',
##	                    extension = events.ChildrenAttributeExtension(),
##	                    post_update=True, uselist=False ,
##	                    backref='takes',
##	                    lazy='subquery')






##	take = relationship('Take', primaryjoin = 'TakeImseq.take_id==Take.id',
##	                     post_update=True, uselist=False, backref='imseq',
##	                     lazy='subquery')



	"""
class Parent(Base):
    __tablename__ = 'parent'
    id = Column(Integer, primary_key=True)
    child = relationship("Child", uselist=False, backref="parent")

class Child(Base):
    __tablename__ = 'child'
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey('parent.id'))
OR

class Parent(Base):
    __tablename__ = 'parent'
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey('child.id'))
    child = relationship("Child", backref=backref("parent", uselist=False))

class Child(Base):
    __tablename__ = 'child'
    id = Column(Integer, primary_key=True)
	"""


##Task.users = relationship('User',
##                          back_populates='tasks',
##                          secondary='x_Task_User', post_update=True,
##                          lazy='subquery')
##
##User.tasks = relationship("Task",
##                          back_populates="users",
##                          extension = events.ChildrenAttributeExtension(),
##                          secondary="x_Task_User",
##                          lazy='subquery')







#take_id = Column(Integer, ForeignKey('take.id', use_alter=True, name='Take_imseq_id'))

"""
class Parent(Base):
    __tablename__ = 'parent'
    id = Column(Integer, primary_key=True)
    child = relationship("Child", uselist=False, backref="parent")

class Child(Base):
    __tablename__ = 'child'
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey('parent.id'))
OR

class Parent(Base):
    __tablename__ = 'parent'
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey('child.id'))
    child = relationship("Child", backref=backref("parent", uselist=False))

class Child(Base):
    __tablename__ = 'child'
    id = Column(Integer, primary_key=True)
"""

##	take_id = Column('take_id', Integer,
##	                 ForeignKey('Take.id', use_alter=True, name='imseq_id'))
##
##	take = relationship('Take', primaryjoin='TakeImseq.take_id==Take.id',
##	                    extension = events.ChildrenAttributeExtension(),
##	                    post_update=True, uselist=False , backref='scenes')


##	def extract(self, projects=True):
##		data = {}
##		for key in self.__table__._columns.keys():
##			data[key] = getattr(self, key)
##		#data['projects'] = [p.extract() for p in self.projects]
##
##		if data and 'id' not in data:
##			# Data may be incomplete if in the middle of a save:
##			# Gotta figure out this - it's completely fucked up
##			prinxt 'incomplete data', self, id(self)
##			time.sleep(1)
##
##			for key in self.__table__._columns.keys():
##				data[key] = getattr(self, key)
##
##		if data and 'id' not in data:
##			import qshot.config as qshotConfig
##			raise qshotConfig.DatabaseError('Incomplete data. Please restart')
##
##		return data




##def Task_Shot(Task, Shot):
##	Task.shots  = sq.orm.relationship('Shot',
##		                       back_populates='tasks',
##		                       secondary='x_Task_Shot',
##		                       post_update=True,
##		                       lazy='subquery')
##
##	Shot.tasks = sq.orm.relationship("Task",
##		                         back_populates="shots",
##		                         extension = _events.AttributeExtension_ManyToMany(),
##		                         secondary="x_Task_Shot",
##		                         lazy='subquery')
##
##	return Table("x_Task_Shot", _base.DeclarativeBase.metadata,
##	             sq.Column("Task_id", sq.Integer, sq.ForeignKey("Task.id")),
##	             sq.Column("Shot_id", sq.Integer, sq.ForeignKey("Shot.id")))
##x_Task_Shot = Task_Shot(Task, Shot)

"""
# many to many: Project/User
Shot.versions  = sq.orm.relationship('Version',
                              back_populates='shots',
                              secondary='x_Shot_Version', post_update=True,
                              lazy='subquery')

Version.shots = sq.orm.relationship("Shot",
                             back_populates="versions",
                             extension = events.ChildrenAttributeExtension(),
                             secondary="x_Shot_Version",
                             lazy='subquery')

x_Shot_Version = Table("x_Shot_Version", _base.DeclarativeBase.metadata,
                       sq.Column("Shot_id", sq.Integer, sq.ForeignKey("Shot.id")),
                       sq.Column("Version_id", sq.Integer, sq.ForeignKey("Version.id"))
)
"""


class __HARVEST:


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
		# ------------------------------------------------------------------------------
		# ------------------------------------------------------------------------------

		class WorkDay(EntityBase, DeclarativeBase):
			__tablename__ =  whore('WorkDay')

			date     = sq.Column(sq.Date, nullable=False)
			username = sq.Column(sq.Unicode(64), nullable=True)

			def __init__(self, date=None, user=None, **kwargs):
				kwargs['code'] = '%s/%s' % (user.code, date)
				super(WorkDay, self).__init__(date=date, user=user, **kwargs)



		class WorkEntry(EntityBase, DeclarativeBase):
			__tablename__ =  whore('WorkEntry')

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

		"""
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
		                                  primaryjoin='WorkEntry.project_id==project.id',
		                                  back_populates='Project')

		WorkEntry.project_id = sq.Column(sq.Integer, sq.ForeignKey('project.id'))
		WorkEntry.project    = sq.orm.relationship('Project',
		                                  primaryjoin='WorkEntry.project_id==project.id',
		                                  back_populates='work',
		                                  lazy='subquery')

		# ------------------------------------# user relations

		# WorkEntry < > User
		User.work = sq.orm.relationship('WorkEntry',
		                                primaryjoin='WorkEntry.user_id==User.id',
		                                back_populates='User')

		WorkEntry.user_id = sq.Column(sq.Integer, sq.ForeignKey('User.id'))
		WorkEntry.user    = sq.orm.relationship('User',
		                                        primaryjoin='WorkEntry.user_id==User.id',
		                                        back_populates='work',
		                                        lazy='subquery')

		# WorkDay < > User
		User.WorkDays = sq.orm.relationship('WorkDay',
		                                    primaryjoin='WorkDay.user_id==User.id',
		                                    back_populates='User')
		WorkDay.user_id = sq.Column(sq.Integer, sq.ForeignKey('User.id'))
		WorkDay.user    = sq.orm.relationship('User',
		                                      primaryjoin='WorkDay.user_id==User.id',
		                                      back_populates='WorkDays',
		                                      lazy='subquery')
		"""