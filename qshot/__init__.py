# -*- coding: utf-8-*-
"""
                ░░    ░                                 ░░░░  ░
      ░         ░▒░   ▒            ▄▄▄▄▄▄▄             ▒░░░  ▒
      ▒          ░▒    ▒        ▄▓██▓█▓▒▓███▄▄         ▓░░░  ▓
     ░▓░   ▄     ▒▒▒   ▓       █▓█▒▓░▓▒█▒▓▓▓▓██▄      █▓░░   █
   ▄▄███▀▀        ▓▓   ▓      █▓█▓░▒░▒▓▓▒▒▒▓▒▓▓██ ▄   █▓░░  █▀
     ░▓░          █▓▒░  ▓ ▄▀ █▓▒▓▒░░▒░█▒▓▒▓█▒▓▒▓█▀    █▒░  ░█
      ▒           █▓▓░  █ ▀▄█▓░█▓▒▒▓▓█▀░█▀█▀▓▒█▒▓█   █▓▒░  █▀          ░
      ░           ▀█▓░  █   █▓▒█▒▒▓█▀     ▀ ▀█▓░▒█   █▓░░  █           ░
                   █▓▒░  █  █▓░█░▓█▀▓▀   ▀█▓  █▓░░█  █▒░  ░█           ▒
                   ▀█▓░  █ █▓░▓▓█▀░    ░      ▀██▄▒ █▓▒░  █▀          ░▓░
                    █▓▒   █▓▓▒█░▒░░   ░█       █▓▒█ █▓░  ░█      ▄ ▄▄█▓█▓█▄▄▄
                    █▓▓░  █▓▒▓█░░░     ▀░      ░█░▓██▒░  ░█           ░▓░
                    ▀█▓░░  █▓░█▓░░             ░█░▓██▒  ░█▀            ▒
                     █▓▒░  █▓░██▓░░  ▄    ▄   ░██░███░ ░░█             ░
                     █▓▓░░  █▓████░░  ███▀   ▄▀░▓░█▓░  ░█▀             ▄
                     ▀█▓▒░  █▓█████▄        ▄▀▒░░▒█▓  ░▒█
                      █▓▓░  █▓█████▀▀▀▄▄▄▄▄▀▀░▓░▓█░▒ ░▒█▀
                     █▀█▓░░  █▓▒░░░█▓▒▀▀▀ █▄░▒▓██░▒  ▒█▀  ▀
                 ▄ ▄▀ ▄█▓▒░   ▀▀▄▀▀▒░      ▀▀▓▀▀    ░▒█▄▄▀
                      █▓█▓░░      ▀▄      ▄▀       ░░▓█
                  ▄  █▓░▓▓▒░░                     ░░▒█░▓
                ▄█ ▄█▓░▓▒▓▓░░                    ░░█░▒░░▄          ░
                █▓█▓▒▓▓░░▒█▓░░        ░           ▄░░▓░▒▓█▄▄       ▒
           ░     █▓█▓░░▄█▓▓▒░░░ ░    ░░░    ░      ▀▀▄ ▀▀█      ▄▄▓▓▓▄ ▄
           ▒      ▀▀▓▄▓▓▓▒░░       ░░▒░▒░░            ▀▄  ▀        ▒▀
       ▄ ▄▓▓▓▄▄     ▄█▓▒░░          ▀▓▒▓█              ▀▄          ░
          ▀▒        █▓░░          ░  █▓█▓               █
           ░       █▓▒░           ░░  ██▒                █
                   █▓░░            ░░ █▓░                █
                   █▓▒   ░▄░       ░  ██▓         ░▄░    █
                    █▒░ ░▄█▓▒     ░░ █▓█▓▒       ▒▓█▄░  █
                    ▀▓▒  ░▒░      ░ ▄▓▓▓█▓░       ░▒░  ▄▀                  ░
                     ▀▓▒░      ░   ▄▓▓▒░▀█▓▒░         ▄▀                   ▒
              ░        ▀▓▓▒░░░  ▄▄▓▒░░░   ▀▓█▓▒░   ▄▄▀                ▄   ░▓░
              ▒           ▀██▓█▓▒▒▒░░        ▀▀▀▀█▀      ░              ▀▀███▄▄
              ▓░ ▄▄        ██▓▓▓▒▒░              █       ▒                ░▓░
           ▄▄▓█▀▀           █▓▓▒▒░              █▀       ▓░                ▒
              ▓             ██▓▒░░              █    ▄ ▄▓█░▄ ▄             ░
              ▒             ██▓▒░               █        ▓░
              ░              █▓░░           ░  █▀        ▒
                             █▓░               █         ░
                    ▄        █▓░            ░  █ /QST'13 ▄
                             █▓░░     ▄▄    ░░ █▄        ▄
"""

