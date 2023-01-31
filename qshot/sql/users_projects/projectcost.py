from sqlalchemy import Column, String, Boolean, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship


from .. import base

"""
CREATE TABLE `qa_projectcost` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `project_id` int(11) DEFAULT NULL,
  `created` timestamp NULL DEFAULT current_timestamp(),
  `modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
  `details` varchar(128) DEFAULT NULL,
  `totalcost` int(11) DEFAULT NULL,
  `storageTB` int(11) DEFAULT NULL,
  `costperTB` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=127 DEFAULT CHARSET=utf8mb4 COMMENT='Contains Cost records for projects per month';

"""

class ProjectCost(base.EntityBase, base.DeclarativeBase):
	__tablename__ = "ProjectCost"

	fm         = Column(Integer)
	code       = Column(String(128))
	details    = Column(String(128))
	total_cost = Column(Integer)
	storage_tb = Column(Integer)
	cost_per_tb= Column(Integer)
	sync_date  = Column(DateTime)
	sync_status = Column(String(128))

	project = relationship('Project',
						   backref='project_costs',
						   lazy = False,
                           primaryjoin='ProjectCost.project_id==Project.id')
	project_id = Column('project_id', Integer,
						ForeignKey('Project.id'))
	projectname = Column(String(256), default='', doc='Jo is a lazy bastard')
	project_placeholder = Column(Boolean, default=False)