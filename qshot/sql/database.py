from __future__ import print_function
import os, sys
import socket
import argparse

import qshot
from _qshot_bootstrap import GLOBAL_ARGS

_SQLITE = GLOBAL_ARGS.sqlite or os.getenv('QSHOT_SQLITE') in ('True','1')
_SQLITE_IN_MEMORY = _SQLITE #and GLOBAL_ARGS.sqlite_file==''
_SQLITE_FILE = GLOBAL_ARGS.sqlite_file


try:
	sys.path.insert(1, r'S:\pipeline\qscripts\studio')
	from database_settings import DATABASE_SETTINGS
	sys.path.pop(1)
except:
	# fuuuuuuuck
	DATABASE_SETTINGS = {
		'mysql_hostname': 'qman.qvisten.no',
		'mysql_user': 'Qshot_root',
		'mysql_password': '',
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

if GLOBAL_ARGS.database:
	_url = GLOBAL_ARGS.database
	import re
	m = re.match('mysql://(.*?):(.*?)@(.*?)/(.*)', GLOBAL_ARGS.database)
	user, password, server, db = m.groups() # GLOBAL_ARGS.database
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
	         sqlite_events = None,
	         sqlite_in_memory = _SQLITE and not GLOBAL_ARGS.sqlite_file,
	         sqlite_file = GLOBAL_ARGS.sqlite_file
	         ):
		if DatabaseConfig.__borg and not refresh:
			if sqlite and not self._DATABASE=='sqlite':
				raise RuntimeError("This class has already been inited.")
			return self

		self._TEST_DB = self._use_test_db() or GLOBAL_ARGS.database or sqlite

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
		else:
			self._DATABASE = 'mysql'
			self._sqlite_path = ''
			self._in_memory = None
			self._sqlite_events = None

			# Select MySQL server
			self._db_name = DATABASE_SETTINGS['db_name']

			mysql_test_database = False
			if self._use_test_db() and not GLOBAL_ARGS.database:
				# Qvisten test machine
				##self._mysql_hostname = 'localhost'
				##self._mysql_user = 'root'
				##self._mysql_password = 'a'
				##self._mysql_port = 3306

				# HK test machine
				self._mysql_hostname = '10.1.0.49'
				self._mysql_user = 'root'
				self._mysql_password = 'WoZZ3mnqY7wtOoOI8viv'
				self._mysql_port = 3306
				self._db_name = 'qshot4_migration'

				# HK real database (we hope)
				self._mysql_hostname = '10.1.0.42'
				self._mysql_user = 'qshot_user'
				self._mysql_password = 'brusen-dyrket-Qvisten-99'
				self._mysql_port = 3306
				self._db_name = 'qshot4'

				#self._mysql_hostname = 'qdb.mysql.database.azure.com'
				#self._mysql_user = 'qdb'
				#self._mysql_password = 'S3bn9prUeM965rRB'
				#self._mysql_port = 3306
				#self._db_name = 'qshot4'
			else:
				self._mysql_hostname = DATABASE_SETTINGS['mysql_hostname']
				self._mysql_user     = DATABASE_SETTINGS['mysql_user']
				self._mysql_password = DATABASE_SETTINGS['mysql_password']
				self._mysql_port     = DATABASE_SETTINGS['mysql_port']

			self._mysql_url = ('mysql://{_mysql_user}:{_mysql_password}'
			                  '@{_mysql_hostname}:{_mysql_port}/{_db_name}'
			                  ).format(**self.__dict__)
			print(('mysql://{_mysql_user}:<password>'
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
	def test_db(self):
		return self._get('_TEST_DB') or self._DATABASE == 'sqlite'

	@property
	def sqlite(self):
		return self._get('_DATABASE')=='sqlite'

	def _use_test_db(self):
		# DAAAANGEEEEROUS OH MY GOD WE ALL GONNA DIIIIIEEEEE
		TESTDB = False
		if os.path.exists(os.path.dirname(__file__)+'/_test_database.py'):
			import _test_database
			TESTDB = _test_database.USE_TEST_DB

			if TESTDB:
				# Make ansolutely sure that we're actually supposed to run with
				# test_db. Having the entire studio using the test db for two
				# days is a bad idea (only happened once, though)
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