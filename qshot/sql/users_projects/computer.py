from sqlalchemy.orm import relationship
from sqlalchemy import Column, String, Integer, DateTime, VARCHAR, Unicode, Float, ForeignKey, Boolean #, JSON
from .. import base
from .. import _sqlalchemy_imports as sq
from . import user


class Computer(base.EntityBase, base.DeclarativeBase):

	__tablename__ =  'Computer'
	name                   = Column(String(256),   default='')
	category               = Column(String(32),    default='New Entry')
	device_type            = Column(String(72),    default='')
	last_login             = Column(String(128),   default='', info={'no_events': True})
	last_login_registered  = Column(DateTime, info={'no_events': True})
	comments               = Column(Unicode(2048), default=u'')
	location               = Column(VARCHAR(128),  default='')
	manufacturer           = Column(String(128),   default='')
	raw_model              = Column(String(128),   default='')
	processor_type         = Column(String(128),   default='')
	human_readable_memory  = Column(String(128), default='')
	ip_address             = Column(String(128),   default='')
	last_boot_up_time      = Column(DateTime, info={'no_events': True})
	number_of_processors   = Column(Integer,       default=0)
	qshot                  = Column(String(24),    default='')
	qshot_branch           = Column(String(24),    default='')
	qshot_master           = Column(String(24),    default='')
	qshot_35               = Column(String(24),    default='')
	qshot_last_launch      = Column(String(256))
	qshot_last_launchtime  = Column(DateTime,  info={'no_events': True})
	qshot_last_launch_maya = Column(String(256))
	qshot_last_launchtime_maya = Column(DateTime, info={'no_events': True})
	qclock_last_launch     = Column(String(256))
	qclock_last_launchtime = Column(DateTime,  info={'no_events': True})
	python                 = Column(String(128),   default='')
	python_benchmark       = Column(Float,         default=0.0)
	python_deploy          = Column(String(128),   default='')
	tagstr                 = Column(Unicode(2048), default=u'')
	http_error             = Column(Unicode(512), default=u'')
	ssh                    = Column(Unicode(512), default=u'')
	rv                     = Column(Boolean,       default=False)
	fm                     = Column(Integer,       nullable=True, doc='ID of corresponding entry in FileNaker')
	os                     = Column(String(100),   default='')
	gpu                    = Column(String(200),   default='')
	workspace_id           = Column(Integer)
	monthly_price          = Column(Integer)
##	data                   = Colum+n(JSON)

	user_id = Column('user_id',
					 Integer,
					 ForeignKey('User.id'))
	username = Column(String(64), default='')
	user = relationship('User',
						back_populates = 'computers',
						primaryjoin = 'Computer.user_id==User.id')


	@sq.orm.validates('user')
	def _validate_user(self, col, value):
		return value

	@sq.orm.validates('user_id')
	def _validate_user(self, col, value):
		if value:
			usr = user.User.find_one(user.User.id==value, precommit=False)
			self.username = usr.shortname
		else:
			self.username = ''
		return value