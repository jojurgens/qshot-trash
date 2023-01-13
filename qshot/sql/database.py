"""
There are several ways of forcing which MySQL database Qshot should use

* Call Qshot with ``-database mysql://user:password@hostname:port/database_name``
  or put the database url in an env var: ``QSHOT_MYSQL_URL``.
* Call Qshot with ``-testdb`` - or set the env var ``QSHOT_TEST_DB=1``.
  This will make Qshot switch to using the standard test database (currently
  qshot4_dev)  on the same server as the main database.
* Set the database url in an env var ``QSHOT_MYSQL_URL=1``: ``QSHOT_MYSQL_URL``.
* Add a file named _test_database.py containing the text ``USE_TEST_DB = True``.
  This is for dev only, so do NOT add this file to Git

Note that the database must be selected on startup - it can not be changed during a Qshot session.

"""

from __future__ import print_function, absolute_import
import os, sys

import _qshot_bootstrap
import qshot
SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()

#_SQLITE = SIMPLE_ARGS.get('sqlite') or os.getenv('QSHOT_SQLITE') in ('True','1')
#_SQLITE_FILE = SIMPLE_ARGS.get('sqlite_file')
#_SQLITE_IN_MEMORY = _SQLITE and not _SQLITE_FILE
#_DATABASE_URL = SIMPLE_ARGS.get('database') or os.getenv('QSHOT_MYSQL_URL')
#_TEST_DB = SIMPLE_ARGS.get('testdb') or os.getenv('QSHOT_TEST_DB') in ('true', 'True','1')


DATABASE_DEFAULT_SETTINGS = {
	'hostname': '10.1.0.42',
	'user': 'qshot_user',
	'password': 'brusen-dyrket-Qvisten-99',
	'port': 3306,
	'db_name': 'qshot4'
}
TEST_DATABASE_SETTINGS = {
	'hostname': '10.1.0.42',
	'user': 'qshot_root',
	'password': 'eieren-grilla-duden-558',
	'port': 3306,
	'db_name': 'qshot4_dev'
}

def get_settings():
	"""
	Resolve order:
	1. _test_database.py
	2. database_url passed as commandline argument or set as envirinment variable
	3. database config file on the server
	4. hard coded settings

	If SqlLite is True, database_url is ignored
	"""

	SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()

	# Database settings can be passed as commandline arguments or environment variables.
	# Commandline arguments takes  precedence over variables.
	_SQLITE           = SIMPLE_ARGS.get('sqlite')      or os.getenv('QSHOT_SQLITE') in ('True','1')
	_SQLITE_FILE      = SIMPLE_ARGS.get('sqlite_file') or os.getenv('QSHOT_SQLITE_FILE')
	_DATABASE_URL     = SIMPLE_ARGS.get('database')    or os.getenv('QSHOT_MYSQL_URL')
	_TEST_DB          = SIMPLE_ARGS.get('testdb')      or os.getenv('QSHOT_TEST_DB') in ('true', 'True','1')

	if os.path.exists(os.path.dirname(__file__)+'/_test_database.py'):
		# Overrides may be added to a file named _test_database.py in the same
		# folder as this file. Settings in that file override any other overrides
		# passed as command line arguments or set as environment variables. Do NOT
		# add _test_database.py to Git!
		from . import _test_database
		_SQLITE           = getattr(_test_database, '_SQLITE', _SQLITE)
		_SQLITE_FILE      = getattr(_test_database, '_SQLITE_FILE', _SQLITE_FILE)
		_DATABASE_URL     = getattr(_test_database, '_DATABASE_URL', _DATABASE_URL)


	if _SQLITE_FILE:
		_SQLITE_FILE = _SQLITE_FILE.replace('\\', '/')
		if not _SQLITE:
			_SQLITE = True

	if _TEST_DB:
		# Make absolutely sure that we're actually supposed to run with
		# test_db. Having the entire studio use the test db for two
		# days is a bad idea (only happened once, though)
		import qshot
		if not (qshot.USERNAME in ('jo.jurgens',)
				and '-dev' in __file__.lower()
				and qshot.HOSTNAME in ['stasjon70', 'stasjon109']):
			_TEST_DB = False

	DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()

	if _TEST_DB:
		DATABASE_SETTINGS = TEST_DATABASE_SETTINGS

	elif _DATABASE_URL:
		import re
		m = re.match('mysql://(.*?):(.*?)@(.*?)/(.*)', _DATABASE_URL) # fixme: fails on hostnames without . (localhost)
		user, password, server, db = m.groups() # ARSE.database
		if ':' in server:
			server, port = server.split(':')
		else:
			port = 3306 # let's just assume...

		DATABASE_SETTINGS = {
			'hostname': server,
			'user': user,
			'password': password,
			'port': int(port),
			'db_name': db
		}
	elif os.path.exists(r"\\storage"):
		try:
			sys.path.insert(0, r"\\storage\pipeline\pipeline\qscripts\studio")
			from database_settings import DATABASE_SETTINGS
		except Exception as err:
			print('database.py error; ' + repr(err))
		sys.path.pop(0)

	return {
		'database_settings': DATABASE_SETTINGS,
		'sqlite': _SQLITE,
		'sqlite_file': _SQLITE_FILE,
		'database_url': _DATABASE_URL,
		'test_db': _TEST_DB
	}