from __future__ import print_function
from _qshot_bootstrap import (__version__, __detailed_version__, __version_string__,
                              __doc_version__, __release_date__, __previous_version__,
                              DatabaseConfig)
database_config = DatabaseConfig()
del(DatabaseConfig)

# Used when saving qt settings. Only update this when the settings need to be cleared
__id__ = ['qshot', '3.0']
__id_previous__ = ['qshot', __previous_version__]


_ASSETLIB_IGNORE = ('assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
                    'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
                    'solan2', 'solan', 'hakkebakke', 'dmt', 'DELETE',
                    'hakkebakke_pilot', 'mayarigs', 'matrevolusjon',
                    'elias_filmkam','elias_island')
import time as _time
_tm = _time.time()

_QSHOT_3 = True
QGRID1 = False
QGRID2 = not QGRID1
QSHOT_3 = True
QLOAD_SHOTS = False
QGRID_ENTITY = True
RELX = '_'
#SIGCMD_FROM_VIEW = True # 2015-11-28
#COMMAND_HISTORY = []
_API_ORGANIZE = False

# Try to load api and stuff without having to import gui config. Causeing pain in Py3
_IMPORT_GUICONFIG = True
import os as _os
import sys as _sys

# ==============================================================================

def __QSHOT_VERSION(): pass

import qshot.startup as _startup
from qshot.startup import (LoggedInUser, get_environment,
                           USERNAME, HOSTNAME, EXECUTABLE, STANDALONE,
                           _SESSION, ROOT, ROOT_PACKAGE, ROOT_EXTERNAL,
                           DEV, BETA, ALPHA, LOCATION,
                           setup_ipython)
_PY2 = _sys.version_info[0] == 2

_startup.startup()
del(_startup)


# Some kind of issue with sys.paths being set in Maya. Enforce qshot root folder
if _sys.path[1] != ROOT_PACKAGE:
	_sys.path.insert(1, ROOT_PACKAGE)

# Set the default Qt version. This will be switched automatically to PySide
# inside Maya/Nuke when Qt is imported. To force using PySide with standalone
# Python, change this here
from _qshot_bootstrap import QT_VERSION, _QT5, _PYSIDE, MAYA
from qshot.core import connect_to_app, SCHEME, get_app_from_parent

def _get_app_from_parent(x):
	return get_app_from_parent(x)
_PYSIDE_CRASH = _QT5

##if _PYSIDE_CRASH:
##	# https://riverbankcomputing.com/pipermail/pyqt/2011-August/030378.html
##	import gc
##	gc.disable()

# ==============================================================================

# Enable beta features - deprecated, I think
BETA_26 = {
    'note_email':    False,
    'filestructure':  USERNAME in ('jo','joju','raymond','frode'),
    'sql_published': False, #USERNAME in ('jo','joju','raymond','frode'),
    'copy_paste':    'qshot-dev' in __file__,
    'copy_paste_hotkeys': False
}

if 'python' not in EXECUTABLE:
	__id__ = ['qshot-'+EXECUTABLE, '3.0']
	__id_previous__ = ['qshot-'+EXECUTABLE, __previous_version__]

__qscripts_version__ = 'release'
if 'qshot-dev' in __file__.lower():
	__qscripts_version__ = 'dev'


#-------------------------------------------------------------------------------
def __SCRIPT_PATHS(): pass

PYTHON  = 'C:/python27/python.exe'
PYTHONW = 'C:/python27/pythonw.exe'
if not _os.path.exists(PYTHON):
	PYTHON  = 'C:/python2'+'6/python.exe'
	PYTHONW = 'C:/python2'+'6/pythonw.exe'

# Refactoring Assetfile; Asset.files etc
# The table and properties will be renamed eventually
ASSETFILE = 'Assetfile'
GALLERY_FILES = 'files'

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
class UserError(QshotError):
	pass
class FUCK_THIS_SHIT(QshotError):
	pass
class DeprecationError(FUCK_THIS_SHIT):
	pass
class DebugError(FUCK_THIS_SHIT):
	pass

# The following also exist in qshot.api._base, and we should eventually
# always import them from there:
class FindOneError(QshotError):
	pass
class FilterError(QshotError):
	pass
class DatabaseError(QshotError):
	pass
class UniqueNameError(QshotError):
	pass
class QueryError(QshotError):
	pass
class SchemaError(QshotError):
	pass
class NothingFoundError(QshotError):
	pass
class QueryRefactorError(QshotError):
	pass


_DIE_ON_ALL  = USERNAME in ('jo','joju')
_DIE_ON_ALL2 = USERNAME in ('jo','joju')
def catch_errors(func):
	def catch_errors_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			print('CAUGHT ERROR: '+repr(e))
			if _DIE_ON_ALL:
				raise type(e), e, _sys.exc_info()[2]
			return
		return res
	return catch_errors_wrapper

