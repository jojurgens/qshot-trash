"""This is the MAIN config, not just the database config. It will be renamed eventually.

This contains settings we want to get hold of BEFORE we actually import Qshot.
Mainly which Qt version to use, so that we can display splashscreens as quickly
as possible, and the database host/password, so that it's easy to find."""

import os, sys, time
# Set the default Qt version. This will be switched automatically to PySide
# inside Maya/Nuke when Qt is imported. To force using PySide with standalone
# Python, change this here
QT_VERSION = 'PyQt4'
if sys.version.startswith('2.6') and QT_VERSION=='PySide':
	raise NotImplementedError('PySide cannot be used with Python 2.6')
if any([x in sys.executable.lower() for x in ('maya', 'hiero', 'nuke')]):
	QT_VERSION = 'PySide'

def set_sip_api():
	if QT_VERSION=='PyQt4':
		try:
			import sip
			sip.setapi(u'QDate', 2)
			sip.setapi(u'QDateTime', 2)
			sip.setapi(u'QString', 2)
			sip.setapi(u'QTextStream', 2)
			sip.setapi(u'QTime', 2)
			sip.setapi(u'QUrl', 2)
			sip.setapi(u'QVariant', 2)
		except:
			# Let's just asume this has already been done; it will fail soon enough otherwise
			pass

def _init_qt():
	tm = time.time()
	if QT_VERSION=='PyQt4':
		set_sip_api()
		from PyQt4 import QtCore, QtGui, Qt
	else:
		from PySide import QtCore, QtGui
		Qt = QtCore.Qt

	print 'startup: Import Qt', round(time.time()-tm, 3)
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	return QtCore, QtGui, Qt, qapp


def _show_splashscreen(filename):
	QtCore, QtGui, Qt, qapp = _init_qt()
##	#tm = time.time()
##	if QT_VERSION=='PyQt4':
##		set_sip_api()
##		from PyQt4 import QtCore, QtGui, Qt
##	else:
##		from PySide import QtCore, QtGui
##		Qt = QtCore.Qt

	#print 'Import Qt', round(time.time()-tm, 3)
	SPLASH = None
	#qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	splash_pix = QtGui.QPixmap('%s/splashscreens/%s' % (os.path.dirname(__file__), filename))
	SPLASH = QtGui.QSplashScreen(splash_pix)
	#print 'SHOW SPLASH'
	SPLASH.show()
	QtGui.QApplication.processEvents()
	return SPLASH

# ------------------------------------------------------------------------------

# DATABASE SETTINGS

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
					if 1:
						TEST_DB = 'qshot-dev' in __file__
		# =================================================

		if TEST_DB:
			# Super safeguards against using test database on any other machine than Stasjon70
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
	elif os.getenv('USERDOMAIN', '').lower() != 'qvisten'\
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
	print 'mysql_hostname:',mysql_hostname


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

