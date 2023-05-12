from sqlalchemy import Column, String, Boolean, Integer, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship


from .. import base

"""

CREATE TABLE `qa_services` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `created` timestamp NULL DEFAULT current_timestamp(),
  `modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),

  `name` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `type` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `company_id` int(11) DEFAULT NULL,
  `icon_id` int(11) DEFAULT NULL,
  `order` int(11) DEFAULT NULL,
  `code` varchar(16) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `costNOK` int(11) DEFAULT NULL,
  `label_no` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `label_en` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `description` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `supportmail` varchar(48) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `mailbody` varchar(1000) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `mailsubject` varchar(96) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `meta` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL COMMENT 'maildetails',
  `defaultnewprojects` int(4) DEFAULT NULL,
  `defaultnewusers` int(4) DEFAULT NULL,
  `ccmail` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=54 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_danish_ci;

"""

class Service(base.EntityBase, base.DeclarativeBase):
	__tablename__ = "Service"

	fm          = Column(Integer)
	code        = Column(String(128))
	type        = Column(String(128))
	order       = Column(Integer)
	description = Column(String(256))
	mail_support = Column(String(256))
	mail_cc      = Column(String(256))
	mail_subject = Column(String(256))
	sync_date  = Column(DateTime)
	sync_status = Column(String(128))



class UserService(base.EntityBase, base.DeclarativeBase):
	"""
	CREATE TABLE `qa_employees_join_services` (
	  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
	  `employees_id` int(11) DEFAULT NULL,
	  `services_id` int(11) DEFAULT NULL,
	  `created` timestamp NULL DEFAULT current_timestamp(),
	  `modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
	  `username` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `password` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `status` varchar(16) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT 'disabled',
	  `uuid` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `data` varchar(255) COLLATE utf8mb4_danish_ci DEFAULT NULL COMMENT 'for tripletex etc.',
	  `startdate` date DEFAULT NULL,
	  `enddate` date DEFAULT NULL,
	  `supportmail` varchar(48) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `emailwork` varchar(48) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `mailbody` varchar(2000) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `meta` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `mailsubject` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `note` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	  `ccmail` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL
	  """
	__tablename__ = "UserService"

	fm          = Column(Integer)
	code        = Column(String(128))

	user = relationship('User',
						lazy = False,
	                    backref='services',
	                    primaryjoin='UserService.user_id==User.id')
	user_id = Column('user_id', Integer,
					 ForeignKey('User.id'))
	_username = Column(String(256), default='') # depr

	user_fm = Column('user_fm', Integer,
					 ForeignKey('User.fm')) # depr
	user_fm_name = Column(String(256), default='')

	service = relationship('Service',
						   lazy = False,
						   backref='user_service',
						   primaryjoin='UserService.service_id==Service.id')
	service_id = Column('service_id', Integer,
						ForeignKey('Service.id'))
	_servicename = Column(String(256), default='') # depr
	service_fm = Column('service_fm', Integer,
					 ForeignKey('Service.fm')) # depr
	service_fm_name = Column(String(256), default='')


	status        = Column(String(128))
	note          = Column(String(128))
	data          = Column(String(256))
	start_date    = Column(Date)
	end_date      = Column(Date)
	mail_support  = Column(String(256))
	mail_cc       = Column(String(256))
	mail_subject  = Column(String(256))
	mail_body     = Column(String(2000))
	meta          = Column(String(256))
	sync_date  = Column(DateTime)
	sync_status = Column(String(128))



class ProjectService(base.EntityBase, base.DeclarativeBase):
	"""
	CREATE TABLE `qa_projects_join_services` (
	`id` int(11) unsigned NOT NULL AUTO_INCREMENT,
	`created` timestamp NULL DEFAULT current_timestamp(),
	`modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
	`services_id` int(11) DEFAULT NULL,
	`projects_id` int(11) DEFAULT NULL,
	`groupname` varchar(64) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`status` varchar(16) COLLATE utf8mb4_danish_ci DEFAULT 'disabled',
	`uuid` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`note` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`supportmail` varchar(48) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`mailbody` varchar(1000) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`mailsubject` varchar(96) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	`meta` varchar(128) COLLATE utf8mb4_danish_ci DEFAULT NULL COMMENT 'maildetails',
	`24so_code` int(8) DEFAULT NULL,
	`ccmail` varchar(256) COLLATE utf8mb4_danish_ci DEFAULT NULL,
	"""
	__tablename__ = "ProjectService"

	fm          = Column(Integer)
	code        = Column(String(128))

	project = relationship('Project',
						   lazy = False,
						   backref='services',
						   primaryjoin='ProjectService.project_id==Project.id')
	project_id = Column('project_id', Integer,
						ForeignKey('Project.id'))
	_projectname = Column(String(256), default='')
	project_fm = Column(Integer,
					 ForeignKey('Project.fm')) # depr

	service = relationship('Service',
						   lazy = False,
						   backref='prject_service',
						   primaryjoin='ProjectService.service_id==Service.id')
	service_id = Column('service_id', Integer,
						ForeignKey('Service.id'))
	_servicename = Column(String(256), default='')


	status        = Column(String(128))
	groupname     = Column(String(128))
	note          = Column(String(128))
	#data          = Column(String(256))
	#start_date    = Column(Date)
	#end_date      = Column(Date)
	mail_support  = Column(String(256))
	mail_cc       = Column(String(256))
	mail_subject  = Column(String(256))
	mail_body     = Column(Text)
	meta          = Column(Text)
	sync_date  = Column(DateTime)
	sync_status = Column(String(128))