import os, sys

def unittesting_bootstrap(username='unittest-user', sqlite=True):
	dirname = os.path.dirname

	# fixme: Move fake pymel to test folder
	##here = dirname(__file__)
	##mock = os.path.normpath(here + '/_mock')
	##if mock not in sys.path:
	##	sys.path.insert(1, mock)

	root = dirname(dirname(dirname(__file__)))
	if root=='':
		root = dirname(os.getcwd())

	if root not in sys.path:
		sys.path.insert(2, root)

	import _qshot_bootstrap
	_qshot_bootstrap.setup_test_environment(sqlite=sqlite)

	from qshot.api2.cache import ProjectCache
	ProjectCache.clear()

	import qshot.sql.events as e
	e.NO_EVENTS2 = True

