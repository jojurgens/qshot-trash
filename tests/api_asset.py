# -*- coding: utf-8-*-

import unittest
from qshot.lib.helpers import assert_raises, run_test
import qshot.sql.config
qshot.sql.config.DATABASE = 'sqlite'
qshot.sql.config.IN_MEMORY = True

import database_config
import qshot.sql.model as m
import qshot.sql.base as base
import qshot.sql.events as events
import qshot.api._base as api_base
import qshot.api.asset as api_asset

class test_Api_asset(unittest.TestCase):
	def test_MYSQL_assets_w_same_code(self):
		if not database_config.mysql_test_database:
			print 'Abort; using production database'
			return

		events.NO_EVENTS = True
		prj = m.Project('a')
		prj.add_to_session()
		prj.commit() # project must be comitted in order to check uniqueness. Probably stupid

		ass1 = api_asset.create('fish', project=prj, commit=False)
		ass2 = api_asset.create('fish2', project=prj, commit=False)
		prj.commit()
		try:
			ass3 = api_asset.create('fish', project=prj)
			raise Exception('Shoulda raised')
		except api_base.UniqueNameError:
			return
		raise Exception('Shoulda raised')


	def _test_AssetCache(self):
		c = AssetCache()
		get_projects_with_subtypes = c.get_projects_with_subtypes()
		get_projects_with_descriptions = c.get_projects_with_descriptions()
		get_subtypes = c.get_subtypes()
		get_techniques = c.get_techniques()
		try:
			get_assets = c.get_assets('big_buck_bunny')
		except:
			print 'get_assets still rasing'

def _run():
	run_test(test_Api_asset)

if __name__=='__main__':
	_run()