_DIE_ON_ALL2 = False # 'qshot-dev' in __file__
def swallow(func):
	def swallow_wrapper(*args, **kw):
		if _DIE_ON_ALL2:
			return func(*args, **kw)
		try:
			res = func(*args, **kw)
		except Exception as err:
			return
		return res
	return swallow_wrapper

def fuckface(func):
	def goddamn_idiot(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as err:
			import qshot.lib.error_handling as liberr
			stakk = liberr.stacktrace(err)
			print('\n'.join(stakk))
			##liberr.send_mail(subject='Fuckface made a booboo',
			##                 message='\n'.join(stakk))
			return
		return res
	return goddamn_idiot

def get_rollbar():
	import qshot.core
	return qshot.core.ErrorLogger.rollbar

#-------------------------------------------------------------------------------

def __CONSTANTS(): pass

WARNINGS   = {'api': False}
EXCEPTIONS = {'api': False}
PRINTING   = {'disabled': True,
              'build_main_gui': False,
              'create_filmstrip': False,
              'create_thumbnails': False,
              'create_thumbnails_detailed': False}

KNUTSEN_FIX_SHOT = ['NEW SHOT','Anim','Comp', 'Slowdown', 'Speedup','Hold', 'Edit','Ignore']
NO_VALUE = -666.12345 # sometimes we want to use None, '' or 0; so test against this
NO_VALUE_WHY = NO_VALUE

class _NULL:
	def __nonzero__(self):
		return False
	def __repr__(self):
		return '<NULL>'
NULL = _NULL()

#zDEBUG = {}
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
"""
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
"""
#-------------------------------------------------------------------------------
def __SHORTCUT_FUNCTIONS(): pass

def playlist():
	import qshot.programs.maya.playlist
	qshot.programs.maya.playlist.qPlayList()

def playblast():
	import qshot.programs.maya.playblast_gui
	qshot.programs.maya.playblast_gui.PlayblastGui()


def qshot(*args, **kwargs):
	startup.startup()
	import qshot.gui.main
	return gui.main.main(*args, **kwargs)

def qload():
	import qshot.apps.published.manage as mng
	return mng.launch()

def wing():
	import qshot.lib.debug
	qshot.lib.debug.wing()

def refresh():
	from qshot.lib.refresh import refresh
	refresh()

def moviedrop(startfile=True):
	import os
	import qshot.apps.export_movie.gui as export_movie_gui
	if startfile:
		os.startfile(export_movie_gui.__file__)
	else:
		export_movie_gui.main()


##def log(level, text):
##	print '[qshot %i]' % level, text

def find(*args, **kwargs):
	import qshot.api
	return qshot.api.find(*args, **kwargs)

def find_one(*args, **kwargs):
	import qshot.api
	return qshot.api.find_one(*args, **kwargs)

def _color_scheme():
	import qshot.configg.gui as gnfgui
	return gnfgui.SCHEME


def __SESSION():pass

##def get_module(what, page_type, projectname, default):
##	return get_page_module(page_type, projectname, what,

def get_page_module(page_type, projectname, what, default=None, modules=None):
	import os
	if modules and what in modules:
		return modules[what]
	import imp
	page_type = page_type.lower()
	if page_type=='mytasks':
		page_type = 'task'

	# Look in qshot/projects/gui for an override module.
	# This is only on a page by page basis at this point; for example, we can
	# have a file named asset_entitytab in order to override the EntityTabs on
	# the asset page; but we can't override the EntityTabs for every page in the
	# current project
	project_override_dir = (ROOT + '/projects/%s/gui' % projectname)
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
	shitdir = ROOT + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (shitdir, page_type, what)
	module_name = shitdir.split('qshot')[-1]#.replace('/','-').replace('\\','-')
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in MODULES:
		module = MODULES[module_name]
	elif os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [shitdir]))
		MODULES[module_name] = module
	if not module:
		return default
	return module
_get_page_module = get_page_module


