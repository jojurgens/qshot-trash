"""
#UPDATE Version set audio='' where audio is NULL;
UPDATE Version set step='' where step is NULL;
UPDATE Version set layer='' where layer is NULL;
UPDATE Version set status='' where status is NULL;

SELECT id,CODE,`shoot_week` FROM shot WHERE shoot_week IS NOT NULL AND projectname='solan2'
SELECT id,CODE,`shoot_week` FROM shot WHERE shoot_week = 666 AND projectname='solan2'

UPDATE shot SET shoot_week = NULL WHERE shoot_week = 666 AND projectname='solan2'

"""
HIDE_OFFLINE = True # 2.4 compatibility hack
import os as _os
import sys as _sys

import datetime as _datetime
STARTED = _datetime.datetime.now()

import socket as _socket
HOSTNAME = _socket.gethostname().lower()
USERNAME = _os.getenv('USERNAME', _os.getenv('USER'))

import uuid as _uuid
UUID = str(_uuid.uuid1())
SESSION_ID = None
ROLLBAR = False
ERROR_LOG = None # set by qshot/main.pyw

# Qvisten specific - are we in Oslo or at the stop motion studio
if _socket.gethostbyname(HOSTNAME).split('.')[1] == '2'\
   and HOSTNAME not in ('sm01','sm05','sm06','sm04','smunit11',
                                'stasjon76','stasjon68'):
	LOCATION = 'grini'
else:
	LOCATION = 'oslo'

# wifi
# 10.3.1
# 10.4.1
opd = _os.path.dirname
#from qshot.api import *

# ==============================================================================

def __QSHOT_VERSION(): pass

_version = opd(opd(__file__)) + '/version.txt'
try:
	_FILE = open(_version, 'r')
	_text = _FILE.read().split('\n')
	_FILE.close()
	__version__	 = _text[0]
	__detailed_version__  = _text[1]
	__version_number__  = _text[2].split(':')[-1]
	__doc_version__  = _text[2].split(':')[-1]
	__release_date__  = _text[3].split(':')[-1]
except:
	__version__ = '2.3.9'
	__detailed_version__  = '2.3.9'
	__doc_version__ = '2.3.9'
	__api_version__  = 23800
	__release_date__ = '?'
del(_version)

__packagename__ = 'Qshot'
__previous_version__ = '2.3'
__version_string__ = '%s' % __version__

# Used when saving qt settings. Only update this when the settings need to be cleared
__id__ = ('qshot', '2.5-b1')

# used to restore settings from previous version when switching to new one
__id_previous__ = ('qshot', __previous_version__)

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'

__qscripts_version__ = 'release'
_pth = __file__.lower()
if 'qshot-dev' in _pth:
	__qscripts_version__ = 'beta'

# ------------------------------------------------------------------------------
def __SCRIPT_PATHS(): pass

rootdir = opd(__file__).replace('\\','/')
shitdir = opd(rootdir)
testdir = shitdir + '/tests'
#rootdir_qshot_releases = opd(opd(rootdir))
#rootdir_qscripts = opd(opd(rootdir_qshot_releases))
ROOT = rootdir
ROOT_PACKAGE = shitdir
ROOT_EXTERNAL = shitdir + '/external'
PYTHON = 'C:/python26/python.exe'
QSHOT_SERVER = 'S:/pipeline/qscripts/qshot/qshot_2_3_4/'
_sys.path.insert(0, ROOT_EXTERNAL + '/sqlalchemy')

EXECUTABLE = 'python26-32'
for k in ('maya','hiero','nuke','rv'):
	if k in _sys.executable.lower():
		EXECUTABLE = k
del(opd,k)

# ==============================================================================
def __EXCEPTIONS(): pass

class ArgumentError(Exception):
	pass
class ResolveError(Exception):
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

def swallow(func):
	def wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as err:
			print 'CAUGHT ERROR: '+repr(err)
			return
		return res
	return wrapper


