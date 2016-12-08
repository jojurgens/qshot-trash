# -*- coding: utf-8-*-

import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import database_config
import qshot.sql.model_sqlite as m
import qshot.sql.base as base
import qshot.sql.events as events
import qshot.api as api
api_asset = api.asset
import qshot.api._base as api_base
from qshot.lib.helpers import assert_raises, run_test

class test_Api_Asset(unittest.TestCase):

	def test_MYSQL_assets_w_same_code(self):
		"""Assert that we can't create multiple assets on same project with same code"""
		if database_config.DATABASE == 'sqlite':
			print 'Skip test_MYSQL_assets_w_same_code() - using SqLite'
		elif not database_config.mysql_test_database:
			print 'Skip test_MYSQL_assets_w_same_code() - using production database'
			return
		events.NO_EVENTS2 = True
		prj = m.Project('a')
		prj.add_to_session()
		prj.commit() # project must be comitted in order to check uniqueness. Probably stupid

		ass1 = api_asset.create('fish', project=prj, commit=True)
		ass2 = api_asset.create('fish2', project=prj, commit=True)
		prj.commit()
		try:
			ass3 = api_asset.create('fish', project=prj)
			raise Exception('Shoulda raised')
		except api_base.UniqueNameError:
			return
		raise Exception('Shoulda raised')


	def test_AssetCache(self): # unittest 237239
		"""Silly test, just test that it doesn't fail"""
		from qshot.api.asset import AssetCache
		c = AssetCache()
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
		projectA.assets[0].technique = 'pinscreen'
		projectA.assets[1].technique = 'pinscreen'
		projectB.assets[1].technique = 'knitting'
		projectA.commit()

		get_projects_with_subtypes = c.get_projects_with_subtypes()
		assert get_projects_with_subtypes == ['prjA']

		get_projects_with_descriptions = c.get_projects_with_descriptions()
		assert get_projects_with_descriptions == ['prjB']

		get_subtypes = c.get_subtypes()
		assert get_subtypes == ['x', 'y', 'z']

		get_techniques = c.get_techniques()
		assert get_techniques == ['knitting', 'pinscreen']

		projectA_assets = c.get_assets_in_project('prjA')
		projectB_assets = c.get_assets_in_project('prjB')

		assert [c['code'] for c in projectA_assets] == ['a1', 'a2', 'a3']
		assert [c['code'] for c in projectB_assets] == ['b1', 'b2', 'b3']

		c = AssetCache()
		c.clear()
		projectA_assets2 = c.get_assets_in_project(projectA.id)
		projectB_assets2 = c.get_assets_in_project(projectB.id)

		assert [c['code'] for c in projectA_assets] == ['a1', 'a2', 'a3']
		assert [c['code'] for c in projectB_assets] == ['b1', 'b2', 'b3']


def run():
	run_test(test_Api_Asset)

if __name__=='__main__':
	run()