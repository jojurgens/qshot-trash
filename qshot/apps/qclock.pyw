from __future__ import absolute_import
import os, sys, time, datetime

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

_SPLASHSCREEN_PROCESS = None
def show_splashscreen():
	global _SPLASHSCREEN_PROCESS
	import subprocess
	splashscript = __file__.split('apps')[0] + '/apps/qclock/gui/splashscreen.py'
	_SPLASHSCREEN_PROCESS = subprocess.Popen(r'python ' + splashscript,
                                             stdout=subprocess.PIPE, shell=False,
                                             creationflags=0x08000000)
if __name__ == '__main__':
	show_splashscreen()

import qshot
qshot._QGRID = 3

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)
loggers.addSocketHandler(qslog)


DEV = 'dev' in __file__.lower()
qshot._QGRID = 3 if DEV else 2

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

	qapp = QtGui.QApplication([])
	print('qshot %s' % qshot.__version__)

	from qshot.apps.qclock import app #, app_old
	#app_class =  (app_old.QClockOld if qshot._SHOW_OLD_QCLOCK_PAGE
	#              else app.QClock)
	qclock_app, window = app.window_factory(None, splashscreen=None,
                                            exec_=False, show=False,
                                            app_class = app.QClock)
	if _SPLASHSCREEN_PROCESS:
		_SPLASHSCREEN_PROCESS.kill()
	window.show()

	QtGui.QApplication.instance().exec_()
	sys.stdout.close()

if __name__ == '__main__':

	# run with logging enabled, broadcast log and show LogWindow
	# -log_broadcast -loglevel DEBUG -logwindow

	# run withlogging enabled and print to StdOut
	# -log_print -loglevel DEBUG

	run()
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
