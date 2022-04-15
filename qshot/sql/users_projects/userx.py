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

class User(base.EntityBase, base.DeclarativeBase, base.Thumbnail_mixin): # import order is important here
    __tablename__ =  'User'

    fm            = Column(Integer,    nullable=True, doc='ID of corresponding entry in FileNaker')
    firstname     = Column(String(96),  default='')
    middlename    = Column(Unicode(96), default=u'', doc='Synced from Qore')
    lastname      = Column(Unicode(96), default=u'', doc='Synced from Qore')
    shortname     = Column(Unicode(64), default=u'', doc='Synced from Qore')
    fm_shortname  = Column(Unicode(96), default=u'', doc='Synced from Qore')
    fm_nickname   = Column(Unicode(96), default=u'', doc='Synced from Qore')

    login         = Column(String(256),
                               default='',
                           doc=('Login name in Active Directory - or similar on Linux/Mac.'))
    employee_id   = Column(Integer) # Tripletex legacy. Deprecating
    name          = Column(Unicode(77), default=u'', doc='Qshot display name')
    active        = Column(Boolean,     default=1)
    assign_tasks  = Column(Boolean,     default=1)
    qshot_user    = Column(Boolean,     default=1)
    email         = Column(String(64),  default='')
    email_private = Column(String(64),  default='')
    retired       = Column(Boolean,     default=0)
    info          = Column(String(256), default='')
    location      = Column(String(64),  default='')
    phone         = Column(String(16),  default='')
    long_gone     = Column(Boolean,     default=0)
    _read_notes   = Column(String(6666)) # evals string to create Python dict. Security risk!

    # Deprecated column, but still needed until removed from Qshot gui code:
    aliases       = Column(Unicode(256), default='')


    def __repr__(self):
        name = self.login if self.login else (self.shortname if self.shortname else self.code)
        return u"<%s(login='%s', id=%s) at %s>"\
                       % (self.__class__.__name__, self.login, self.id,
                  str(hex(id(self)).upper().replace('X', 'x'))[0:-1])

    @validates('firstname')
    def _validate_firstname(self, key, value):
        if not self.name and self.lastname:
            self.name = value + ' ' + self.lastname
        return value

    @validates('lastname')
    def _validate_lastname(self, key, value):
        if not self.name and self.firstname:
            self.name = self.firstname + ' ' + value
        return value

    @validates('name')
    def _validate_name(self, key, value):
        if not self.code:
            self.code = _str_safe(value)
        return value