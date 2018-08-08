# -*- coding: utf-8-*-
import os as _os
import sys as _sys
USERNAME = _os.getenv('USERNAME', _os.getenv('USER')).lower()

# Silly old Bid Days hack for showing FAKE numbers to artists.
# Disabled, but we'll leave it around for a while, in case
# Sylvia or Arntzen want it back
_SYLVIAS_HACK = False
_REAL_BID = USERNAME == 'jo' or USERNAME.startswith('sylvia')
_I_HATE_THIS_SHIT = False
# -----------------------------------------------------------------------------


# dbconfig
_ASSETLIB_IGNORE = ('assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
                    'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
                    'solan2', 'solan', 'hakkebakke', 'dmt', 'DELETE',
                    'hakkebakke_pilot', 'mayarigs', 'matrevolusjon',
                    'elias_filmkam','elias_island')

QSHOT_3 = False

from _qshot_core import QT_VERSION, connect_to_app
import datetime as _datetime
STARTED = _datetime.datetime.now()

import socket as _socket
HOSTNAME = _socket.gethostname().lower()
JOJU = USERNAME == 'jo'

SESSION_ID = None
ROLLBAR = False

if len(_sys.argv) > 1 and _sys.argv[1] == 'log':
	LOG_TO_FILE = True
else:
	LOG_TO_FILE = _os.path.exists(r"C:\qvisten_pipeline\QSHOT_LOG_TO_FILE")
if LOG_TO_FILE:
	print 'Enable LOG_TO_FILE'

COMMAND_HISTORY = []

# Qvisten specific - are we in Oslo or at the stop motion studio
# wifi:
# 10.3.1
# 10.4.1
if _socket.gethostbyname(HOSTNAME).split('.')[1] == '2':
	LOCATION = 'grini'
elif _socket.gethostbyname(HOSTNAME).split('.')[1] == '10':
	LOCATION = 'animando'
else:
	LOCATION = 'oslo'

opd = _os.path.dirname

# ==============================================================================

# enable beta features
BETA_26 = {
    'note_email':    False,
    'projectfiles':  False, #USERNAME in ('jo','joju','raymond','frode'),
    'sql_published': False, #USERNAME in ('jo','joju','raymond','frode'),
    'copy_paste':    USERNAME in ('Xjo','joju'),
    'copy_paste_hotkeys': USERNAME in ('Xjo','joju'),
}

# ==============================================================================

def __QSHOT_VERSION(): pass

def _get_version_info():
	import _qshot_core
	opd = _os.path.dirname
	#try:
	_FILE = open(_qshot_core._version_txt, 'r')
	_text = _FILE.read().split('\n')
	_FILE.close()

	__detailed_version__  = _text[1]
	__version__	 = _text[0]#.split('-')[0]
	try:
		while not __version__[-1].isdigit():
			__version__ = __version__[:-1]
	except:
		pass
	__version_number__  = _text[2].split(':')[-1]
	__doc_version__  = _text[2].split(':')[-1]
	__release_date__  = _text[3].split(':')[-1]
##	except:
##		__version__ = '2.6.9'
##		__detailed_version__  = '2.6.9'
##		__doc_version__ = '2.6.9'
##		#__api_version__  = 23800
##		__release_date__ = '?'
	return (__version__, __detailed_version__, __version_number__,
	        __doc_version__, __release_date__)
(__version__, __detailed_version__, __version_number__,
 __doc_version__, __release_date__) = _get_version_info()

__packagename__ = 'Qshot'
__previous_version__ = '2.3'
__version_string__ = '%s' % __version__

# Used when saving qt settings. Only update this when the settings need to be cleared
__id__ = ('qshot', '2.7b')

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'

__qscripts_version__ = 'release'
_pth = __file__.lower()
if 'qshot-dev' in _pth:
	__qscripts_version__ = 'beta'


# ------------------------------------------------------------------------------
def __SCRIPT_PATHS(): pass

