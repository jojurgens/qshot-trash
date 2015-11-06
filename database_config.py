import os, sys, socket

# ------------------------------------------------------------------------------
# MySQL
mysql_db = 'qshot'
mysql_test_database = False
TEST_DB = False
if 'qshot-dev' not in __file__ and 'qshot_beta' not in __file__:
	TEST_DB = False
TEST_CARL = False
	

USE_JOS_MACHINE_BECAUSE_QMAN_FUCKING_DIED = False

if os.getenv('USERDOMAIN', '').lower() == 'knu2t': # joju at home
	mysql_hostname = 'localhost'
	mysql_user = 'root'
	mysql_password = 'a'
	mysql_port = 3306
	mysql_test_database = True
elif os.getenv('USERDOMAIN', '').lower() != 'qvisten'\
     or socket.gethostname().lower()=='qlap01'\
     or os.getenv('USER', os.getenv('USERNAME'))=='TISSEFANTEN': # external users
	mysql_hostname = '80.241.87.189'
	mysql_user = 'Qvisten'
	mysql_password = 'Dnab3XwygY0OlIkc6oKNcof56cRnmY'
	mysql_port = 3306
	mysql_test_database = False
	print 'QVISTEN USER'
elif USE_JOS_MACHINE_BECAUSE_QMAN_FUCKING_DIED\
     or (((os.getenv('USER', os.getenv('USERNAME'))=='jo' \
       and socket.gethostname().lower()=='stasjon70')\
      or (TEST_CARL \
          and os.getenv('USER', os.getenv('USERNAME')).lower()=='carl' \
          and socket.gethostname().lower()=='stasjon84'))\
	 and 'stable' not in __file__\
     and TEST_DB):
	mysql_hostname = 'stasjon70'
	mysql_user = 'root'
	mysql_password = 'a'
	mysql_port = 3307
	mysql_test_database = True
else:
	mysql_hostname = 'qman.qvisten.no'
	mysql_user = 'Qshot_root'
	mysql_password = ''
	mysql_port = 3306

mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
             '@%(mysql_hostname)s:%(mysql_port)s/%(mysql_db)s') % locals()
print 'mysql_hostname:',mysql_hostname
# ------------------------------------------------------------------------------

def force_qvisten():
	global mysql_hostname, mysql_user, mysql_password, mysql_port, mysql_test_database, mysql_url
	mysql_hostname = '80.241.87.189'
	mysql_user = 'Qvisten'
	mysql_password = 'Dnab3XwygY0OlIkc6oKNcof56cRnmY'
	mysql_port = 3307
	mysql_test_database = False

	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
	             '@%(mysql_hostname)s:%(mysql_port)s/%(mysql_db)s') % globals()

def force_debug_db():
	global mysql_hostname, mysql_user, mysql_password, mysql_port, mysql_test_database, mysql_url
	mysql_hostname = 'stasjon70'
	mysql_user = 'root'
	mysql_password = 'a'
	mysql_port = 3307
	mysql_test_database = True

	mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
	             '@%(mysql_hostname)s:%(mysql_port)s/%(mysql_db)s') % globals()
	print 'USING TEST DATABASE', mysql_url

"""
des 22 - 20 000
jan 5  - 10 000
jan 9  -  5 000
jan 22 - 20 000
"""

