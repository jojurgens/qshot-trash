import __main__
import os, sys
import datetime as dt
import socket as _socket
__all__ = ['USERNAME',
           'HOSTNAME',
           'EXECUTABLE',
           'NO_SPLASHSCREEN',
           'LoggedInUser',
           'get_environment',
           'ROOT',
           'ROOT_PACKAGE',
           'ROOT_EXTERNAL',
           'get_environment',
          '_set_session_data',
          ]


HOSTNAME = _socket.gethostname().lower()
USERNAME = os.getenv('USER', os.getenv('USERNAME')).lower()

DEV = USERNAME in ('jo','joju') # just enable various debug shit, not features

STANDALONE = True
NO_SPLASHSCREEN = False
EXECUTABLE = 'python26-32'

if '2.7' in sys.version:
	if '64-bit' in sys.version:
		EXECUTABLE = 'python27-64'
	else:
		EXECUTABLE = 'python27-32'

for k in ('maya','hiero','nuke','rv'):
	if k in sys.executable.lower():
		EXECUTABLE = k
		STANDALONE = False
		NO_SPLASHSCREEN = False

ROOT = os.path.dirname(__file__)
ROOT_PACKAGE = os.path.dirname(ROOT)
ROOT_EXTERNAL = ROOT_PACKAGE + os.sep + 'external'

##if os.name=='nt':
##	ROOT = ROOT.replace('/','\\')
##	ROOT_PACKAGE = ROOT_PACKAGE.replace('/','\\')
##	ROOT_EXTERNAL = ROOT_EXTERNAL.replace('/','\\')


### get rid of legacy shit
##REMOVE_FROM_SYS_PATH = [
##    r'S:\pipeline\external\python\PyQt\win64',
##    r'S:\pipeline\external\python\site-packages-64',
##
##REMOVE_FROM_SYS_PATH__maya_foundry_rv = [
##    r'C:\Python27\Lib\site-packages',
##    'c:\python26\lib\site-packages',
##    'c:\python26_x64\lib\site-packages',

##PYTHON_QTRAY   = r"C:\Python26\pythonw.exe"
##PYTHON_QLAUNCH = r"C:\Python26\pythonw.exe"
##PYTHON_QSHOT   = r"C:\Python26\pythonw.exe"
##
##if os.path.exists(r"C:\Python26\qtray.exe"):
##	PYTHON_QTRAY = r"C:\Python26\qtray.exe"
##if os.path.exists(r"C:\Python26\qtray.exe"):
##	PYTHON_QLAUNCH = r"C:\Python26\qtray.exe"
##if os.path.exists(r"C:\Python26\qshot.exe"):
##	PYTHON_QSHOT = r"C:\Python26\qshot.exe"


def startup(): # print '\n'.join(sorted(sys.path))
	if getattr(__main__, '__QSHOT_STARTED__', False):
		return
	if os.name=='nt':
		for i, x in enumerate(sys.path):
			if '/' in x:
				sys.path[i] = x.replace('/','\\')

	# remove any occurence of qshot from sys,path, in order to reset it
	for i, p in enumerate(sys.path):
		if 'qshot' in p and ROOT not in p:
			sys.path.pop(i)
		for x in (ROOT_PACKAGE, ROOT_EXTERNAL, (ROOT_EXTERNAL + os.sep + 'sqlalchemy')):
			if p==x:
				sys.path.pop(i)

	sys.path.insert(1, ROOT_PACKAGE)
	sys.path.insert(2, ROOT_EXTERNAL)
	sys.path.insert(3, (ROOT_EXTERNAL + os.sep + 'sqlalchemy'))

##	for i, p in enumerate(sys.path):
##		if os.path.basename(p) == 'qscripts'  and p != qscripts_dir:
##			sys.path[i] = qscripts_dir
##			break
##	if not any([(os.path.basename(x) == 'qscripts') for x in sys.path]):
##		# oh what the fuck, this no good with new folder structure
##		if qscripts_dir != 'C:\\':
##			sys.path.insert(1, qscripts_dir)
	#print '-'*80
	#print '\n'.join(sys.path)
	#print '-'*80
	#sys
	if EXECUTABLE == 'maya':
		_maya_startup()
	if EXECUTABLE in ('nuke','hiero'):
		_foundry_startup()

	sys.path = [x for x in sys.path if x]
	__main__.__QSHOT_STARTED__ = dt.datetime.now()


##if 'maya' in sys.executable.lower():
##	# temp hack: force using Maya's PySide
##	MAYA_SITE_PACKAGES = r'%sPython\Lib\site-packages' % sys.executable.split('bin')[0]
##else:
##	MAYA_SITE_PACKAGES = None

