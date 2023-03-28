# pyright: reportGeneralTypeIssues=false

from __future__ import absolute_import
import os, sys, datetime
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

if os.name != 'nt':
	os.environ['QSHOT_REST'] = '1'
	os.environ['QSHOT_REST_NO_SQLA'] = '1'

def _showSplashScreen():
	import _qshot_bootstrap
	from _init_qt import show_qshot_splashscreen
	_qapp, _SPLASHSCREEN = show_qshot_splashscreen('qclock_beta',
												   applyStyle=None,#_qshot_bootstrap.GUI_STYLE,
												   max_dimensions = [500, 600])
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	sys.argv.extend(['-testdb',
					 '-log_broadcast',
					 '-loglevel', 'DEBUG',
					 '-logwindow'])
	if not os.path.exists(__file__) and os.curdir=='.':
		print('* __file__', __file__)
		print('* curdir:', os.curdir)
		rootdir = os.path.abspath('.')
		print('* abspath:', os.curdir)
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

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)
loggers.addSocketHandler(qslog)


def run():
	import qshot
	from qshot.qt import QtGui

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	print('qshot %s' % qshot.__version__)

	from qshot.apps.qclock import app
	qclock_app, window = app.window_factory(None,
											splashscreen = None,
											exec_ = False,
											show = False,
											report_exceptions = False)


	if _SPLASHSCREEN:
		_SPLASHSCREEN.hide()
		_SPLASHSCREEN.deleteLater()
	window.show()

	qapp.exec_()

if __name__ == '__main__':
	run()
	sys.stdout.close()

	# run with logging enabled, broadcast log and show LogWindow
	# -log_broadcast -loglevel DEBUG -logwindow

	# run withlogging enabled and print to StdOut
	# -log_print -loglevel DEBUG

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