rootdir = opd(__file__).replace('\\','/')
ROOT_PACKAGE = opd(rootdir)
testdir = ROOT_PACKAGE + '/tests'
ROOT = rootdir
ROOT_EXTERNAL = ROOT_PACKAGE + '/external'

_QVISTEN_PYTHON = r'C:\qvisten_pipeline\python'
if _QVISTEN_PYTHON not in _sys.path:
	_sys.path.append(_QVISTEN_PYTHON)
if ROOT_EXTERNAL not in _sys.path:
	_sys.path.append(ROOT_EXTERNAL)

PYTHON = 'C:/python27/python.exe'
PYTHONW = 'C:/python27/pythonw.exe'

QSHOT_SERVER = 'S:/pipeline/qscripts/qshot/qshot_2_3_4/'
_sys.path.insert(0, ROOT_EXTERNAL + '/sqlalchemy')

EXECUTABLE = 'python2'+'6-32'
if '2.7' in _sys.version:
	if '64-bit' in _sys.version or '64 bit' in _sys.version:
		EXECUTABLE = 'python27-64'
	else:
		EXECUTABLE = 'python27-32'

for k in ('maya','hiero','nuke','rv'):
	if k in _sys.executable.lower():
		EXECUTABLE = k
del(opd,k)

# refactor galore
GALLERY = 'files'
ASSETFILE = 'Assetfile'
# ==============================================================================
def __COLORS(): pass

# colors
_BASE = 55     # list background, tab stripe, button borders
_WINDOW = 65   # general background color
_TEXT = 220
_BUTTON = 80

if EXECUTABLE=='rv':
	_BASE = 45
	_WINDOW = 50

# used by grid, not by gui
COLORS = {
    '_base':      _BASE,
    '_window':    _WINDOW,
    '_text':      _TEXT,
    '_button':    _TEXT,
    'base_rgb':   (_BASE,_BASE,_BASE),
    'window_rgb': (_WINDOW,_WINDOW,_WINDOW),
    'button_rgb': (_BUTTON,_BUTTON,_BUTTON), # button, scrollbar, header
    'text_rgb':   (_TEXT,_TEXT,_TEXT),
    'rowDarkNot_rgb':  (65,65,65),
    'rowLightNot_rgb': (57,57,57),
}


# ==============================================================================
def __EXCEPTIONS(): pass
class QshotError(Exception):
	pass
class ArgumentError(QshotError):
	pass
class ResolveError(QshotError):
	pass
class FilterError(QshotError):
	pass
class DatabaseError(QshotError):
	pass
class UniqueNameError(QshotError):
	pass
class UserError(QshotError):
	pass
class ShotgunError(QshotError):
	pass
class QueryError(QshotError):
	pass
class FindOneError(QshotError):
	pass
class FUCK_THIS_SHIT(QshotError):
	pass
class DebugError(FUCK_THIS_SHIT):
	pass
class SchemaError(QshotError):
	pass

from qshot.lib.error_reporting import report_exception, report_message
def swallow(func):
	def wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as err:
			print 'CAUGHT ERROR: '+repr(err)
			return
		return res
	return wrapper

_DIE_ON_ALL  = 'qshot-dev' in __file__ or 'qshot-2' in __file__ or USERNAME in ('jo','joju')
_DIE_ON_ALL2 = 'qshot-dev' in __file__ or 'qshot-2' in __file__ or USERNAME in ('jo','joju')
def catch_errors(func):
	def wrapper(*args, **kw):
		if _DIE_ON_ALL:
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
	def wrapper(*args, **kw):
		if _DIE_ON_ALL2:
			res = func(*args, **kw)
		try:
			res = func(*args, **kw)
		except Exception as err:
			return
		return res
	return wrapper


