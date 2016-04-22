"""This is the MAIN config, not just the database config. It will be renamed eventually.

This contains settings we want to get hold of BEFORE we actually import Qshot.
Mainly which Qt version to use, so that we can display splashscreens as quickly
as possible, and the database host/password, so that it's easy to find."""

import os, sys, socket
_hostname = socket.gethostname().lower()

if os.getenv('QSHOT_SQLITE', False) in ('True','1'):
	# Use SqLite instead of MySql. This is only used by unit tests
	DATABASE = 'sqlite'
	SQLITE_PATH = os.getenv('QSHOT_SQLITE_URL', None)
	IN_MEMORY = not SQLITE_PATH
	mysql_test_database = True
	mysql_hostname = 'sqlite'

else:
	DATABASE = 'MySql'
	SQLITE_PATH = ''
	IN_MEMORY = False

	# Select MySQL server
	db_name = 'qshot4'
	mysql_test_database = False

	TEST_DB = os.getenv('QSHOT_TEST_DATABASE', False)

	if not os.getenv('QSHOT_TEST_DATABASE', None):
		# =================================================
		# Change TEST_DB here to manually override env vars
		# =================================================
		# CAREFUL!!!
		if 1:
			if 1:
				if 1:
					if False:
						TEST_DB = 'qshot-dev' in __file__
		# =================================================

		if TEST_DB:
			# Super safeguards against using test database on any other machine than Stasjon70
			"""
			if not (_username=='jo' and _hostname == 'stasjon70') \
			   and not ('qshot-test_db' in __file__ \
			            and _username in ('carl', 'georg')\
			            and _hostname in ('stasjon42','stasjon85')):
			"""
			if os.getenv('USER', os.getenv('USERNAME'))!='jo'\
			   or _hostname != 'stasjon70':
				TEST_DB = False
			elif '/qshot/' in __file__.replace('\\','/')\
			    or '/qshot_stable/' in __file__.replace('\\','/'):
				TEST_DB = False

	# Jo's home machine
	if os.getenv('USERDOMAIN', '').lower() == 'knut': # joju at home
		mysql_hostname = 'localhost'
		mysql_user = 'root'
		mysql_password = 'a'
		mysql_port = 3306
		mysql_test_database = True

	# Qman, when acessed over the web (outside Qvisten's network)
	elif os.getenv('USERDOMAIN', '').lower() not in ('qvisten', 'animando')\
		 or _hostname=='qlap01'\
		 or os.getenv('USER', os.getenv('USERNAME'))=='TISSEFANTEN': # external users
		mysql_hostname = '80.241.87.189'
		mysql_user = 'Qvisten'
		mysql_password = 'Dnab3XwygY0OlIkc6oKNcof56cRnmY'
		mysql_port = 3306
		mysql_test_database = False
		print 'startup: QVISTEN USER'

	elif TEST_DB:
		# Jo's Qvisten machine
		mysql_hostname = 'stasjon70'
		mysql_user = 'root'
		mysql_password = 'a'
		mysql_port = 3307
		mysql_test_database = True

	else:
		# DEFAULT (qman on network)
		mysql_hostname = 'qman.qvisten.no'
		mysql_user = 'Qshot_root'
		mysql_password = ''
		mysql_port = 3306


	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
		         '@%(mysql_hostname)s:%(mysql_port)s/%(db_name)s') % locals()
	print 'mysql_hostname: %s:%s - user: %s' % (mysql_hostname, mysql_port, mysql_user)
	#print 'mysql_user:',mysql_user
	#print 'mysql_password:',mysql_password
	#print 'mysql_port:',mysql_port




def force_qvisten():
	global mysql_hostname, mysql_user, mysql_password, mysql_port, mysql_test_database, mysql_url
	mysql_hostname = '80.241.87.189'
	mysql_user = 'Qvisten'
	mysql_password = 'Dnab3XwygY0OlIkc6oKNcof56cRnmY'
	mysql_port = 3307
	mysql_test_database = False

	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
                 '@%(mysql_hostname)s:%(mysql_port)s/%(db_name)s') % globals()

def force_debug_db():
	global mysql_hostname, mysql_user, mysql_password, mysql_port, mysql_test_database, mysql_url
	mysql_hostname = 'stasjon70'
	mysql_user = 'root'
	mysql_password = 'a'
	mysql_port = 3307
	mysql_test_database = True

	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
                 '@%(mysql_hostname)s:%(mysql_port)s/%(db_name)s') % globals()
	print 'USING TEST DATABASE', mysql_url

def get_config():
	return {
	    'DATABASE':      DATABASE,
	    'IN_MEMORY':     IN_MEMORY,
	    'SQLITE_PATH':   SQLITE_PATH,
	    'TEST_DB':       TEST_DB,
	    'db_name':       db_name,
	    'mysql_hostname':mysql_hostname,
	    'mysql_password':mysql_password,
	    'mysql_port':    mysql_port,
	    'mysql_url':     mysql_url,
	    'mysql_user':    mysql_user,
	    'mysql_test_database':mysql_test_database}

# avoid annoying decrepation warning from MySqlDb in Python 2.6
import warnings as _war
_war.filterwarnings('ignore', '.*the sets module is deprecated.*',
                        DeprecationWarning, 'MySQLdb')

