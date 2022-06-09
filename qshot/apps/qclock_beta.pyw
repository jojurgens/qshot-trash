from __future__ import absolute_import
import os, sys, time, datetime

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	#try:
	#	import _init_qt
	#	_qapp, _splashscreen = _init_qt.show_qshot_splashscreen('qclock_beta.jpg')
	#except:
	#	_splashscreen = None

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

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)
loggers.addSocketHandler(qslog)
if 'dev' not in __file__:
	loggers.addStdoutHandler(qslog, format_template='%(levelname)5s %(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')

if 'dev' not in __file__:
	try:
		import _qshot_bootstrap
		LOGDIR = os.path.join(_qshot_bootstrap.PACKAGE_ROOT, 'logs', 'qclock')
		if not os.path.exists(LOGDIR):
			os.makedirs(LOGDIR)
		NOW = datetime.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')

		QSHOT_OUTPUT = LOGDIR + '/%s_QCLOCK_OUTPUT.txt' % NOW
		sys.stdout = open(QSHOT_OUTPUT, 'w')

		from qshot.lib.qdebug import Reporter
		rollbar = Reporter('qshot')
		rollbar.attach_rollbar()
	except:
		pass

def run():
	import qshot
	qshot._SHOW_NEW_QCLOCK_PAGE = True
	qshot._SHOW_OLD_QCLOCK_PAGE = False

	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])
	from qshot import __version__
	print('qshot %s' % __version__)

	from qshot.apps.qclock import config

	from qshot.apps.qclock import app, app_old
	app_class =  (app_old.QClockOld if qshot._SHOW_OLD_QCLOCK_PAGE
				  else app.QClock)
	qclock_app, window = app.window_factory(None, splashscreen=None,
											exec_=False, show=False,
											app_class = app_class)
	if _SPLASHSCREEN_PROCESS:
		_SPLASHSCREEN_PROCESS.kill()
	window.show()

	QtGui.QApplication.instance().exec_()
	sys.stdout.close()

if __name__ == '__main__':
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
