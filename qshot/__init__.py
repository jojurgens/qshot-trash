"""
#UPDATE Version set audio='' where audio is NULL;
UPDATE Version set step='' where step is NULL;
UPDATE Version set layer='' where layer is NULL;
UPDATE Version set status='' where status is NULL;

SELECT id,CODE,`shoot_week` FROM shot WHERE shoot_week IS NOT NULL AND projectname='solan2'
SELECT id,CODE,`shoot_week` FROM shot WHERE shoot_week = 666 AND projectname='solan2'

UPDATE shot SET shoot_week = NULL WHERE shoot_week = 666 AND projectname='solan2'

"""
import os as _os
import sys as _sys
import subprocess as _subproces
import socket as _socket

HOSTNAME = _socket.gethostname().lower()
# ==============================================================================

def __QSHOT_VERSION(): pass

EXECUTABLE = 'python26-32'
for k in ('maya','hiero','nuke','rv'):
	if k in _sys.executable.lower():
		EXECUTABLE = k
		NO_SPLASHSCREEN = False

_version = _os.path.dirname(_os.path.dirname(__file__)) + '/version.txt'
try:
	_FILE = open(_version, 'r')
	_text = _FILE.read().split('\n')
	_FILE.close()
	__version__	 = _text[0]
	__detailed_version__  = _text[1]
	__version_number__  = _text[2].split(':')[-1]
	__doc_version__  = _text[3].split(':')[-1]
except:
	__version__ = '2.4'
	__detailed_version__  = '2.4'
	__doc_version__ = '2.4'
	__api_version__  = 24001
del(_version)

__packagename__ = 'qShot'
__previous_version__ = '2.4'
__version_string__ = '%s' % __version__

# Used when saving qt settings. Only update this when the settings need to be cleared
__id__ = ['qshot', '2.4']

# used to restore settings from previous version when switching to new one
__id_previous__ = ['qshot', __previous_version__]

if 'python' not in EXECUTABLE:
	__id__ = ['qshot-'+EXECUTABLE, '2.4']
	__id_previous__ = ['qshot-'+EXECUTABLE, __previous_version__]

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'

__qscripts_version__ = 'release'
_pth = __file__.lower()
if 'qshot-dev' in _pth:
	__qscripts_version__ = 'beta'

# ------------------------------------------------------------------------------
def __SCRIPT_PATHS(): pass

rootdir = _os.path.dirname(__file__).replace('\\','/')
shitdir = _os.path.dirname(rootdir)
testdir = shitdir + '/tests'
#rootdir_qshot_releases = _os.path.dirname(_os.path.dirname(rootdir))
#rootdir_qscripts = _os.path.dirname(_os.path.dirname(rootdir_qshot_releases))
ROOT = rootdir
ROOT_PACKAGE = shitdir
ROOT_EXTERNAL = shitdir + '/external'
PYTHON = 'C:/python26/python.exe'
QSHOT_SERVER = 'S:/pipeline/qscripts/qshot/qshot-dev/'
_sys.path.insert(0, ROOT_EXTERNAL + '/sqlalchemy')


#EXECUTABLE = 'hiero'

# ==============================================================================
def __EXCEPTIONS(): pass

class ArgumentError(Exception):
	pass
class FilterError(Exception):
	pass
class UserError(Exception):
	pass
class ShotgunError(Exception):
	pass
class DatabaseError(BaseException):
	pass
class QueryError(BaseException):
	pass
class FindOneError(BaseException):
	pass


def catch_errors(func):
	def wrapper(*args, **kw):
		if 'qshot-d2ev' in __file__:
			res = func(*args, **kw)
		else:
			try:
				res = func(*args, **kw)
			except Exception as err:
				print 'CAUGHT ERROR: '+repr(err)
				return
		return res
	return wrapper

# ------------------------------------------------------------------------------

def __CONSTANTS(): pass

NO_VALUE = -666.12345 # sometimes we want to use None, '' or 0; so test against this
NO_VALUE_WHY = NO_VALUE
DEBUG = {}
MODULES = {}
CONDITION_GROUP = 'conditions'
CONDITION_GROUP_OPERATOR = 'operator'
CONDITION_GROUP_COMPARISION = 'comparision'
CONDITION_GROUP_ALL = 'all'
CONDITION_GROUP_ANY = 'any'
CLAUSES = 'conditions'

def __IMPORTS(): pass

