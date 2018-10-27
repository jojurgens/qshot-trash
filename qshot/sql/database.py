from __future__ import print_function
import os, sys
import socket

_SQLITE = os.getenv('QSHOT_SQLITE') in ('True', '1')
_SQLITE_IN_MEMORY = os.getenv('QSHOT_SQLITE_IN_MEMORY') not in ('False', '0')
_SQLITE_FILE = os.getenv('QSHOT_SQLITE_FILE', '')

# Database details are in one central file, so that all version of Qshot
# can switch db simultaneously
try:
	configpath = os.getenv('QSHOT_GLOBAL_CONFIG',
                           __file__.split('qvisten_pipeline')[0]+'/qvisten_pipeline')
	sys.path.insert(0, configpath)
	from _qshot_global_config import DATABASE as DATABASE_SETTINGS
	sys.path.pop(0)
except Exception as err:
	print(repr(err))
	DATABASE_SETTINGS = {}

class DatabaseConfig(object):
	__borg = {}
	_hostname = socket.gethostname().lower()
	_username = os.getenv('USER', os.getenv('USERNAME')).lower()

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
	         sqlite_in_memory = _SQLITE_IN_MEMORY,
	         sqlite_file = _SQLITE_FILE
	         ):
		if DatabaseConfig.__borg and not refresh:
			if sqlite and not self._DATABASE=='sqlite':
				raise RuntimeError("This class has already been inited.")
			return self

		# DAAAANGEEEEROUS OH MY GOD WE ALL GONNA DIIIIIEEEEE
		self._TEST_DB = self._use_test_db()

		if DATABASE_SETTINGS:
			self.qube_hostname = DATABASE_SETTINGS['qube_hostname']
			self.qube_user     = DATABASE_SETTINGS['qube_user']
			self.qube_password = DATABASE_SETTINGS['qube_password']
			self.qube_port     = DATABASE_SETTINGS['qube_port']
		else:
			self.qube_hostname = 'qb.qvisten.no'
			self.qube_user = 'qube_readonly'
			self.qube_password = ''
			self.qube_port = 3306

		self.qube_test_database = False

		if sqlite:
			os.environ['QSHOT_SQLITE'] = 'True'
		elif sqlite is None:
			sqlite = os.getenv('QSHOT_SQLITE') in ('True','1')

		if sqlite:
			# Use SqLite instead of MySql. This is only used by unit tests
			self._DATABASE = 'sqlite'

			if os.getenv('QSHOT_SQLITE_IN_MEMORY') in ('False','0'):
				self._sqlite_path = os.getenv('QSHOT_SQLITE_FILE',
					                    os.path.normpath(os.path.dirname(__file__)+'/qshot.sqlite'))
			else:
				self._sqlite_path = os.getenv('QSHOT_SQLITE_FILE')

			self._in_memory = not self._sqlite_path
			self._TEST_DB = True
			self._db_name = 'sqlite'
			self._sqlite_events = sqlite_events or os.getenv('QSHOT_SQLITE_EVENTS') in ('True','1')
			self._mysql_url = 'sqlite:///:memory:'
			self._mysql_hostname, self._mysql_user, self._mysql_password, = '','',''
			self._mysql_port =  -1
			print( self._mysql_url)
		else:
			self._DATABASE = 'mysql'
			self._sqlite_path = ''
			self._in_memory = None
			self._sqlite_events = None

			# Select MySQL server
			self._db_name = DATABASE_SETTINGS.get('db_name', 'qshot4')

			mysql_test_database = False
			# Jo's home machine
			if os.getenv('USERDOMAIN', '') == 'JOJU': # joju at home
				# apache: 81/a
				self._mysql_hostname = 'localhost'
				self._mysql_user = 'root'
				self._mysql_password = 'a'
				self._mysql_port = 3306
				self._TEST_DB = True

			elif self._TEST_DB:
				# Qvisten test machine
				self._mysql_hostname = 'localhost'
				self._mysql_user = 'root'
				self._mysql_password = 'a'
				self._mysql_port = 3306
				if self._hostname == 'stasjon85':
					self._mysql_password = 'Nvb7E416FgG4'

			else:
				# DEFAULT (qman on network)
				if DATABASE_SETTINGS:
					self._mysql_hostname = DATABASE_SETTINGS['mysql_hostname']
					self._mysql_user     = DATABASE_SETTINGS['mysql_user']
					self._mysql_password = DATABASE_SETTINGS['mysql_password']
					self._mysql_port     = DATABASE_SETTINGS['mysql_port']
				else:
					self._mysql_hostname = 'qman.qvisten.no'
					self._mysql_user = 'Qshot_root'
					self._mysql_password = ''
					self._mysql_port = 3306

			self._mysql_url = ('mysql://{_mysql_user}:{_mysql_password}'
			                  '@{_mysql_hostname}:{_mysql_port}/{_db_name}'
			                  ).format(**self.__dict__)
			print(('mysql://{_mysql_user}:<password>'
			       '{_mysql_hostname}:{_mysql_port}/{_db_name}'
			       ).format(**self.__dict__))

			if self._mysql_hostname in ('stasjon70','localhost'):
				import warnings
				warnings.warn('Using test database')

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
				if not ((self._username in ('jo', 'carl')
				         and self._hostname in ['stasjon70', 'stasjon85', 'stasjon109'])\
				    or '/qshot/' in __file__.replace('\\','/')):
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