import qshot.loggers as _loggers
class Command(object):
	__log = _loggers.register_logger('qshot.Command')
	#command_run = QtCore.Signal(str, object)
	_lazy = True
	_extra_report_data = ['entity_info', 'takefolder']
	_report = False

	def __init__(self, parent, lazy=None, **kwargs):
		assert parent is not None
		# todo 2015-09-02 - equivalent action in take_menu; merge it
		self.__log.debug(u'%s %s' % (parent, kwargs))
		self.parent = parent
		self.args = kwargs
		if lazy is None:
			lazy = self._lazy
		if not lazy:
			#self.before()
			self.execute()
			#self.after()
			#self.command_run.emit(self.__class__.__name__, self.__dict__)
			if self._report:
				self.report()

	def execute(self, *args, **kwargs):
		self.__log.info('')
		self.main()
		if self._report:
			self.report()

	def before(self):
		pass

	def main(self):
		raise Exception('The main() method must be implemented on the subclass')

	def after(self):
		pass

	def warning(self, message):
		self.__log.warning('')
		if self.parent and message:
			from qshot.qt import QtGui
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
		self.__log.debug('%s %s' % (level, message))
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
		self.__log.debug('%s %s' % (level, message))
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
		self.__log.error(repr(err))
		raise type(err), err, _sys.exc_info()[2]


	def show_traceback(self, exception):
		from qshot.qt import QtGui
		message = u'%s: %s' % (exception.__class__.__name__,
	                          unicode(exception))

		from qshot.lib.error_handling import stacktrace
		stack = stacktrace(exception)

		import qshot.programs.dragon.create_take_gui as crui
		crui.AngryBobby(self.parent, 'Fail fail fail',
				        message, more_text='\n'.join(stack))
		self.raise_exception(exception)

	def registerGuiToMainWindow(self, what, gui):
		self.__log.debug('%s %s' % (what, gui))
		windowList = self.parent.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT
		windowList[what].append(gui)



class _Compatibility(object):
	def copy_data(self, entity):
		"""Extracts a copy of the __dict__ on an Entity instance, or just copies it
		if given entity is a dict already"""
		try:
			return entity.__dict__.copy()
		except:
			return entity.copy()

	def entity_dict(self, entity):
		if isinstance(entity, dict):
			return entity
		return entity.copy_data()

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


def PRINT(text, error_text='', flush=False, what='', dev=False):
	if dev and 'qshot-dev' not in __file__:
		return

	if PRINTING.get(what) is False:
		return
	if isinstance(error_text, bool):
		print('qshot.PRINT error_text is bool')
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
			print(text.__repr__())
		except:
			if error_text:
				print(error_text)
			else:
				fuckthis = []
				for x in text:
					fuckthis.append(str(x))
				try:
					print(''.join(fuckthis))
				except:
					print('unicode error')

	if flush:
		try:
			_sys.stdout.flush()
		except Exception as err:
			print('Print error: ' + repr(err))

def crashprint(category, text):
	# qload_thumbnail - c:\qvisten_pipeline\qshot-dev\qshot\apps\published\actions.py
	# tagcrash
	if category=='adfadfasdfasdf':
		print(text)


# CONSTANTS
class _Constants:
	# The following may seem pointless, but it's to make it easier to search through
	# 100 000 lines of code to find places where the framerate is set explicitely
	FPS_DEFAULT = 24
	FPS_24 = 24
	FPS_25 = 25
	FPS_30 = 30
constants = _Constants()




import datetime
try:
	# ujson is a lot faster than standard json. msgpack is even faster when it
	# comes to deserializing, but it's not completely reliable
	import ujson as json
except:
	import json

##def _extract_thumbnail(entity, sql=False, inject=True):
##	if isinstance(entity, basestring):
##		text = entity
##	# Todo: thumbnail placeholder data MUST be set by the reader
##	if entity['_thumbnail2'] in (None,{},'deferred','','None'):
##		if inject:
##			entity['thumbnail'] = 'deferred'
##			return {}
##	else:
##		data = json.loads(entity['_thumbnail2'])
##
##	# Moved from sql.base.extract_thumbnail
##	if sql:
##		if ',' in data.get('thumbnail_sizes', ''):
##			data['thumbnail_sizes'] = map(int, data['thumbnail_sizes'].split(','))
##
##		data['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
##		                         for k,v in data.items() if k.startswith('filmstrip_'))
##		data['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
##		                         for k,v in data.items() if k.startswith('thumbnail_'))
##	if inject:
##		entity['thumbnail'] = data
##	return data



def _extract_thumbnail(entity, sql=False):
	"""Old version from Qshot 2 - creating thumbnails broke"""
	if isinstance(entity, basestring):
		text = entity
	elif entity['_thumbnail'] in (None,{},'deferred',''):
		return {}
	else:
		data = None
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
			if text.startswith('{') and text.endswith('}'):
				data = eval(text)
			else:
				raise Exception('thumbnail')

	# Moved from sql.base.extract_thumbnail
	if sql:
		if ',' in data.get('thumbnail_sizes', ''):
			data['thumbnail_sizes'] = map(int, data['thumbnail_sizes'].split(','))

		data['filmstrip'] = dict((k.replace('filmstrip_',''), v) \
		                         for k,v in data.items() if k.startswith('filmstrip_'))
		data['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
		                         for k,v in data.items() if k.startswith('thumbnail_'))
	return data


if __name__=='__main__':
	import qshot
	things = []
	for k in sorted(dir(qshot)):
		if not k.startswith('__'):
			things.append('%s %s' % (str(type(getattr(qshot,k))).rjust(20), k))
	print('\n'.join(sorted(things)))