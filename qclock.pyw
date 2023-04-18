import os, sys, time

if os.name == 'posix':
	os.environ['QSHOT_REST'] = '1'
	os.environ['QSHOT_REST_NO_SQLA'] = '1'

import _qshot_bootstrap
import _init_qt

if __name__=='__main__':
	sys.argv.extend(['-log_broadcast',
					 '-loglevel', 'DEBUG'])
	if 'dev' in __file__.lower():
		sys.argv.append('-testdb')
	qapp, splashscreen = _init_qt.show_qshot_splashscreen('qclock',
														  max_dimensions = [500, 600])

	if sys.platform=='darwin':
		import qshot.icons2 as qicons
		qapp.setWindowIcon(qicons.launcher.clock.QIcon)
		qapp.setApplicationDisplayName('QClock')

	from qshot.apps.qclock.__main__ import run
	run(splashscreen)