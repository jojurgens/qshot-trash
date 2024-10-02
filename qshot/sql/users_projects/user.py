from __future__ import print_function, division
import datetime as dt

from .. import _sqlalchemy_imports as sq
from sqlalchemy.orm import relationship
from sqlalchemy.ext.associationproxy import association_proxy

import qshot
from qshot.lib.helpers import str_safe
from .. import base as _b
from .. import helpers as sqh

class User(_b.EntityBase, _b.DeclarativeBase,
           _b.Thumbnail_mixin):
	"""
	::

	   ===================  ============   ===========================================
	   name                 type           Description
	   ===================  ============   ===========================================
	   **active**           *Boolean*      User is currently working
	   **assign_tasks**     *Boolean*      Show user name in task menus
	   **code**             *String*       Internal
	   **email**            *String*       User's work email
	   **email_private**    *String*       User's private email. This may be deprecated because of GDPR
	   **firstname**        *String*
	   **fm**               *Integer*      Qvisten only. The user's id in FileMaker
	   **info**             *String*       Usually the user's job title
	   **lastname**         *Unicode*
	   **location**         *String*       Oslo, external, Kristiansand, etc
	   **login**            *String*       Computer user name. This is what is used to automatically log in the user in Qshot gui
	   **long_gone**        *Boolean*      User hasn't worked for Qvisten in a long while. Will be hidden in gui by default
	   **name**             *Unicode*
	   **phone**            *String*
	   **shortname**        *Unicode*
	   ===================  ============   ===========================================
	"""
	__tablename__ =  'User'

	fm            = sq.Column(sq.Integer, doc='ID of corresponding entry in ShitMaker')
	pj            = sq.Column(sq.Integer, doc='ID of corresponding entry in Projectal')
	tb            = sq.Column(sq.Integer, doc='ID of corresponding entry in TiffBiffen')
	firstname     = sq.Column(sq.String(96),  default='')
	middlename    = sq.Column(sq.Unicode(96), default=u'')
	lastname      = sq.Column(sq.Unicode(96), default=u'')
	shortname     = sq.Column(sq.Unicode(64), default=u'')
	name          = sq.Column(sq.Unicode(77), default=u'')
	fm_shortname  = sq.Column(sq.Unicode(96), default=u'') # deprecate
	fm_nickname   = sq.Column(sq.Unicode(96), default=u'') # deprecate
	login         = sq.Column(sq.String(256), default='')
	active        = sq.Column(sq.Boolean,     default=True)
	title         = sq.Column(sq.Unicode(255),default=u'')
	assign_tasks  = sq.Column(sq.Boolean,     default=True)
	qshot_user    = sq.Column(sq.Boolean,     default=True)
	email         = sq.Column(sq.String(64),  default='')
	email_private = sq.Column(sq.String(64),  default='')
	retired       = sq.Column(sq.Boolean,     default=False)
	info          = sq.Column(sq.Text, default='')
	remote        = sq.Column(sq.Boolean,     default=0)
	location      = sq.Column(sq.String(64),  default='') # oslo, grini, kristiansand, remote
	long_gone     = sq.Column(sq.Boolean,     default=False)
	_read_notes   = sq.Column(sq.String(6666))
	postcode      = sq.Column(sq.Integer)
	address       = sq.Column(sq.Unicode(256),default=u'')
	# city - longest city name is 87 chars:
	#  Taumatawhakatangihangakoauauo tamateaturipukakapikimaungahoronuku pokaiwhenuakitanatahu
	city          = sq.Column(sq.Unicode(87), default=u'')

	# country - longest country name is Lichtenstein, unless someone insists on using
	#  The United Kingdom of Great Britain and Northern Ireland
	country       = sq.Column(sq.Unicode(16), default=u'')
	nationality   = sq.Column(sq.Unicode(32), default=u'')
	languages     = sq.Column(sq.Unicode(128), default=u'')
	start_date    = sq.Column(sq.DateTime)
	end_date      = sq.Column(sq.DateTime)
	payment_type  = sq.Column(sq.String(13))
	phone         = sq.Column(sq.String(16),  default='')
	postcode      = sq.Column(sq.Integer)
	address       = sq.Column(sq.Unicode(256),default=u'')

	# longest city name is 87 chars:
	#   Taumatawhakatangihangakoauauo tamateaturipukakapikimaungahoronuku pokaiwhenuakitanatahu
	city          = sq.Column(sq.Unicode(87), default=u'')

	# longest country name is Lichtenstein, unless someone insists on
	#   The United Kingdom of Great Britain and Northern Ireland
	country       = sq.Column(sq.Unicode(16), default=u'')

	nationality   = sq.Column(sq.Unicode(32), default=u'')
	languages     = sq.Column(sq.Unicode(128), default=u'')
	start_date    = sq.Column(sq.DateTime)
	end_date      = sq.Column(sq.DateTime)
	payment_type  = sq.Column(sq.String(13), default='')
	data = sq.Column(sq.Text)


	if qshot.database_config().test_db:
		tb          = sq.Column(sq.Integer,     doc = 'Tidsbanken id')
		#sync_status = sq.Column(sq.String(128), doc = "ignore, synced, new, updated, error")
		#sync_date   = sq.Column(sq.DateTime,    doc = "Date of last sync with Tidsbanken")

	# User.positions <> Positon.user
	positions = relationship(
			'Position',
			back_populates = 'user',
			cascade = 'all, delete-orphan',
			primaryjoin ='User.id==Position.user_id'
		)
	department_assignments = association_proxy(
			'positions',
			'department',
			creator=lambda d: not_implemented(d)
		)
	project_assignments = association_proxy(
			'positions',
			'project',
			creator=lambda d: not_implemented(d)
		)

	computers = relationship('Computer',
							back_populates='user',
							primaryjoin='Computer.user_id==User.id')

	def get_data(self):
		if self.data:
			return sqh.json_decode(self.data)
		else:
			return {}

	def set_data(self, data, commit=False):
		if not data:
			self.data = None
		else:
			self.data = sqh.json_encode(data)
		if commit:
			self.commit()

	def update_data(self, data, commit=False):
		if not data:
			self.data = sqh.json_encode(data)
		else:
			current_data = sqh.json_decode(self.data)
			current_data.update(data)
			self.data = sqh.json_encode(current_data)
		if commit:
			self.commit()

	@property
	def departments(self):
		return sorted(set(self.department_assignments), key=lambda x: x.id)

	@property
	def users(self):
		return sorted(set(self.project_assignments), key=lambda x: x.id)


	def __repr__(self):
		name = self.login if self.login else (self.shortname if self.shortname else self.code)
		return u"<%s('%s', id=%s)" % (self.__class__.__name__, name, self.id)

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
			self.code = str_safe(value)
		return value

	@sq.orm.validates('payment_type')
	def _validate_payment_type(self, key, value):
		if value and value.lower().startswith('sa'):
			value = 'Salary'
		return value.capitalize()