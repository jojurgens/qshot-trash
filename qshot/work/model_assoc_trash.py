"""
users = User2.find()
users
[User2(u'bobby')]
user = users[0]
user.keywords
[Keyword(u'anal'), Keyword(u'flowers')]
user.linked_keywords
[<__main__.UserKeyword object at 0x03BD9930>,
 <__main__.UserKeyword object at 0x03BD9CF0>]
user.linked_keywords[0].user
User2(u'bobby')
user.linked_keywords[0].keyword
Keyword(u'anal')
user.linked_keywords[0].keyword.users
[User2(u'bobby')]
user.linked_keywords[0].keyword.linked_users
[<__main__.UserKeyword object at 0x03BD9930>]
"""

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
##	__tablename__ = 'x_Shot_Asset'
##	Shot_id = sq.Column(sq.Integer)
##	Asset_id = sq.Column(sq.Integer)



from qshot.sql._sqlalchemy_imports import Column, Integer, ForeignKey, String, relationship

##class Association(EntityBase, DeclarativeBase):
##	__tablename__ = 'Association'
##	left_id = Column(Integer, ForeignKey('Left.id'), primary_key=True)
##	right_id = Column(Integer, ForeignKey('Right.id'), primary_key=True)
##	extra_data = Column(String(50))
##	child = relationship("Child", backref="parent_assocs")
##
##
##class Parent(EntityBase, DeclarativeBase):
##	__tablename__ = 'Left'
##	#id = Column(Integer, primary_key=True)
##	children = relationship("Association", backref="parent")
##
##class Child(EntityBase, DeclarativeBase):
##	__tablename__ = 'Right'
##	#id = Column(Integer, primary_key=True)