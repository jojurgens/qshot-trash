from sqlalchemy.ext.associationproxy import association_proxy

from qshot.sql._sqlalchemy_imports import Column, String, Integer, ForeignKey, backref, relationship

class User2(EntityBase, DeclarativeBase):
	__tablename__ = 'User2'
	id = Column(Integer, primary_key=True)

	# association proxy of "user_keywords" collection
	# to "keyword" attribute
	keywords = association_proxy('linked_keywords', 'keyword')

	def __init__(self, name):
		self.code = name

	def __repr__(self):
		return 'User2(%s)' % repr(self.code)


class Keyword(EntityBase, DeclarativeBase):
	__tablename__ = 'keyword'
	code = Column(String(64))
	id = Column(Integer, primary_key=True)
	#keyword = Column(String(64))

	users = association_proxy('linked_users', 'user')
	#keywords = association_proxy('user_keywords', 'keyword')


	def __init__(self, keyword):
		self.code = keyword

	def __repr__(self):
		return 'Keyword(%s)' % repr(self.code)

class UserKeyword(DeclarativeBase):
	__tablename__ = 'User_keyword'
	id = Column(Integer, primary_key=True)
	code = Column(String(64))
	user_id     = Column(Integer, ForeignKey('User2.id'), primary_key=True)
	keyword_id  = Column(Integer, ForeignKey('keyword.id'), primary_key=True)

	# bidirectional attribute/collection of "user"/"user_keywords"
	user = relationship(User2,
		                backref=backref("linked_keywords",
		                                cascade="all, delete-orphan")
		                )

	keyword = relationship(Keyword,
		                backref=backref("linked_users",
		                                cascade="all, delete-orphan")
		                )

	# reference to the "Keyword" object
	#keyword = relationship("Keyword", backref='user')

	def __init__(self, keyword=None, user=None, special_key=None):
		self.user = user
		self.keyword = keyword
		self.code = str(keyword)
##
##if __name__=='__main__':
##	user = User2('bobby')
##	user.keywords = [
##		Keyword('anal'),
##		Keyword('flowers')]
##	kw = user.keywords[0]
##	user.add_to_session()
##	user.commit()
##	user




setattr(Shot, 'assets',
        association_proxy('linked_assets', 'asset'))

setattr(Asset, 'shots',
        association_proxy('linked_shots', 'shot'))


class LinkShotAsset(DeclarativeBase):
	__tablename__ = 'link_shot_asset'
	id = Column(Integer, primary_key=True)
	code = Column(String(64))
	shot_id   = Column(Integer, ForeignKey('Shot.id'), primary_key=True)
	asset_id  = Column(Integer, ForeignKey('Asset.id'), primary_key=True)

	shot = relationship(Shot,
		                backref=backref("linked_assets",
	                                    #primaryjoin='LinkShotAsset.shot_id==Shot.id',
		                                cascade="all, delete-orphan")
		                )

	asset = relationship(Asset,
		                backref=backref("linked_shots",
	                                    primaryjoin='LinkShotAsset.asset_id==Asset.id',
		                                cascade="all, delete-orphan")
		                )

	def __init__(self, shot=None, asset=None):
		self.shot = shot
		self.asset = asset
		self.code = 'Shot<%s>/Asset<%s> link' % (shot, asset)