def fuckface(func):
	def goddamn_idiot(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as err:
			import qshot.lib.error_handling as liberr
			stakk = liberr.stacktrace(err)
			print '\n'.join(stakk)
			##liberr.send_mail(subject='Fuckface made a booboo',
			##                 message='\n'.join(stakk))
			return
		return res
	return goddamn_idiot

# ------------------------------------------------------------------------------

def __CONSTANTS(): pass

KNUTSEN_FIX_SHOT = ['NEW SHOT','Anim','Comp', 'Slowdown', 'Speedup','Hold', 'Edit','Ignore']
NO_VALUE = -666.12345 # sometimes we want to use None, '' or 0; so test against this
NO_VALUE_WHY = NO_VALUE
class NULL:
	def __repr__(self):
		return '<NULL>'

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
	version = map(int, (_sys.version[0], _sys.version[2], platform.architecture()[0][:2]))
	if version == [2,7,64]:
		_sys.path.insert(0, r'C:\qvisten_pipeline\python\py27-x64')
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

def wing():
	import qshot.lib.debug
	qshot.lib.debug.wing()

def moviedrop(startfile=True):
	import qshot.apps.export_movie.gui as export_movie_gui
	if startfile:
		_os.startfile(export_movie_gui.__file__)
	else:
		export_movie_gui.main()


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
	# C:\Python27\Lib\site-packages\numpy\_import_tools.py
	import imp
	page_type = page_type.lower()
	if page_type=='mytasks':
		page_type = 'task'

	module = None
	ROOT_PACKAGE = rootdir + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (ROOT_PACKAGE, page_type, what)

	# Eh.. tried changing repr to . separator instead of /
	##module_name = ROOT_PACKAGE.split('qshot')[-1].replace('/','.').replace('\\','.')
	##module_name = 'qshot%s.%s_%s' % (module_name, page_type, what)

	module_name = ROOT_PACKAGE.split('qshot')[-1]#.replace('/','-').replace('\\','-')
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in MODULES:
		module = MODULES[module_name]
	elif _os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [ROOT_PACKAGE]))
		MODULES[module_name] = module
	return module
_get_page_module = get_page_module


def get_environment(sys_path=True):
	# C:\Python27\Lib\site-packages\pandas\util\_print_versions.py
	import sys
	import qshot.qt
	from qshot.sql.session import SESSION, EVENTLOG_SESSION
	import MySQLdb
	import sqlalchemy
	import database_config
	from qshot.lib.helpers import time_ago
	import _qshot_core

	syspath= sorted([p for p in sys.path if 'python2' not in p.lower()
	                 and p.lower() not in ('c:/','c:\\')])
	syspath = '\n'.join(syspath)

	syspath2= sorted([p for p in sys.path if 'python2' in p.lower()])
	syspath2 = '\n'.join(syspath2)

	version1 = __version__
	version2 = __detailed_version__
	if version2 and version2!=version1:
		version2 += '\n'

	data = dict(qshot_version_string = version1,
	            qscripts_version      = __qscripts_version__,
	            #released              = __release_date__,
	            started               = STARTED,
	            uptime                = (_datetime.datetime.now() - STARTED).seconds,
	            uptime_pretty         = time_ago(STARTED, suffix=''),
	            qshot_version_details = version2.strip(),
	            #error_log             = ERROR_LOG,
	            sqlalchemy_version    = sqlalchemy.__version__,
	            pysideqt_version      = qshot.qt.__version__[0],
	            qt_version            = qshot.qt.__version__[1],
	            python_version        = _sys.version,
	            qshot_path            = _os.path.dirname(str(qshot).split("'")[3]),
	            pyqt_path             = qshot.qt.__file_original__,
	            mysqldb_path          = _os.path.dirname(str(MySQLdb).split("'")[3]),
	            sqlalchemy_path       = _os.path.dirname(str(sqlalchemy).split("'")[3]),
	            #env = env,
	            syspath               = syspath,
	            syspath2              = syspath2,
	            #session_id            = SESSION_ID,
	            mysql_host            = database_config.mysql_hostname,
	            #connection_id         = SESSION._CONNECTION_ID,
	            #eventlog_connection_id= EVENTLOG_SESSION._CONNECTION_ID,
	            hostname              = HOSTNAME,
	            rollbar               = _qshot_core.ErrorLogger._rollbar is not None,
	            username              = USERNAME,
	            user                  = LoggedInUser.user.name)

	message = ('qshot {qshot_version_string} ({qscripts_version})\n'
	           '{qshot_version_details}\n'
	           '\n'
	           'Host Name: {hostname}\n'
	           'User Name: {username}\n'
	           'Logged in User: {user}\n'
	           'Rollbar: {rollbar}\n'
	           'Started: {started}\n'
	           'Uptime: {uptime_pretty} ({uptime} seconds)\n'
	           '\n'
	           'Database Server: {mysql_host}\n'
	           '\n'
	           '\n%s {pysideqt_version} (Qt {qt_version})\n'
	           'SqlAlchemy {sqlalchemy_version}\n'
	           'Python {python_version}\n'
	           '\nPATHS:\n'
	           '{qshot_path}\n'
	           '{pyqt_path}\n'
	           '{mysqldb_path}\n'
	           '{sqlalchemy_path}\n\n'
	           'SYS.PATH\n'
	           '{syspath2}\n\n'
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
	            ('anaconda', 'Continuum' in env['python_version']),
	            ('result', '')]
	cols, values = [],[]
	for col, value in shitbang:
		cols.append(col)
		if isinstance(value, basestring):
			values.append("'%s'" % value)
		else:
			values.append(str(value))
	statement = ('INSERT INTO sessions (%s) VALUES (%s)'
	             % (','.join(cols), ','.join(values)))
	try:
		result = sqh.execute(statement)
	except Exception as err:
		print 'Save db session error:',repr(err)
		print '   '+statement
		return
