#import qshot.sql._sqlalchemy_imports
import qshot.sql._sqlalchemy_imports as sq
from qshot.sql._sqlalchemy_imports import not_, or_, and_, or_
sqlalchemy = sq.sqlalchemy

from qshot.sql import whore
from qshot.sql.base import DeclarativeBase, Base, EntityBase, DeclarativeBase, ProjectLink_mixin
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.associationproxy import association_proxy
from qshot.sql._sqlalchemy_imports import Column, String, Integer, ForeignKey, backref, relationship

class User2(EntityBase, DeclarativeBase):
	__tablename__ = 'User2'
	id = Column(Integer, primary_key=True)

	# association proxy of "user_keywords" collection
	# to "keyword" attribute
	#keywords = association_proxy('linked_keywords', 'keyword')

	def __init__(self, name):
		self.code = name

	def __repr__(self):
		return 'User2(%s)' % repr(self.code)


class Keyword(EntityBase, DeclarativeBase):
	__tablename__ = 'keyword'
	code = Column(String(64))
	id = Column(Integer, primary_key=True)
	#keyword = Column(String(64))

##	users = association_proxy('linked_users', 'user')
##	#keywords = association_proxy('user_keywords', 'keyword')


	def __init__(self, keyword):
		self.code = keyword

	def __repr__(self):
		return 'Keyword(%s)' % repr(self.code)



setattr(User2, 'keywords',
        association_proxy('linked_keywords', 'keyword'))

setattr(Keyword, 'users',
        association_proxy('linked_users', 'user'))

class UserKeyword(DeclarativeBase):
	__tablename__ = 'User_keyword'
	id = Column(Integer, primary_key=True)
	code = Column(String(64))
	user_id     = Column(Integer, ForeignKey('User2.id'), primary_key=True)
	keyword_id  = Column(Integer, ForeignKey('keyword.id'), primary_key=True)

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
		self.code = str(keyword)

# ------------------------------------------------------------------------------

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





"""associationproxy is used to create a read/write view of a target attribute
across a relationship. It essentially conceals the usage of a 'middle'
attribute between two endpoints, and can be used to cherry-pick fields from a
collection of related objects or to reduce the verbosity of using the
association object pattern. Applied creatively, the association proxy allows
the construction of sophisticated collections and dictionary views of
virtually any geometry, persisted to the database using standard,
transparently configured relational patterns.
"""

# Could not determine join condition between parent/child tables on
# relationship LinkShotAsset.asset - there are no foreign keys linking these
# tables. Ensure that referencing columns are associated with a ForeignKey or
# ForeignKeyConstraint, or specify a 'primaryjoin' expression.




"""
##class Shot2(EntityBase, DeclarativeBase):
##	__tablename__ = 'Shot2'
##	id = sq.Column(sq.Integer, primary_key=True)
##	code = sq.Column(sq.String(64))
##
##	# association proxy of "ShotAssetLinks" collection
##	# to "asset" attribute
##	assets = association_proxy('asset_links', 'asset')
##
##	def __init__(self, code):
##		self.code = code
##
##	def __repr__(self):
##		return 'Shot2(%s)' % repr(self.code)
##
##
##class Asset2(EntityBase, DeclarativeBase):
##	__tablename__ = 'Asset2'
##	id = sq.Column(sq.Integer, primary_key=True)
##	code = sq.Column(sq.String(64))
##
##	# association proxy of "ShotAssetLinks" collection
##	# to "asset" attribute
##	shots = association_proxy('shot_links', 'shot')
##
##	def __init__(self, code):
##		self.code = code
##
##	def __repr__(self):
##		return 'Asset(%s)' % repr(self.code)



class ShotAssetLink(DeclarativeBase):
	__tablename__ = 'Shotassetlink'
	id = sq.Column(sq.Integer, primary_key=True)
	code = sq.Column(sq.String(50))
	shot_id  = sq.Column(sq.Integer, sq.ForeignKey('Shot.id'), primary_key=True)
	asset_id = sq.Column(sq.Integer, sq.ForeignKey('Asset.id'), primary_key=True)

	special_key = sq.Column(sq.String(50))

	# bidirectional attribute/collection of "Shot"/"ShotAssetLinks"
	shot = sq.relationship(Shot,
	                       backref=sq.backref("asset_links",
	                                          cascade="all, delete-orphan"),
	                       #primaryjoin='ShotAssetLink.shot_id==Shot.id',
	                       )

##	# bidirectional attribute/collection of "Asset"/"ShotAssetLinks"
##	asset = sq.relationship(Asset,
##	                        backref=sq.backref("shot_links",
##	                                           cascade="all, delete-orphan"),
##	                        #primaryjoin='ShotAssetLink.asset_id==Asset.id',
##	                       )

	def __init__(self, asset=None, user=None, special_key=None):
		self.user = user
		self.asset = asset
		self.special_key = special_key
		self.code = 'asdasdkjaskdjaksjdk'


if __name__=='__main__':
	shot1 = Shot('s1')
	shot2 = Shot('s2')
	ass1 = Asset('solan')
	ass2 = Asset('ludvig')
	shot1.assets2 = [shot1, shot2]
	shot2.assets2 = [ass2]

	for x in [shot1,shot2,ass1,ass2]:
		x.add_to_session()
	shot2.commit()
	set
"""