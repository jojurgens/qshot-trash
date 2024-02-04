"""
There are several ways of controlling which MySQL database Qshot should use

Use a credentials file. By default, Qshot will read database credentials from
*\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py*
on Windows, and from *$HOME/Library/Application Support/qvisten/qmenu on Mac*.

You can also save local copy of this file as %USERPROFILE%\_qshot\database_settings.py
- or specify an override by calling Qshot with `-credentials <path>`, OR by setting a
`QSHOT_CREDENTIALS_FILE` environent variable.

You can also change what database is used with environment varables or commandline arguments:

* Call Qshot with `-database mysql://user:password@hostname:port/database_name``
  or put the database url in an env var: ``QSHOT_MYSQL_URL``.

* Call Qshot with `-testdb`` - or set the env var ``QSHOT_TEST_DB=1``.
  This will make Qshot switch to using the standard test database (currently
  qshot4_dev)  on the same server as the main database.

Note that the database must be selected on startup - it can NOT be changed during a
Qshot session.

For testing with SqLite, pass `-sqlite`` or set ``QSHOT_SQLITE=1``. To
persist the SqLite database to disk, also pass -sqllite_file <path> or set
``QSHOT_SQLITE_FILE=<path>`. Note that not all of Qshot will work
properly with SqLite unless you do this.


| Cmd arg      | Env var           | Info                        |
| ------------ | ----------------- | ----------------------------|
| -database    | QSHOT_DATABASE    | MySql URL                   |
|              | QSHOT_MYSQL_URL   | MySql URL                   |
| -testdb      | QSHOT_TEST_DB     | Use test database           |
| -sqlite      | QSHOT_SQLITE      | Use SQLite                  |
| -sqlite_file | QSHOT_SQLITE_FILE | Path to SQLite db file      |
"""

from __future__ import print_function, absolute_import
import os

import _qshot_bootstrap
import qshot
from qshot.core.credentials import import_credentials
SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()

DATABASE_DEFAULT_SETTINGS = {
	'hostname': '10.1.0.42',
	'user': 'qshot_user',
	'password': 'brusen-dyrket-Qvisten-99',
	'port': 3306,
	'db_name': 'qshot4'
}