class DatabaseConfig(object):
	__shared_state = {}

	def __init__(self,
				 sqlite = None,
				 sqlite_file = None,
				 ):
		self.__dict__ = DatabaseConfig.__shared_state

		if '_inited' not in self.__dict__:
			self._inited = False
			self.settings = get_settings()
			self.sqlite_events = False
			self.sqlite = sqlite      if sqlite is not None      else self.settings['sqlite']
			self.sqlite_file = sqlite_file if sqlite_file is not None else self.settings['sqlite_file']
			self.sqlite_in_memory = (self.sqlite and not self.sqlite_file)

	def __repr__(self):
		if hasattr(self, 'user'):
			return (('<DatabaseConfig mysql://{user}:{password}'
			       ' {hostname}:{port}/{db_name})'
		           ' at {address}>'
			       ).format(address = hex(id(self)).upper().replace('X', 'x'),
		                    **self.__dict__))
		else:
			return super(DatabaseConfig, self).__repr__()

	def init(self, caller='', refresh = False):
		if self._inited and not refresh:
			return self
		self.test_db = False

		if self.sqlite:
			os.environ['QSHOT_SQLITE'] = 'True'

			# Use SqLite instead of MySql. This is only used by unit tests, and for testing gui
			self.database = 'sqlite'
			if self.sqlite_file=='.':
				import qshot
				self.sqlite_file = os.path.join(qshot.PACKAGE_ROOT, 'qshot.db')
			self.sqlite_path = self.sqlite_file # remove this

			self.db_name = 'sqlite'
			if self.sqlite_in_memory:
				self.database_url = 'sqlite:///:memory:'
			else:
				self.database_url = 'sqlite:///'+self.sqlite_path

			self.hostname, self.user, self.password, = '', '', ''
			self.port =  -1
			print(self.database_url)
			self.test_db = True
		else:
			self.database = 'mysql'
			self.sqlite_path = ''
			self.sqlite_in_memory = None

			db_settings = self.settings['database_settings']
			if self._use_local_db():
				self.test_db = True
				db_settings = LOCAL_DATABASE_SETTINGS

			elif self.settings['test_db'] \
				 or (self._use_test_db()
					 and not self.settings['database_url']):
				self.test_db = True
				db_settings = TEST_DATABASE_SETTINGS

			self.hostname = db_settings['hostname']
			self.user     = db_settings['user']
			self.password = db_settings['password']
			self.port     = db_settings['port']
			self.db_name  = db_settings['db_name']

			self.database_url = ('mysql://{user}:{password}'
			                  '@{hostname}:{port}/{db_name}'
			                  ).format(**self.__dict__)

			if self.test_db:
				print(('Using test database -  mysql://{user}:<password>'
					   '{hostname}:{port}/{db_name}'
					   ).format(**self.__dict__))

		# I have no idea why I named the mysql attrs with underscore, should
		# change that everywhere, but for now, allow both
		for k in ('hostname', 'user', 'password',
		          'port', 'database_url'):
			setattr(self, k, getattr(self, k))
		self._inited = True
	_init_database = lambda slf, *x, **xx: slf.init(*x, **xx)

	def url(self, show_password=False): # silly name, `database_url` was taken
		pw = self.password if show_password else '<password>'
		return ('mysql://{user}:{pw}'
				'{hostname}:{port}/{db_name}'
				).format(pw=pw, **self.__dict__)

	def _use_local_db(self):
		if os.path.exists(os.path.dirname(__file__)+'/_test_database.py'):
			from . import _test_database
			return getattr(_test_database, 'USE_LOCAL_DB', False)

	def _use_test_db(self):
		# DAAAANGEEEEROUS OH MY GOD WE ALL GONNA DIIIIIEEEEE
		TESTDB = False
		if os.path.exists(os.path.dirname(__file__)+'/_test_database.py'):
			from . import _test_database
			TESTDB = getattr(_test_database, 'USE_TEST_DB', False)

		if TESTDB:
			# Make absolutely sure that we're actually supposed to run with
			# test_db. Having the entire studio using the test db for two
			# days is a bad idea (only happened once, though)
			import qshot
			if not (qshot.USERNAME in ('jo.jurgens',)
					and '-dev' in __file__.lower()
					 and qshot.HOSTNAME in ['stasjon70', 'stasjon109']):
				TESTDB = False
		return TESTDB

	def get_config(self):
		qshot.RAISE_HELL('Database.get_config')
		return {
	        'database':            self.database,
	        'in_memory':           not self.sqlite_path,
	        'test_db':             self.test_db,
	        'sqlite_path':         self.sqlite_path,
	        'db_name':             self.db_name,
	        'hostname':            self.hostname,
	        'password':            self.password,
	        'port':                self.port,
	        'database_url':           self.database_url,
	        'user':                self.user
		}