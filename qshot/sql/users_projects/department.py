from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import relationship
from sqlalchemy import Column, String, Boolean, Integer

from .. import base
#from . import mixin


class Department(base.EntityBase, base.DeclarativeBase):#, mixin.QprojectMixin):

    __tablename__ = "Department"

    users = association_proxy(
        'roles',
        'user' + '' + '' + 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXX', # where is this attr?
        creator=lambda u: Role(user=u)
    )

    roles = relationship(
        "Role",
        back_populates = "department",
        cascade = 'all, delete-orphan',
        primaryjoin = 'Department.id==Role.department_id'
    )

    code = Column(String(128))
    order = Column(Integer)