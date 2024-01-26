import os, sys
if __name__=='__main__':
	sys.argv.extend(['-log_prints', '-loglevel', 'DEBUG'])

sys.FORCE_ERRORLOGGER = True # FixMe: use sys.argv for this

# Hack: Logging is inited automatically when _qshot_bootstrap is imported, so
# force some options by injecting args into sys.argv
sys.argv.extend(['-log_prints', '-loglevel', 'DEBUG'])

import _qshot_bootstrap

del sys.FORCE_ERRORLOGGER

if __name__=='__main__' and (_qshot_bootstrap.MAC or _qshot_bootstrap.FAKE_MAC):
	os.environ['QSHOT_REST'] = '1'
	os.environ['QSHOT_REST_NO_SQLA'] = '1'

import _init_qt

if __name__=='__main__':
	qapp, splashscreen = _init_qt.show_qshot_splashscreen(
		'qclock', max_dimensions = [500, 600]
	)

	if sys.platform=='darwin':
		import qshot.icons2 as qicons
		qapp.setWindowIcon(qicons.launcher.clock.QIcon)
		qapp.setApplicationDisplayName('QClock')

	# Don\t disable stdout, even when running with pythonw. Debug only
	# _qshot_bootstrap._DONT_REROUTE_STDOUT = True

	from qshot.apps.qclock.__main__ import run

	_qshot_bootstrap.setup_logging_output('qclock')
##	_qshot_bootstrap.attach_reporter('qclock')

	run(splashscreen)