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

	#from qshot import loggers, __version__
	#for logname in ('qclock', 'qshot.api'):
	#	log = loggers.getLogger(logname)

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
	from qclock import qclock_gui
	qclock_gui.show(splashscreen=_splashscreen)
	sys.stdout.close()