import os, sys

sys._DONT_REROUTE_STDOUT = True
sys.FORCE_ERRORLOGGER = True
import _qshot_bootstrap

del sys._DONT_REROUTE_STDOUT
del sys.FORCE_ERRORLOGGER

if __name__=='__main__' and (_qshot_bootstrap.MAC or _qshot_bootstrap.FAKE_MAC):
	os.environ['QSHOT_REST'] = '1'
	os.environ['QSHOT_REST_NO_SQLA'] = '1'

import _init_qt

if __name__=='__main__':
	sys.argv.extend(['-log_broadcast', '-loglevel', 'DEBUG'])
	qapp, splashscreen = _init_qt.show_qshot_splashscreen(
		'qclock', max_dimensions = [500, 600]
	)

	if sys.platform=='darwin':
		import qshot.icons2 as qicons
		qapp.setWindowIcon(qicons.launcher.clock.QIcon)
		qapp.setApplicationDisplayName('QClock')

	_qshot_bootstrap._DONT_REROUTE_STDOUT = True

	from qshot.apps.qclock.__main__ import run

	_qshot_bootstrap.setup_logging_output(name='qclock', attach_error_reporter=True)
	run(splashscreen)