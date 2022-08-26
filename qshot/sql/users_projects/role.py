from __future__ import print_function, division

from sqlalchemy import Column, Integer, String, Boolean, Integer, Date, ForeignKey
from sqlalchemy.orm import relationship

import qshot
from qshot.sql import base
from sqlalchemy.ext.associationproxy import association_proxy


class Role(base.EntityBase, base.DeclarativeBase):
    __tablename__ = 'Role'

    id = Column(Integer, primary_key=True)
    user_id = Column('user_id', Integer,
                     ForeignKey('User.id'))

    user = relationship('User',
                        back_populates='roles',
                        primaryjoin='Role.user_id==User.id')

    department_id = Column('department_id', Integer,
                           ForeignKey('Department.id'))

    department = relationship('Department',
                              back_populates='roles',
                              primaryjoin='Role.department_id==Department.id')

    project_id = Column('project_id', Integer,
                     ForeignKey('Project.id'),
                     nullable=False)

    project = relationship('Project',
                           back_populates='roles',
                           primaryjoin='Role.project_id==Project.id')

    projectname  = Column(String(256), default='')
    username     = Column(String(256), default='')
    deptname     = Column(String(256), default='')
    step         = Column(String(256), default='')
    supervisor   = Column(Boolean, default=False)
    start_date   = Column(Date)
    end_date     = Column(Date)

    def __init__(self, department=None, user=None, project=None, **kwargs):
        super(Role, self).__init__()
        self.department = department
        self.user = user
        self.project = project

        self.projectname = project.code
        self.username = user.shortname or user.code
        self.deptname = department.code
        self.code = u'{projectname} {deptname} {username}'.format(**self.__dict__)

        for k, v in kwargs.items():
            self[k] = v

    #def __repr__(self):
    #    return ('<Role %s - %s, %s, %s>'
    #            % (self.id, self.department.code,
    #               self.user.shortname or self.user.code, self.project.code))

    #def _composite_key(self):
    #    return {
    #        'user_id': self.user_id,
    #        'department_id': self.department_id,
    #        'project_id': self.project_id,
    #    }