try:
	from qshot.lib.qpath import Path, PathStr
except:
	_sys.path.insert(0, _os.path.dirname(_os.path.dirname(__file__)))
	from qshot.lib.qpath import Path, PathStr

import qshot.lib.helpers as helpers
from qshot.lib.dicts import sdict, odict

def assetdir(project, asset, step=''):
	from qshot.projectpaths.assetpath import assetdir
	return assetdir(project, asset, step)

def _rv_path_hack():
	try:
		import platform
		version = map(int, (sys.version[0], sys.version[2], platform.architecture()[0][:2]))
		if version == (2,7,64):
			sys.path.insert(0, 'C:\qvisten_pipeline\programfiles\rv\qvisten')
		del(platform, version)
	except:
		pass
_rv_path_hack()

# ------------------------------------------------------------------------------
def __SHORTCUT_FUNCTIONS(): pass

def projectconfig():
	import qshot.api.project as api_project
	return api_project.ProjectConfig()

def playlist():
	import qshot.programs.maya.playlist
	qshot.programs.maya.playlist.qPlayList()

def playblast():
	import qshot.programs.maya.playblast_gui
	qshot.programs.maya.playblast_gui.PlayblastGui()


def qshot():
	if 'maya' in _sys.executable:
		_sys.path.append(r's:\pipeline\qscripts\qscripts_jj2\qscripts')
		_sys.path.insert(0, r'C:\Python27\Lib\site-packages')
	import qshot.gui.main
	gui.main.main()


def moviedrop(startfile=True):
	import qshot.apps.export_movie.gui as gui
	if startfile:
		_os.startfile(gui.__file__)
	else:
		gui.main()


def log(level, text):
	print '[qshot %i]' % level, text


# api functions
def _find(wat, *args, **kwargs):
	import qshot.api
	qshot.api.RETURN_TYPE = 2
	import qshot.api.find as api_find
	if wat=='find':
		return api_find.find(*args, **kwargs)
	else:
		return api_find.find_one(*args, **kwargs)

def find(*args, **kwargs):
	return _find('find', *args, **kwargs)

def find_one(*args, **kwargs):
	return _find('find_one', *args, **kwargs)

def _color_scheme():
	import qshot.configg.gui as gnfgui
	return gnfgui.SCHEME

SETTINGS = None
def userprefs(username=''):
	global SETTINGS
	if not SETTINGS:
		import qshot.api.config as _api_config
		SETTINGS = _api_config.Config()
	return SETTINGS.get_userprefs(username)


def __SESSION():pass


_SESSION = {'error_log':''}

def _set_session_data():
	import datetime as _datetime
	_SESSION['started'] = _datetime.datetime.now()

	import uuid as _uuid
	UUID = str(_uuid.uuid1())
	_SESSION['id'] = None

	_SESSION['hostname'] = _socket.gethostname()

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

def get_page_module(page_type, projectname, what):
	import imp
	page_type = page_type.lower()
	if page_type=='mytasks':
		page_type = 'task'
##	project_override_dir = (qshot.rootdir + '/projects/%s/gui/pages/%s'\
##	                        % (page_type, projectname))
##	default_module_name = None

##	if Path(project_override_dir, what + '.py').exists():
##		modules = imp.find_module(what, [project_override_dir])
##		override_module = imp.load_module(what, *modules)
##		return override_module

	module = None
	shitdir = rootdir + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (shitdir, page_type, what)
	module_name = shitdir.split('qshot')[-1]#.replace('/','-').replace('\\','-')
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in MODULES:
		module = MODULES[module_name]
	elif _os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [shitdir]))
		MODULES[module_name] = module
	return module
_get_page_module = get_page_module


