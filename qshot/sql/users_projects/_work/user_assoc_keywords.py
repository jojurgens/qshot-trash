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
import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment(default_username='billy.boing')

from qshot.sql import base
from sqlalchemy.ext.associationproxy import association_proxy

Base = base.DeclarativeBase


from qshot.sql.users_projects import User

User.keywords = association_proxy('user_keywords', 'keyword')

class Keyword(Base):
    __tablename__ = 'Keyword'
    id = Column(Integer, primary_key=True)
    keyword = Column('keyword', String(64))

    def __init__(self, keyword):
        self.keyword = keyword

    def __repr__(self):
        return 'Keyword(%s)' % repr(self.keyword)

class UserKeyword(base.EntityBase, base.DeclarativeBase):
    __tablename__ = 'UserKeyword'

    user_id = Column(Integer,
                     ForeignKey('User.id'))      #, primary_key=True)
    keyword_id = Column(Integer,
                        ForeignKey(Keyword.__tablename__+'.id'))#,, primary_key=True)
    special_key = Column(String(50))

    # bidirectional attribute/collection of "user"/"user_keywords"
    user = relationship(User,
                        primaryjoin='UserKeyword.user_id==User.id',
                        backref = backref("user_keywords",
                                          cascade="all, delete-orphan")
                        )

    # reference to the "Keyword" object
    keyword = relationship("Keyword")

    def __init__(self, keyword=None, user=None, special_key=None):
        assert isinstance(keyword, Keyword)
        super(UserKeyword, self).__init__(keyword.keyword, retired=False)
        self.retired = False
        self.user = user
        self.keyword = keyword
        self.special_key = special_key

    def __repr__(self):
        text = super(UserKeyword, self).__repr__()
        if self.special_key:
            text = "%s, special_key='%s')" % (text[:-1], self.special_key)
        return text


userkeywords_table = Table('userkeywords', base.DeclarativeBase.metadata,
                           Column('user_id', Integer, ForeignKey("User.id"), primary_key=True),
                           Column('keyword_id', Integer, ForeignKey(Keyword.__tablename__+".id"), primary_key=True)
)



##	kw = relationship("keyword", secondary=lambda: userkeywords_table)
##	from sqlalchemy.ext.associationproxy import association_proxy
##	keywords = association_proxy('kw', 'code')
##
##class keyword(base.EntityBase, base.DeclarativeBase):
##	__tablename__ = 'keyword'
####	id = Column(Integer, primary_key=True)
####	code = Column('keyword', String(64))
##
####	def __init__(self, code):
####		super(keyword, self).__init__(code)
####		self.code = code
##
##userkeywords_table = Table('userkeywords', base.DeclarativeBase.metadata,
##    Column('user_id', Integer, ForeignKey("User.id"),
##           primary_key=True),
##    Column('keyword_id', Integer, ForeignKey("keyword.id"),
##           primary_key=True)
##)