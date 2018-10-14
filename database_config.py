import os, sys, socket
_hostname = socket.gethostname().lower()
_username = os.getenv('USER', os.getenv('USERNAME')).lower()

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

if os.getenv('QSHOT_SQLITE', False):
	# Use SqLite instead of MySql. This is only used by unit tests
	DATABASE = 'sqlite'
	SQLITE_PATH = os.getenv('QSHOT_SQLITE_URL', None)
	IN_MEMORY = not SQLITE_PATH

else:
	DATABASE = 'MySql'
	SQLITE_PATH = ''
	IN_MEMORY = False

	if DATABASE_SETTINGS:
		qube_hostname = DATABASE_SETTINGS['qube_hostname']
		qube_user     = DATABASE_SETTINGS['qube_user']
		qube_password = DATABASE_SETTINGS['qube_password']
		qube_port     = DATABASE_SETTINGS['qube_port']
		db_name       = DATABASE_SETTINGS['db_name']
	else:
		qube_hostname = 'qb.qvisten.no'
		qube_user = 'qube_readonly'
		qube_password = ''
		qube_port = 3306
		db_name = 'qshot4'

	qube_test_database = False


	# ==========================================================================
	# DAAAANGEEEEROUS OH MY GOD WE ALL GONNA DIIIIIEEEEE
	TEST_DB = False

	if TEST_DB:
		# Make absolutely sure that we're actually supposed to run with test db,
		# in case we deployed this while drunk
		if not ((_username=='jo' and _hostname in ('stasjon70', 'stasjon109')) \
		        or ('qshot-test_db' in __file__))\
		   or '/qshot/' in __file__.replace('\\','/')\
		   or 'stable' in __file__:
			TEST_DB = False
	# ==========================================================================

	# Jo's home machine
	if os.getenv('USERDOMAIN', '').lower() == 'joju': # joju at home
		# apache: 81/a
		mysql_hostname = 'localhost'
		mysql_user = 'root'
		mysql_password = 'a'
		mysql_port = 3306
		mysql_test_database = True
		(qube_hostname, qube_user, qube_password, qube_port, qube_test_database)\
		    = (mysql_hostname, mysql_user, mysql_password, mysql_port, mysql_test_database)

	# Qman, when acessed over the web (outside Qvisten's network)
	elif os.getenv('USERDOMAIN', '').lower() not in ('qvisten', 'animando', 'adnoctum')\
		 or _hostname=='qlap01'\
		 or os.getenv('USER', os.getenv('USERNAME'))=='TISSEFANTEN': # external users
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
		if DATABASE_SETTINGS:
			mysql_hostname = DATABASE_SETTINGS['mysql_hostname']
			mysql_user     = DATABASE_SETTINGS['mysql_user']
			mysql_password = DATABASE_SETTINGS['mysql_password']
			mysql_port     = DATABASE_SETTINGS['mysql_port']
		else:
			mysql_hostname = 'qman.qvisten.no'
			mysql_user = 'Qshot_root'
			mysql_password = ''
			mysql_port = 3306
		mysql_test_database = False

##	mysql_hostname = 'localhost'
##	mysql_user = 'root'
##	mysql_password = 'a'
##	mysql_port = 3306
##	mysql_test_database = True
######	db_name = 'qshot4_2018-01-02'
######	db_name = 'qshot4_2018-01-09'
######	db_name = 'qshot4_2018-01-16'
######	db_name = 'qshot4_2018-01-23'
######	db_name = 'qshot4_2018-01-30'
######	db_name = 'qshot4_2018-02-06'
######	db_name = 'qshot4_2018-02-13'
######	db_name = 'qshot4_2018-02-20'
######	db_name = 'qshot4_2018-02-27'
######	db_name = 'qshot4_2018-03-07'
######	db_name = 'qshot4_2018-03-13'
######	db_name = 'qshot4_2018-03-20'
######	db_name = 'qshot4_2018-03-27'
######	db_name = 'qshot4_2018-04-03' # ok
######	db_name = 'qshot4_2018-04-10' # ok
######	db_name = 'qshot4_2018-04-17' # ok
###### 	db_name = 'qshot4_2018-04-24' # ok
######	db_name = 'qshot4_2018-05-01' # ok
######	db_name = 'qshot4_2018-05-08' # ok
######	db_name = 'qshot4_2018-04-66' # test hoho
######	db_name = 'qshot4_2018-05-22'
######	db_name = 'qshot4_2018-05-29'
####	db_name = 'qshot4_2018-06-05'
##	db_name = 'qshot4_2018-06-13' # eh?
####	db_name = 'qshot4_2018-06-19'
####	db_name = 'qshot4_2018-06-26'

	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
		         '@%(mysql_hostname)s:%(mysql_port)s/%(db_name)s') % locals()
	print 'mysql_hostname: %s:%s - user: %s, db:%s' % (mysql_hostname, mysql_port, mysql_user, db_name)
	##print 'mysql_user:',mysql_user
	##print 'mysql_password:',mysql_password
	##print 'mysql_port:',mysql_port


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

# avoid annoying deprecation warning from MySqlDb in Python 2.6
##import warnings as _war
##_war.filterwarnings('ignore', '.*the sets module is deprecated.*',
##                        DeprecationWarning, 'MySQLdb')

