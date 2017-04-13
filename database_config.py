import os, sys, socket
_hostname = socket.gethostname().lower()
_username = os.getenv('USER', os.getenv('USERNAME')).lower()

if os.getenv('QSHOT_SQLITE', False) in ('True','1'):
	# Use SqLite instead of MySql. This is only used by unit tests
	DATABASE = 'sqlite'
	SQLITE_PATH = os.getenv('QSHOT_SQLITE_URL', None)
	IN_MEMORY = not SQLITE_PATH
	TEST_DB = True
	db_name = 'sqlite'
	mysql_url = 'sqlite:///:memory:'
	mysql_hostname, mysql_user, mysql_password, = '','',''
	mysql_test_database, mysql_port = True, -1
else:
	DATABASE = 'MySql'
	SQLITE_PATH = ''
	IN_MEMORY = False

	# Select MySQL server
	db_name = 'qshot4'

	mysql_test_database = False

	TEST_DB = os.getenv('QSHOT_TEST_DATABASE', False)
	#TEST_DB = _hostname == 'stasjon70'

	if not TEST_DB:
		# =================================================
		# Change TEST_DB here to manually override env vars
		# =================================================

		# CAREFUL!!!
		if (_username=='jo' and _hostname == 'stasjon70') \
		   or ('qshot-test_db' in __file__ \
		       and _username in ('carl', 'georg')\
		       and _hostname in ('stasjon42','stasjon85')):
			if 1:
				if 1:
					if 1:
						if 1:
							TEST_DB = False

		if '/qshot/' in __file__.replace('\\','/')\
		   or '/qshot_stable/' in __file__.replace('\\','/'):
			TEST_DB = False
		# =================================================

	# db snapshots hack

##	if 	_username=='jo' and _hostname == 'stasjon70':
##		TEST_DB = True
##		db_name = 'weekly_qshot4_2017-01-01'
##		db_name = 'weekly_qshot4_2017-01-08'
##		db_name = 'weekly_qshot4_2017-01-15'
##		db_name = 'weekly_qshot4_2017-01-22'
##		db_name = 'weekly_qshot4_2017-01-29'
##		db_name = 'weekly_qshot4_2017-02-05'
##
##		db_name = 'qshot4_2017-02-13_11h00m_monday'
##		db_name = 'qshot4_2017-02-14'
##		db_name = 'qshot4_2017-02-15_11h00m_Wednesday'
##		db_name = 'qshot4_2017-02-16_11h00m_Thursday'
##		db_name = 'qshot4_2017-02-17_11h00m_Friday'
##		db_name = 'qshot4_2017-02-18_11h00m_Saturday'
##
##		db_name = 'qshot4_2017-02-20_11h00m_monday'
##		db_name = 'qshot4_2017-02-21'
##		db_name = 'qshot4_2017-02-22_11h00m_wednesday'
##		db_name = 'qshot4_2017-02-23_11h00m_thursday'
##		db_name = 'qshot4_2017-02-24__13_40'
##		db_name = 'qshot4_2017-02-25_11h00m_saturday'
##		db_name = 'qshot4_2017-02-25_11h00m_saturday'
##		db_name = 'qshot4_2017-02-26_11h00m_sunday'
##
##		db_name = 'qshot4_2017-02-19_11h00m_sunday'
##		db_name = 'qshot4_2017-03-07_11h00m_tuesday'
##		db_name = 'daily_qshot4_2017-03-14'
##		db_name = 'daily_qshot4_2017-03-21'
##		db_name = 'daily_qshot4_2017-03-28'



	# Jo's home machine
	if os.getenv('USERDOMAIN', '').lower() == 'knut': # joju at home
		# apache: 81/a
		mysql_hostname = 'localhost'
		mysql_user = 'root'
		mysql_password = 'a'
		mysql_port = 3306
		mysql_test_database = True

	# Qman, when acessed over the web (outside Qvisten's network)
	elif os.getenv('USERDOMAIN', '').lower() not in ('qvisten', 'animando'):
		mysql_hostname = '80.241.87.189'
		mysql_user = 'Qvisten'
		with open(r'C:\qvisten_pipeline\qshot\work\bench'r'mark_gui.py', 'r') as f:
			mysql_password = f.read().strip().decode('ro''t13')
		mysql_port = 3306
		mysql_test_database = False
		print 'QVISTEN USER'

	elif TEST_DB:
		# Jo's Qvisten machine
		mysql_hostname = 'localhost'
		mysql_user = 'root'
		mysql_password = 'a'
		mysql_port = 3306
		mysql_test_database = True

	else:
		# DEFAULT (qman on network)
		mysql_hostname = 'qman.qvisten.no'
		mysql_user = 'Qshot_root'
		mysql_password = ''
		mysql_port = 3306


	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
		         '@%(mysql_hostname)s:%(mysql_port)s/%(db_name)s') % locals()
	print 'mysql_hostname: %s:%s - user: %s, db:%s' % (mysql_hostname, mysql_port, mysql_user, db_name)
	if mysql_hostname in ('stasjon70','localhost'):
		import warnings
		warnings.warn('Using test database')




##def force_qvisten():
##	global mysql_hostname, mysql_user, mysql_password, mysql_port, mysql_test_database, mysql_url
##	mysql_hostname = '80.241.87.189'
##	mysql_user = 'Qvisten'
##	mysql_password = 'Dnab3XwygY0OlIkc6oKNcof56cRnmY'
##	mysql_port = 3307
##	mysql_test_database = False
##
##	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
##                 '@%(mysql_hostname)s:%(mysql_port)s/%(db_name)s') % globals()

# Ohnly used by C:\qvisten_pipeline\qshot-dev\tests\_tst_sql_model__events.py
##def force_debug_db():
##	global mysql_hostname, mysql_user, mysql_password, mysql_port, mysql_test_database, mysql_url
##	mysql_hostname = 'stasjon70'
##	mysql_user = 'root'
##	mysql_password = 'a'
##	mysql_port = 3307
##	mysql_test_database = True
##
##	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
##                 '@%(mysql_hostname)s:%(mysql_port)s/%(db_name)s') % globals()
##	print 'USING TEST DATABASE', mysql_url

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

