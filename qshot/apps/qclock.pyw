from __future__ import absolute_import
import os, sys, imp, datetime

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '':
		_here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

	try:
		import _init_qt
		from qshot.apps.qclock2 import config
		_splashscreen = 'qclock_beta.jpg' if config.SHOW_BETA_DESIGN else 'schedule.jpg'
		_qapp, _splashscreen = _init_qt.show_qshot_splashscreen(_splashscreen)
	except:
		_splashscreen = None

if 'dev' in __file__:
	from qshot import loggers
	for logname in ('qshot.qclock', 'qshot.api'):
		log = loggers.getLogger('qshot.qclock')
		log.setLevel(loggers.NAG)
		loggers.addSocketHandler(log)
else:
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
	from qclock2.app import window_factory
	window_factory(splashscreen=_splashscreen)
	sys.stdout.close()