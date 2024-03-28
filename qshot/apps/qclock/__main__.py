"""
All them QCLock branches:

qclock-submit_approval
   Submit button in QClock and Hours page
qclock-save
    * Cleaning qclock/taskwork save operations
	  - moved qclock.write.create_missing_studio_tasks() to api.taskgroup.create_studio_task()
    * update_taskwork(), validate_taskwork(); SqlA taskwork validators (taskgroup, project, hours)
	* Pass entities - not just ids - to create_missing_studio_tasks()
qclock-clean-app
    * Rearranged QCLock app a bit:
     - Renamed add_weekview_activity() > add_taskgroup(), _check_activity_ended() > _check_taskgroup_ended()
     - Only use callback class for TidsBanken; renamed it
     - Renamed and moved _weekview_edited() > App.save_taskwork()
     - Split save_taskwork() into multiple methods
     - Move Tidsbanken crap out of the way
* qclock-columns
  * Removed tw_/qr_ prefix from TaskWorkEntry, QClockRow; added classes for linked Project, TaskGroup et; some cleaning
  * QClockRow (qr_), TaskWorkEntry (tw_)
  * Cleanup TaskWork datatype/worktype
* MegaBOLLE
  * Use TaskWorkEntry on TimeLog/TaskWork page, so QClock and QShot use the same data

"""

import sys
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

LOG_TO_FILE = '' # r"C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\logs\qclock-dev.log"


if __name__=='__main__':
	def _showSplashScreen():
		# type: () -> (QtGui.QApplication, QtGui.QSplashScreen)
		from _init_qt import show_qshot_splashscreen
		qapp, splashscreen = show_qshot_splashscreen(
			'qclock.jpg' if os.name=='nt' else 'qclock.png',
			applyStyle = None, #_qshot_bootstrap.GUI_STYLE,
			max_dimensions = [500, 600]
		)
		if sys.platform=='darwin':
			import qshot.icons2 as qicons
			qapp.setWindowIcon(qicons.launcher.clock.QIcon)
		return qapp, splashscreen

	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	# Hack: Logging is inited automatically when _qshot_bootstrap is imported, so
	# force some options by injecting args into sys.argv
	sys.argv.extend([
		'-log_broadcast',
		# '-testdb',
		'-log_prints',
		#'-log_to_stdout',
		'-loglevel', 'DEBUG',
		'-logwindow'
	])
	import _qshot_bootstrap

	args = _qshot_bootstrap.global_argparse().parse_known_args()[0]
	if args.logfile:
		_LOGFILE = args.logfile
	if LOG_TO_FILE:
		sys.argv.append('-log_prints')

	# Init QApplication and show splashscreen
	_QAPP, _SPLASHSCREEN = _showSplashScreen()
else:
	_SPLASHSCREEN = None

import qshot
from _qshot_bootstrap import MAC, FAKE_MAC

if MAC or FAKE_MAC:
	qshot.REST = True
	qshot.REST_NO_SQLA = True

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)

LOG_FORMAT_TEMPLATE = '%(levelname)7s %(asctime)s %(name)50s - %(funcName)40s %(lineno)4s: %(message)s'


def run(splashscreen=_SPLASHSCREEN):
	import qshot
	if LOG_TO_FILE:
		from _qshot_bootstrap import setup_logging_output
		setup_logging_output(logfile=LOG_TO_FILE)

	from qshot.qt import QtGui, _patch_qt_logging
	_patch_qt_logging()
	if MAC:
		# Make sure these actually work
		from qshot.lib.daniels_funky_wrapper import request, _api_request # type: ignore
		from qshot import _api_request # type: ignore

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	print('qshot %s' % qshot.__version__)

	from qshot.apps.qclock import app
	import datetime as dt
	qclock_app, window = app.show_qclock_window(
		parent = None,
		exec_ = False,
		show = False,
		#date = dt.date(2023, 10, 1),
		#user = {
		#	'code': 'julija_scura',
		#	'entity_type': 'User',
		#	'id': 938,
		#	'login': 'julija.scura',
		#	'shortname': 'Julija',
		#	},
		#attach_errorlogger = True,
		report_exceptions = False,
	)

	if _SPLASHSCREEN:
		_SPLASHSCREEN.hide()
		_SPLASHSCREEN.deleteLater()
	window.show()

	qapp.exec_()

	# Crash on shutdown happening here on stupid Macs - need to delete window
	window.deleteLater()

	# Also tried these things:
	"""
	qclock_app.__dict__ = {}
	window.deleteLater()
	window = None
	for c in qapp.children():
		c.deleteLater()
	qapp.exit()
	qapp.quit()
	"""
	if '-coverage' not in sys.argv:
		sys.exit(0)


if __name__ == '__main__':
	from _qshot_bootstrap import global_argparse
	parser = global_argparse()
	args = parser.parse_args()

	if args.coverage:
		import qshot.lib.qdebug
		with qshot.lib.qdebug.Coverage(
			args.coverage_path or qshot.PACKAGE_ROOT +  '/coverage/qclock'
			):
			run()
		sys.exit(0)
	else:
		run()
		sys.stdout.close() # dont remember why...

	# run with logging enabled, broadcast log and show LogWindow
	# -log_broadcast -loglevel DEBUG -logwindow

	# run with logging enabled and print to StdOut
	# -log_prints -loglevel DEBUG

	# Override which database to connect to by providing a different MySQL url
	# -database mysql://qshot_user:password@10.1.0.42:3306/qshot5_dev
	# -database mysql://root:a@localhost:3306/qshot4

	#import qshot
	#if 1:#'-coverage' in sys.argv:
	#	from coverage import Coverage
	#	from qshot import Path
	#	cov_dir = Path(r'C:\qvisten_pipeline\qshot_dump\coverage\qclock')
	#	cov_dir.mkdir()
	#	cov = Coverage()
	#	cov.start()
	#
	#	run()
	#	cov.stop()
	#	cov.html_report(directory=cov_dir)
	#	(cov_dir / 'qclock_app_py.html').startfile()
