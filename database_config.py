import os, sys, socket

# ------------------------------------------------------------------------------
# MySQL
mysql_db = 'qshot'
mysql_test_database = False

mysql_hostname = 'qman.qvisten.no'
mysql_user = 'root'
mysql_password = ''
mysql_port = 3307

##if os.name=='nt' and os.getenv('USERDOMAIN', '') != 'QVISTEN': # joju at home
##	mysql_hostname = 'localhost'
##	mysql_user = 'root'
##	mysql_password = 'a'
##	mysql_port = 3306
##elif os.getenv('USER', os.getenv('USERNAME'))=='jo' \
##     and socket.gethostname().lower()=='stasjon70':
##	mysql_hostname = 'qman.qvisten.no'
##	mysql_user = 'root'
##	mysql_password = ''
##	mysql_port = 3307
##	mysql_test_database = True
##else:
##	mysql_hostname = 'stasjon70'
##	mysql_user = 'root'
##	mysql_password = 'a'
##	mysql_port = 3307
##	mysql_test_database = True

mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
             '@%(mysql_hostname)s:%(mysql_port)s/%(mysql_db)s') % locals()

# ------------------------------------------------------------------------------
