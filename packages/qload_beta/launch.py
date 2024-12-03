import os, sys, time
os.environ['RUNNING_QLOAD'] = '1'

_tm = time.time()
try:
	import sqlalchemy  # type: ignore
except ImportError:
	from qshot.sql._sqlalchemy_imports import sqlalchemy  # type: ignore

if __name__ == '__main__':
	sys.path.pop(0)
	sys.path.insert(1, __file__.split('packages')[0])  # sys.path.insert allowed
	import _init_qt
	_qapp, _splashscreen = _init_qt._show_splashscreen('qconfig.jpg')


import qshot
if not hasattr(qshot, '_API2'):
	qshot._API2 = False
	qshot._DEBUG_CLASS_DICTS = True

if __name__ == '__main__':
	if 'qload_beta' in __file__:
		import qshot
		qshot._API2 = False
		import qload_beta.launch as this
	else:
		import qload.launch as this
	this._main(_qapp, _splashscreen)
	sys.exit(0)


NEW_APP = True
import qshot
from qshot import loggers
import qshot.qt
import qshot.qt.style
import qshot.qt.settings as qtsettings
import qshot.gui.misc

from .gui import window
from . import overrides
from qshot.lib.qdebug.widgets import make_debug_hotkeys

if 'qload_beta' in __file__:
	from qload_beta.application import QloadGuiApp
	from qload_beta.gui import window
	from qload_beta import overrides
else:
	from qload.application import QloadGuiApp
	from qload.gui import window
	from qload import overrides

try:
	import qsnap # type: ignore
except:
	sys.path.append(r'S:\pipeline\qscripts\qsnap\qsnap-dev')


LOG = loggers.getLogger(__name__)

if __name__== '__main__':
	loggers.getLogger('qload').setLevel(loggers.DEBUG)
	os.environ['USD_PIP_VERSION'] = '3'

print('Imported QLoad in {:.1f} seconds'.format(time.time()-_tm))

_PROJECTNAME = os.getenv('PROJECTNAME', 'fullgass')


def launch(parent=None, show=True, project=_PROJECTNAME):
	if 'qshot-stable' in __file__:
		from  _init_qt import startup as init_qt
	else:
		import _init_qt
		if hasattr(_init_qt, 'init_qt'):
			from _init_qt import init_qt 
		else:
			from _init_qt import _init_qt as init_qt

	init_qt(
	    # Don't apply style when window has another parent, like MayaWindow or Qshot
	    applyStyle = parent is None and qshot.EXECUTABLE == 'python'
	)
	if qtsettings.OVERRIDE_QSETTINGS:
		qtsettings.patchQSettings()

	LOG.info('Launch QLoad')
	if not qshot.gui.misc.test_database_connection(None):
		return None, None

	if parent is None:
		parent = qshot.qt.getMainWindow()

	# First initialize the application
	app = QloadGuiApp(project=project)
	app.appOverrides = overrides.OVERRIDES

	# Initialize the gui
	gui = window.PublishedWindow(parent)
	app.WINDOW = gui

	# Connect app and gui
	gui.bootstrap(app)
	make_debug_hotkeys(gui)

	# Build the gui
	gui._build()

	# Show it
	if show:
		gui.show()
	gui.resize(app.preferences2018.window_width, app.preferences2018.window_height)

	# Due to a generally depressing level of laziness among the QLoad
	# programmers (me), we need to set the project *first* when initing the
	# application, and *again* after building the gui, in order to make the gui
	# update correctly
	app.set_project(app.project, force=True)

##	if not parent:
##		# Apply dark mode, unless window is parented to another gui, like Qshot or Maya
##		qshot.qt.style.applyQshotStyle(gui)

	if qshot.HOSTNAME != 'stasjon109':
		exe = qshot.EXECUTABLE
		if exe == 'maya':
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


def _main(_qapp, _splashscreen=None):
	app, gui = launch(project=_PROJECTNAME)  # type: ignore
	_splashscreen.hide()
	_splashscreen.deleteLater()
	sys.exit(_qapp.exec_())