def get_environment():
	import sys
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

	version1 = __version__
	version2 = __detailed_version__
	if version2 and version2!=version1:
		version2 += '\n'

	#started = _SESSION['started']
	#tdelta = _datetime.datetime.now() - _SESSION['started']
	from qshot.lib.helpers import time_ago

	data = dict(qshot_version_string = version1,
	            qscripts_version      = __qscripts_version__,
	            started               = _SESSION['started'],
	            uptime                = (dt.datetime.now() - _SESSION['started']).seconds,
	            uptime_pretty         = time_ago(_SESSION['started'], suffix=''),
	            qshot_version_details = version2,
	            error_log             = _SESSION['error_log'],
	            sqlalchemy_version    = sqlalchemy.__version__,
	            pysideqt_version      = qshot.qt.__version__[0],
	            qt_version            = qshot.qt.__version__[1],
	            python_version        = _sys.version,
	            qshot_path            = _os.path.dirname(str(qshot).split("'")[3]),
	            pyqt_path             = _os.path.dirname(str(qshot.qt.PyQt_or_PySide).split("'")[3]),
	            mysqldb_path          = _os.path.dirname(str(MySQLdb).split("'")[3]),
	            sqlalchemy_path       = _os.path.dirname(str(sqlalchemy).split("'")[3]),
	            #env = env,
	            syspath               = syspath,
	            syspath2              = syspath2,
	            session_id            = _SESSION['id'],
	            mysql_host            = database_config.mysql_hostname,
	            connection_id         = SESSION._CONNECTION_ID,
	            eventlog_connection_id= EVENTLOG_SESSION._CONNECTION_ID,
	            hostname              = _SESSION['hostname'],
	            username              = _os.getenv('USERNAME', _os.getenv('USER')))

	message = ('qshot {qshot_version_string} ({qscripts_version})\n'
	           '{qshot_version_details}\n'
	           '\n'
	           'Started: {started}\n'
	           'Uptime: {uptime_pretty} ({uptime} seconds)\n'
	           'Error Log: {error_log}\n'
	           '\n'
	           'Database Server: {mysql_host}\n'
	           'Main Connection id: {connection_id}\n'
	           'EventLog Connection id: {eventlog_connection_id}\n'
	           'Qshot Session id: {session_id}'
	           'Host Name: {hostname}'
	           'User Name: {username}'
	           '\n'
	           '\n%s {pysideqt_version} (Qt {qt_version})\n'
	           'SqlAlchemy {sqlalchemy_version}\n'
	           'Python {python_version}\n'
	           '\nPATHS:\n'
	           '{qshot_path}\n'
	           '{pyqt_path}\n'
	           '{mysqldb_path}\n'
	           '{sqlalchemy_path}\n\n'
	           'SYS.PATH:\n{syspath}'
	           ).format(**data)

	if qshot.qt.QtCore.PYSIDE:
		message = message % 'PySide'
	else:
		message = message % 'PyQt'

	data['text'] = message
	return data


def _save_session_info():
	import time
	tm = time.time()
	env = get_environment()
	import qshot.sql.helpers as sqh
	import qshot.sql.session as sess
	shitbang = [('code', 'qshot'),
	            ('version', __detailed_version__),
	            #('error_log', ERROR_LOG),
	            ('hostname', _SESSION['hostname']),
	            ('username', _os.getenv('USERNAME', _os.getenv('USER'))),
	            ('started', str(_SESSION['started'])),
	            ('connection_id', sess.SESSION._CONNECTION_ID),
	            ('connection_opened', str(sess.SESSION._OPENED)),
	            ('eventlog_connection_id', sess.EVENTLOG_SESSION._CONNECTION_ID),
	            ('path', rootdir),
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
		result = sqh.execute(statement)
	except Exception as err:
		print 'Save db session error:',repr(err)
		print '   '+statement
		return
	print round(time.time()-tm, 3), result.lastrowid, statement

	#global _SESSION['id']
	_SESSION['id'] = result.lastrowid
	return result.lastrowid

def _update_session_info(column, value):
	try:
		import qshot.sql.helpers as sqh
		closed = ''
		if value in ('closed','restart'):
			closed = ", closed='%s'" % _datetime.datetime.now()
			statement = "UPDATE sessions set %s='%s'%s WHERE id=%i" \
				% (column, value, closed, _SESSION['id'])
		print statement
		sqh.execute(statement)
	except:
		pass


USER_SIGNATURES = {
	'even':   'eho',
	'alvaro': 'alv',
	'kevin':  'ks',
	'steven': 'sel',
	'heidi':  'hei',
	'marius.j': 'mj',
	'martin':  'mask'
}

class LoggedInUser(object):
	_USERNAME = _os.getenv('USERNAME', _os.getenv('USER'))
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


if __name__=='__main__':
	print get_environment()['text']
##	import qshot
##	print qshot.LoggedInUser.name
##	print qshot.LoggedInUser.user
##	qshot.LoggedInUser.set_user('hege')
##	print qshot.LoggedInUser.name
##	print qshot.LoggedInUser.user
####	print qshot.LoggedInUser.name
####	print qshot.LoggedInUser.user
