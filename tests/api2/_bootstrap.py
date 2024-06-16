import os, sys

def unittesting_bootstrap(username='unittest-user', sqlite=True, testdb=False):
	dirname = os.path.dirname

	# fixme: Move fake pymel to test folder
	##here = dirname(__file__)
	##mock = os.path.normpath(here + '/_mock')
	##if mock not in sys.path:
	##	sys.path.insert(1, mock)

	root = dirname(dirname(__file__))
	if root=='':
		root = dirname(os.getcwd())

	if root not in sys.path:
		sys.path.insert(2, root)

	if testdb:
		os.environ['QSHOT_TEST_DB'] = '1'
		sqlite = False

	import _qshot_bootstrap
	_qshot_bootstrap.setup_test_environment(sqlite=sqlite)

	if 'api2' in __file__:
		import qshot
		qshot._API2 = True
		os.environ['UNITTEST_API2'] = 'True'
		from qshot.api2.cache import ProjectCache
	else:
		from qshot.api.cache import ProjectCache
	ProjectCache.clear()

	import qshot.sql.events as e
	e.NO_EVENTS2 = True

