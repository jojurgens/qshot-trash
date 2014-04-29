from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship, backref

from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User2(Base):
	__tablename__ = 'user'
	id = Column(Integer, primary_key=True)
	name = Column(String(64))

	keywords = association_proxy('linked_keywords', 'keyword')

class Keyword(Base):
	__tablename__ = 'keyword'
	id = Column(Integer, primary_key=True)
	keyword = Column(String(64))

	users = association_proxy('linked_users', 'user')


class UserKeyword(Base):
	__tablename__ = 'user_keyword'

	id =  Column(Integer, primary_key=True)
	code = Column(String(64))
	user_id = Column(Integer, ForeignKey('user.id'), primary_key=True)
	keyword_id = Column(Integer, ForeignKey('keyword.id'), primary_key=True)
	special_key = Column(String(50))

	user = relationship(User2,
		                backref=backref("linked_keywords",
		                                cascade="all, delete-orphan")
		                )

	keyword = relationship(Keyword,
		                   backref=backref("linked_users",
		                                   cascade="all, delete-orphan")
		                   )

	def __init__(self, keyword=None, user=None, special_key=None):
		self.user = user
		self.keyword = keyword
		self.special_key = special_key

user = User2(name='bobby')
kw1 = Keyword(keyword='anal')
kw2 = Keyword(keyword='flowers')
user.keywords = [kw1,kw2]
kw2.users = [user]

kw = user.keywords[0]
print kw.users[0].keywords

user