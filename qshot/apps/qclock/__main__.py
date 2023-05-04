# pyright: reportGeneralTypeIssues=false

from __future__ import absolute_import
import os, sys, datetime
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)


def _showSplashScreen():
	from _init_qt import show_qshot_splashscreen as blarggh
	_qapp, _SPLASHSCREEN = blarggh('qclock.jpg',
								   applyStyle = None, #_qshot_bootstrap.GUI_STYLE,
								   max_dimensions = [500, 600])
	if sys.platform=='darwin':
		import qshot.icons2 as qicons
		_qapp.setWindowIcon(qicons.launcher.clock.QIcon)
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	DEV = True
	sys.argv.extend([
		'-log_broadcast',
		'-loglevel', 'INFO',
		'-logwindow'
	])
	if not os.path.exists(__file__) and os.curdir=='.':
		rootdir = os.path.abspath('.')
	else:
		rootdir = os.path.dirname(__file__)

	import imp
	while os.path.basename(rootdir) != 'qshot':
		print(rootdir)
		rootdir = os.path.dirname(rootdir)
	imp.load_module('startup',
					*imp.find_module('startup', [rootdir])).startup()
	_QAPP, _SPLASHSCREEN = _showSplashScreen()
else:
	_SPLASHSCREEN = None
	DEV = False

import qshot
import _qshot_bootstrap
from _qshot_bootstrap import MAC, FAKE_MAC

if MAC or FAKE_MAC:
	qshot.REST = True
	qshot.REST_NO_SQLA = True
	DEV = False

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)
LOG_FORMAT_TEMPLATE = '%(levelname)7s %(asctime)s %(name)50s - %(funcName)40s %(lineno)4s: %(message)s'

if not DEV:
	now = datetime.datetime.now()
	if 1:
		# Add logging handlers to write log messages to the console, and to broadcast
		# them on the network (for use in LogWindow)
		if '-log_broadcast' in sys.argv:
			loggers.addSocketHandler(qslog)
		else:
			loggers.addStdoutHandler(qslog, format_template=LOG_FORMAT_TEMPLATE)

		# Also write log to a text file
		if _qshot_bootstrap.MAC:
			LOGDIR = os.path.join(os.getenv("HOME"),
								  'logs', 'qclock-3',
								  now.strftime('%Y-%m-%d'),
								  now.strftime('%H-%M-%S'),
								  )
		else:
			LOGDIR = os.path.join(_qshot_bootstrap.PACKAGE_ROOT,
								  'logs', 'qclock-3', now.strftime('%Y-%m-%d'))
		if not os.path.exists(LOGDIR):
			os.makedirs(LOGDIR)

		stdout_file = (LOGDIR + '/%s_output.txt'
					   % datetime.datetime.now().strftime('%Y-%m-%d__%H.%M.%S'))
		print('Writing output to %s' % os.path.normpath(stdout_file))
		print('-'*100)
		sys.stdout = open(stdout_file, 'w')

		log_file = (LOGDIR + '/%s_log.txt'
					% datetime.datetime.now().strftime('%Y-%m-%d__%H.%M.%S'))
		loggers.addFileHandler(None, log_file,
							   format_template=LOG_FORMAT_TEMPLATE)

		if not MAC:
			# Connect to RollBar so all exceptions are logged there
			from qshot.lib.qdebug import Reporter
			rollbar = Reporter('qclock')
			rollbar.attach_rollbar()
	#except Exception as err:
	#	pass

def run(splashscreen=_SPLASHSCREEN):
	import qshot
	from qshot.qt import QtGui, _patch_qt_logging
	_patch_qt_logging()
	if MAC:
		# Make sure these actually work
		from qshot.lib.daniels_funky_wrapper import request, _api_request, DANIELS_FUCKING_WRAPPER
		from qshot import _api_request

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	print('qshot %s' % qshot.__version__)
	rollbar = not DEV and sys.platform != "darwin"
	from qshot.apps.qclock import app
	qclock_app, window = app.window_factory(None,
											splashscreen = None,
											exec_ = False,
											show = False,
											attach_errorlogger = _qshot_bootstrap.ERRORLOGGER,
											report_exceptions = _qshot_bootstrap.ERRORLOGGER,)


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
	sys.exit(0)


if __name__ == '__main__':
	run()
	sys.stdout.close()

	# run with logging enabled, broadcast log and show LogWindow
	# -log_broadcast -loglevel DEBUG -logwindow

	# run with logging enabled and print to StdOut
	# -log_print -loglevel DEBUG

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
