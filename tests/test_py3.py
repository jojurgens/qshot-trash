import unittest
import warnings
import datetime as dt
import os, sys

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap
_bootstrap.unittesting_bootstrap(sqlite=False)
from .test_api_note import THUMBNAIL
from .test_api_task import _setupLotsOfTasks
sys.path.pop(0)

import qshot
import qshot.api as api
import qshot.api.note as api_note
from qshot.api import _fnd
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import assert_raises, run_test
from qshot.api._base import Operators as op


class TestVariousStuff(unittest.TestCase):

	def test_api_cache2(self):
		qshot.api.cache._test2()

		
class test_Api_Note(unittest.TestCase):
	def test_create_basic(self):
		project = m.Project('prj')
		project.add_to_session() # @session-bind-bug
		ass = m.Asset('ass', project=project, _thumbnail=THUMBNAIL)

		note1 = api_note.create(subject='unittest', author='unittest', assets=ass, commit=False)
		assert note1.project is project
		assert note1.assets == [ass]
		assert not note1.tasks
		assert note1.linked_entity_type == 'Asset'
		assert note1.link_code == 'ass'
		
		
class TestApi_task__old_test(unittest.TestCase):
	def setUp(self):
		_setupLotsOfTasks(self)

	def test_change_link_type(self):
		task = api._create_task(self.assets['ass1'], step='DingDong', commit=True)
		assert task.id is not None
		assert task.link_type == 'Asset'

		task.asset = None
		assert task.link_type == 'Asset' # link_type isnt changed, should it?

		task.asset = self.assets['ass2']
		assert task.link_type == 'Asset'

		task.shot = self.shots['s1']
		assert task.link_type == 'Asset' # link_type still not changed, it definitively should

if __name__=='__main__':
	run()