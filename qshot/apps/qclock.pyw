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
		_qapp, _splashscreen = _init_qt.show_qshot_splashscreen('schedule.jpg')
	except:
		_splashscreen = None

import qshot
qshot._SHOW_OLD_QCLOCK_PAGE = True
qshot._SHOW_NEW_QCLOCK_PAGE = False

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.INFO)
loggers.getLogger('qshot.apps').setLevel(loggers.NAG)
for logname in ('qshot.api', 'qshot.entities.qclock',
				'qshot.entities.taskwork', 'qshot.entities.work'):
	loggers.getLogger(logname).setLevel(loggers.DEBUG)
loggers.addSocketHandler(qslog)
loggers.addStdoutHandler(qslog, format_template='%(levelname)6s %(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')

if 'de2v' not in __file__.lower():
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
	from qclock import app_old
	from qclock import app # must go AFTER app_old
	app.window_factory(splashscreen=_splashscreen,
					   app_class=app_old.QClockOld)
	sys.stdout.close()