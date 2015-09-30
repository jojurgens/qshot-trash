"""
#UPDATE Version set audio='' where audio is NULL;
UPDATE Version set step='' where step is NULL;
UPDATE Version set layer='' where layer is NULL;
UPDATE Version set status='' where status is NULL;

SELECT id,CODE,`shoot_week` FROM shot WHERE shoot_week IS NOT NULL AND projectname='solan2'
SELECT id,CODE,`shoot_week` FROM shot WHERE shoot_week = 666 AND projectname='solan2'

UPDATE shot SET shoot_week = NULL WHERE shoot_week = 666 AND projectname='solan2'

"""
NEW_FILTERS = True
COMMAND_HISTORY = []
HIDE_OFFLINE = True # 3.0 compatibility hack
import os as _os
import sys as _sys

# ==============================================================================

def __QSHOT_VERSION(): pass

import qshot.startup as _startup
from qshot.startup import (USERNAME, HOSTNAME, EXECUTABLE, NO_SPLASHSCREEN, LoggedInUser, _SESSION,
                           get_environment, _set_session_data, _save_session_info, _update_session_info)

DEV = USERNAME in ('jo','joju') # just enable various debug shit, not features

if EXECUTABLE == 'maya':
	_startup.maya_startup()

_version = _os.path.dirname(_os.path.dirname(__file__)) + '/version.txt'
#try:
_FILE = open(_version, 'r')
_text = _FILE.read().split('\n')
_FILE.close()
__version__	 = _text[0]
__detailed_version__  = _text[1]
__version_number__  = _text[2].split(':')[-1]
__doc_version__  = _text[2].split(':')[-1]
__release_date__  = _text[3].split(':')[-1]
##except:
##	__version__ = '3.0'
##	__detailed_version__  = '3.0'
##	__doc_version__ = '3.0'
##	__api_version__  = 30001
##del(_version)

__packagename__ = 'Qshot'
__previous_version__ = '3.0'
__version_string__ = '%s' % __version__

# Used when saving qt settings. Only update this when the settings need to be cleared
__id__ = ['qshot', '3.0']

# used to restore settings from previous version when switching to new one
__id_previous__ = ['qshot', __previous_version__]

if 'python' not in EXECUTABLE:
	__id__ = ['qshot-'+EXECUTABLE, '3.0']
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


def catch_errors(func):
	def wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
##			if DEV:
##				# re-raise the original exception
##				raise type(e), e, _sys.exc_info()[2]
			print 'CAUGHT ERROR: '+repr(e)
			raise type(e), e, _sys.exc_info()[2]
			return
		return res
	return wrapper

ROLLBAR = False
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

def catch_errors2(func):
	def wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			print 'CAUGHT ERROR: '+repr(e)
			#raise type(e), e, _sys.exc_info()[2]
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

def config():
	import qshot.api.config as api_config
	return api_config.Config()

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
def userprefs(username=''): # nooooo
	global SETTINGS
	if not SETTINGS:
		import qshot.api.config as _api_config
		SETTINGS = _api_config.Config()
	return SETTINGS.get_userprefs(username)


def _pprintTooltip(widget, data, hello):
	import pprint
	try:
		widget.setToolTip('<pre>%s\n%s</pre>' % (pprint.pformat(data), hello))
	except Exception as err:
		widget.setToolTip('_set_pprintTooltip error: %s>' % repr(err))



def __SESSION():pass

##def get_module(what, page_type, projectname, default):
##	return get_page_module(page_type, projectname, what,

def get_page_module(page_type, projectname, what, default=None):
	import imp
	page_type = page_type.lower()
	if page_type=='mytasks':
		page_type = 'task'

	# Look in qshot/projects/gui for an override module.
	# This is only on a page by page basis at this point; for example, we can
	# have a file named asset_entitytab in order to override the EntityTabs on
	# the asset page; but we can't override the EntityTabs for every page in the
	# current project
	project_override_dir = (rootdir + '/projects/%s/gui' % projectname)
	module_name = '%s_%s' % (page_type, what)
	if Path(project_override_dir, module_name+'.py').exists():
		key = '%s-%s' % (projectname, module_name)
		if key in MODULES:
			return MODULES[key]
		module = imp.load_module(module_name,
		                         *imp.find_module(module_name, [project_override_dir]))
		MODULES['%s-%s' % (projectname, module_name)] = module
		return module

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
	if not module:
		return default
	return module
_get_page_module = get_page_module


if __name__=='__main__':
	get_page_module('Asset', 'entity_tabs', 'hakkebakke')

USER_SIGNATURES = {
	'even':   'eho',
	'alvaro': 'alv',
	'kevin':  'ks',
	'steven': 'sel',
	'heidi':  'hei',
	'marius.j': 'mj',
	'martin':  'mask'
}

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
	find('Asset', projectname='knutsen', code='amanda')
##	import qshot
##	print qshot.LoggedInUser.name
##	print qshot.LoggedInUser.user
##	qshot.LoggedInUser.set_user('hege')
##	print qshot.LoggedInUser.name
##	print qshot.LoggedInUser.user
####	print qshot.LoggedInUser.name
####	print qshot.LoggedInUser.user