def attach_rollbar():
	global ROLLBAR
	ROLLBAR = True
	try:
		environment = get_environment()
		version = __detailed_version__
		#if 'qshot-dev' in __file__:
		#	version += ' dev'
		version = '2.5_beta_2'
		if 'c:/qvisten_pipeline/qshot/external' not in _sys.path:
			_sys.path.append('c:/qvisten_pipeline/qshot/external')
		import rollbar
		rollbar.init('2e9929006bcf4229b0267932c6917963', version)
	except:
		rollbar = None

	def shitfuck(exctype, value, traceback):
		print '-'*100
		print 'FAIL'#, repr(err)
		print exctype, value, traceback
		#for x in traceback:
		#	print x
		print '-'*100
		print rollbar.report_exc_info((exctype, value, traceback),
		                              extra_data=environment)
		print '-'*100

	if rollbar:
		class SwallowStdOut:
			def write(self, string):
				pass
			def close(self):
				pass
			def flush(self):
				pass

		_sys.stdout = SwallowStdOut()
		_sys.excepthook = shitfuck
	return rollbar


def catch_errors(func):
	def wrapper(*args, **kw):
		#return func(*args, **kw)
		if 'qshot-dev' in __file__:
			res = func(*args, **kw)
		else:
			try:
				res = func(*args, **kw)
			except Exception as err:
				print 'CAUGHT ERROR: '+repr(err)
				return
		return res
	return wrapper

def swallow(func):
##	if 'qshot-dev' in __file__:
##		res = func(*args, **kw)
	def wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as err:
			return
		return res
	return wrapper

# ------------------------------------------------------------------------------

def __CONSTANTS(): pass
KNUTSEN_FIX_SHOT = ['NEW SHOT','Anim','Comp', 'Slowdown', 'Speedup','Hold', 'Edit','Ignore']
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
from qshot.projectpaths.assetpath import assetdir

try:
	import platform
	version = map(int, (sys.version[0], sys.version[2], platform.architecture()[0][:2]))
	if version == (2,7,64):
		sys.path.insert(0, 'C:\qvisten_pipeline\programfiles\rv\qvisten')
	del(platform, version)
except:
	pass

# ------------------------------------------------------------------------------
def __SHORTCUT_FUNCTIONS(): pass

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
def find(*args, **kwargs):
	import qshot.api.find as api_find
	kwargs['return2'] = True
	return api_find.find(*args, **kwargs)

def scheme():
	import qshot.configg.gui as gnfgui
	return gnfgui.SCHEME


def __SESSION():pass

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


