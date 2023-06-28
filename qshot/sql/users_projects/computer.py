from sqlalchemy.orm import relationship
from sqlalchemy import Column, String, Boolean, Integer, DateTime, VARCHAR, Unicode, Float, ForeignKey
from .. import base


class Computer(base.EntityBase, base.DeclarativeBase):

	__tablename__ =  'Computer'
	name                = Column(String(256),   default='')
	category            = Column(String(32),    default='New Entry')
	device_type         = Column(String(72),    default='')
	#primary_owner_name  = Column(String(128),   default='')
	last_login          = Column(String(128),   default='', info={'no_events': True})
	last_login_registered=Column(DateTime, info={'no_events': True})
	comments            = Column(Unicode(2048), default=u'')
	#site                = Column(VARCHAR(128),  default='')
	location            = Column(VARCHAR(128),  default='')
	manufacturer        = Column(String(128),   default='')
	raw_model           = Column(String(128),   default='')
	processor_type      = Column(String(128),   default='')
	human_readable_memory = Column(String(128), default='')
	ip_address          = Column(String(128),   default='')
	last_boot_up_time   = Column(DateTime, info={'no_events': True})
	number_of_processors= Column(Integer,       default=0)

	#spiceworks_id       = Column(Integer,       default=0, info={'no_events': True})
	#spiceworks_sync     = Column(DateTime)

	qshot               = Column(String(24),    default='')
	qshot_branch        = Column(String(24),    default='master')
	qshot_master        = Column(String(24),    default='')
	qshot_35            = Column(String(24),    default='')
	qshot_last_launch   = Column(String(256))
	qshot_last_launchtime=Column(String(256), info={'no_events': True})
	python              = Column(String(128),   default='')
	python_benchmark    = Column(Float,         default=0.0)
	python_deploy       = Column(String(128),   default='')
	#comprank_group      = Column(Integer,       default=0)
	tagstr              = Column(Unicode(2048), default=u'')
	#qube_groups         = Column(String(128),   default='')
	#qube_description    = Column(String(128),   default='')
	#env_paths           = Column(Unicode(2222), default=u'')
	#env_paths_main      = Column(Unicode(2222), default=u'')
	#pythonpath          = Column(Unicode(2222), default=u'')
	#maya2018            = Column(String(3),     default='')
	#maya2019            = Column(String(3),     default='')
	#maya2020            = Column(String(3),     default='')
	#maya2022            = Column(String(3),     default='')
	rv                  = Column(String(3),     default='')
	#linux               = Column(Boolean,       default=0)
	#comprank            = Column(Integer,       default=0)
	fm                  = Column(Integer,       nullable=True, doc='ID of corresponding entry in FileNaker')
	#fm_note             = Column(String(255),   default='')
	os                  = Column(String(100),   default='')
	gpu                 = Column(String(200),   default='')
	# DELETE FROM eventlog WHERE entity_type = 'Computer' AND attribute_name IN ('last_boot_up_time', 'spiceworks_id')
	workspace_id        = Column(Integer)
	monthly_price       = Column(Integer)

	user_id = Column('user_id',
					 Integer,
					 ForeignKey('User.id'))
	username = Column(String(64), default='')
	user = relationship('User',
						back_populates = 'computers',
						primaryjoin = 'Computer.user_id==User.id')