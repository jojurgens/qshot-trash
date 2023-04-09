import _qshot_bootstrap

class LoggedInUser(object):
	_USERNAME = _qshot_bootstrap.USERNAME
	_USER = None
	_userdata = None
	_userhash = None

	@classmethod
	def _fetch_user(cls, filters, assert_one=True):
		#from qshot import _api_request
		#users = _api_request('qshot/find',
		#                     filters=filters,
		#                     entity_type='User',
		#                     columns = ['id', 'fm', 'code', 'name', 'active', 'shortname',
		#                                'email', 'assign_tasks', 'login'])
		#return users
		from qshot.api import find
		users = find('User', filters, map_entity=True)
		users.execute() # Call execute() to avoid problems with __len__ in Wing IDE

		if assert_one and len(users) > 1:# and not os.getenv('RUNNING_UNITTEST'):
			# Raise an errotr igf we find more than one user matching filters, but NOT
			# if no user is found - in which case we'll fall back to the unknown user
			from qshot.core.exceptions import FindOneError
			raise FindOneError('Found more than one user with filters %s' % filters)
		return users

	def _get_user(cls):
		import qshot, qshot.constants, qshot.startup
		user = None
		if cls._USERNAME in ('qshot', 'qube', 'deadline', 'admin'):
			if cls._USER is None:
				user = cls._fetch_user(['code', 'is', 'qshot'])[0]
				#return cls._set_user_properties(user[0])
			else:
				assert cls._USER['code'] == 'qshot'

		elif not cls._USER:
			users = cls._fetch_user([['login', 'is', cls._USERNAME]])

			if not users._raw:
				# Once more, with feeling
				users = cls._fetch_user([['email', 'is', cls._USERNAME+'@qvisten.no']])

			if users._raw:
				user = users[0]
			else:
				#if os.getenv('QSHOT_SQLITE'):
				#	user = qshot.startup.create_default_user('Demo User')
				#else:
				users = cls._fetch_user([['shortname', 'is', 'Unknown User']])
				if users:
					user = users[0]

			if not users._raw:
				#os.getenv('RUNNING_UNITTEST'):
				#	# test user not created yet


				# Do we have any users at all?
				from qshot.sql.model import User
				users = User.find()
				if not users:
					# Probably a brand new Qshot installation
					raise qshot.exc.QshotError('Create a user first')
				else:
					raise qshot.exc.QshotError('Login failed')
		cls._set_user_properties(user)
		return user
	_get_user = classmethod(_get_user)

	@classmethod
	def _set_user_properties(cls, user):
		from qshot.core.support import _entity_hash
		cls._USER = user
		cls._userdata = user

		from qshot.core.support import _entity_hash
		cls._userhash = _entity_hash(user)
	@classmethod
	def _clear_user(cls):
		cls._USER = None
		cls._userdata = None
		cls._userhash = None

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	def _get_user_shortname(cls):
		if not cls._USER:
			cls._get_user()
		return cls._USER['shortname']
	_get_user_shortname = classmethod(_get_user_shortname)

	def _get_user_login(cls):
		if not cls._USER:
			cls._get_user()
		return cls._USER['login']
	_get_user_login = classmethod(_get_user_login)

	def _get_user_id(cls):
		return cls._get_user()['id']
	_get_user_id = classmethod(_get_user_id)

	id         = _ClassProperty(_get_user_id, None)
	shortname  = _ClassProperty(_get_user_shortname, None)
	login      = _ClassProperty(_get_user_login, None)

	class LoggedInUserData(object):
		def __init__(self, data):
			self.__dict__ = data.copy()
		def __getitem__(self, key):
			return self.__dict__[key]
	@classmethod
	def set_user(cls, user):
		user = cls._fetch_user([['id', 'is', user['id']]],
		                       assert_one=True)[0]
		cls._set_user_properties(user)
		return user

	@classmethod
	def clear(cls, refetch=True):
		qshot.RAISE_HELL('LoggedInUSer cle')
		return