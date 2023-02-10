# pyright: reportGeneralTypeIssues=false

from __future__ import absolute_import
import os, sys, time, datetime

def _showSplashScreen():
	import _qshot_bootstrap
	from _init_qt import show_qshot_splashscreen
	_qapp, _SPLASHSCREEN = show_qshot_splashscreen('qclock_beta',
												   applyStyle=_qshot_bootstrap.GUI_STYLE)
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	_QAPP, _SPLASHSCREEN = _showSplashScreen()
else:
	_SPLASHSCREEN = None

# qclock2depr
"""
_SPLASHSCREEN_PROCESS = None
def show_splashscreen():
	global _SPLASHSCREEN_PROCESS
	import subprocess
	splashscript = __file__.split('apps')[0] + '/apps/qclock/gui/splashscreen.py'
	_SPLASHSCREEN_PROCESS = subprocess.Popen(r'C:/Python27/pythonw.exe ' + splashscript,
                                             stdout=subprocess.PIPE, shell=False,
                                             creationflags=0x08000000)
if __name__ == '__main__':
	show_splashscreen()
"""

import qshot

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)
loggers.addSocketHandler(qslog)


DEV = 'dev' in __file__.lower()

LOG_FORMAT_TEMPLATE = '%(levelname)7s %(asctime)s %(name)50s - %(funcName)40s %(lineno)4s: %(message)s'

if not DEV:
	now = datetime.datetime.now()
	try:
		loggers.addStdoutHandler(qslog, format_template=LOG_FORMAT_TEMPLATE)

		import _qshot_bootstrap
		LOGDIR = os.path.join(_qshot_bootstrap.PACKAGE_ROOT,
							  'logs', 'qclock-1.5', now.strftime('%Y-%m-%d'))
		if not os.path.exists(LOGDIR):
			os.makedirs(LOGDIR)

		stdout_file = (LOGDIR + '/%s_output.txt'
					   % datetime.datetime.now().strftime('%Y-%m-%d__%H.%M.%S'))
		sys.stdout = open(stdout_file, 'w')

		log_file = (LOGDIR + '/%s_log.txt'
					% datetime.datetime.now().strftime('%Y-%m-%d__%H.%M.%S'))
		loggers.addFileHandler(None, log_file,
							   format_template=LOG_FORMAT_TEMPLATE)

		from qshot.lib.qdebug import Reporter
		rollbar = Reporter('qclock')
		rollbar.attach_rollbar()

		print(__file__)
		print('Writing output to %s' % stdout_file)
	except:
		pass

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
											report_exceptions = not DEV)
	if _SPLASHSCREEN:
		_SPLASHSCREEN.hide()
		_SPLASHSCREEN.deleteLater()
	window.show()

	QtGui.QApplication.instance().exec_()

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
