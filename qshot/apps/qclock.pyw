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
		                      'logs', 'qclock-1.0', now.strftime('%Y-%m-%d'))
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


if __name__ == '__main__':
	from qshot import __version__
	print('qshot %s' % __version__)
	from qclock import app_old
	from qclock import app # must go AFTER app_old
	app.window_factory(splashscreen=_splashscreen,
					   app_class=app_old.QClockOld)
	sys.stdout.close()