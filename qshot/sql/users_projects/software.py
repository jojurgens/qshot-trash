from sqlalchemy import Column, String, Boolean, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship


from .. import base

"""
SELECT
  swa.id,
  swa.code,
  swa.status,
  swa.user_id,
  swa._username,
  usr.shortname AS "user.shortname",
  usr.fm as "user.fm",
  #swa._softwarename,
  swa.software_id,
  sw.code as 'sw.code',
  swa.*

FROM softwareassignment AS swa
LEFT OUTER JOIN `User` AS usr ON swa.user_id = usr.id
LEFT OUTER JOIN Software AS sw ON swa.software_id = sw.id

"""

class Software(base.EntityBase,
			   base.DeclarativeBase,
			   base.Thumbnail_mixin):
	__tablename__ = "Software"

	fm          = Column(Integer)
	code        = Column(String(128))
	name        = Column(String(128))
	type        = Column(String(128))
	cost_nok    = Column(Integer)
	description = Column(String(256))
	cost_per_tb = Column(Integer)
	url         = Column(String(128))
	sync_date  = Column(DateTime)
	sync_status = Column(String(128))
	_thumbnail  = Column(String(2048))



class SoftwareAssignment(base.EntityBase,
						 base.DeclarativeBase):
	__tablename__ = "SoftwareAssignment"
	__repr_columns__ = ['code', 'active']

	user = relationship(
		'User',
		lazy = False,
		backref = 'software',
		primaryjoin = 'SoftwareAssignment.user_id==User.id'
	)
	user_id   = Column(Integer,  ForeignKey('User.id'))
	_username = Column(String(256), default='')

	software = relationship(
		'Software',
		lazy = False,
		backref = 'software',
		primaryjoin = 'SoftwareAssignment.software_id==Software.id'
	)
	software_id   = Column(Integer, ForeignKey('Software.id'))
	_softwarename = Column(String(256), default='')

	#status = Column(String(256), default='')
	active = Column(Boolean, default=True)

	def __repr__(self):
		return super(SoftwareAssignment, self).__repr__(columns=['active'])


# temp code for ray:
"""
from qshot.sql.model import User, Software, SoftwareAssignment

software = Software.find(Software.code=='Mistika')
assert len(software)==1
user = User.find_one(User.login=='jo.jurgens')

assignments = SoftwareAssignment.find(
	SoftwareAssignment.user_id==user.id,
	SoftwareAssignment.software_id==software[0].id,
	include_retired = True
)

# to retire an entry:

#assignments[0].retired = True
#SoftwareAssignment.commit()


if assignments:
	if assignments[0].retired:
		print('Unretired existing entry')
		assignments[0].retired = False
		SoftwareAssignment.commit()
	else:
		print('%s already assigned to %s' % (user.login, software.code))
else:
	assign = SoftwareAssignment(
		code = software[0].code + ' ' + user.shortname,
		user = user,
		_username = user.name,
		software = software[0],
		_softwarename = software[0].code,
		status = 'active'
	)
	assign.add_to_session(commit=True)
	print(u'Created %s' % assign)

"""