from __future__ import absolute_import
import os, sys, datetime

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	try:
		import _init_qt
		_qapp, _splashscreen = _init_qt.show_qshot_splashscreen('qclock_beta.jpg')
	except:
		_splashscreen = None

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)
loggers.addSocketHandler(qslog)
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
	from qshot import __version__
	print('qshot %s' % __version__)
	from qclock import app, config
	config.SHOW_NEW_QCLOCK_PAGE = True
	config.SHOW_OLD_QCLOCK_PAGE = True

	app.window_factory(splashscreen=_splashscreen)
	sys.stdout.close()