def get_settings():
	"""
	Resolves the database settings based on the following order:

	1. _test_database.py
	2. database_url passed as commandline argument or set as envirinment variable
	3. database config file on the server
	4. hard coded settings

	If SqlLite is True, database_url is ignored
	Returns:
	    dict: The database settings.
	"""

	SIMPLE_ARGS = _qshot_bootstrap.simple_argparse()

	# Database settings can be passed as command-line arguments or environment variables.
	# Command-line arguments take precedence over variables.
	_SQLITE       = SIMPLE_ARGS.get('sqlite')       or os.getenv('QSHOT_SQLITE') in ('True', '1')
	_SQLITE_FILE  = SIMPLE_ARGS.get('sqlite_file')  or os.getenv('QSHOT_SQLITE_FILE')
	_DATABASE_URL = SIMPLE_ARGS.get('database')     or os.getenv('QSHOT_MYSQL_URL', os.getenv('QSHOT_DATABASE'))
	_TEST_DB      = SIMPLE_ARGS.get('testdb')       or os.getenv('QSHOT_TEST_DB') in ('true', 'True', '1')

	if '-dev' in __file__.lower():
		# Dev hack for overriding settings
		_TEST_DB, _DATABASE_URL, _SQLITE, _SQLITE_FILE = \
			_stupid_dev_hack(_TEST_DB, _DATABASE_URL, _SQLITE, _SQLITE_FILE)

	if _SQLITE_FILE:
		_SQLITE_FILE = _SQLITE_FILE.replace('\\', '/')
		if not _SQLITE:
			# If SQLite is not explicitly set, enable it since a file path is provided
			_SQLITE = True

	if _SQLITE:
		DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()

	elif qshot.REST_NO_SQLA:
		# Database access is disabled - only using REST
		print('Database access disabled')
		DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()

	elif _DATABASE_URL:
		# Use specific URL to the MySQL database
		# FIXME: May fail on hostnames without '.' in name (e.g., 'localhost', might work with '127.0.0.1')
		import re
		m = re.match('mysql://(.*?):(.*?)@(.*?)/(.*)', _DATABASE_URL)
		user, password, server, db = m.groups()
		if ':' in server:
			server, port = server.split(':')
		else:
			port = 3306  # Let's just assume the default MySQL port is 3306

		DATABASE_SETTINGS = {
			'hostname': server,
			'user': user,
			'password': password,
			'port': int(port),
			'db_name': db
		}
	else:
		# Load database settings from credentials file
		try:
			credentials = import_credentials()
			DATABASE_SETTINGS = credentials.DATABASE_SETTINGS
		except Exception as err:
			# Absolutely last resort - having the db password in Git is bad,
			# but having Qshot break completely is badder
			print(repr(err))
			print('Importing credentials failed. Fallback to defaults')
			DATABASE_SETTINGS = DATABASE_DEFAULT_SETTINGS.copy()

		if _TEST_DB:
			DATABASE_SETTINGS['db_name'] = 'qshot4_dev'

	return {
		'database_settings': DATABASE_SETTINGS,
		'sqlite': _SQLITE,
		'postgres': SIMPLE_ARGS.get('postgres'),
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
			self.sqlite = sqlite	  if sqlite is not None	  else self.settings['sqlite']
			self.sqlite_file = sqlite_file if sqlite_file is not None else self.settings['sqlite_file']
			self.sqlite_in_memory = (self.sqlite and not self.sqlite_file)
			self.test_db = self.settings['test_db']
			self.postgres = self.settings['postgres']

	def __repr__(self):
		if hasattr(self, 'user'):
			return (
				'<DatabaseConfig mysql://{user}:{password}'
				' {hostname}:{port}/{db_name}) at {address}>'
			).format(address=hex(id(self)).upper().replace('X', 'x'), **self.__dict__)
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

			self.hostname, self.user, self.password = '', '', ''
			self.port = -1
			print(self.database_url)
			self.test_db = True

		elif self.postgres:
			self.database = 'postgres'
			self.sqlite_path = ''
			self.sqlite_in_memory = None

			db_settings = self.settings['database_settings']

			self.hostname = 'localhost'
			self.user	  = 'postgres'
			self.password = 'a'
			self.port	  = 5432
			self.db_name  = 'qshot6'
			self.database_url = 'postgresql://localhost/qshot6?user=postgres&password=a'

		else:
			self.database = 'mysql'
			self.sqlite_path = ''
			self.sqlite_in_memory = None

			db_settings = self.settings['database_settings']

			self.hostname = db_settings['hostname']
			self.user	  = db_settings['user']
			self.password = db_settings['password']
			self.port	  = db_settings['port']
			self.db_name  = db_settings['db_name']

			self.database_url = (
				'mysql://{user}:{password}@{hostname}:{port}/{db_name}'
				.format(**self.__dict__))

		if self.test_db or 'localhost' in self.hostname:
			print(('Using test database -  mysql://{user}:<password>'
				   '{hostname}:{port}/{db_name}'
				   ).format(**self.__dict__))

		# I have no idea why I named the mysql attrs with underscore, should
		# change that everywhere, but for now, allow both
		for k in ('hostname', 'user', 'password', 'port', 'database_url'):
			setattr(self, k, getattr(self, k))
		self._inited = True
	_init_database = lambda slf, *x, **xx: slf.init(*x, **xx)

	def url(self, show_password=False):
		"""
		Returns the URL of the database configuration. Leaves out passowrd unless `show_password` is True"""
		if not self._inited:
			self._init_database()
		pw = self.password if show_password else '<password>'
		return (
			'mysql://{user}:{pw} {hostname}:{port}/{db_name}'
			.format(pw=pw, **self.__dict__)
		)


def _stupid_dev_hack(_TEST_DB, _DATABASE_URL, _SQLITE, _SQLITE_FILE):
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
	return _TEST_DB, _DATABASE_URL, _SQLITE, _SQLITE_FILE




@qshot.catch_errors
def database_version_warnings(override=''):
	# type: (str) -> tuple[str, str]
	dbconfig = DatabaseConfig()
	if dbconfig.sqlite:
		msg = (
			'QShot is running in demo mode. Changes will not be'
			' visible in standard Qshot, so go crazy and test things!'
		)
		if qshot.database_config().sqlite_path:
			msg += (
				'\nData is saved to %s. Remove this file to reset the demo to default'
				% qshot.database_config().sqlite_path
			)
		else:
			msg += (
				'\nData is only held in memory while Qshot is running and'
				' will not be saved when Qshot quits.'
			)
		#QtGui.QMessageBox.warning(self, 'Demo Warning', msg)
		return 'Demo Warning', msg

	elif override or dbconfig.test_db:
		msg = (
			'QShot is running with a test database. Changes will not be'
			' visible in standard Qshot, so go crazy and break things!'
			'\n\nAny data in the test database may be restored to default at any moment,'
			' and can NOT be exported to normal QShot, so this is for testing only.'
		)
		#QtGui.QMessageBox.warning(parent, 'Testy Database Warning', msg)
		return 'Testy Database Warning', msg
	else:
		from qshot.sql.helpers import _sq_exe
		database_name = _sq_exe("SELECT text FROM Stuff WHERE code='qshot.database_name'")
		if database_name[0]['text'] != dbconfig.db_name:
			return (
				'Wrong database',
				'Looks like Qshot is using an older version of the database.'
				'\nPlease update Qshot IMMEDIATELY!'
				'\n\nTell pipe if you still see this warning after updating.'
			)
	return '', ''