##	print round(time.time()-tm, 3), result.lastrowid, statement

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
	if HOSTNAME == 'production6':
		_USERNAME = 'olve'
	elif HOSTNAME=='adnoctum':
		_USERNAME = 'eva'
	else:
		_USERNAME = _os.getenv('USERNAME', _os.getenv('USER')).lower()

	if _USERNAME=='joju':
		_USERNAME = 'jo'

	if _USERNAME=='williamashurst':
		_USERNAME = 'will'

	if _USERNAME=='alexander.edvard':
		_USERNAME = 'edvard'

	elif _USERNAME.lower()=='qvisteninstall':
		_USERNAME = 'kristin'

	elif HOSTNAME.lower()=='adnoctum':
		_USERNAME = 'eva'

	if '.' in _USERNAME:
		_USERNAME = _USERNAME.split('.')[0]

	if ' ' in _USERNAME:
		_USERNAME = _USERNAME.split(' ')[0]

	_USER = None

	def _get_username(cls):
		# This is insanely stupid, we've split the username so that
		# firstname.lastname is shown as firstname only, but that goes straight
		# down the drain the moment we have more than one user with the same
		# firstname. Cannot fix that right here, as it will mess up wherever
		# `username` is set in db, so only fix for those people we know about where
		# this is an issue
		"""
users = User.find(User.shortname.like('%.%'), User.login!=None, User.login!='')

for usr in users:
	print usr.shortname, usr.login

Christian m. Christian.Enger
David.b David.Beer
Henrik.Dyrkorn Henrik.Dyrkorn
Jonas.r jonas.ny
Kristian.w Kristian.Wangen
Kristian.k Kristian.Karijord
Marius.j Marius.Jacobsen
M@rius.s marius
Morten.l morten.lund.hansen
Morten.S morten.s
Ola.Haldor Ola.Haldor
Stig.s Stig.Saxegaard
Svein.Otto Svein.Otto.Vesteng
		"""
