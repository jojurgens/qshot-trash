# pyright: reportGeneralTypeIssues=false

from __future__ import absolute_import
import os, sys
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)


def _showSplashScreen():
	from _init_qt import show_qshot_splashscreen
	_qapp, _SPLASHSCREEN = show_qshot_splashscreen(
		'qclock.jpg' if os.name=='nt' else 'qclock.png',
		applyStyle = None, #_qshot_bootstrap.GUI_STYLE,
		max_dimensions = [500, 600]
	)
	if sys.platform=='darwin':
		import qshot.icons2 as qicons
		_qapp.setWindowIcon(qicons.launcher.clock.QIcon)
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	sys.argv.extend([
		'-log_broadcast',
		'-log_print',
		'-log_stdout',
		'-loglevel', 'DEBUG',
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

import qshot
import _qshot_bootstrap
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
	from qshot.qt import QtGui, _patch_qt_logging
	_patch_qt_logging()
	if MAC:
		# Make sure these actually work
		from qshot.lib.daniels_funky_wrapper import request, _api_request
		from qshot import _api_request

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	print('qshot %s' % qshot.__version__)

	from qshot.apps.qclock import app
	qclock_app, window = app.show_qclock_window(
		parent = None,
		exec_ = False,
		show = False,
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
