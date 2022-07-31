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

Note that the database must be selected on startup - it can not be changed during a QWshot session.

"""

from __future__ import print_function, absolute_import
import os, sys

import _qshot_bootstrap
import qshot
SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()

_SQLITE = SIMPLE_ARGS.get('sqlite') or os.getenv('QSHOT_SQLITE') in ('True','1')
_SQLITE_FILE = SIMPLE_ARGS.get('sqlite_file')
_SQLITE_IN_MEMORY = _SQLITE and not _SQLITE_FILE
_DATABASE_URL = SIMPLE_ARGS.get('database') or os.getenv('QSHOT_MYSQL_URL')
_TEST_DB = SIMPLE_ARGS.get('testdb') or os.getenv('QSHOT_TEST_DB') in ('true', 'True','1')

try:
	sys.path.insert(0, r"\\storage\pipeline\pipeline\qscripts\studio")
	from database_settings import DATABASE_SETTINGS
	sys.path.pop(0)
except Exception as err:
	print('database.py error; ' + repr(err))
	if sys.path[0] == r"\\storage\pipeline\pipeline\qscripts\studio":
		sys.path.pop(0)
	# Fallback to hard coded defaults
	DATABASE_SETTINGS = {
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
LOCAL_DATABASE_SETTINGS = {
	'hostname': 'localhost',
	'user': 'root',
	'password': 'a',
	'port': 3306,
	'db_name': 'qshot4'
}

if _DATABASE_URL:
	import re
	m = re.match('mysql://(.*?):(.*?)@(.*?)/(.*)', _DATABASE_URL) # fixme: fails on hostnames without . (localhost)
	user, password, server, db = m.groups() # ARSE.database
	if ':' in server:
		server, port = server.split(':')
	else:
		port = 3306 # let's just assume...

	DATABASE_SETTINGS.update({
		'hostname': server,
		'user': user,
		'password': password,
		'port': int(port),
		'db_name': db
	})


class DatabaseConfig(object):
	__shared_state = {}
	sqlite = _SQLITE
	sqlite_in_memory = _SQLITE_FILE in (None, '')
	sqlite_file = _SQLITE_FILE
	sqlite_events = False

	def __init__(self):
		self.__dict__ = DatabaseConfig.__shared_state
		self._inited = False

	def __repr__(self):
		if hasattr(self, 'user'):
			return (('<DatabaseConfig mysql://{user}:{password}'
			       ' {hostname}:{port}/{db_name})'
		           ' at {address}>'
			       ).format(address = hex(id(self)).upper().replace('X', 'x'),
		                    **self.__dict__))
		else:
			return super(DatabaseConfig, self).__repr__()

	def init(self, caller='',
	         refresh = False,
	         sqlite = None,
	         sqlite_in_memory = None,
	         sqlite_file = None,
	         sqlite_events = None,
	         ):
		for arg in ('sqlite', 'sqlite_in_memory', 'sqlite_file', 'sqlite_events'):
			value = locals()[arg]
			if value is not None:
				setattr(self.__class__, arg, value)

		if self._inited and not refresh:
			if sqlite and not self.database=='sqlite':
				raise RuntimeError("This class has already been inited.")
			return self

		self.test_db = False

		if self.sqlite:
			os.environ['QSHOT_SQLITE'] = 'True'

			# Use SqLite instead of MySql. This is only used by unit tests, and for testing gui
			self.database = 'sqlite'
			if sqlite_file=='.':
				import qshot
				sqlite_file = os.path.join(qshot.PACKAGE_ROOT, 'qshot.db')
			self.sqlite_path = sqlite_file
			self._in_memory = sqlite_in_memory

			##self._in_memory = not self.sqlite_path
			self.db_name = 'sqlite'
			self.mysql_url = 'sqlite:///:memory:'
			self.hostname, self.user, self.password, = '','',''
			self.port =  -1
			print(self.mysql_url)
			self.test_db = True
		else:
			self.database = 'mysql'
			self.sqlite_path = ''
			self._in_memory = None
			self.sqlite_events = None

			db_settings = DATABASE_SETTINGS
			if self._use_local_db():
				self.test_db = True
				db_settings = LOCAL_DATABASE_SETTINGS

			elif _TEST_DB or (self._use_test_db() and not _DATABASE_URL):
				self.test_db = True
				db_settings = TEST_DATABASE_SETTINGS

			self.hostname = db_settings['hostname']
			self.user     = db_settings['user']
			self.password = db_settings['password']
			self.port     = db_settings['port']
			self.db_name  = db_settings['db_name']

			self.mysql_url = ('mysql://{user}:{password}'
			                  '@{hostname}:{port}/{db_name}'
			                  ).format(**self.__dict__)

			if self.test_db:
				print(('Using test database -  mysql://{user}:<password>'
					   '{hostname}:{port}/{db_name}'
					   ).format(**self.__dict__))

		# I have no idea why I named the mysql attrs with underscore, should
		# change that everywhere, but for now, allow both
		for k in ('hostname', 'user', 'password',
		          'port', 'mysql_url'):
			setattr(self, k, getattr(self, k))
		self._inited = True

	def _get(self, key):
		qshot.RAISE_HELL('Database._get')
		if not self.__dict__:
			self.init()
		return getattr(self, key)

	##@property
	##def sqlite(self):
	##	#qshot.RAISE_HELL('Database.sqlite')
	##	if not self._inited:
	##		self.init()
	##	return self.database=='sqlite'

	def url(self, show_password=False): # silly name, `mysql_url` was taken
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
					 and qshot.HOSTNAME in ['stasjon70', 'stasjon109', 'joju']):
				TESTDB = False
		return TESTDB

	def get_config(self):
		qshot.RAISE_HELL('Database.get_config')
		return {
	        'database':            self.database,
	        'in_memory':           self._in_memory,
	        'test_db':             self.test_db,
	        'sqlite_path':         self.sqlite_path,
	        'db_name':             self.db_name,
	        'hostname':      self.hostname,
	        'password':      self.password,
	        'port':          self.port,
	        'mysql_url':           self.mysql_url,
	        'user':          self.user
		}