##		if cls._USERNAME in ('kristian','david','espen'):
##			#return cls.user.shortname
##		else:
##			return cls._USERNAME
		# Damnit, completely broke Qshot here for a few people
		loginname = USERNAME
		if USERNAME == 'kristian':#,'david','espen'):
			return "Kristian.k"
		if cls._USERNAME == 'david':#,'david','espen'):
			return "David.b"
		return cls._USERNAME

	_get_username=classmethod(_get_username)

	def _get_user(cls):
		if not cls._USER or cls._USER.shortname!=cls._USERNAME:
			from qshot.sql.model import User
			from qshot.sql.model import User
			_os_user = _os.getenv('USERNAME', _os.getenv('USER'))
			users = User.find(User.login==_os_user)
			if not users:
				users = User.find(User.shortname==cls._USERNAME)
			if not users:
				# @340948
				# Eh.... something happened that made Qshot fail on startup if
				# NO user can be found. Just fixing this for now with an
				# <Unknown User> record
				users = User.find(User.shortname=='Unknown User')
			##if len(users)==1:
			cls._USER = sdict(users[0].extract())
			##else:
			##	cls._USER = None
			##	raise Exception("No user named '%s' exists" % cls._USERNAME)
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
		elif isinstance(user, dict):
			if user.get('shortname'):
				cls._USERNAME = user['shortname']
				cls._USER = None
			else:
				cls._USERNAME = 'Unknown User'
				cls._USER = None
		else:
			from qshot.sql.model import User
			if isinstance(user, User):
				cls._USERNAME = user.shortname
				cls._USER = User
			else:
				raise TypeError('user must be string, dict or dadatabase record')


class Command(object):
	_extra_report_data = ['entity_info', 'takefolder']
	_report = False

	def __init__(self, parent=None, lazy=False, **kwargs):
		# todo 2015-09-02 - equivalent action in take_menu; merge it
		self.parent = parent
		self.args = kwargs
		if not lazy:
##			self.before()
			self.main()
##			self.after()
##			self.command_run.emit(self.__class__.__name__, self.__dict__)
			if self._report:
				self.report()

	def main(self, *args, **kwargs):
		raise Exception('The main() method must be implemented on the subclass')

	def warning(self, message):
		from qshot.qt import QtGui
		if self.parent and message:
			QtGui.QMessageBox.warning(self.parent, 'Warning',
			                          message, QtGui.QMessageBox.Ok)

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
		message = message or self.__class__.__name__
		if self._extra_report_data:
			for k in self._extra_report_data:
				if hasattr(self, k):
					extra_data[k] = getattr(self, k)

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

	def registerGuiToMainWindow(self, what, gui):
		windowList = self.parent.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT
		windowList[what].append(gui)

def copy_data(entity):
	"""Extracts a copy of the __dict__ on an Entity instance, or just copies it
	if given entity is a dict already"""
	try:
		return entity.__dict__.copy()
	except:
		return entity.copy()

def _entity_dict(entity):
	if isinstance(entity, dict):
		return entity
	return entity.copy_data()

class _Compatibility(object):
	@classmethod
	def copy_data(cls, entity):
		return copy_data(entity)

	@classmethod
	def entity_dict(cls, entity):
		return _entity_dict(entity)
compatibility = _Compatibility()


def storage(what=''):
	what = what or ''
	if 'elias' in what or LOCATION == 'animando':
		storage = 'S:/pipeline/qshot_storage2/animando'
	elif 'kongsberg_protector' in what:
		storage = 'P:/kongsberg_protector/.config'
	elif 'kongsberg' in what:
		storage = 'R:/kongsberg/qshot_storage'
	else:
		storage = 'S:/pipeline/qshot_storage2'

	if what in ('placeholders', 'project_banners', 'filetypes'):
		return Path(storage + '/misc/' + what)
	return Path(storage)


#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
# APP/ENGINE/BUNDLE
MEGA = True

def _get_app_from_parent(widget):
	if not MEGA:
		return False
	upstairs = widget
	i = 0
	while 1:
		if hasattr(upstairs, 'APP'):
			APP = upstairs.APP
			if not APP:
				raise RuntimeError('APP')
			return APP
		if  upstairs is None:
			return None
		upstairs = upstairs.parent()
		i += 1
		if i==100:
			raise RuntimeError('APP')


def connect_app2018(widget, app=None, signals=None):
	if not app:
		import qshot
		app = qshot._get_app_from_parent(widget)
	app._connected_widgets.append(widget)

	if signals:
		# @093 Signals to App experiment
		import qshot._compat.app_compat as compat
		compat.App_connect_signals(app, signals)
	return app
#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-



