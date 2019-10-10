"""
  In that Empire, the Art of Cartography attained such Perfection that the
  map of a single Province occupied the entirety of a City, and the map of
  the Empire, the entirety of a Province. In time, those Unconscionable Maps
  no longer satisfied, and the Cartographers Guilds struck a Map of the
  Empire whose size was that of the Empire, and which coincided point for
  point with it. The following Generations, who were not so fond of the Study
  of Cartography as their Forebears had been, saw that that vast Map was
  Useless, and not without some Pitilessness was it, that they delivered it
  up to the Inclemencies of Sun and Winters. In the Deserts of the West,
  still today, there are Tattered Ruins of that Map, inhabited by Animals and
  Beggars; in all the Land there is no other Relic of the Disciplines of
  Geography.
"""
from __future__ import print_function as _print_function
import os as _os
import sys as _sys

from _qshot_bootstrap import (__version__, __doc_version__, __previous_version__,
                              __detailed_version__,
                              __id__,  __id2__, QT_VERSION, _QT5, _AVOID_QT5_ERRORS,
                              _PYQT5, _PYSIDE, _PYSIDE1, _PYSIDE2)
from sql.database import DatabaseConfig
database_config = DatabaseConfig()

from qshot.lib.qpath import Path, PathStr
import qshot.startup as _startup
from qshot.startup import (LoggedInUser, get_environment,
                           USERNAME, HOSTNAME, EXECUTABLE,
                           ROOT, ROOT_PACKAGE, ROOT_EXTERNAL,
                           DEV, _QVISTEN_PYTHON)
from qshot.startup import LOCATION as _LOCATION
from qshot.core.support import (wing, refresh, rollbar, report_message, report_exception,
                                STORAGE, storage, PRINT, _entity_hash, _NO_VALUE, NULL)

_startup.startup()
del(_startup, DatabaseConfig)

# ==============================================================================

import time as _time
_tm = _time.time()

_QGRID_ENTITY = True
_NOCOMMIT = False
RELX = '_' # backwards compatibility stupidity
_RELX = '_' # backwards compatibility stupidity

# Silly Bid Days hack for showing FAKE numbers to artists.
# Disabled, but we'll leave it around for a while, in case
# Sylvia or Arntzen want it back
_SYLVIAS_HACK = False
_REAL_BID = False


import qshot.lib.helpers as helpers
from qshot.lib.dicts import sdict, odict

import qshot.core as core
import qshot.config.debug2 as debug
import qshot.config.beta as beta
import qshot.core.exceptions as exc
from  qshot.core.exceptions import ArgumentError
from qshot.core import (connect_to_app2, connect_app2018, RAISE_HELL, catch_errors,
                        swallow)

#-------------------------------------------------------------------------------
def __SCRIPT_PATHS(): pass
_PYTHON  = 'C:/python27/python.exe'  if _os.name=='nt' else 'python'
_PYTHONW = 'C:/python27/pythonw.exe' if _os.name=='nt' else 'python'

# =============================================================================

def __SHORTCUT_FUNCTIONS(): pass

def assetdir(project, asset, step=''):
	from qshot.projectpaths.assetpath import assetdir
	return assetdir(project, asset, step)

def playlist():
	print( 'import qshot; qshot.playlist()')
	import qshot.programs.maya.playlist
	qshot.programs.maya.playlist.qPlayList()

def playblast():
	print( 'import qshot; qshot.playblast()')
	import qshot.programs.maya.playblast_gui
	qshot.programs.maya.playblast_gui.PlayblastGui()

def qshot(*args, **kwargs):
	# This is kind'a broken, though works inside Maya
	##from _qshot_bootstrap import _show_splashscreen
	##qapp, splashscreen = _show_splashscreen()
	##
	##import qshot.gui.manage as manage
	##app, window = manage.launch(splashscreen=splashscreen)
	##qapp.exec_()
	import qshot.gui.manage as manage
	app, window = manage.launch()
	return app, window

def qload():
	print( 'import qshot; qshot.qload()')
	import qshot.apps.published.manage as mng
	return mng.launch()

##def snapshot(sourcefile='', gui=True, **kwargs):
##	kwargstring = (', **%s' % kwargs) if kwargs else ''
##	PRINT(("import qshot; qshot.snapshot(sourcefile='%s', gui=%s%s)"
##	       % (sourcefile.replace('\\','/'), gui, kwargstring)),
##	      "import qshot;qshot.snapshot()")
##	import qshot.apps.snapshot.snapshot as snap
##	reload(snap)
##	snap.refresh()
##	snap.main(sourcefile, dialog=gui, **kwargs)

def snapshot(sourcefile='', gui=True, **kwargs):
	kwargstring = (', **%s'%kwargs) if kwargs else ''
	PRINT(("import qshot; qshot.snapshot(sourcefile='%s', gui=%s%s)"
	       % (sourcefile.replace('\\','/'), gui, kwargstring)),
	      "import qshot;qshot.snapshot()")
	import qshot.apps.snapshot.snapshot as snap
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

import qshot.loggers2 as loggers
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
		if lazy is True:
			RAISE_HELL('refactoring lazy')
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

		import rollbar
		rollbar.report_message(message, level, None, extra_data)

	def raise_exception(self, err):
		self.__log.error(repr(err))
		raise type(err), err, _sys.exc_info()[2]

	def show_traceback(self, exception):
		from qshot.qt import QtGui
		message = u'%s: %s' % (exception.__class__.__name__,
	                          unicode(exception))

		from qshot.lib.error_reporting import stacktrace
		stack = stacktrace(exception)

		import qshot.programs.dragon.create_take_gui as crui
		crui.AngryBobby(self.parent, 'Fail fail fail',
				        message, more_text='\n'.join(stack))
		self.raise_exception(exception)

	def registerGuiToMainWindow(self, what, gui):
		self.__log.debug('%s %s' % (what, gui))
		windowList = self.parent._dialogs
		windowList[what].append(gui)

import constants
import constants as C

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
