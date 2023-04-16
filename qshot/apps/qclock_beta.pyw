import os, sys, time

if os.name == 'posix':
	os.environ['QSHOT_REST'] = '1'
	os.environ['QSHOT_REST_NO_SQLA'] = '1'

if __name__=='__main__':
	sys.argv.extend([
		'-log_broadcast',
		 '-loglevel', 'DEBUG'
	])

	if not os.path.exists(__file__) and os.curdir=='.':
		print('* __file__', __file__)
		print('* curdir:', os.curdir)
		rootdir = os.path.abspath('.')
		print('* abspath:', os.curdir)
	else:
		rootdir = os.path.dirname(__file__)

	import imp
	while os.path.basename(rootdir) != 'qshot':
		print(rootdir)
		rootdir = os.path.dirname(rootdir)
	imp.load_module('startup',
					*imp.find_module('startup', [rootdir])).startup()


	import _qshot_bootstrap
	import _init_qt
	qapp, splashscreen = _init_qt.show_qshot_splashscreen('qclock',
														  max_dimensions = [500, 600])

	if sys.platform=='darwin':
		import qshot.icons2 as qicons
		qapp.setWindowIcon(qicons.launcher.clock.QIcon)

	from qshot.apps.qclock.__main__ import run
	run(splashscreen)