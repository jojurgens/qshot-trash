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


from qshot.sql.users_projects import User



class Department(base.DeclarativeBase):

    __auto_name__ = False
    __tablename__ = "Department"
    __mapper_args__ = {"polymorphic_identity": "Department"}

    department_id = Column(
        "department_id",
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
        primaryjoin='Department.id==Department_Users.department_id',
        doc="""List of users representing the members of this department."""
    )

    code = Column(String(128))
    def __init__(self, code):
        #super(Role, self).__init__(**kwargs)
        self.code = code

    def __repr__(self):
        return "Department('%s', %s)" % (self.code, self.id)


# DEPARTMENTS_USERS
class DepartmentUser(Base):
    __tablename__ = 'Department_Users'

    user_id = Column('user_id', Integer,
                     ForeignKey('User.id'),
                     primary_key=True)

    user = relationship('User',
                        back_populates='department_role',
                        primaryjoin='DepartmentUser.user_id==User.id')

    department_id = Column('department_id', Integer,
                           ForeignKey('Department.id'), primary_key=True)

    department = relationship('Department',
                              back_populates='user_role',
                              primaryjoin='DepartmentUser.department_id==Department.department_id')

    role_id = Column('role_id', Integer,
                     ForeignKey('Role.id'),
                     nullable=False,
                     primary_key=True)

    role = relationship('Role',
                        primaryjoin='DepartmentUser.role_id==Role.role_id')
    title = Column(String(128), nullable=False)

    code = Column(String(128))

    def __init__(self, department=None, user=None, role=None, title=''):
        self.department = department
        self.code = str(department)
        self.user = user
        self.role = role
        self.title = title

    def __repr__(self):
        return ('<DepartmentUser %s - %s, %s, %s>'
                % (self.title, self.department, self.user, self.role))

    def _composite_key(self):
        return {
            'user_id': self.user_id,
            'department_id': self.department_id,
            'role_id': self.department_id,
        }



class Role(base.DeclarativeBase):
    __tablename__ = 'Role'
    __mapper_args__ = {"polymorphic_identity": "Role"}

    role_id = Column('role_id', Integer,
                     #ForeignKey('Entities.id'),
                     primary_key=True)

    code = Column(String(128))
    def __init__(self, code):
        #super(Role, self).__init__(**kwargs)
        self.code = code

    def __repr__(self):
        return "Role('%s', %i)" % (self.code, self.role_id)


def create_department_user(department):
    """helper function to create DepartmentUser instance on association proxy
    """
    from stalker.models.department import DepartmentUser
    return DepartmentUser(department=department)




User.departments = association_proxy(
        'department_role',
        'department',
        creator=lambda d: create_department_user(d)
    )

User.department_role = relationship(
        'DepartmentUser',
        back_populates='user',
        cascade='all, delete-orphan',
        primaryjoin='User.id==Department_Users.user_id',
        doc="""A list of :class:`.Department` s that
        this user is a part of"""
    )