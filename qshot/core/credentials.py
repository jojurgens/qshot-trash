from __future__ import print_function
import os
import sys
import _qshot_bootstrap
import logging
from qshot.lib.helpers import import_file

LOG = logging.getLogger('qshot.daniels_funky_wrapper')
_CREDENITIALS_MODULE = None

def import_credentials():
	"""
	Imports the database credentials from a custom or default credentials file.

	Returns:
	    object: The imported database settings module.
	"""
	global _CREDENITIALS_MODULE
	if _CREDENITIALS_MODULE:
		return _CREDENITIALS_MODULE

	args = _qshot_bootstrap.simple_argparse()
	if args.get('credentials'):
		CREDENTIALS = args['credentials']
	else:
		CREDENTIALS = os.getenv('QSHOT_CREDENTIALS_FILE')

	database_settings = None
	if CREDENTIALS:
		database_settings = import_file('database_settings', CREDENTIALS)
		print('Using api/db login details from custom credentials file')
		print('Imported %s #1' % database_settings)

	elif os.name=="posix":
		qmenudir = os.getenv("HOME") + '/Library/Application Support/qvisten/qmenu'

		print('Using api/db login details from default qmenu credentials file')
		print('qmenu folder:', qmenudir)
		print('qmenu folder exists:', os.path.exists(qmenudir))

		try:
			sys.path.append(os.getenv("HOME") + '/Library/Application Support/qvisten/qmenu')
			import database_settings # type: ignore
			print('Imported %s #2' % database_settings)
		except:
			# temp hack for machines missing proper Joseph
			sys.path.append(os.getenv("HOME"))
			import database_settings # type: ignore
			print('Imported %s #3' % database_settings)
		sys.path.pop(-1)
	else:
		attempts = [
			os.path.expandvars('%USERPROFILE%') + '\\_qshot\\database_settings.py',
			r'C:\qvisten_pipeline\database_settings.py',
			r'C:\qvisten_pipeline\qshot\database_settings.py',
			r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py'
		]

		for maybe_this in attempts:
			if os.path.exists(maybe_this):
				try:
					database_settings = import_file('database_settings', maybe_this)
					if 'DATABASE_SETTINGS' in dir(database_settings):
						print('Reading database settings from %s' % maybe_this)
						break
				except Exception as err:
					print(repr(err))
					print('ERROR: Failed to import database settings from' + maybe_this)

	if not database_settings:
		print(r"Could not import database credentials. Please tell Pipe/IT")

	_CREDENITIALS_MODULE = database_settings
	return database_settings

def rest_credentials():
	"""
	Retrieves the REST API credentials from environment variables or the imported credentials module.

	Returns:
	    tuple: A tuple containing the API URLs, API name, and API key.
	"""
	urls = os.getenv('QAPI_URL')
	if urls:
		urls = [urls]
	name = os.getenv('QAPI_API_NAME')
	key = os.getenv('QAPI_API_KEY')

	if all([urls, name, key]):
		print('Using QApi credentials specified in environment variables QAPI_URL, QAPI_API_NAME, QAPI_API_KEY')
	else:
		foo = import_credentials()
		urls, name, key = foo.API_URLS,  foo.API_NAME,  foo.API_KEY

		if os.getenv('QAPI_URL'):
			urls = [os.getenv('QAPI_URL')]
	return urls[:], name, key

if __name__=='__main__':
	import pprint
	dbsettings = import_credentials()
	pprint.pprint(dbsettings.DATABASE_SETTINGS)
	print(dbsettings.API_URLS[0])
	print((dbsettings.API_NAME, dbsettings.API_URLS))