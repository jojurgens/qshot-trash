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
		# this no good with sqlite
		qshot.api.cache._test2()

		
class test_Api_Note(unittest.TestCase):
	def test_create_basic(self):
		project = m.Project('prj')
		project.add_to_session() # @session-bind-bug
		ass = m.Asset('ass', project=project, _thumbnail=THUMBNAIL)

		note1 = api_note.create(subject='unittest', author='unittest',
								assets=ass, commit=False)
		assert note1.project is project
		assert note1.assets == [ass]
		assert not note1.tasks
		assert note1.linked_entity_type == 'Asset'
		assert note1.link_code == 'ass'

if __name__=='__main__':
	unittest.main(verbosity=1)