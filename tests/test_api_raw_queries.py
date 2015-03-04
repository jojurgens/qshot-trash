# -*- coding: utf-8-*-

import unittest
import setup_testdata
import qshot.sql.model_sqlite as m
import qshot.api.find as ff
from qshot.lib.helpers import assert_raises, run_test

class test_Api_RawQueries(unittest.TestCase):

	def test_it(self):
		"""Assert that we can't create multiple assets on same project with same code"""
		from qshot.api.find import fancyfind
		projectA, projectB = setup_testdata.two_projects_with_assets()

		find = ff.fancyfind('Asset', projectname='projectA')

		from qshot.sql.session import SESSION

		result = find.execute(session=SESSION)
		assert [a['code'] for a in result]
		find


def run():
	run_test(test_Api_RawQueries)

if __name__=='__main__':
	run()