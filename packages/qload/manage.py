from __future__ import print_function
import os, sys
import warnings

try:
	import sqlalchemy
except ImportError:
	sys.path.append(r'C:\qvisten_pipeline\qshot\qshot_2.7.9\external\sqlalchemy')
	import sqlalchemy

def _setup_logging():
	import qshot.loggers2 as loggers
	#loggers.setLevel(loggers.WARN)
	#qload_logger = loggers.getLogger(__name__)
	rootlogger = loggers.getLogger('')

	qloadLogger = loggers.getLogger('qload')
	qloadLogger.setLevel(loggers.DEBUG)
	loggers.addSocketHandler(qloadLogger)

	qshotLogger = loggers.getLogger('qshot')
	qshotLogger.setLevel(loggers.WARN)
	loggers.addSocketHandler(qshotLogger)

	### Add StdOut handler
	##loggers.addStdoutHandler(qloadLogger, ('%(name)s - %(lineno)s : '
	##                                       '%(funcName)s - %(message)s (%(levelname)s) -  %(pathname)s'))
	##loggers.addStdoutHandler(qshotLogger, ('%(name)s - %(lineno)s : '
	##                                       '%(funcName)s - %(message)s (%(levelname)s) -  %(pathname)s'))
	##qshotLogger.nag2( 'qshot nag2')
	##qloadLogger.nag2( 'qload nag2')
	##qshotLogger.nag(  'qshot nag')
	##qloadLogger.nag(  'qload nag')
	##qshotLogger.debug('qshot debug')
	##qloadLogger.debug('qload debug')
	##qshotLogger.info( 'qshot info')
	##qloadLogger.info( 'qload info')
	##qshotLogger.notice( 'qshot notice')
	##qloadLogger.notice( 'qload notice')
	##qshotLogger.warn( 'qshot warn')
	##qloadLogger.warn( 'qload warn')

if __name__=='__main__':
	sys.path.pop(0)
	sys.path.insert(1, __file__.split('packages')[0]) # sys.path.insert allowed
	import _init_qt
	_qapp, _splashscreen = _init_qt._show_splashscreen('qshot_loader.jpg')

import qshot
import qshot.loggers2 as loggers
import qshot.core.application
import qshot.lib.refresh
import qshot.qt
import qshot.qt.style
import qshot.gui.misc

from qload.gui import window
from qload import application
from qload import actions
from qload import overrides

LOG = loggers.getLogger(__name__)
if 'dev' in __file__:
	_setup_logging()

_PROJECTNAME = os.getenv('PROJECTNAME', 'kutoppen2')


def launch(parent=None, show=True, project=_PROJECTNAME):
	qshot.qt._patch_qsettings()

	LOG.info('Launch QLoad')
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	appi = application.QloadApp(overrides=overrides.OVERRIDES,
								project=_PROJECTNAME)
	application.QloadApp._reload_app = reload_app

	# Initialize the gui
	gui = window.PublishedWindow(parent)
	# Connect app and gui
	gui.bootstrap(appi)

	# actions.CommandManager needs window (crap)
	appi._install_commands()

	# Build the gui
	gui._build()

	# Show it
	if show:
		gui.show()
	gui.resize(appi.preferences2018.window_width,
	           appi.preferences2018.window_height)

	# Due to a generally depressing level of laziness among the QLoad
	# programmers (me), we need to set the project *first* when initing the
	# application, and again after building the gui, in order to make the gui
	# update correctly
	appi.set_project(appi.project, force=True)

	qshot.qt.style.applyQshotStyle(gui)

	return appi, gui


def reload_app(current):
	from qshot.qt import QtCore
	qshot.lib.refresh.refresh()
	restarts = application.QloadApp.__restarts__

	appi = application.QloadApp(parent_app = current._parent_app,
		                          parent_widget = current._parent_widget,
		                          projectname = current._default_project,
	                              registry=current.registry,
	                              overrides=overrides.OVERRIDES)
	application.QloadApp.__restarts__ = restarts + 1

	for k in ('registry', 'window', 'project', 'context'):
		setattr(appi, k, getattr(current, k))

	application
	appi._install_commands()

	import qshot.gui.main_config as cnf
	#cnf.__shared_state = {}
	appi.config_global = cnf.GuiConfig(appi.window, appi)

	for name, things in appi.registry.connected_dict.items():
		for thing in things:
			if hasattr(thing, 'appx'):
				thing.appx = appi
			elif hasattr(thing, 'APP_HACK'):
				thing.APP_HACK = appi

	for  k in ['engine',
		       '_commands',
		       '_dbconfig',
		       'cache',
		       '_default_project',
		       'api',
		       'gui']: # clearing global_config fails
		thing = getattr(current, k, None)
		if thing is not None and hasattr(thing, '__dict__'):
			if qshot.qt.QT_VERSION=='PySide' and isinstance(thing, QtCore.QObject):
				continue
			try:
				thing.__dict__ = {}
			except Exception as err:
				warnings.warn(repr(err))
	current.__dict__ = {}

	title = appi.window.windowTitle().split(' [App restart: ')[0]
	appi.window.setWindowTitle('%s [App restart: %i]' % (title, restarts))

	LOG.info('Reloaded %s' % appi)
	appi.__dict__.setdefault('_deleted', [])
	for dlg in appi.registry.things['screenGrabDialog']:
		appi._deleted.append(dlg)
		dlg.deleteLater()
	appi.registry.things['screenGrabDialog'] = []

	return appi

def _main():
	appi, gui = launch(project='knerten4')
	_splashscreen.hide()
	_splashscreen.deleteLater()
	if 'coverage' in sys.argv:
		_qapp.exec_()
	else:
		sys.exit(_qapp.exec_())

if __name__=='__main__':
	args  = sys.argv[1:]

	if 'profile' in args or 'snake' in sys.argv:
		if 'profile' in args or 'snake' in args:
			import cProfile
			cProfile.run("main()", filename=r"C:\qvisten_pipeline\qshot-dev\profile.prof")
			os.system(r"C:\Python27\Scripts\snakeviz.exe C:\qvisten_pipeline\qshot-dev\profile.prof")
	elif 'coverage' in sys.argv:
		from qpath import Path
		import coverage
		cov_dir = Path(__file__).parent / 'coverage/test_data'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		print('Run with coverage')
		cov.start()

	_main()

	if 'coverage' in sys.argv:
		print('Writing coverage report')
		cov.stop()
		cov.html_report(directory=cov_dir)
		print(cov_dir)
		Path(cov_dir).startfile()