def get_environment(sys_path=True):
	import sys
	import qshot.qt
	from qshot.sql.session import SESSION, EVENTLOG_SESSION
	import MySQLdb
	import sqlalchemy
	import database_config

	syspath= sorted([p for p in sys.path if 'python26' not in p.lower()
	                  and p.lower() not in ('c:/','c:\\')])
	syspath = '\n'.join(syspath)

	syspath2= sorted([p for p in sys.path if 'python26' in p.lower()])
	syspath2 = '\n'.join(syspath2)

	version1 = __version__
	version2 = __detailed_version__
	if version2 and version2!=version1:
		version2 += '\n'

	#started = STARTED
	#tdelta = _datetime.datetime.now() - STARTED
	from qshot.lib.helpers import time_ago

	data = dict(qshot_version_string = version1,
	            qscripts_version      = __qscripts_version__,
	            released              = __release_date__,
	            started               = STARTED,
	            uptime                = (_datetime.datetime.now() - STARTED).seconds,
	            uptime_pretty         = time_ago(STARTED, suffix=''),
	            qshot_version_details = version2,
	            error_log             = ERROR_LOG,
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
	            session_id            = SESSION_ID,
	            mysql_host            = database_config.mysql_hostname,
	            connection_id         = SESSION._CONNECTION_ID,
	            eventlog_connection_id= EVENTLOG_SESSION._CONNECTION_ID,
	            hostname              = HOSTNAME,
	            rollbar               = ROLLBAR,
	            username              = USERNAME)

	#'Error Log: {error_log}\n'
	message = ('qshot {qshot_version_string} ({qscripts_version})\n'
	           '{qshot_version_details}\n'
	           'Released: {released}\n'
	           '\n'
	           'Rollbar: {rollbar}\n'
	           'Started: {started}\n'
	           'Uptime: {uptime_pretty} ({uptime} seconds)\n'
	           '\n'
	           'Database Server: {mysql_host}\n'
	           'Main Connection id: {connection_id}\n'
	           'EventLog Connection id: {eventlog_connection_id}\n'
	           'Qshot Session id: {session_id}\n'
	           'Host Name: {hostname}\n'
	           'User Name: {username}\n'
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

@catch_errors
def _save_session_info():
	import time
	tm = time.time()
	env = get_environment()
	import qshot.sql.helpers as sqh
	import qshot.sql.session as sess
	shitbang = [('code', 'qshot'),
	            ('version', __detailed_version__),
	            #('error_log', ERROR_LOG),
	            ('hostname', HOSTNAME),
	            ('username', _os.getenv('USERNAME', _os.getenv('USER'))),
	            ('started', str(STARTED)),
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

	global SESSION_ID
	SESSION_ID = result.lastrowid
	return result.lastrowid

def _update_session_info(column, value):
	try:
		import qshot.sql.helpers as sqh
		closed = ''
		if value in ('closed','restart'):
			closed = ", closed='%s'" % _datetime.datetime.now()
			statement = "UPDATE sessions set %s='%s'%s WHERE id=%i" \
				% (column, value, closed, SESSION_ID)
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


class Command(object):
	#command_run = QtCore.Signal(str, object)
	_extra_report_data = ['entity_info', 'takefolder']
	_report = False

	def __init__(self, parent=None, lazy=False):
		# todo 2015-09-02 - equivalent action in take_menu; merge it
		self.parent = parent
		if not lazy:
			#self.before()
			self.main()
			#self.after()
			#self.command_run.emit(self.__class__.__name__, self.__dict__)
			if self._report:
				self.report()


	def warning(self, message):
		from qshot.qt import QtGui
		if self.parent and message:
			QtGui.QMessageBox.warning(self.parent, 'Warning',
				                      message,
			                          QtGui.QMessageBox.Ok)

			"""
					if level=='info':
			QtGui.QMessageBox.information(self.parent, title or 'Qshot',
			                              message, QtGui.QMessageBox.Ok)
		elif 'warn' in level:
			QtGui.QMessageBox.warning(self.parent, title or 'Warning',
			                          message, QtGui.QMessageBox.Ok)

		else:
			box = QtGui.QMessageBox.create
			title = title or 'Error'
			QtGui.QMessageBox.warning(self.parent, title or 'Warning',
			                          message, QtGui.QMessageBox.Ok)"""

	def messageBox(self, level, message, title=''):
		from qshot.qt import QtGui
		if level=='info':
			box = QtGui.QMessageBox.information
			title = title or 'Qshot'
		elif 'warn' in level:
			box = QtGui.QMessageBox.warning
			title = title or 'Warning'
		else:
			box = QtGui.QMessageBox.critical
			title = title or 'Error'

		if self.parent and message:
			box(self.parent, title, message, QtGui.QMessageBox.Ok)


	def report(self, message='', level='info', **extra_data):
		import sys,pprint
		#if shitbang:
		#	message += '\n' + pprint.pformat(shitbang)
		message = message or self.__class__.__name__
		if self._extra_report_data:
			for k in self._extra_report_data:
				if hasattr(self, k):
					extra_data[k] = getattr(self, k)
		try:
			import rollbar
		except:
			sys.path.append('c:/qvisten_pipeline/qshot/external')
			import rollbar

		rollbar.report_message(message, level, None, extra_data)

	def raise_exception(self, err):
		raise type(err), err, _sys.exc_info()[2]

	def show_traceback(self, x):
		from qshot.qt import QtGui
		if isinstance(x, (OSError, WindowsError)):
			message = unicode(x)
		else:
			message = repr(x)

		from qshot.lib.error_handling import stacktrace
		stack = stacktrace(x)

		import qshot.programs.dragon.create_take_gui as crui
		crui.AngryBobby(self.parent, 'Fail fail fail',
				        message, more_text='\n'.join(stack))
		self.raise_exception(x)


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
