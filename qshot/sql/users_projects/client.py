from sqlalchemy import Column, String, Boolean, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship


from .. import base

"""
CREATE TABLE `qa_clients` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `created` timestamp NULL DEFAULT current_timestamp(),
  `modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
  `name` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `address` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `logo` int(6) DEFAULT NULL,
  `vat` int(11) DEFAULT NULL,
  `phone` int(11) DEFAULT NULL,
  `mail` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `web` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `about` varchar(2000) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `contact` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=130 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_danish_ci;

"""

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

    projects    = relationship('Project',
                              lazy = False,
                              back_populates='client',
                              primaryjoin='Client.id==Project.client_id')
##    project_id = Column('project_id',
##                        Integer,
##                        ForeignKey('Project.id'))