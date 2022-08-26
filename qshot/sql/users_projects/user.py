from __future__ import print_function, division
import datetime as dt

from .. import _sqlalchemy_imports as sq
from sqlalchemy.orm import relationship
from sqlalchemy.ext.associationproxy import association_proxy

import qshot
from qshot.sql import base as _b

class User(_b.EntityBase, _b.DeclarativeBase,
           _b.Thumbnail_mixin):
	__tablename__ =  'User'

	fm            = sq.Column(sq.Integer,        nullable=True, doc='ID of corresponding entry in FileNaker')
	firstname     = sq.Column(sq.String(96),  default='')
	middlename    = sq.Column(sq.Unicode(96), default=u'')
	lastname      = sq.Column(sq.Unicode(96), default=u'')
	shortname     = sq.Column(sq.Unicode(64), default=u'')
	fm_shortname  = sq.Column(sq.Unicode(96), default=u'')
	fm_nickname   = sq.Column(sq.Unicode(96), default=u'')
	#ms_project_name=sq.Column(sq.Unicode(64))
	aliases       = sq.Column(sq.Unicode(256),
	                          default=u'', nullable=False,
	                          doc=('Alternative ways name may be written - '
	                               'to help us resolve users from text entries. '
	                               'Watch out for duplicates!'))
	name_os       = sq.Column(sq.Unicode(256),
	                          default=u'',
	                          doc=('User name in Active Directory - or similar on Linux/Mac.'))
	login         = sq.Column(sq.String(256),
	                          default='',
	                          doc=('Login name in Active Directory - or similar on Linux/Mac.'))
	employee_id   = sq.Column(sq.Integer)
	name          = sq.Column(sq.Unicode(77), default=u'')
	active        = sq.Column(sq.Boolean,     default=1)
	assign_tasks  = sq.Column(sq.Boolean,     default=1)
	qshot_user    = sq.Column(sq.Boolean,     default=1)
	email         = sq.Column(sq.String(64),  default='')
	email_private = sq.Column(sq.String(64),  default='')
	retired       = sq.Column(sq.Boolean,     default=0)
	info          = sq.Column(sq.String(256), default='')
	location      = sq.Column(sq.String(64),  default='')
	phone         = sq.Column(sq.String(16),  default='')
	long_gone     = sq.Column(sq.Boolean,     default=0)
	_read_notes   = sq.Column(sq.String(6666)) # eval
	#shotgun_status= _DEFERRED(sq.Column(sq.String(16)))
	#settings      = sq.Column(sq.PickleType)


##	User.project_roles = relationship(
##			'ProjectUserRole', #'ProjectUserRole',
##			back_populates='user',
##			cascade='all, delete-orphan',
##			primaryjoin='User.id==ProjectUserRole.user_id'
##		)
##	User.departments = association_proxy(
##			'project_roles',
##			'department'
##		)
##	User.projects = association_proxy(
##			'project_roles',
##			'project',
##			creator=lambda d: _creator(d)
##		)

	# funky business
	project_roles = relationship(
			'ProjectUserRole',
			back_populates='user',
			cascade='all, delete-orphan',
			primaryjoin='User.id==ProjectUserRole.project_id'
		)
	department_assignments = association_proxy(
			'project_roles',
			'department',
			creator=lambda d: not_implemented(d)
		)
	project_assignments = association_proxy(
			'project_roles',
			'project',
			creator=lambda d: not_implemented(d)
		)

	@property
	def departments(self):
		return sorted(set(self.department_assignments), key=lambda x: x.id)

	@property
	def users(self):
		return sorted(set(self.project_assignments), key=lambda x: x.id)





	def __repr__(self):
		name = self.login if self.login else (self.shortname if self.shortname else self.code)
		return u"<%s(login='%s', id=%s) at %s>"\
		       % (self.__class__.__name__, self.login, self.id,
		          unicode(hex(id(self)).upper().replace('X', 'x'))[0:-1])

	@sq.orm.validates('firstname')
	def _validate_firstname(self, key, value):
		if not self.name and self.lastname:
			self.name = value + ' ' + self.lastname
		return value

	@sq.orm.validates('lastname')
	def _validate_lastname(self, key, value):
		if not self.name and self.firstname:
			self.name = self.firstname + ' ' + value
		return value

	@sq.orm.validates('name')
	def _validate_name(self, key, value):
		if not self.code:
			self.code = _str_safe(value)
		return value