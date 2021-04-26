from __future__ import print_function
from __future__ import absolute_import
from builtins import hex
from builtins import object
import os, sys
import socket

import _qshot_bootstrap
SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()

_SQLITE = SIMPLE_ARGS.get('sqlite') or os.getenv('QSHOT_SQLITE') in ('True','1')
_SQLITE_FILE = SIMPLE_ARGS.get('sqlite_file')
_SQLITE_IN_MEMORY = _SQLITE and not _SQLITE_FILE
_DATABASE_URL = SIMPLE_ARGS.get('database')
_TESTDB_ARG = SIMPLE_ARGS.get('testdb')

try:
	sys.path.insert(1, r'S:\pipeline\qscripts\studio')
	from database_settings import DATABASE_SETTINGS
	sys.path.pop(1)
except:
	# fuuuuuuuck
	#DATABASE_SETTINGS = {
	#	'mysql_hostname': 'qman.qvisten.no',
	#	'mysql_user': 'Qshot_root',
	#	'mysql_password': '',
	#	'mysql_port': 3306,
	#	'db_name': 'qshot4'
	#}
	DATABASE_SETTINGS = {
		'mysql_hostname': '10.1.0.42',
		'mysql_user': 'qshot_user',
		'mysql_password': 'brusen-dyrket-Qvisten-99',
		'mysql_port': 3306,
		'db_name': 'qshot4'
	}

# Database details are in one central file, so that all version of Qshot
# can switch db simultaneously
DATABASE_SETTINGS.update({
	'qube_hostname': 'qb.qvisten.no',
	'qube_user': 'qube_readonly-go-to-hell',
	'qube_password': '',
	'qube_port': 3306
})

if _DATABASE_URL:
	import re
	m = re.match('mysql://(.*?):(.*?)@(.*?)/(.*)', _DATABASE_URL)
	user, password, server, db = m.groups() # ARSE.database
	server, port = server.split(':')

	DATABASE_SETTINGS.update({
		'mysql_hostname': server,
		'mysql_user': user,
		'mysql_password': password,
		'mysql_port': int(port),
		'db_name': db
	})


