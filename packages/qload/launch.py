from __future__ import print_function
import os, sys

try:
	import sqlalchemy # type: ignore
except ImportError:
	from qshot.sql._sqlalchemy_imports import sqlalchemy # type: ignore

def _setup_logging():
	from qshot import loggers

	qloadLogger = loggers.getLogger('qload')
	qloadLogger.setLevel(loggers.DEBUG)
	loggers.addSocketHandler(qloadLogger)

	qshotLogger = loggers.getLogger('qshot')
	qshotLogger.setLevel(loggers.WARN)
	loggers.addSocketHandler(qshotLogger)

if __name__=='__main__':
	sys.path.pop(0)
	sys.path.insert(1, __file__.split('packages')[0]) # sys.path.insert allowed
	import _init_qt
	_qapp, _splashscreen = _init_qt._show_splashscreen('qconfig.jpg')

import qshot
from qshot import loggers
import qshot.qt
import qshot.qt.style
import qshot.gui.misc

from qload.gui import window
from qload import application
from qload import overrides
from qshot.lib.qdebug.widgets import make_debug_hotkeys

LOG = loggers.getLogger(__name__)
if 'dev' in __file__:
	_setup_logging()

_PROJECTNAME = os.getenv('PROJECTNAME', 'sabeltann2')


def launch(parent=None, show=True, project=_PROJECTNAME):
	qshot.qt._patch_qsettings()

	LOG.info('Launch QLoad')
	if not qshot.gui.misc.test_database_connection(None):
		return None, None

	if parent is None:
		parent = qshot.qt.getMainWindow()

	# First initialize the application
	app = application.QloadApp(overrides=overrides.OVERRIDES, project=project)
	#application.QloadApp._reload_app = reload_app

	# Initialize the gui
	gui = window.PublishedWindow(parent)
	# Connect app and gui
	gui.bootstrap(app)
	make_debug_hotkeys(gui)

	# actions.CommandManager needs window (crap)
	app._install_commands()

	# Build the gui
	gui._build()

	# Show it
	if show:
		gui.show()
	gui.resize(app.preferences2018.window_width,
	           app.preferences2018.window_height)


	app._install_commands(qt_parent=window) # This is stupid and confusing

	# Due to a generally depressing level of laziness among the QLoad
	# programmers (me), we need to set the project *first* when initing the
	# application, and again after building the gui, in order to make the gui
	# update correctly
	app.set_project(app.project, force=True)

	qshot.qt.style.applyQshotStyle(gui)
	app.WINDOW = gui

	if 1:#qshot.HOSTNAME != 'stasjon109':
		exe = qshot.EXECUTABLE
		if exe=='maya':
			try:
				import pymel.all as p
				exe = 'maya %s' % p.mel.getApplicationVersionAsFloat()
			except:
				pass

		qshot.report_message(
			'Started QLoad %s' % qshot.__version__,
			'info',
			extra_data={'user': qshot.USERNAME, 'exe': exe},
		)

	return app, gui

def _main():
	app, gui = launch(project=_PROJECTNAME) # type: ignore
	_splashscreen.hide()
	_splashscreen.deleteLater()
	if 'coverage' in sys.argv:
		_qapp.exec_()
	else:
		sys.exit(_qapp.exec_())

if __name__=='__main__':
	args  = sys.argv[1:]

	if 'profile' in args:
		import cProfile

		cProfile.run("main()", filename=r"C:\qvisten_pipeline\qshot-dev\profile.prof")
		os.system(
			r"C:\Python27\Scripts\snakeviz.exe C:\qvisten_pipeline\qshot-dev\profile.prof"
		)
	elif 'coverage' in sys.argv:
		from qshot.lib.qpath import Path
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