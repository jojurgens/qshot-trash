from __future__ import print_function, division

__all__ = ['User', 'Keyword']
import datetime as dt

import sqlalchemy
from sqlalchemy.orm import validates
from sqlalchemy import not_, or_, and_, or_
from sqlalchemy import Column, Unicode, Date, BigInteger, Integer, Float, String, Boolean

from sqlalchemy import Table, Column, Integer, ForeignKey
from sqlalchemy.orm import relationship, backref

import qshot
from qshot.sql import base
from sqlalchemy.ext.associationproxy import association_proxy

Base = base.DeclarativeBase


from qshot.sql.users_projects import User, Project


DEPARTMENTS = False
if DEPARTMENTS:
    class Department(base.DeclarativeBase):

        __auto_name__ = False
        __tablename__ = "Departments"
        __mapper_args__ = {"polymorphic_identity": "Department"}

        department_id = Column(
            "id",
            Integer,
            primary_key=True
        )

        users = association_proxy(
            'user_role',
            'user',
            creator=lambda u: DepartmentUser(user=u)
        )

        user_role = relationship(
            "DepartmentUser",
            back_populates="department",
            cascade='all, delete-orphan',
            primaryjoin='Departments.c.id==Department_Users.c.did',
            doc="""List of users representing the members of this department."""
        )

        code = Column(String(128))
        def __init__(self, code):
            #super(Role, self).__init__(**kwargs)
            self.code = code

        def __repr__(self):
            return "Department('%s', %s)" % (self.code, self.department_id)


# DEPARTMENTS_USERS
class DepartmentUser(Base):
    __tablename__ = 'Department_Users'

    user_id = Column('uid', Integer,
                     ForeignKey('User.id'),
                     primary_key=True)

    user = relationship('User',
                        back_populates='department_role',
                        primaryjoin='DepartmentUser.user_id==User.id')

    if DEPARTMENTS:
        department_id = Column('did', Integer,
                               ForeignKey('Departments.id'), primary_key=True)

        department = relationship('Department',
                                  back_populates='user_role',
                                  primaryjoin='DepartmentUser.department_id==Department.department_id')
    else:
        role_id = Column('rid', Integer,
                         ForeignKey('Role.id'),
                         nullable=False,
                         primary_key=True)

        role = relationship('Role',
                               back_populates='users',
                               primaryjoin='DepartmentUser.role_id==Role.id')

    project_id = Column('pid', Integer,
                     ForeignKey('Project.id'),
                     nullable=False,
                     primary_key=True)

    project = relationship('Project',
                           back_populates='users',
                           primaryjoin='DepartmentUser.project_id==Project.id')
    title = Column(String(128), nullable=False)

    code = Column(String(128))

    def __init__(self, department=None, user=None, role=None, project=None, title=''):
        if DEPARTMENTS:
            self.department = department
        self.code = str(department)
        self.title = title

        self.user = user
        self.role = role
        self.project = project

    def __repr__(self):
        if DEPARTMENTS:
            return ('<DepartmentUser %s - %s, %s, %s>'
                    % (self.title, self.department, self.user, self.role))
        else:
            return ('<DepartmentUser %s - %s, %s>'
                    % (self.title, self.user, self.role))

    def _composite_key(self):
        key = {
            'user_id': self.user_id,
            'project_id': self.project_id,
            'role_id': self.role_id,
        }
        if DEPARTMENTS:
            key['department_id'] = self.department_id
        return key



class Role(base.DeclarativeBase):
    __tablename__ = 'Role'
    __mapper_args__ = {"polymorphic_identity": "Role"}

    if not DEPARTMENTS:
        id = Column('id', Integer,
                    #ForeignKey('Entities.id'),
                    primary_key=True)
        users = association_proxy(
            'user_role',
            'user',
            creator=lambda u: GubbeTryneDontCreateRolesDirectly(user=u)
        )

        user_role = relationship(
            "DepartmentUser",
            back_populates="users",
            cascade='all, delete-orphan',
            primaryjoin='Role.c.id==Department_Users.c.rid',
            doc="""List of users representing the members of this department."""
        )

    code = Column(String(128))
    def __init__(self, code):
        #super(Role, self).__init__(**kwargs)
        self.code = code

    def __repr__(self):
        return "Role('%s', %s)" % (self.code, self.role_id)


def create_department_user(department):
    """helper function to create DepartmentUser instance on association proxy
    """
    from stalker.models.department import DepartmentUser
    return DepartmentUser(department=department)




Project.departments = association_proxy(
        'department_role',
        'department',
        creator=lambda d: create_department_user(d)
    )

Project.users = relationship(
        'DepartmentUser',
        back_populates='project',
        cascade='all, delete-orphan',
        primaryjoin='Project.id==Department_Users.c.pid',
        doc="""A list of :class:`.Department` s that
        this user is a part of"""
    )



User.departments = association_proxy(
        'department_role',
        'department',
        creator=lambda d: create_department_user(d)
    )

User.department_role = relationship(
        'DepartmentUser',
        back_populates='user',
        cascade='all, delete-orphan',
        primaryjoin='User.id==Department_Users.c.uid',
        doc="""A list of :class:`.Department` s that
        this user is a part of"""
    )

