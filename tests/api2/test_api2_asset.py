# -*- coding: utf-8-*-

import os, sys, unittest

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap
_bootstrap.unittesting_bootstrap()
_setup_testdata.create_current_user()
sys.path.pop(0)


import qshot
import qshot.core.exceptions
import qshot.sql.session
import qshot.sql.model as m
if 'api2' in __file__:
	import qshot.api2 as api
else:

	import qshot.api as api
from qshot.lib.qdebug.helpers import assert_raises

SESSION = {}

class test_Api_Asset(unittest.TestCase):

	def __init__(self, x):
		super(test_Api_Asset, self).__init__(x)

	def test_MYSQL_assets_w_same_code(self):
		"""Assert that we can't create multiple assets on same project with same code"""
		prj = m.Project('a')
		prj.add_to_session()
		prj.commit() # project must be comitted in order to check uniqueness. Probably stupid

		ass1 = api.asset.create_asset('fish', project=prj, commit=True)
		ass2 = api.asset.create_asset('fish2', project=prj, commit=True)
		prj.commit()
		try:
			ass3 = api.asset.create_asset('fish', project=prj)
			raise Exception('Shoulda raised')
		except qshot.core.exceptions.UniqueNameError:
			return
		raise Exception('Shoulda raised')

if __name__=='__main__':
	unittest.main()