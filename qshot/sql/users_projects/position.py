"""
Creating a new page

Create the SqlAlchemy database table class
Run create_db

Create the page folder

Add the new data type to the header.ui. This is a bit tricky, long story.
It will be completely refactored, so just ask Jo for help.

Add as custom page type that will show under the pages menu in the Qshot window header


"""
from __future__ import print_function, division

from sqlalchemy import Column, Integer, String, Boolean, Integer, Date, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship

import qshot
from qshot.sql import base
from sqlalchemy.ext.associationproxy import association_proxy

if __name__=='__main__':
	from qshot.sql.model import Position, User, Project, Role
	import qshot.sql.helpers as sqh
	positions = Position.query()
	sqh.format_query(positions)
	role = Role.find_one(Role.code=='Animator')
	usr = User.find_one(User.shortname=='jo')
	prj = Project.find_one(Project.code=='bukkene')

	role = Position(user=usr, project=prj, role=role)
	role.add_to_session(True)
	print(sqh.format_query(Position.query()))
	positions



class Role(base.EntityBase, base.DeclarativeBase):
	__tablename__ = 'Role'

	label_no       = Column(String(256), default='')
	label_en       = Column(String(256), default='')
	location       = Column(String(256), default='')
	category       = Column(String(256), default='') # qa role
	order          = Column(Integer)
	cost_day       = Column(Integer)
	description    = Column(Text)
	responsibility = Column(Text)
	requirements   = Column(Text)
	bonus          = Column(Text)
	fm             = Column(Integer)
	sync_date      = Column(DateTime)
	sync_status    = Column(String(256))

	department_id = Column('department_id', Integer,
	                       ForeignKey('Department.id'))
	department = relationship('Department',
	                          backref='roles',
							  primaryjoin='Role.department_id==Department.id')

class Position(base.EntityBase, base.DeclarativeBase):
	__tablename__ = 'Position'

	def __init__(self, role=None, department=None, user=None, project=None, **kwargs):
		self.role    = role
		#self.projectname = kwargs.pop('projectname', '') or project.code
		#self.username    = kwargs.pop('username', '')  or user.shortname or user.code
		##if kwargs.get('department'):
		##	self.departmentname = kwargs['department'].code
		##elif kwargs.get('departmentname'):
		##	self.departmentname = kwargs.pop('departmentname', '')

		# Set code before linking other entities!
		#self.code = u'{projectname} {username} {departmentname}'.format(**self.__dict__)
		if not kwargs.get('code'):
			code = []
			if role:
				code.append(role.code)
			if project:
				code.append(project.code)
			if user:
				code.append(user.shortname)
			if code:
				kwargs['code']
			else:
				kwargs['code'] = 'POSITION'

		##self.department = department
		##if self.department:
		##	self.department_fm = kwargs.get('department_fm') or department.fm
		##	self.departmentname = kwargs['department'].code

		if user and not kwargs.get('user_fm'):
			kwargs['user_fm'] = user.fm
		if project and not kwargs.get('project_fm'):
			kwargs['project_fm'] = project.fm
		#	#self.user = user
		#kwargs['user_fm'] = kwargs.get('user_fm') or user.fm

		# project is the Qshot project. In cases where we're syncing a Qore
		# project that do not exist in Qshot yet, we will only set project_fm,
		# which is the id of the Qore project
		#self.project    = project
		#self.project_fm = kwargs.get('project_fm') or project.fm

		super(Position, self).__init__(**kwargs)


	id = Column(Integer, primary_key=True)
	fm = Column(Integer)

	# Name is usually inherited from Role, but we do set that value on
	# each Position record, since that's easier to deal with instead of having to
	# use joins everywhere to get it all the time (im lazy).
	name_cached   = Column(String(256), default='', doc='Inherited from Role.')
	name_override = Column(Boolean, default=False, doc='Name is DIFFERENT from default name on Role')

	role = relationship('Role',
						lazy = False,
						backref='positions',
						primaryjoin='Position.role_id==Role.id')
	role_id = Column('role_id', Integer,
					 ForeignKey('Role.id'))#, nullable=False)
	rolename = Column(String(256), default='')
	role_placeholder = Column(Boolean, default=False)

	user = relationship('User',
						lazy = False,
	                    back_populates='positions',
	                    primaryjoin='Position.user_id==User.id')
	user_id = Column('user_id', Integer,
					 ForeignKey('User.id'))
	username = Column(String(256),
					  default='',
					  doc='Debug column for user shortname/code. Do not use this in production')
	#user_fm = Column(Integer,
	#				 doc="Qore project id (qa_positions.employees_id)")
	user_placeholder = Column(Boolean, default=False)

	department = relationship('Department',
							  lazy = False,
	                          back_populates='positions',
	                          primaryjoin='Position.department_id==Department.id')
	department_id = Column('department_id', Integer,
						   ForeignKey('Department.id'))
	departmentname = Column(String(256), default='')
	department_placeholder = Column(Boolean, default=False)

	project = relationship('Project',
	                       back_populates='positions',
						   lazy = False,
	                       primaryjoin='Position.project_id==Project.id')
	project_id = Column('project_id', Integer,
	                    ForeignKey('Project.id'))
	projectname = Column(String(256), default='', doc='Jo is a lazy bastard')
	project_placeholder = Column(Boolean, default=False)

	tagstr           = Column(String(2048), default='', doc='qshot only')
	#supervisor      = Column(Boolean, default=False)
	start_date       = Column(Date, doc='Qore: qa_positions.startdate')
	end_date         = Column(Date, doc='Qore: qa_positions.enddate')
	comment          = Column(String(2048), default='', doc='Qore: qa_positions.comment')
	status           = Column(String(128), default='', doc='Qore: qa_positions.status')
	sync_status      = Column(String(2048), default='', doc='Qore -> Qshot sync status')
	sync_date        = Column(DateTime, doc='Qore -> Qshot sync status')
	workload         = Column(Integer, doc='Some Qore column - not sure')
	primary_position = Column(Integer, doc='Some Qore column - not sure')
	employment_type  = Column(String(128), default='', doc='Qore: qa_positions.qa_employment_type')
	order            = Column(Integer, default=0, doc='Some Qore column')

	#department_label_override  = Column(String(256), default='', doc='Position specific override of department.code')
	location_override       = Column(String(256), default='', doc='Position specific override of role.location')
	#category_override       = Column(String(256), default='', doc='Position specific override of role.category')
	responsibility_override = Column(Text, default='', doc='Position specific override of role.responsibility')

	def __repr__(self):
		if self.department:
			return ('<Position %s - %s, %s, %s (%s)>'
					% (self.id, self.department.code,
					   self.user.shortname, self.project.code, self.id))
		else:
			try:
				return ('<Position %s - %s, %s (%s)>'
						% (self.id, self.user.shortname, self.project.code, self.id))
			except:
				return super(Position, self).__repr__()


	#def _composite_key(self):
	#    return {
	#        'user_id': self.user_id,
	#        'department_id': self.department_id,
	#        'project_id': self.project_id,
	#    }

