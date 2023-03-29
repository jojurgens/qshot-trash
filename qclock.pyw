import os, sys, time

if os.name == 'posix':
	os.environ['QSHOT_REST'] = '1'
	os.environ['QSHOT_REST_NO_SQLA'] = '1'

import _qshot_bootstrap
import _init_qt

if __name__=='__main__':
	sys.argv.extend(['-testdb',
					 '-log_broadcast',
					 '-loglevel', 'DEBUG',
					 ])
	qapp, splashscreen = _init_qt.show_qshot_splashscreen('qclock',
														  max_dimensions = [500, 600])

	from qshot.apps.qclock.__main__ import run
	run(splashscreen)