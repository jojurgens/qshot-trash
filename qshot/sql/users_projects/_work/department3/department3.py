"""
**AssociationProxy**

A descriptor that presents a read/write view of an object attribute.

The :func:`.association_proxy` function is provided as the usual
entrypoint here, though :class:`.AssociationProxy` can be instantiated
and/or subclassed directly.

:param target_collection: Name of the collection we'll proxy to,
  usually created with :func:`.relationship`.

:param attr: Attribute on the collected instances we'll proxy
  for.  For example, given a target collection of [obj1, obj2], a
  list created by this proxy property would look like
  [getattr(obj1, attr), getattr(obj2, attr)]

:param creator: Optional. When new items are added to this proxied
  collection, new instances of the class collected by the target
  collection will be created.  For list and set collections, the
  target class constructor will be called with the 'value' for the
  new instance.  For dict types, two arguments are passed:
  key and value.

  If you want to construct instances differently, supply a 'creator'
  function that takes arguments as above and returns instances.

:param cascade_scalar_deletes: when True, indicates that setting
 the proxied value to ``None``, or deleting it via ``del``, should
 also remove the source object.  Only applies to scalar attributes.
 Normally, removing the proxied target will not remove the proxy
 source, as this object may have other state that is still to be
 kept.

 .. versionadded:: 1.3

 .. seealso::

    :ref:`cascade_scalar_deletes` - complete usage example

:param getset_factory: Optional.  Proxied attribute access is
  automatically handled by routines that get and set values based on
  the `attr` argument for this proxy.

  If you would like to customize this behavior, you may supply a
  `getset_factory` callable that produces a tuple of `getter` and
  `setter` functions.  The factory is called with two arguments, the
  abstract type of the underlying collection and this proxy instance.

:param proxy_factory: Optional.  The type of collection to emulate is
  determined by sniffing the target collection.  If your collection
  type can't be determined by duck typing or you'd like to use a
  different collection implementation, you may supply a factory
  function to produce those collections.  Only applicable to
  non-scalar relationships.

:param proxy_bulk_set: Optional, use with proxy_factory.  See
  the _set() method for details.

:param info: optional, will be assigned to
 :attr:`.AssociationProxy.info` if present.

"""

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


from qshot.sql.users_projects.project import Project
from qshot.sql.users_projects.user import User

#class _Base(base.DeclarativeBase)

BASE = base.Base

class Department(base.Base, base.DeclarativeBase):

    __auto_name__ = False
    __tablename__ = "Department"
    #__mapper_args__ = {"polymorphic_identity": "Department"}

    id = Column(
        "id",
        Integer,
        primary_key=True
    )

    users = association_proxy(
        'user_roles',
        'user' + '' + '' + 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXX', # where is this attr?
        creator=lambda u: ProjectUserRole(user=u)
    )

    user_roles = relationship(
        "ProjectUserRole",
        back_populates="department",
        cascade='all, delete-orphan',
        primaryjoin='Department.id==ProjectUserRole.department_id'
    )

    code = Column(String(128))
    def __init__(self, code):
        self.code = code

    def __repr__(self):
        return "Department('%s', %s)" % (self.code, self.id)


class ProjectUserRole(base.Base, base.DeclarativeBase):
    __tablename__ = 'ProjectUserRole'
    #__mapper_args__ = {"polymorphic_identity": "ProjectUserRole"}

    id = Column(Integer, primary_key=True)
    user_id = Column('user_id', Integer,
                     ForeignKey('User.id'),
                     #primary_key=True
                     )

    user = relationship('User',
                        back_populates='project_roles',
                        primaryjoin='ProjectUserRole.user_id==User.id')

    department_id = Column('department_id', Integer,
                           ForeignKey('Department.id'),
                           #primary_key=True
                           )

    department = relationship('Department',
                              back_populates='user_roles',
                              primaryjoin='ProjectUserRole.department_id==Department.id')

    project_id = Column('project_id', Integer,
                     ForeignKey('Project.id'),
                     nullable=False,
                     #primary_key=True
                     )

    project = relationship('Project',
                           back_populates='user_roles',
                           primaryjoin='ProjectUserRole.project_id==Project.id')
    title = Column(String(128), nullable=False)

    code = Column(String(128))

    def __init__(self, department=None, user=None, role=None, project=None, title=''):
        self.department = department
        self.code = str(department)
        self.user = user
        self.role = role
        self.project = project
        self.title = title

    def __repr__(self):
        return ('<ProjectUserRole %s - %s, %s, %s>'
                % (self.id, self.department.code,
                   self.user.shortname or self.user.code, self.project.code))

    def _composite_key(self):
        return {
            'user_id': self.user_id,
            'department_id': self.department_id,
            'project_id': self.project_id,
        }


Project.user_roles = relationship(
        ProjectUserRole,#'ProjectUserRole',
        back_populates='project',
        cascade='all, delete-orphan',
        primaryjoin='Project.id==ProjectUserRole.project_id'
    )
Project.departments = association_proxy(
        'user_roles',
        'department',
        creator=lambda d: _creator(d)
    )
Project.users = association_proxy(
        'user_roles',
        'user',
        #creator=lambda d: _creator(d)
    )




User.project_roles = relationship(
        ProjectUserRole, #'ProjectUserRole',
        back_populates='user',
        cascade='all, delete-orphan',
        primaryjoin='User.id==ProjectUserRole.user_id'
    )
User.departments = association_proxy(
        'project_roles',
        'department'
    )
User.projects = association_proxy(
        'project_roles',
        'project',
        creator=lambda d: _creator(d)
    )