from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship, backref
import sqlalchemy as sq
sq.relationship = relationship
sq.backref = backref
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Shot2(Base):
	__tablename__ = 'Shot2'
	id = sq.Column(sq.Integer, primary_key=True)
	code = sq.Column(sq.String(64))

	# association proxy of "ShotAssetLinks" collection
	# to "asset" attribute
	assets = association_proxy('asset_links', 'asset')

	def __init__(self, code):
		self.code = code

	def __repr__(self):
		return 'Shot2(%s)' % repr(self.code)


class Asset2(Base):
	__tablename__ = 'Asset2'
	id = sq.Column(sq.Integer, primary_key=True)
	code = sq.Column(sq.String(64))
	shots = association_proxy('shot_links', 'shot')

	def __init__(self, code):
		self.code = code

	def __repr__(self):
		return 'Asset(%s)' % repr(self.code)



class ShotAssetLink(Base):
	__tablename__ = 'ShotAssetLink'
	shot_id = sq.Column(sq.Integer, sq.ForeignKey('Shot2.id'), primary_key=True)
	asset_id = sq.Column(sq.Integer, sq.ForeignKey('Asset2.id'), primary_key=True)

	special_key = sq.Column(sq.String(50))

	# bidirectional attribute/collection of "Shot"/"ShotAssetLinks"
	shot = sq.relationship(Shot2,
	                       backref=sq.backref("asset_links",
	                                          cascade="all, delete-orphan")
	                       )

	# bidirectional attribute/collection of "Asset"/"ShotAssetLinks"
	asset = sq.relationship(Asset2,
	                        backref=sq.backref("shot_links",
	                                           cascade="all, delete-orphan")
	                        )

	def __init__(self, asset=None, user=None, special_key=None):
		self.user = user
		self.asset = asset
		self.special_key = special_key

shot1 = Shot2('q1_s1')
shot2 = Shot2('q1_s2')
ass1 = Asset2('solan')
ass2 = Asset2('ludvig')

shot1.assets = [ass1, ass2]
shot2.assets = [ass1]
assert shot1.assets == [ass1, ass2]
assert shot2.assets == [ass1]

user