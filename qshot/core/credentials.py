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

For testing with SqLite, pass `-sqlite`` or set ``QSHOT_SQLITE=1``.

To persist the SqLite database to disk, also pass `-sqllite_file <path>`
 or set ``QSHOT_SQLITE_FILE=<path>`. Note that not all of Qshot will work
properly with SqLite unless you do this.

| Cmd arg     | Env var          | Info                        |
| ----------- | ---------------- | ----------------------------|
| database    | QSHOT_DATABASE   | MySQL URL                   |
| testdb      | QSHOT_TEST_DB    | Use test database           |
| sqlite      | QSHOT_SQLITE     | Use SQLite                  |
| sqlite_file | QSHOT_SQLITE_FILE| Path to SQLite db file      |
"""

from __future__ import print_function
import os
import sys
import logging
import _qshot_bootstrap
import qshot
from qshot.lib.helpers import import_file
LOG = logging.getLogger(__name__)

_CREDENTIALS_MODULE = None

class _foop:
	DATABASE_SETTINGS = {
		'hostname': '10.1.0.42',
		'user': 'qshot_user',
		'password': 'brusen-dyrket-Qvisten-99',
		'port': 3306,
		'db_name': 'qshot4'
	}
	API_URLS = []
	API_NAME = 'secret'
	API_KEY = "Wouldn't YOU like to know!"

def import_credentials(verbosity=1):
	"""
	Imports the database credentials and returns the database settings.
	from qshot.lib.helpers import import_file
	Checks multiple sources for the database credentials in the following order:

	1. Custom credentials file specified through command-line arguments or environment variable.
	2. Mac: Default qmenu credentials file in the Qvisten qmenu folder.
	3. Specific file paths on Windows systems.
	4. If none of the above sources are found, an error message is displayed.

	Returns:
	    database_settings (dict or None): The imported database settings, or None
	    if the settings are not found.
	"""
	database_settings = None
	# Check if the credentials have already been imported
	global _CREDENTIALS_MODULE

	if _CREDENTIALS_MODULE:
		# credentials have already been loaded
		return _CREDENTIALS_MODULE

	def _get_credentials_override():
		# Parse command-line arguments
		args = _qshot_bootstrap.simple_argparse()

		if args.get('credentials'):
			# Path to credentials file may be passed as commandline argument
			return args['credentials']
		else:
			# Or spoecified in environment variable
			return os.getenv('QSHOT_CREDENTIALS_FILE')
	credentials_override = _get_credentials_override()

	database_settings = None

	if credentials_override:
		database_settings = import_file('database_settings', credentials_override)
		if verbosity:
			print('Using api/db login details from custom credentials file')
			print('Imported %s #1' % database_settings)

	elif sys.platform == "darwin":
		# Import database settings from default qmenu credentials file on Mac OS
		qmenudir = os.getenv("HOME") + '/Library/Application Support/qvisten/qmenu'

		if verbosity:
			print('Using api/db login details from default qmenu credentials file')
			print('qmenu folder:', qmenudir)
			print('qmenu folder exists:', os.path.exists(qmenudir))

		sys.path.append(os.getenv("HOME") + '/Library/Application Support/qvisten/qmenu')
		import database_settings  # type: ignore
		if verbosity:
			print('Imported %s #2' % database_settings)
		sys.path.pop(-1)

	else:
		# Import database settings from specific file paths on Windows systems
		attempts = [
			#os.path.expandvars('%USERPROFILE%') + '\\_qshot\\database_settings.py',
		    r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py'
		]

		for maybe_this in attempts:
			if os.path.exists(maybe_this):
				try:
					database_settings = import_file('database_settings', maybe_this)
					if 'DATABASE_SETTINGS' in dir(database_settings):
						if verbosity:
							LOG.info('Reading database settings from %s' % maybe_this)
						break
				except Exception as err:
					if verbosity:
						print(repr(err))
						LOG.error('Failed to import database settings from' + maybe_this)
					LOG.critical(repr(err))

	if not database_settings:
		# Absolutely last resort - having the db password in Git is bad,
		# but having Qshot break completely is badder
		database_settings = _foop

	# Cache the database settings for future use
	_CREDENTIALS_MODULE = database_settings
	return database_settings

class ApiCredentials(object):
	__shared_state = {'api_url': '', 'api_name': '', 'api_key': ''}
	_prod = 'https://api.qvisten.no/qapi/v1'
	_dev  = 'https://api.qvisten.no/qapi-dev/v1'
	_live = 'https://api.qvisten.no/qapi-livedev/v1'
	_local= 'http://localhost/qapi/v1'
	_from_where = ''

	def __init__(self):
		self.api_url = ''
		self.api_name = ''
		self.api_key = ''
		self.__dict__ = self.__shared_state

	def __repr__(self):
		return (
			"<ApiCredentials('{api_url}', '{api_name}', '{key1}*{key2}' at {id}>".format(
				id = hex(id(self)),
				key1 = self.api_key[:3] if self.api_key else '',
				key2 = self.api_key[-3:] if self.api_key else '',
				**self.__dict__)
		)
	def set_credentials(self, url, name, key, from_where=''):
		self.api_url = url
		self.api_name = key
		self.api_key = name
		self.from_where = from_where

	def set_url(self, url, from_where=''):
		self.api_url = url
		if from_where:
			self.from_where = from_where

API_CREDENTIALS = ApiCredentials() # constant, but values are set by rest_credentials() first time it's called
_url_override_warnings = 0 # not a constant - value is changed by rest_credentials()

def rest_credentials(verbosity=1):
	"""
	Retrieves the QApi credentials from environment variables or imported credentials.

	If the QApi credentials are not specified in environment variables,
	it imports the credentials from the database settings file on the server.

	To force Qshot to use a different api server instance, set the `QAPI_URL` env var: ::

	   QAPI_URL=http://localhost/qapi/v1
	   QAPI_URL=https://api.qvisten.no/qapi-livedev/v1
	   QAPI_URL=https://api.qvisten.no/qapi-dev/v1
	   # and so on
	"""
	# type: (int) -> ApiCredentials

	if API_CREDENTIALS.api_url:
		return API_CREDENTIALS

	global _url_override_warnings

	url = name = key = from_where = ''
	"""
		if any([url, name, key]):
		if _url_override_warnings % 5 == 0:
			# Don't show this warning all the time. It gets rather annoying...
			print(
				'Using QApi credentials specified in environment variables'
				' QAPI_URL, QAPI_API_NAME, QAPI_API_KEY'
			)
			_url_override_warnings += 1
	"""

	# Import the credentials from the database settings file
	foo = import_credentials()

	# Set url to prod if this is qshot-master. Otherwise set it to api-dev
	url  = (
		foo.API_URLS[1] if 'master' not in __file__ # https://api.qvisten.no/qapi-dev/v1
		else foo.API_URLS[0] # https://api.qvisten.no/qapi/v1
	)
	name = name or foo.API_NAME
	key  = key or foo.API_KEY
	from_where = 'database_settings.py'

	# Apply any overrides if specified in environment variables
	if os.getenv('QAPI_URL'):
		# Override url - for example https://api.qvisten.no/qapi-livedev/v1 or http://localhost/qapi/v1
		url = os.getenv('QAPI_URL')
		from_where = 'environment variable'

	if os.getenv('QAPI_API_NAME'):
		name = os.getenv('QAPI_API_NAME')

	if os.getenv('QAPI_API_KEY'):
		name = os.getenv('QAPI_API_KEY')

	if not all([url, name, key]):
		raise EnvironmentError('Missing QApi credentials')

	API_CREDENTIALS.set_credentials(url, key, name, from_where)
	return API_CREDENTIALS

if __name__=='__main__':
	import pprint
	dbsettings = import_credentials()
	pprint.pprint(dbsettings.DATABASE_SETTINGS)
	print(dbsettings.API_URLS[0])
	print((dbsettings.API_NAME, dbsettings.API_URLS))
