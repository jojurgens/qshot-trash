from sqlalchemy import Column, String, Boolean, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship


from .. import base


class Client(base.EntityBase, base.DeclarativeBase):#, mixin.QprojectMixin):

    __tablename__ = "Client"

    code       = Column(String(128))
    contact    = Column(String(128))
    address    = Column(String(128))
    mail       = Column(String(128))
    phone      = Column(String(128))
    web        = Column(String(128))
    fm         = Column(Integer)
    about      = Column(Text)
    sync_date  = Column(DateTime)

    # this can wait: Perhaps client / project should be m2m
    ##projects   = relationship('Project',
    ##                          lazy = False,
    ##                          back_populates='client',
    ##                          primaryjoin='Client.id==Project.client_id')
    ##project_id = Column('project_id',
    ##                    Integer,
    ##                    ForeignKey('Project.id'))