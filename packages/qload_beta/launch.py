from __future__ import print_function
import os, sys, time


# maya2022/py3
"""
import sys
print('\n'.join([p for p in sys.path if 'Autodesk' not in p]))
#print('\n'.join([p for p in sorted(sys.modules) if p.startswith('q')]))

print(sys.version)
qshot_release = 'beta' # dev, master, etc
sys.path.insert(1, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-%s' % qshot_release)
sys.path.insert(2, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-%s\packages' % qshot_release)
'''
sys.path.append(r'S:\pipeline\qscripts\qscripts\qscripts-py3')
sys.path.append(r'S:\pipeline\qscripts\qdebug\qdebug-dev')
sys.path.append(r'S:\pipeline\qscripts\qtemplates\qtemplates-dev')
sys.path.append(r'S:\pipeline\qscripts\vendor\python3')
'''
# import qload FIRST while testing with custom QShot package
import qload
import qshot
qshot.wing()
qshot.qload()

import qshot35; print(qshot35)
import qshot4; print(qshot4)
import qshot; print(qshot)
import MySQLdb; print(MySQLdb)

from qshot.qt import getMainWindow
from qshot.qt.qtawesome.icon_browser import IconBrowser
mayaWindow = getMainWindow()
browser = IconBrowser(mayaWindow)
browser.show()



"""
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

NEW_APP = True
import qshot
from qshot import loggers
import qshot.qt
import qshot.qt.style
import qshot.gui.misc

if 'qload_beta' in __file__:
	import qload_beta
	from qload_beta.application import QloadGuiApp
	from qload_beta.gui import window
	from qload_beta import overrides
else:
	from qload.application import QloadGuiApp
	from qload.gui import window
	from qload import overrides

from qshot.lib.qdebug.widgets import make_debug_hotkeys

try:
	import qsnap
except:
	sys.path.append(r'S:\pipeline\qscripts\qsnap\qsnap-dev')


LOG = loggers.getLogger(__name__)
if __name__== '__main__':
	loggers.getLogger('qload').setLevel(loggers.DEBUG)

print('Imported QLoad in {:.1f} seconds'.format(time.time()-_tm))

_PROJECTNAME = os.getenv('PROJECTNAME', 'pipepath')


def launch(parent=None, show=True, project=_PROJECTNAME):
	from _init_qt import init_qt

	init_qt(
	    # Don't apply style when window has another parent, like MayaWindow or Qshot
	    applyStyle=parent is None
	    and qshot.EXECUTABLE == 'python'
	)
	qshot.qt._patch_qsettings()

	LOG.info('Launch QLoad')
	if not qshot.gui.misc.test_database_connection(None):
		return None, None

	if parent is None:
		parent = qshot.qt.getMainWindow()

	# First initialize the application
	app = QloadGuiApp(overrides=overrides.OVERRIDES, project=project)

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

	if not parent:
		# Apply dark mode, unless window is parented to another gui, like Qshot or Maya
		qshot.qt.style.applyQshotStyle(gui)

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


def _main():
	app, gui = launch(project=_PROJECTNAME)  # type: ignore
	_splashscreen.hide()
	_splashscreen.deleteLater()
	if 'coverage' in sys.argv:
		_qapp.exec_()
	else:
		sys.exit(_qapp.exec_())


if __name__ == '__main__':
	args = sys.argv[1:]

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
