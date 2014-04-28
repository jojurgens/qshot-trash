from qshot.sql.base import *
import qshot.sql.events as _events


# one to many: Scene/Sequence
def Scene_Sequence(Scene, Sequence):
	Scene.sequence_id = sq.Column('sequence_id', sq.Integer,
		                       sq.ForeignKey('Sequence.id', use_alter=True, name='scene_sequence_idik'))

	Scene.sequence = sq.orm.relationship('Sequence', primaryjoin='Scene.sequence_id==Sequence.id',
		                          extension = _events.ChildrenAttributeExtension(),
		                          post_update=True, uselist=False , backref = 'scenes')

# ==============================================================================


# one to many: Shot/Sequence
def Shot_Sequence(Shot, Sequence):
	Shot.sequence_id = sq.Column('sequence_id', sq.Integer,
		                      sq.ForeignKey('Sequence.id', use_alter=True,
		                                 name='shot_sequence_idik'))

	Shot.sequence = sq.orm.relationship('Sequence', primaryjoin='Shot.sequence_id==Sequence.id',
		                         extension = _events.ChildrenAttributeExtension(),
		                         post_update=True, uselist=False , backref = 'shots')

# ------------------------------------------------------------------------------

# one to many: Shot/Scene
def Shot_Scene(Shot, Scene):
	Shot.scene_id = sq.Column('scene_id', sq.Integer,
		              sq.ForeignKey('Scene.id', use_alter=True, name='shot_scene_ik'))

	Shot.scene = sq.orm.relationship('Scene', primaryjoin='Shot.scene_id==Scene.id',
		                 extension = _events.ChildrenAttributeExtension(),
		                 post_update=True, uselist=False , backref = 'shots')


# ##############################################################################


# many to many: Project/User
def Project_User(Project, User):
	Project.users  = sq.orm.relationship('User',
		                       back_populates='projects',
		                       secondary='x_Project_User',
		                       post_update=True,
		                       lazy='subquery')

	User.projects = sq.orm.relationship("Project",
		                         back_populates="users",
		                         extension = _events.AttributeExtension_ManyToMany(),
		                         secondary="x_Project_User",
		                         lazy='subquery')

	return Table("x_Project_User", DeclarativeBase.metadata,
	             sq.Column("Project_id", sq.Integer, sq.ForeignKey("Project.id")),
	             sq.Column("User_id", sq.Integer, sq.ForeignKey("User.id")))

# ------------------------------------------------------------------------------

# many to many: Task/Asset
def Task_Asset(Task, Asset):
	Asset.tasks  = sq.orm.relationship('Task',
		                       back_populates='assets',
		                       secondary='x_Task_Asset',
		                       post_update=True,
		                       lazy='subquery')

	Task.assets = sq.orm.relationship("Asset",
		                      back_populates="tasks",
		                      extension = _events.AttributeExtension_ManyToMany(),
		                      secondary="x_Task_Asset",
		                      lazy='subquery')

	return Table("x_Task_Asset", DeclarativeBase.metadata,
		                sq.Column("Task_id", sq.Integer, sq.ForeignKey("Task.id")),
		                sq.Column("Asset_id", sq.Integer, sq.ForeignKey("Asset.id"))
	)

# ------------------------------------------------------------------------------

# many to many: Task/Shot
def Task_Shot(Task, Shot):
	Shot.tasks  = sq.orm.relationship('Task',
		                       back_populates='shots',
		                       secondary='x_Task_Shot',
		                       post_update=True,
		                       lazy='subquery')

	Task.shots = sq.orm.relationship("Shot",
		                      back_populates="tasks",
		                      extension = _events.AttributeExtension_ManyToMany(),
		                      secondary="x_Task_Shot",
		                      lazy='subquery')

	return Table("x_Task_Shot", DeclarativeBase.metadata,
		                sq.Column("Task_id", sq.Integer, sq.ForeignKey("Task.id")),
		                sq.Column("Shot_id", sq.Integer, sq.ForeignKey("Shot.id"))
	)

# ------------------------------------------------------------------------------

# many to many: Task/User
def Task_User(Task, User):
	Task.users  = sq.orm.relationship('User',
		                       back_populates='tasks',
		                       secondary='x_Task_User',
		                       post_update=True,
		                       lazy='subquery')

	User.tasks = sq.orm.relationship("Task",
		                      back_populates="users",
		                      extension = _events.AttributeExtension_ManyToMany(),
		                      secondary="x_Task_User",
		                      lazy='subquery')

	return Table("x_Task_User", DeclarativeBase.metadata,
	             sq.Column("Task_id", sq.Integer, sq.ForeignKey("Task.id")),
	             sq.Column("User_id", sq.Integer, sq.ForeignKey("User.id"))
	)

# ------------------------------------------------------------------------------

# many to many: Shot/Take
def Shot_Take(Shot, Take):
	Shot.takes  = sq.orm.relationship('Take',
		                       back_populates='shots',
		                       secondary='x_Shot_Take',
		                       post_update=True,
		                       lazy='subquery')

	Take.shots = sq.orm.relationship("Shot",
		                      back_populates="takes",
		                      extension = _events.AttributeExtension_ManyToMany(),
		                      secondary="x_Shot_Take",
		                      lazy='subquery')

	return Table("x_Shot_Take", DeclarativeBase.metadata,
		                 sq.Column("Shot_id", sq.Integer, sq.ForeignKey("Shot.id")),
		                 sq.Column("Take_id", sq.Integer, sq.ForeignKey("Take.id"))
	)
# ------------------------------------------------------------------------------


# many to many: Version/Shots
def Shot_Version(Shot, Version):
	Shot.versions  = sq.orm.relationship('Version',
                              back_populates='shots',
                              secondary='x_Shot_Version', post_update=True,
                              lazy='subquery')

	Version.shots = sq.orm.relationship("Shot",
		                         back_populates="versions",
		                         extension = _events.AttributeExtension_ManyToMany(),
		                         secondary="x_Shot_Version",
		                         lazy='subquery')

	return Table("x_Shot_Version", DeclarativeBase.metadata,
	               sq.Column("Shot_id", sq.Integer, sq.ForeignKey("Shot.id")),
	               sq.Column("Version_id", sq.Integer, sq.ForeignKey("Version.id"))
	)
# ==============================================================================

# many to many: Project/Tag
def make_relationshit(Shot, Version, lazy='subquery'):
	name_shot = Shot.__tablename__
	name_version = Version.__tablename__

	plural_shot  = '%ss' % name_shot.lower()
	plural_version = '%ss' % name_version.lower()

	secondary_table = 'x_%s_%s' % (name_shot, name_version)

	setattr(Shot, plural_version,
	        sq.orm.relationship(name_version,
	                     back_populates = plural_shot,
	                     secondary = secondary_table,
	                     post_update = True,
	                     lazy = lazy))

	setattr(Version, plural_shot,
	        sq.orm.relationship(name_shot,
	                     back_populates = plural_version,
	                     extension = _events.AttributeExtension_ManyToMany(),
	                     secondary = secondary_table,
	                     lazy = lazy))


	return Table(secondary_table, DeclarativeBase.metadata,
	             sq.Column(name_shot+"_id", sq.Integer, sq.ForeignKey(name_shot+".id")),
	             sq.Column(name_version+"_id", sq.Integer, sq.ForeignKey(name_version+".id"))
	)
