# -*- coding: utf-8-*-

import os
import sys
import unittest

import _qshot_bootstrap
_qshot_bootstrap.setup_test_environment()

import qshot
import qshot.core.exceptions
import qshot.sql.model_sqlite as m
import qshot.sql.base as base
import qshot.api as api
from qshot.api import _base as api_base
from qshot.lib.qdebug.helpers import assert_raises, run_test

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

SESSION = {}

class test_Api_Asset(unittest.TestCase):
	"""Rendunant tests - this hsould be part"""

	def __init__(self, x):
		super(test_Api_Asset, self).__init__(x)
		self.startSession()


	def startSession(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add default test data.

		We don't need to run this with every test method; only after running
		methods that change the data"""
		if qshot.database_config().sqlite:
			SESSION['session'] = m.set_sqlite_session()
		_setup_testdata.create_current_user()

		SESSION['data'] = _setup_testdata.project_seq_shots(commit=False)
		_setup_testdata.shots_with_tasks(SESSION['data'], commit=False)
		_setup_testdata.assets_with_tasks(SESSION['data'], commit=False)
		_setup_testdata.takes_with_versions(SESSION['data'], commit=True)

	def test_MYSQL_assets_w_same_code(self):
		"""Assert that we can't create multiple assets on same project with same code"""
		#if database_config().DATABASE == 'sqlite':
		#	print 'Skip test_MYSQL_assets_w_same_code() - using SqLite'
		#elif not database_config().mysql_test_database:
		#	print 'Skip test_MYSQL_assets_w_same_code() - using production database'
		#	return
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


def run():
	run_test(test_Api_Asset)

if __name__=='__main__':
	run()