def _maya_startup():
	import maya.mel as mel
	for i, x in enumerate(sys.path):
		if x in (r'C:\Python27\Lib\site-packages',
		         r'C:\qvisten_pipeline\python\py27-x64',
		         r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014'):
			sys.path.pop(i)
	sys.path.insert(0, r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')
	sys.path.insert(0, r'C:\qvisten_pipeline\python\py27-x64')

	if 'scripts/others' in mel.eval('whatIs performFileDropAction'):
		import qshot.programs.maya.maya_overrides as ovr
		ovr.performFileDropAction()
		print 'performFileDropAction:',mel.eval('whatIs performFileDropAction'),'# 39831'
		#print qshotDrop

def _foundry_startup():
	for i, x in enumerate(sys.path):
		if 'qscripts' in x and 'nuke' not in x:
			print 'sys.path.pop(%i) - %s' % (i,x)
	for i, x in enumerate(sys.path):
		if 's:\\pipeline' in x.lower() and 'nuke' not in x:
			print 'sys.path.pop(%i) - %s' % (i,x)
			sys.path.pop(i)
	sys.path.insert(4, r'C:\qvisten_pipeline\python\py27-x64')
	sys.path.insert(5, r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014')

##	if not any(['py27-x64' in x for x in sys.path]):

# ------------------------------------------------------------------------------

class LoggedInUser(object):
	_USERNAME = os.getenv('USERNAME', os.getenv('USER'))
	if _USERNAME=='joju':
		_USERNAME = 'jo'
	_USER = None

	def _get_username(cls):
		return cls._USERNAME
	_get_username=classmethod(_get_username)

	def _get_user(cls):
		if not cls._USER or cls._USER.shortname!=cls._USERNAME:
			from qshot.sql.model import User
			users = User.find(User.shortname==cls._USERNAME)
			if len(users)==1:
				cls._USER = users[0]
			else:
				cls._USER = None
				raise Exception("No user named '%s' exists" % cls._USERNAME)
		return cls._USER
	_get_user=classmethod(_get_user)

	def _get_signature(cls):
		shortname = cls.user.shortname.lower()
		return USER_SIGNATURES.get(shortname, shortname)
	_get_signature=classmethod(_get_signature)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	name = _ClassProperty(_get_username, None)
	user = _ClassProperty(_get_user, None)
	signature = _ClassProperty(_get_signature, None)

	@classmethod
	def set_user(cls, user):
		if user is None:
			cls._USERNAME = None
			cls._USER = None
		elif isinstance(user, basestring):
			cls._USERNAME = user
			cls._USER = None
		elif isinstance(user, dict) and user.get('shortname'):
			cls._USERNAME = user['shortname']
			cls._USER = None
		else:
			from qshot.sql.model import User
			if isinstance(user, User):
				cls._USERNAME = user.shortname
				cls._USER = User
			else:
				raise TypeError('user must be string, dict or dadatabase record')

# ------------------------------------------------------------------------------

_SESSION = {'error_log':''}

def _set_session_data():
	import datetime as dt
	_SESSION['started'] = dt.datetime.now()

	import uuid as _uuid
	UUID = str(_uuid.uuid1())
	_SESSION['id'] = None

	_SESSION['hostname'] = HOSTNAME

	# Qvisten specific - are we in Oslo or at the stop motion studio
	if _socket.gethostbyname(_SESSION['hostname']).split('.')[1] == '2'\
	   and _SESSION['hostname'].lower() not in ('sm01','sm05','sm06','sm04','smunit11',
	                                            'stasjon76','stasjon68'):
		_SESSION['location'] = 'grini'
	else:
		_SESSION['location'] = 'oslo'

		# wifi
		# 10.3.1
		# 10.4.1
_set_session_data()


def get_environment(sys_path=True):
	import sys
	import qshot
	import qshot.qt
	from qshot.sql.session import SESSION, EVENTLOG_SESSION
	import MySQLdb
	import sqlalchemy
	import database_config
	import datetime as dt

	syspath= sorted([p for p in sys.path if 'python26' not in p.lower()
	                 and p.lower() not in ('c:/','c:\\')])
	syspath = '\n'.join(syspath)

	syspath2= sorted([p for p in sys.path if 'python26' in p.lower()])
	syspath2 = '\n'.join(syspath2)

	version1 = qshot.__version__
	version2 = qshot.__detailed_version__
	if version2 and version2!=version1:
		version2 += '\n'

	#started = _SESSION['started']
	#tdelta = dt.datetime.now() - _SESSION['started']
	from qshot.lib.helpers import time_ago

	data = dict(qshot_version_string = version1,
	            qscripts_version      = qshot.__qscripts_version__,
	            released              = qshot.__release_date__,
	            started               = _SESSION['started'],
	            uptime                = (dt.datetime.now() - _SESSION['started']).seconds,
	            uptime_pretty         = time_ago(_SESSION['started'], suffix=''),
	            qshot_version_details = version2,
	            #error_log             = ERROR_LOG,
	            sqlalchemy_version    = sqlalchemy.__version__,
	            pysideqt_version      = qshot.qt.__version__[0],
	            qt_version            = qshot.qt.__version__[1],
	            python_version        = sys.version,
	            qshot_path            = os.path.dirname(str(qshot).split("'")[3]),
	            pyqt_path             = qshot.qt.__file_original__,
	            mysqldb_path          = os.path.dirname(str(MySQLdb).split("'")[3]),
	            sqlalchemy_path       = os.path.dirname(str(sqlalchemy).split("'")[3]),
	            #env = env,
	            syspath               = syspath,
	            syspath2              = syspath2,
	            session_id            = _SESSION['id'],
	            mysql_host            = database_config.mysql_hostname,
	            connection_id         = SESSION._CONNECTION_ID,
	            eventlog_connection_id= EVENTLOG_SESSION._CONNECTION_ID,
	            hostname              = _SESSION['hostname'],
	            rollbar               = qshot.ROLLBAR,
	            username              = qshot.USERNAME)

	#'Error Log: {error_log}\n'
	message = ('qshot {qshot_version_string} ({qscripts_version})\n'
	           '{qshot_version_details}\n'
	           'Released: {released}\n'
	           '{qshot_path}\n'
	           '\n'
	           'Host Name: {hostname}\n'
	           'User Name: {username}\n'
	           'Rollbar: {rollbar}\n'
	           'Started: {started}\n'
	           'Uptime: {uptime_pretty} ({uptime} seconds)\n'
	           '\n'
	           'Database Server: {mysql_host}\n'
	           'Main Connection id: {connection_id}\n'
	           'EventLog Connection id: {eventlog_connection_id}\n'
	           'Qshot Session id: {session_id}\n'
	           '\n'
	           '\n%s {pysideqt_version} (Qt {qt_version})\n'
	           'SqlAlchemy {sqlalchemy_version}\n'
	           'Python {python_version}\n'
	           '\nPATHS:\n'
	           '{qshot_path}\n'
	           '{pyqt_path}\n'
	           '{mysqldb_path}\n'
	           '{sqlalchemy_path}\n\n'
	           ).format(**data)
	if sys_path:
		message += 'SYS.PATH:\n{syspath}'.format(**data)

	if qshot.qt.QtCore.PYSIDE:
		message = message % 'PySide'
	else:
		message = message % 'PyQt'

	data['text'] = message
	return data


def _save_session_info():
	import time
	import qshot
	tm = time.time()
	env = get_environment()
	import qshot.api.db as db
	import qshot.sql.session as sess
	shitbang = [('code', 'qshot'),
	            ('version', qshot.__detailed_version__),
	            #('error_log', ERROR_LOG),
	            ('hostname', _SESSION['hostname']),
	            ('username', os.getenv('USERNAME', os.getenv('USER'))),
	            ('started', str(_SESSION['started'])),
	            ('connection_id', sess.SESSION._CONNECTION_ID),
	            ('connection_opened', str(sess.SESSION._OPENED)),
	            ('eventlog_connection_id', sess.EVENTLOG_SESSION._CONNECTION_ID),
	            ('path', qshot.ROOT),
	            ('result', '')]
	cols, values = [],[]
	for col, value in shitbang:
		cols.append(col)
		if isinstance(value, basestring):
			values.append("'%s'" % value)
		else:
			values.append(str(value))
	statement = 'INSERT INTO sessions (%s) VALUES (%s)' \
	    % (','.join(cols), ','.join(values))
	try:
		result = db.execute(statement, query_name = '_save_session_info')
	except Exception as err:
		print 'Save db session error:',repr(err)
		print '   '+statement
		return
	#print round(time.time()-tm, 3), result.lastrowid, statement

	_SESSION['id'] = result
	return result

def _update_session_info(column, value):
	try:
		import qshot.api.db as db
		closed = ''
		if value in ('closed','restart'):
			closed = ", closed='%s'" % dt.datetime.now()
			statement = "UPDATE sessions set %s='%s'%s WHERE id=%i" \
			    % (column, value, closed, _SESSION['id'])
		print statement
		db.execute(statement)
	except:
		pass

def check_drive_mapping(mainWindow): # qvisten specific
	if not os.path.exists('S:/pipeline'):
		from qshot.qt import QtGui
		QtGui.QMessageBox.critical(mainWindow, 'Error',
		            ('Could not connect to the S drive. This will make parts of '
		             'Qshot fail. Please double click the S drive in My Computer. '
		             'If you can\'t get in, try to restart your computer, then '
		             'send a mail to it@qvisten.no if it still doesn\'t work.'),
		            QtGui.QMessageBox.Ok)


if __name__=='__main__':
	startup()