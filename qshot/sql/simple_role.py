""" Simplified version of Role table without relations, for use in Qshot
3.7.6 so that we can display role data

"""
from __future__ import print_function, division

from sqlalchemy import Column, Integer, String, Boolean, Integer, Date, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship

import qshot
from qshot.sql import base
from sqlalchemy.ext.associationproxy import association_proxy

class Department(base.DeclarativeBase):
    __auto_name__ = False
    __tablename__ = "Departments"

    department_id = Column(
        "id",
        Integer,
        primary_key=True
    )

    code = Column(String(128))

    def __repr__(self):
        return "Department('%s', %s)" % (self.code, self.department_id)


class Role(base.EntityBase, base.DeclarativeBase):
	__tablename__ = 'Role'

	id = Column(Integer, primary_key=True)
	#fm = Column(Integer)

	name = Column(String(256), default='')

	# Name is usually inherited from BaseRole, but we do set that value on
	# each Role record, which is easier to deal with than having to use jons
	# to get it all the time (im lazy)specific override of BaseRole.code
	name_override = Column(Boolean, default=False, doc='Name is not the same as defaulot name on BaseRole')

	baserole_id = Column('baserole_id', Integer, nullable=False)

	username = Column(String(256), default='',
					  doc='Debug column for user shortname/code. Do not use this in production')
	user_id = Column('user_id', Integer,
	                 ForeignKey('User.id'))
	user_fm = Column(Integer)


	departmentname = Column(String(256), default='')
	department_id = Column('department_id', Integer)
	department_fm = Column(Integer)

	projectname = Column(String(256), default='')
	projectname_override = Column(Boolean, default=False,
								  doc='projectname is for project that doesnt exist in Qshot')
	project_id = Column('project_id', Integer,
	                    ForeignKey('Project.id'),
	                    nullable=False)
	project_fm = Column(Integer)

	tagstr         = Column(String(2048), default='', doc='qshot only')
	#supervisor     = Column(Boolean, default=False)
	start_date     = Column(Date)
	end_date       = Column(Date)
	comment        = Column(String(2048), default='')
	status         = Column(String(128), default='')
	sync_status    = Column(String(2048), default='', doc='qshot only')
	sync_date      = Column(DateTime, doc='qshot only')
	workload       = Column(Integer, doc='No idea what this is for')
	primary_position = Column(Integer, doc='Not sure if we need this')
	employment_type  = Column(String(128), default='')
	order            = Column(Integer, default=0)


	#department_label_override  = Column(String(256), default='', doc='Role specific override of department.code')
	location_override    = Column(String(256), default='', doc='Role specific override of baserole.location')
	category_override    = Column(String(256), default='', doc='Role specific override of baserole.category')


	def __repr__(self):
		return ('<Role %s - %s, %s, %s (%s)>'
		        % (self.id, self.department.code,
		           self.username, self.projectname, self.id))