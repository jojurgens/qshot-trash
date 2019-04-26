"""
Runs various test function that are spread out throgh the Qshot code.
These are not full fledged tests yet, but we should still run them.
Note that these all work against the production database, not a fake SqLite db,
so care should be taken not to change or add any data with these tests.
Several tests also require the Qvisten file server to be avilable
"""

import unittest

class test_stuff(unittest.TestCase):

	def test_context(self):
		import qshot.context
		qshot.context._test()

	def test_timecode(self):
		import qshot.lib.edl.timecode as tc
		tc.test()

	def test_timecode_docs(self):
		import qshot.lib.edl.timecode as tc
		import doctest
		dtest = doctest.DocTestSuite(tc)
		dtest.debug()

if __name__=='__main__':
	unittest.main(verbosity=2)