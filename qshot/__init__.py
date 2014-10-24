import os as _os
import sys as _sys

import socket as _socket
HOSTNAME = _socket.gethostname()

# Qvisten specific - are we in Oslo or at the stop motion studio
if _socket.gethostbyname(HOSTNAME).split('.')[1] == '2'\
   and HOSTNAME.lower() not in ('sm05','sm06'):
	LOCATION = 'grini'
else:
	LOCATION = 'oslo'

# wifi
# 10.3.1
# 10.4.1
opd = _os.path.dirname
from qshot.api import *

# ==============================================================================

def __QSHOT_VERSION(): pass

_version = opd(opd(__file__)) + '/version.txt'
try:
	_FILE = open(_version, 'r')
	_text = _FILE.read().split('\n')
	_FILE.close()
	__version__	 = _text[0]
	__detailed_version__	 = _text[1]
except:
	__version__ = '2.2.5x'
del(_version)

__packagename__ = 'qShot'
__previous_version__ = '2.3'
__version_string__ = '%s' % __version__
__doc_version__ = '2.3.2'
__api_version__ = 2.31

# Used when saving qt settings. Only update this when the settings need to be cleared
__id__ = ('qshot', '2.3.1b')

# used to restore settings from previous version when switching to new one
__id_previous__ = ('qshot', __previous_version__)

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'

__qscripts_version__ = 'release'
_pth = __file__.lower()
if 'jj' in __file__ \
   or ('c:' in _pth and 'qvisten_pipeline' not in _pth.lower())\
   or 'qshot-dev' in _pth:
	__qscripts_version__ = 'alpha'
elif 'beta' in _pth:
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
_sys.path.insert(1, ROOT_EXTERNAL + '/sqlalchemy')

del(opd)

# ------------------------------------------------------------------------------
def __EXCEPTIONS(): pass

# ------------------------------------------------------------------------------

class ArgumentError(Exception):
	pass
class UserError(Exception):
	pass
class ShotgunError(Exception):
	pass
class DatabaseError(BaseException):
	pass

# ------------------------------------------------------------------------------

def __GLOBALS(): pass

NO_VALUE = -666.12345
NO_VALUE_WHY = NO_VALUE

# STARTUP PATHS
##try:
##	import qconfig.environment as qenv
##except:
##	_sys.path.append(rootdir_qscripts)
##	_sys.path.append(rootdir_qscripts+'/packages')
##	try:
##		# temp git hack
##		import qconfig.environment as qenv
##	except:
##		if _os.path.exists(r'C:\Users\joju\OneDrive\pipeline\qscripts\qscripts_jj2\qscripts'):
##			_sys.path.append(r'C:\Users\joju\OneDrive\pipeline\qscripts\qscripts_jj2\qscripts')
##		else:
##			_sys.path.append(r'S:\pipeline\qscripts\qscripts_current\qscripts')
##		import qconfig.environment as qenv

def __IMPORTS_AND_FUNCTIONS(): pass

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

##if not any(['external/sqlalchemy' in x.replace('\\','/') for x in _sys.path]):
##	if os.name=='nt':
##		sys.path.insert(0, (ROOT_EXTERNAL+'/sqlalchemy').replace('/','\\'))
##	else:
##		sys.path.insert(0, (ROOT_EXTERNAL+'/sqlalchemy'))

# ------------------------------------------------------------------------------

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

MODULES = {}


# api functions
def find(*args, **kwargs):
	import qshot.api.find as api_find
	kwargs['return2'] = True
	return api_find.find(*args, **kwargs)


def _get_page_module(page_type, projectname, what):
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



def get_environment():
	import sys
	import qshot.qt
	import MySQLdb
	import sqlalchemy
	import database_config

##	try:
##		sys.path.insert(0, shitdir)
##		import launch
##		env = launch.get_versions(return_all=True)
##		import pprint
##		env = pprint.pformat(env)
##		sys.path.pop(0)
##	except Exception as err:
##		env = str(err)

	syspath = sorted([p for p in sys.path if 'python26' not in p.lower()])
	syspath = '\n'.join(syspath)

	version1 = __version__
	version2 = __detailed_version__
	if version2 and version2!=version1:
		version2 += '\n'

	message = ('qshot {qshot_version_string} ({qscripts_version})\n'
	           '{qshot_version_details}'
	           '\n%s {pysideqt_version} (Qt {qt_version})\n'
	           'Python {python_version}\n\n'
	           '{qshot_path}\n'
	           '{pyqt_path}\n'
	           '{mysqldb_path}\n'
	           '{sqlalchemy_path}\n\n'
	           'Database Server: {mysql_host}\n'
	           '\n\n{syspath}'
	           )\
	        .format(qshot_version_string = version1,
	                qscripts_version = __qscripts_version__,
	                qshot_version_details = version2,
	                pysideqt_version = qshot.qt.__version__[0],
	                qt_version = qshot.qt.__version__[1],
	                python_version = _sys.version,
	                qshot_path = _os.path.dirname(str(qshot).split("'")[3]),
	                pyqt_path = _os.path.dirname(str(qshot.qt.PyQt_or_PySide).split("'")[3]),
	                mysqldb_path = _os.path.dirname(str(MySQLdb).split("'")[3]),
	                sqlalchemy_path = _os.path.dirname(str(sqlalchemy).split("'")[3]),
	                #env = env,
	                syspath = syspath,
	                mysql_host = database_config.mysql_hostname)
	if qshot.qt.QtCore.PYSIDE:
		message = message % 'PySide'
	else:
		message = message % 'PyQt'


	return message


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

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	name = _ClassProperty(_get_username, None)
	user = _ClassProperty(_get_user, None)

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

def log(level, text):
	print '[qshot %i]' % level, text

if __name__=='__main__':
	print get_environment()
##	import qshot
##	print qshot.LoggedInUser.name
##	print qshot.LoggedInUser.user
##	qshot.LoggedInUser.set_user('hege')
##	print qshot.LoggedInUser.name
##	print qshot.LoggedInUser.user
####	print qshot.LoggedInUser.name
####	print qshot.LoggedInUser.user