def PRINT(text, error_text='', flush=False):
	if isinstance(error_text, bool):
		print TypeError('qshot.PRINT error_text is bool')
		flush = error_text
		error_text = ''
	if 'pythonw' in _sys.executable:
		# We may get `IOError: [Errno 9] Bad file descriptor` when running with
		# pythonw - particularly if we call sys.stdout.flush(). At least this seems
		# to happen every now and then when starting a pyw file with os.startfile
		return
	try:
		print(text)
	except UnicodeEncodeError:
		# TODO: do something better here
		try:
			print text.__repr__()
		except:
			if error_text:
				print error_text
			else:
				print 'unicode print error'

	if flush:
		try:
			_sys.stdout.flush()
		except Exception as err:
			print('Print error: ' + repr(err))


# CONSTANTS
class _Constants:
	from  qshot.lib.qpath.qpath import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE

	# The following may seem pointless, but it's to make it easier to search through
	# 100 000 lines of code to find places where the framerate is set explicitely
	FPS_DEFAULT = 24
	FPS_24 = 24
	FPS_25 = 25
	FPS_30 = 30

	STEP_SEPARATOR = '_'

	mediaviewer_enableStuff = True
	mediaviewer_separate_window = 'separate_window'
	mediaviewer_reuse_window = 'reuse_window'

	# maybe we SHOULD use upper case. Easier to spot the constants that way, and
	# it's of course standard. BUT - I know what I'll do. I'll mix both, to have
	# absolutely NO consistency until I've decided
	MEDIAVIEWER_STATUSCHANGED = 'status_changed'
	MEDIAVIEWER_INJECT_VALUE = 'inject_value'
	GALLERY_SET_TASK_STATUS = 'set_task_value'

	qube_open_destdir   = 'qube_open_destdir'
	qube_open_sourcedir = 'qube_open_sourcedir'
	qube_play           = 'qube_play'
	qube_assprobe       = 'qube_assprobe'
	qube_assprobe_copy  = 'qube_assprobe_copy'
	qube_block_purge    = 'qube_block_purge'
	qube_block_finish   = 'qube_block_finish'
	qube_unblock        = 'qube_unblock'
	qube_kill           = 'qube_kill'
	qube_override_status= 'qube_override_status'

constants = _Constants()
C = constants

import datetime
try:
	# ujson is a lot faster than standard json. msgpack is even faster when it
	# comes to deserializing, but it's not completely reliable
	import ujson as json
except:
	import json

def _extract_thumbnail(entity, sql=False):
	if isinstance(entity, basestring):
		text = entity
	elif entity.get('_thumbnail') in (None,{},'deferred',''):
		return {}
	else:
		data = {}
##		if isinstance(entity, dict):
##			if entity.get('_thumbnail2'):
##				data = json.loads(entity['_thumbnail2'])
##		elif getattr(entity, '_thumbnail2'):
##			data = json.loads(entity._thumbnail2)
##
##		if not data and entity['entity_type'] in ('Assetfile','Version'):
##			# go for it!
##			return {}

		if not data:
			text = entity['_thumbnail']
			if text in ('',None,'None'):
				return {}
			elif text.startswith('{') and text.endswith('}'):
				data = eval(text)
			else:
				import warnings
				warnings.warn('thumbnail')

	# Moved from sql.base.extract_thumbnail
	if sql:
		if ',' in data.get('thumbnail_sizes', ''):
			data['thumbnail_sizes'] = map(int, data['thumbnail_sizes'].split(','))

		data['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
		                         for k,v in data.items() if k.startswith('filmstrip_'))
		data['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
		                         for k,v in data.items() if k.startswith('thumbnail_'))
	return data

#if not text.startswith('{2}') or not text.endswith('%'):
#	try:
#		import rollbar
#	except:
#		_sys.path.append('c:/qvisten_pipeline/qshot/external')
#		import rollbar
#	rollbar.report_message('THUMNBNAIL FUCK!', 'error', None, {'thumbnail':text})

if __name__=='__main__':
	LoggedInUser.name