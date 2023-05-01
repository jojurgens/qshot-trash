"""
There are several ways of forcing which MySQL database Qshot should use

* Call Qshot with ``-database mysql://user:password@hostname:port/database_name``
  or put the database url in an env var: ``QSHOT_MYSQL_URL``.
* Call Qshot with ``-testdb`` - or set the env var ``QSHOT_TEST_DB=1``.
  This will make Qshot switch to using the standard test database (currently
  qshot4_dev)  on the same server as the main database.
* Add a file `qshot/sql/_test_database.py` containing the text ``USE_TEST_DB = True``.
  This is for dev only, so do NOT add this file to Git

Note that the database must be selected on startup - it can not be changed during a Qshot session.

For testing with SqLite, pass ``-sqlite`` or set ``QSHOT_SQLITE=1``. To
persist the SqLite database to disk, also pass -sqllite_file <path> or set
``QSHOT_SQLITE_FILE=<path>``. Note that not all of Qshot will work
properly with SqLite unless you do this.

| Cmd arg     | Env var          | Info                        |
| ----------- | ---------------- | ----------------------------|
| database    | QSHOT_DATABASE   | MySQL URL                   |
| testdb      | QSHOT_TEST_DB    | Use test database           |
| sqlite      | QSHOT_SQLITE     | Use SQLite                  |
| sqlite_file | QSHOT_SQLITE_FILE| Path to SQLite db file      |
"""

from __future__ import print_function, absolute_import
import os, sys

import _qshot_bootstrap
import qshot
SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()


DATABASE_DEFAULT_SETTINGS = {
	'hostname': '10.1.0.42',
	'user': 'qshot_user',
	'password': 'brusen-dyrket-Qvisten-99', # too much hassle to hide this at the moment
	'port': 3306,
	'db_name': 'qshot4'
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

	if (qshot.USERNAME in ('jo.jurgens',)
		and '-dev' in __file__.lower()
		and qshot.HOSTNAME in ['stasjon70', 'stasjon109']
		and os.path.exists(os.path.dirname(__file__)+'/_test_database.py')):
		# Overrides may be added to a file named _test_database.py in the same
		# folder as this file. Settings in that file override any other overrides
		# passed as command line arguments or set as environment variables. Do NOT
		# add _test_database.py to Git!
		from . import _test_database
		if hasattr(_test_database, 'TEST_DB'):
			_TEST_DB  = _test_database.TEST_DB # type: ignore | bool
		elif hasattr(_test_database, 'DATABASE_URL'):
			_DATABASE_URL = _test_database.DATABASE_URL # type: ignore | str
		if hasattr(_test_database, 'SQLITE'):
			_SQLITE = _test_database.SQLITE # type: ignore | str
		if hasattr(_test_database, 'SQLITE_FILE'):
			_SQLITE_FILE = _test_database.SQLITE_FILE # type: ignore | str

	if _SQLITE_FILE:
		_SQLITE_FILE = _SQLITE_FILE.replace('\\', '/')
		if not _SQLITE:
			_SQLITE = True

	if _DATABASE_URL:
		# Use specific url to database
		# fixme: fails on hostnames without . in name ('localhost', will probably work with '127.0.0.1')
		import re
		m = re.match('mysql://(.*?):(.*?)@(.*?)/(.*)', _DATABASE_URL)
		user, password, server, db = m.groups()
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

	else:
		#if 'dev' in __file__:
		#W	DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()
		if os.name=="posix":
			# Mac credentials must be saved on the actual machine
			try:
				sys.path.append(os.getenv("HOME") + '/Library/Application Support/qvisten/qmenu')
				from database_settings import DATABASE_SETTINGS # type: ignore
			except Exception as err:
				print(repr(err))
				try:
					# temp hack for machines missing proper Joseph
					sys.path.append(os.getenv("HOME"))
					from database_settings import DATABASE_SETTINGS # type: ignore
				except Exception as err:
					print(repr(err))
					DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()

			sys.path.pop(-1)

		else:
			# Windows credentials are read from the server. Maybe have a local copy
			# for cases where the server is down, so people NOT using the server can still do their thing
			if os.path.exists(r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py'):
				try:
					sys.path.insert(0, r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio')
					from database_settings import DATABASE_SETTINGS # type: ignore
					sys.path.pop(0)
					assert 'hostname' in DATABASE_SETTINGS.keys()
				except:
					DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()
			else:
				DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()

		if _TEST_DB:
			DATABASE_SETTINGS['db_name'] = 'qshot4_dev'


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
			self.test_db = self.settings['test_db']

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

			self.hostname = db_settings['hostname']
			self.user     = db_settings['user']
			self.password = db_settings['password']
			self.port     = db_settings['port']
			self.db_name  = db_settings['db_name']

			self.database_url = (
				'mysql://{user}:{password}@{hostname}:{port}/{db_name}'
				.format(**self.__dict__))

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

	# This doesn't work yet:
	##def set_password(self, password):
	##	self.password = password
	##	self.database_url = (
	##		'mysql://{user}:{password}@{hostname}:{port}/{db_name}'
	##		.format(**self.__dict__))

	def url(self, show_password=False): # silly name, `database_url` was taken
		pw = self.password if show_password else '<password>'
		return ('mysql://{user}:{pw}'
				'{hostname}:{port}/{db_name}'
				).format(pw=pw, **self.__dict__)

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