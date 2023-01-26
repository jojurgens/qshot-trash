from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import relationship
from sqlalchemy import Column, String, Boolean, Integer, DateTime

from .. import base
#from . import mixin


class Department(base.EntityBase, base.DeclarativeBase):#, mixin.QprojectMixin):

    __tablename__ = "Department"

    users = association_proxy(
        'positions',
        'user' + '' + '' + 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXX', # where is this attr?
        creator=lambda u: Role(user=u)
    )

    positions = relationship(
        "Position",
        back_populates = "department",
        cascade = 'all, delete-orphan',
        primaryjoin = 'Department.id==Position.department_id'
    )

    code = Column(String(128))
    order = Column(Integer)
    fm = Column(Integer)
    sync_date = Column(DateTime)