class DatabaseConfig(object):
	__borg = {}

	def __init__(self):
		self.__dict__ = DatabaseConfig.__borg

	def __repr__(self):
		if hasattr(self, '_mysql_user'):
			return (('<DatabaseConfig mysql://{_mysql_user}:{_mysql_password}'
			       ' {_mysql_hostname}:{_mysql_port}/{_db_name})'
		           ' at {address}>'
			       ).format(address = hex(id(self)).upper().replace('X', 'x'),
		                    **self.__dict__))
		else:
			return super(DatabaseConfig, self).__repr__()

	def init(self, caller='',
	         refresh = False,
	         sqlite = _SQLITE,
	         sqlite_in_memory = _SQLITE_FILE,
	         sqlite_file = _SQLITE_FILE,
	         sqlite_events = None,
	         ):
		if DatabaseConfig.__borg and not refresh:
			if sqlite and not self._DATABASE=='sqlite':
				raise RuntimeError("This class has already been inited.")
			return self

		self.test_db = False

		self.qube_hostname = DATABASE_SETTINGS['qube_hostname']
		self.qube_user     = DATABASE_SETTINGS['qube_user']
		self.qube_password = DATABASE_SETTINGS['qube_password']
		self.qube_port     = DATABASE_SETTINGS['qube_port']
		self.qube_test_database = False

		if sqlite:
			os.environ['QSHOT_SQLITE'] = 'True'

			# Use SqLite instead of MySql. This is only used by unit tests, and for testing gui
			self._DATABASE = 'sqlite'
			if sqlite_file=='.':
				sqlite_file = os.path.join(qshot.PACKAGE_ROOT, 'qshot.db')
			self._sqlite_path = sqlite_file
			self._in_memory = sqlite_in_memory

			##self._in_memory = not self._sqlite_path
			self._db_name = 'sqlite'
			self._sqlite_events = sqlite_events or os.getenv('QSHOT_SQLITE_EVENTS') in ('True','1')
			self._mysql_url = 'sqlite:///:memory:'
			self._mysql_hostname, self._mysql_user, self._mysql_password, = '','',''
			self._mysql_port =  -1
			print(self._mysql_url)
			self.test_db = True
		else:
			self._DATABASE = 'mysql'
			self._sqlite_path = ''
			self._in_memory = None
			self._sqlite_events = None

			# Select MySQL server
			self._db_name = DATABASE_SETTINGS['db_name']

			if _TESTDB_ARG or (self._use_test_db() and not _DATABASE_URL):
				# Qvisten test machine
				##self._mysql_hostname = 'localhost'
				##self._mysql_user = 'root'
				##self._mysql_password = 'a'
				##self._mysql_port = 3306

				# HK test machine
				##self._mysql_hostname = '10.1.0.49'
				##self._mysql_user = 'root'
				##self._mysql_password = 'WoZZ3mnqY7wtOoOI8viv'
				##self._mysql_port = 3306
				##self._db_name = 'qshot4_migration'

				# HK real database (we hope)
				self.test_db = True
				self._mysql_hostname = '10.1.0.42'
				self._mysql_user = 'qshot_user'
				self._mysql_password = 'brusen-dyrket-Qvisten-99'
				self._mysql_port = 3306
				self._db_name = 'qshot4_dev'
			else:
				self._mysql_hostname = DATABASE_SETTINGS['mysql_hostname']
				self._mysql_user     = DATABASE_SETTINGS['mysql_user']
				self._mysql_password = DATABASE_SETTINGS['mysql_password']
				self._mysql_port     = DATABASE_SETTINGS['mysql_port']

			self._mysql_url = ('mysql://{_mysql_user}:{_mysql_password}'
			                  '@{_mysql_hostname}:{_mysql_port}/{_db_name}'
			                  ).format(**self.__dict__)

			if self.test_db:
				print(('Using test database -  mysql://{_mysql_user}:<password>'
					   '{_mysql_hostname}:{_mysql_port}/{_db_name}'
					   ).format(**self.__dict__))

		# I have no idea why I named the mysql attrs with underscore, should
		# change that everywhere, but for now, allow both
		for k in ('mysql_hostname', 'mysql_user', 'mysql_password',
		          'mysql_port', 'mysql_url'):
			setattr(self, k, getattr(self, '_'+k))
		return self

	def _get(self, key):
		if not self.__dict__:
			self.init()
		return getattr(self, key)

	@property
	def database(self):
		return self._get('_DATABASE')

	@property
	def hostname(self):
		return self._get('_mysql_hostname')

	@property
	def sqlite(self):
		return self._get('_DATABASE')=='sqlite'

	def url(self, show_password=False): # silly name, `mysql_url` was taken
		pw = self._mysql_password if show_password else '<password>'
		return ('mysql://{_mysql_user}:{pw}'
				'{_mysql_hostname}:{_mysql_port}/{_db_name}'
				).format(pw=pw, **self.__dict__)

	def _use_test_db(self):
		# DAAAANGEEEEROUS OH MY GOD WE ALL GONNA DIIIIIEEEEE
		TESTDB = False
		if os.path.exists(os.path.dirname(__file__)+'/_test_database.py'):
			from . import _test_database
			TESTDB = _test_database.USE_TEST_DB

			if TESTDB:
				# Make absolutely sure that we're actually supposed to run with
				# test_db. Having the entire studio using the test db for two
				# days is a bad idea (only happened once, though)
				import qshot
				if not (qshot.USERNAME in ('jo.jurgens', 'benjamin.bruheim')
						and '-dev' in __file__.lower()
				         and qshot.HOSTNAME in ['stasjon70', 'stasjon60', 'stasjon109', 'joju']):
					TESTDB = False
		return TESTDB

	def get_config(self):
		return {
	        'database':            self._DATABASE,
	        'in_memory':           self._in_memory,
	        'test_db':             self.test_db,
	        'sqlite_path':         self._sqlite_path,
	        'db_name':             self._db_name,
	        'mysql_hostname':      self.mysql_hostname,
	        'mysql_password':      self.mysql_password,
	        'mysql_port':          self.mysql_port,
	        'mysql_url':           self._mysql_url,
	        'mysql_user':          self.mysql_user
		}

if __name__=='__main__':
	dbconf = DatabaseConfig()
	print(dbconf)
	dbconf.init()
	print(dbconf,'\n')
	for k in sorted(dbconf.__dict__.keys()):
		if not k.startswith('_mysql_'):
			print('{0:.<25}{1}'.format(k, dbconf.__dict__[k]))
	dbconf.get_config()