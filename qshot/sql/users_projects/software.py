from sqlalchemy import Column, String, Boolean, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship


from .. import base

"""
CREATE TABLE `qa_software_pricing` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `created` timestamp NULL DEFAULT current_timestamp(),
  `modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
  `name` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `company_id` int(11) DEFAULT NULL,
  `icon_id` int(11) DEFAULT NULL,
  `order` int(11) DEFAULT NULL,
  `code` varchar(16) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `type` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `costNOK` int(11) DEFAULT NULL,
  `label_no` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `label_en` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `description` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `supportmail` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=113 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_danish_ci;

"""

class Software(base.EntityBase,
			   base.DeclarativeBase,
			   base.Thumbnail_mixin):
	__tablename__ = "Software"

	fm          = Column(Integer)
	code        = Column(String(128))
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

	user = relationship('User',
						lazy = False,
	                    backref='software',
	                    primaryjoin='SoftwareAssignment.user_id==User.id')
	user_id = Column(Integer,
					 ForeignKey('User.id'))
	_username = Column(String(256), default='')

	software = relationship('Software',
							lazy = False,
							backref='software',
							primaryjoin='SoftwareAssignment.software_id==Software.id')
	software_id = Column(Integer,
						 ForeignKey('Software.id'))
	_softwarename = Column(String(256), default='')

	status = Column(String(256), default='')