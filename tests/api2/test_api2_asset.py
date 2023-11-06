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
import qshot.sql.base as base
if 'api2' in __file__:
	import qshot.api2 as api
	import qshot.api2._base as api_base
	from qshot.api2.asset import AssetInfo
else:

	import qshot.api as api
	import qshot.api._base as api_base
	from qshot.api.asset import AssetInfo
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


	def test_AssetInfo(self): # unittest 237239
		"""Silly test, just test that it doesn't fail"""
		_setup_testdata.start_session(create_stuff=False)

		c = AssetInfo()
		projectA, projectB = m.Project('prjA'), m.Project('prjB')
		def ass(project, code, subtype=None, description=None):
			a = m.Asset(code,
			            project=project,
			            subtype=subtype,
			            description=description)
			a.add_to_session()
			return a
		projectA.assets = [ass(projectA, 'a1','x'),
		                   ass(projectA, 'a2','y'),
		                   ass(projectA, 'a3','z')]
		projectB.assets = [ass(projectB, 'b1',None,'x'),
		                   ass(projectB, 'b2',None,'y'),
		                   ass(projectB, 'b3',None,'z')]
		projectA.commit()

		get_projects_with_subtypes = c.get_projects_with_subtypes()
		assert get_projects_with_subtypes == ['prjA']

		get_projects_with_descriptions = c._get_projects_with_descriptions()
		assert get_projects_with_descriptions == ['prjB']

		get_subtypes = c.get_subtypes()
		assert get_subtypes == ['x', 'y', 'z']

		projectA_assets = c._get_assets_in_project('prjA')
		projectB_assets = c._get_assets_in_project('prjB')

		assert [c['code'] for c in projectA_assets] == ['a1', 'a2', 'a3']
		assert [c['code'] for c in projectB_assets] == ['b1', 'b2', 'b3']

		c = AssetInfo()
		c.clear()
		projectA_assets2 = c._get_assets_in_project(projectA.id)
		projectB_assets2 = c._get_assets_in_project(projectB.id)

		assert [c['code'] for c in projectA_assets] == ['a1', 'a2', 'a3']
		assert [c['code'] for c in projectB_assets] == ['b1', 'b2', 'b3']

if __name__=='__main__':
	unittest.main()