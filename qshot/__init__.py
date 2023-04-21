from __future__ import absolute_import

import os as _os
import sys as _sys

import _qshot_bootstrap
from qshot.qsix import reload
if not _qshot_bootstrap._SYS_PATH_ORIG:
	_qshot_bootstrap.set_sys_path()

REST         = _os.getenv('QSHOT_REST')=='1'
REST_NO_SQLA = _os.getenv('QSHOT_REST_NO_SQLA')=='1'

from _qshot_bootstrap import (__version__, __doc_version__, __major_version__,
                              __deploy__, deploy_config,
                              USERNAME, HOSTNAME, EXECUTABLE, DEV, DEV2022, DEBUGMODE,
                              __id__,  __id2__,
                              ROOT, PACKAGE_ROOT, VENDOR_DIR,
                              LOCATION as _LOCATION, GUI_STYLE as _GUI_STYLE,
                              KARDEMOMME_FIXES as _KARDEMOMME_FIXES,
							  MAC as _MAC, FAKE_MAC as _FAKE_MAC)           # type: ignore
__detailed_version__ = __version__ # backwards compatibility hack

from . import startup as _startup                                              # type: ignore
from .startup import LoggedInUser, get_environment                             # type: ignore
from .core import get_app, connect_app                                         # type: ignore
from .core.support import (STORAGE, storage, PRINT, _entity_hash,
						   _NO_VALUE, NULL)                                    # type: ignore
from .lib.qpath import Path, PathStr                                           # type: ignore
from .lib.qdebug import (wing, refresh, report_message, report_exception,
						 RAISE_HELL, catch_errors)                             # type: ignore

if DEBUGMODE:
	from qshot.lib.daniels_funky_wrapper import request, _api_request, DANIELS_FUCKING_WRAPPER              # type: ignore
else:
	try:
		from qshot.lib.daniels_funky_wrapper import request, _api_request              # type: ignore
	except Exception as err:
		#import socket
		#print('Failed to import daniels_funky_wrapper. HostName: %s, error: %s'
		#	  % (socket.gethostname(), repr(err)))
		pass

_database_config = None
def database_config():
	"""
	Wrapping this in a function so that we can avoid importing
	qshot.sql/SqlAlchemy etc at startup. Will move whole thing to
	``qshot.sql`` eventually."""
	global _database_config
	if not _database_config:
		from .sql.database import DatabaseConfig                               # type: ignore
		_database_config = DatabaseConfig()
	return _database_config

_startup.startup()
del _startup

# ==============================================================================

_PY3 = _sys.version_info.major == 3
_PY3_ERRORS = []
_PY3_SQA_ERRORS = []

if _sys.version_info.major==3:
	from typing import TYPE_CHECKING # type: bool # type: ignore
else:
	# typing module is missing from at least some Maya and Nuke versions
	TYPE_CHECKING = False

_QGRID = 2 # if 'dev' in __file__ else 2
_QGRID_SORTING = True
_QGRID_ENTITY = True
_NOCOMMIT = False
_BREAKPOINT = True
RELX = '_' # backwards compatibility stupidity
_RELX = '_' # backwards compatibility stupidity
_FILTER_ARG_REACTOR = False
_ELEMENTS = False #'dev' in __file__.lower()
_SPAGHETTI = 'fix this ugly crap' # search for this and wheep
_STOPWATCH_GUI = 'dev' in __file__.lower()
_STOPWATCH_DB = False
_FEED = False
_LAST_UGLY_MOV_PLAYBACK_FIX = False
_ENTITY_FORM = 2
_SQLA_PARAMETRIC = 'dev' in __file__ and USERNAME=='jo.jurgens'

_QPROJECT = True # Must be True - too many bugs otherwise. But hiding stuff in gui
_PROJECT_DETAILS = False
_PROJECT_FORM = True

_SHOTS_USE_VERSION_AUDIO = False

_RUNNING_QCLOCK = False

_SHOW_OLD_QCLOCK_PAGE = False
#_RV_MOV_BETA = ('kajsakavat', 'kutoppen3',
#				'kardemommeby', 'heltsuper',
#				'bukkene', 'all_versions')


# Some tables have a column named 'entity_type', which tells us what
# entity type a Version is linked to, for example. That's silly, since
# entity_type is supposed to tell us what type the given entity is. So we
# will replace all of these columns with one nameds link_type, but that
# will take quite a while. In the meantime, try to replace references to
# columns named 'entity_type' with this constant
_LINKTYPE = 'entity_type'


KARDEMOMMEBY = 'kardemommeby' # last couple of hacks

from .lib import helpers as helpers                                            # type: ignore
from qshot.lib.dicts import sdict, odict                                       # type: ignore
from . import core                                                             # type: ignore
from .config import debug2 as debug                                            # type: ignore
from .core import exceptions as exc                                            # type: ignore
from .core.exceptions import ArgumentError                                     # type: ignore
from .core import (connect_to_app2, connect_app2018)                           # type: ignore
from . import constants                                                        # type: ignore
from . import constants as C                                                   # type: ignore

#-------------------------------------------------------------------------------

_PYTHON  = 'C:/python27/python.exe'  if _os.name=='nt' else 'python'
_PYTHONW = 'C:/python27/pythonw.exe' if _os.name=='nt' else 'python'

# =============================================================================


def launch(*args, **kwargs):
	# This is kind'a broken, though works inside Maya
	import qshot.gui.manage as manage
	app, window = manage.launch()
	return app, window
qshot = launch

def qload(): # deprecate
	from . import startup
	startup.startup()
	print('import qshot; qshot.qload()')
	import qload.launch
	return qload.launch.launch()

def snapshot(sourcefile='', gui=True, **kwargs): # deprecate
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
			                          message, QtGui.QMessageBox.Ok)
		"""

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
		message = message or self.__class__.__name__
		if self._extra_report_data:
			for k in self._extra_report_data:
				if hasattr(self, k):
					extra_data[k] = getattr(self, k)

		qshot.report_message(message, level, None, extra_data)

	def raise_exception(self, err):
		self.__log.error(repr(err))
		import six
		six.reraise(*_sys.exc_info())

	def show_traceback(self, exception):
		from qshot.lib.qdebug.widgets import showTracebackDialog
		showTracebackDialog(self.parent)

	def registerGuiToMainWindow(self, what, gui):
		self.__log.debug('%s %s' % (what, gui))
		windowList = self.parent._dialogs
		windowList[what].append(gui)

