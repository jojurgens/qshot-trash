from __future__ import print_function
from __future__ import absolute_import
import os as _os
import sys as _sys
import qsix as _qsix

try:
	# just try to import something from deploy packages dir to see if sys.path is set correctly
	import qtray as _qtray
except ImportError:
	import _qshot_bootstrap
	_qshot_bootstrap.set_sys_path()

from _qshot_bootstrap import (__version__, __doc_version__,
                              __detailed_version__, __deploy__, deploy_config,
                              USERNAME, HOSTNAME, EXECUTABLE, DEV, DEV2022, DEBUGMODE,
                              __id__,  __id2__,
                              ROOT, PACKAGE_ROOT, VENDOR_DIR,
                              LOCATION as _LOCATION, GUI_STYLE as _GUI_STYLE,
                              KARDEMOMME_FIXES as _KARDEMOMME_FIXES,
                              CACHE_THUMBNAILS as _CACHE_THUMBNAILS)

##def MAGIC_SYS_PATH_HACK():
##	# Some ugly sys.path hacking - which we're generally trying to avoid -
##	# but we really do need it here
##	#opd = os.path.dirname
##	#rootdir = opd(opd(__file__))
##
##	#sys.path.insert(1, rootdir) # sys.path hack allowed
##	import _qshot_bootstrap
##	_qshot_bootstrap.set_sys_path()
##
##	# This code gets hit multiple times, so we end up with multiple entries
##	# for rootdir in sys.path nless we clean things up
##	syspath2 = []
##	for p in _sys.path:
##		if p not in syspath2:
##			syspath2.append(p)
##	_sys.path = syspath2
##
##MAGIC_SYS_PATH_HACK()


from .sql.database import DatabaseConfig
database_config = DatabaseConfig()

from .lib.qpath import Path, PathStr, Path1, Path2
from . import startup as _startup
from .startup import LoggedInUser, get_environment
from .core.support import (wing, refresh, report_message, report_exception,
						   STORAGE, storage, PRINT, _entity_hash, _NO_VALUE, NULL)

_startup.startup()
del(_startup, DatabaseConfig)

# ==============================================================================

import time as _time
_tm = _time.time()

_QGRID = 2 #if 'dev' in __file__ else 2
REVIEW = False
_SLATES = True
_QGRID_ENTITY = True
_NOCOMMIT = False
_BREAKPOINT = True
RELX = '_' # backwards compatibility stupidity
_RELX = '_' # backwards compatibility stupidity
QCLOCK_HACK = True
_FILTER_ARG_REACTOR = False
_PLAYLIST  = True # 'dev' in __file__
_QUICKPLAY = True # 'dev' in __file__

# Some tables have a column named 'entity_type', which tells us what
# entity type a Versioon is linked to, for example. That's silly, since
# entity_type is suppsoed to tell us what type the given entuty is. So we
# will replace all of these coolumns with one nameds link_type., bbut tat
# will take a while
_LINKTYPE = 'entity_type'


KARDEMOMMEBY = 'kardemommeby' # last couple of hacks
GRINIMOVIES = ('solan', 'solan2', 'solan3', 'hakkebakke')

from .lib import helpers as helpers
from qshot.lib.dicts import sdict, odict

from . import core
from .config import debug2 as debug
from .core import exceptions as exc
from .core.exceptions import ArgumentError
from .core import (connect_to_app2, connect_app2018, RAISE_HELL, deprecation_warning,
				   catch_errors, swallow)

#-------------------------------------------------------------------------------
def __SCRIPT_PATHS(): pass
_PYTHON  = 'C:/python27/python.exe'  if _os.name=='nt' else 'python'
_PYTHONW = 'C:/python27/pythonw.exe' if _os.name=='nt' else 'python'

# =============================================================================

def __SHORTCUT_FUNCTIONS(): pass

def assetdir(project, asset, step=''):
	import qshot.projectpaths.assetpath_old as assetpath_old
	return assetpath_old.assetdir(project, asset, step)

def playlist():
	print('import qshot; qshot.playlist()')
	import qshot.programs.maya.playlist
	qshot.programs.maya.playlist.qPlayList()

def playblast():
	print('import qshot; qshot.playblast()')
	import qshot.programs.maya.playblast_gui
	qshot.programs.maya.playblast_gui.PlayblastGui()

def qshot(*args, **kwargs):
	# This is kind'a broken, though works inside Maya
	import qshot.gui.manage as manage
	app, window = manage.launch()
	return app, window

def qload():
	print('import qshot; qshot.qload()')
	import qload.manage as mng
	return mng.launch()

def snapshot(sourcefile='', gui=True, **kwargs):
	kwargstring = (', **%s'%kwargs) if kwargs else ''
	PRINT(("import qshot; qshot.snapshot(sourcefile='%s', gui=%s%s)"
	       % (sourcefile.replace('\\','/'), gui, kwargstring)),
	      "import qshot;qshot.snapshot()")
	import qsnap.snapshot as snap
	reload(snap)
	snap.refresh()
	import _qshot_bootstrap as bs
	if bs._IS_MAYA:
		import pymel.all as p
		sourcefile = p.sceneName()
		if not sourcefile:
			return
		snap.main(sourcefile, dialog=gui, **kwargs)
	else:
		snap.main(sourcefile, dialog=gui, **kwargs)

def moviedrop(startfile=True):
	import os
	import qshot.apps.export_movie.gui as export_movie_gui
	if startfile:
		os.startfile(export_movie_gui.__file__)
	else:
		export_movie_gui.main()

from . import loggers
class Command(object):
	__log = loggers.getLogger('qshot.Command')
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

		# I have NO idea what was the thought behind this:
		if lazy is None:
			lazy = self._lazy
		##if lazy is True:
		##	RAISE_HELL('refactoring lazy') wat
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

		qshot.report_message(message, level, None, extra_data)

	def raise_exception(self, err):
		self.__log.error(repr(err))
		raise type(err), err, _sys.exc_info()[2]

	def show_traceback(self, exception):
		from qshot.qt import QtGui
		message = u'%s: %s' % (exception.__class__.__name__,
	                          unicode(exception))

		from qshot.lib.qdebug import format_traceback
		stack = format_traceback(exception)

		import qshot.sm.qtake.window as crui
		from qshot.lib.qdebug.widgets import TracebackDialog
		TracebackDialog(self.parent, 'Fail fail fail',
						message, more_text='\n'.join(stack))
		self.raise_exception(exception)

	def registerGuiToMainWindow(self, what, gui):
		self.__log.debug('%s %s' % (what, gui))
		windowList = self.parent._dialogs
		windowList[what].append(gui)

from . import constants
from . import constants as C

if __name__=='__main__':
	#import qshot
	#things = []
	#for k in sorted(dir(qshot)):
	#	if not k.startswith('__'):
	#		things.append('%s %s' % (str(type(getattr(qshot,k))).rjust(20), k))
	#print('\n'.join(sorted(things)))
	import qshot
	things = []
	for k in sorted(globals()):
		if not k.startswith('__'):
			things.append('%s %s' % (str(type(globals()[k])).rjust(20), k))
	print('\n'.join(sorted(things)))
