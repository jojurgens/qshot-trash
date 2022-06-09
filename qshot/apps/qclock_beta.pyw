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
	import subprocess
	splashscript = __file__.split('apps')[0] + '/apps/qclock/gui/splashscreen.py'
	process = subprocess.Popen(r'python ' + splashscript,
							   stdout=subprocess.PIPE, shell=False,
							   creationflags=0x08000000)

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


if __name__ == '__main__':
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])
	from qshot import __version__
	print('qshot %s' % __version__)

	from qclock import config
	config.SHOW_NEW_QCLOCK_PAGE = True
	config.SHOW_OLD_QCLOCK_PAGE = True

	from qclock import app, app_old
	app_class =  (app_old.QClockOld if config.SHOW_OLD_QCLOCK_PAGE
				  else app.QClock)
	qclock_app, window = app.window_factory(None, splashscreen=None,
											exec_=False, show=False,
											app_class = app_class)
	process.kill()
	window.show()

	QtGui.QApplication.instance().exec_()
	#os.killpg(os.getpgid(process.pid), signal.SIGTERM)
	sys.stdout.close()