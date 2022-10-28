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


class BaseRole(base.EntityBase, base.DeclarativeBase):
	__tablename__ = 'BaseRole'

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

	department_id = Column('department_id', Integer,
	                       ForeignKey('Department.id'))
	department = relationship('Department',
	                          backref='base_roles',
	                      primaryjoin='BaseRole.department_id==Department.id')

class Role(base.EntityBase, base.DeclarativeBase):
	__tablename__ = 'Role'

	def __init__(self, department=None, user=None, project=None, **kwargs):

		self.projectname    = kwargs.pop('projectname', '') or project.code
		self.username       = kwargs.pop('username', '')  or user.shortname or user.code
		self.departmentname = kwargs.pop('departmentname', '') or department.code

		# Set code before linking other entities!
		self.code = u'{projectname} {username} {departmentname}'.format(**self.__dict__)

		self.department = department
		self.department_fm = kwargs.get('department_fm') or department.fm

		self.user = user
		self.user_fm = kwargs.get('user_fm') or user.fm

		# project is the Qshot project. In cases where we're syncing a Qore
		# project that do not exist in Qshot yet, we will only set project_fm,
		# which is the id of the Qore project
		self.project    = project
		self.project_fm = kwargs.get('project_fm') or project.fm

		super(Role, self).__init__(**kwargs)


	id = Column(Integer, primary_key=True)
	#fm = Column(Integer)

	# Name is usually inherited from BaseRole, but we do set that value on
	# each Role record, since that's easier to deal with instead of having to
	# use joins everywhere to get it all the time (im lazy).
	name = Column(String(256), default='', doc='Inherited from BaseRole, but may be changed')
	name_override = Column(Boolean, default=False, doc='Name is DIFFERENT from default name on BaseRole')

	baserole_id = Column('baserole_id', Integer,
						 ForeignKey('BaseRole.id'))#, nullable=False)
	baserole = relationship('BaseRole',
							backref='roles',
							primaryjoin='Role.baserole_id==BaseRole.id')
	baserolename = Column(String(256), default='')
	baserole_placeholder = Column(Boolean,
								  doc= 'Temp baserole while dealing with inconsistencies in Qore')

	user = relationship('User',
	                    back_populates='roles',
	                    primaryjoin='Role.user_id==User.id')
	username = Column(String(256),
					  default='',
					  doc='Debug column for user shortname/code. Do not use this in production')
	user_id = Column('user_id', Integer,
					 ForeignKey('User.id'))
	user_fm = Column(Integer,
					 doc="Qore project id (qa_positions.employees_id)")
	user_placeholder = Column(Boolean,
							  doc='Temp user while dealing with inconsistencies in Qore')

	department = relationship('Department',
	                          back_populates='roles',
	                          primaryjoin='Role.department_id==Department.id')
	departmentname = Column(String(256), default='')
	department_id = Column('department_id', Integer,
						   ForeignKey('Department.id'))
	department_placeholder = Column(Boolean,
									doc= 'Temp department while dealing with inconsistencies in Qore')



	project = relationship('Project',
	                       back_populates='roles',
	                       primaryjoin='Role.project_id==Project.id')
	projectname = Column(String(256), default='')
	projectname_override = Column(Boolean, default=False,
								  doc='projectname is for project that doesnt exist in Qshot')
	project_id = Column('project_id', Integer,
	                    ForeignKey('Project.id'),
	                    nullable=False)
	project_fm = Column(Integer, doc="Qore project id (qa_positions.project_id)")
	project_placeholder = Column(Boolean, doc= 'Temp project while dealing with inconsistencies in Qore')

	tagstr         = Column(String(2048), default='', doc='qshot only')
	#supervisor     = Column(Boolean, default=False)
	start_date     = Column(Date, doc='Qore: qa_positions.startdate')
	end_date       = Column(Date, doc='Qore: qa_positions.enddate')
	comment        = Column(String(2048), default='', doc='Qore: qa_positions.comment')
	status         = Column(String(128), default='', doc='Qore: qa_positions.status')
	sync_status    = Column(String(2048), default='', doc='Qore -> Qshot sync status')
	sync_date      = Column(DateTime, doc='Qore -> Qshot sync status')
	workload       = Column(Integer, doc='Some Qore column - not sure')
	primary_position = Column(Integer, doc='Some Qore column - not sure')
	employment_type  = Column(String(128), default='', doc='Qore: qa_positions.qa_employment_type')
	order            = Column(Integer, default=0, doc='Some Qore column')


	#department_label_override  = Column(String(256), default='', doc='Role specific override of department.code')
	location_override    = Column(String(256), default='', doc='Role specific override of baserole.location')
	category_override    = Column(String(256), default='', doc='Role specific override of baserole.category')

	def __repr__(self):
		return ('<Role %s - %s, %s, %s (%s)>'
		        % (self.id, self.department.code,
		           self.username, self.projectname, self.id))


	#def _composite_key(self):
	#    return {
	#        'user_id': self.user_id,
	#        'department_id': self.department_id,
	#        'project_id': self.project_id,
	#    }