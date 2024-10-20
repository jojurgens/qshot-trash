"""
Runs various test function that are spread out throgh the Qshot code.
These are not full fledged tests yet, but we should still run them.
Note that these all work against the production database, not a fake SqLite db,
so care should be taken not to change or add any data with these tests.
Several tests also require the Qvisten file server to be avilable
"""
import os, sys
import unittest


os.environ['RUNNING_UNITTEST'] = 'True'
os.environ['MYSQL_UNITTEST'] = 'True'
# os.environ['QSHOT_TEST_DB'] = '1' 

sys.path.insert(0, os.path.dirname(__file__))
#import _bootstrap
#_bootstrap.unittesting_bootstrap(sqlite=False)

import unittest
import qshot.api.rest as rest1

class TestRest(unittest.TestCase):

	def test_find(self):
		args = {
			'entity_type': 'Project',
			'filters': [['code', 'is', 'big_buck_bunny']]
		}
		result1 = rest1.find(args)
		result2 = rest1.find(args)

		import pprint
		pprint.pprint(result1)
		for k in  ('qshot_version', 'fetched'):
			result1.pop(k)
			result2.pop(k)
		from qshot.lib.qdebug import compare_dicts
		compare_dicts(result1, result2)
		assert result1 == result2

if __name__=='__main__':
	unittest.main(verbosity=2)
