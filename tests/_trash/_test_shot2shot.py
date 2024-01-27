# -*- coding: utf-8-*-
import os
os.environ['QSHOT_SQLITE'] = 'True'

import unittest
import json
import warnings
import qshot.sql.model_sqlite as m
import qshot.sql.events
#qshot.sql.events.NO_EVENTS2 = True
from qshot.api import _base as api_base
from qshot.lib.helpers import assert_raises, run_test


class test_Shot2shot(unittest.TestCase):

	def setUp(self):
		self.project = m.Project('prj')
		self.shot1, self.shot2, self.shot3 = (m.Shot('s1', project=self.project),
		                                      m.Shot('s2', project=self.project),
		                                      m.Shot('s3', project=self.project))
		self.project.add_to_session()
		self.project.commit()


	def test_link_shots(self):
		warnings.warn('Duplicate Shot has not been fully ported to Qshot 3')
		return
		children = [self.shot2, self.shot3]
		self.shot1.children = children
		for s in children:
			assert s.parent_id is None
			assert '"children":' in s._cache_parent_child

		self.shot1.commit()
		##print 1, self.shot1._cache_parent_child
		##print 2, self.shot2._cache_parent_child
		##print 3, self.shot3._cache_parent_child
		#self.shot1.children = [self.shot2]
		for s in children:
			assert s.parent_id == self.shot1.id
			#assert s._cache_parent_child == ''

		for s in (self.shot1, self.shot2):
			jsondata = json.loads(s._cache_parent_child)
			assert jsondata == {'children': [{'code': 's2', 'id': self.shot2.id},
			                                 {'code': 's3', 'id': self.shot3.id}],
				                'parent': {'code': 's1', 'id': self.shot1.id}}

		assert self.shot2.parent == self.shot1
		assert self.shot3.parent == self.shot1

		assert '"children":' in self.shot1._cache_parent_child
		assert '"children":' in self.shot2._cache_parent_child
		assert '"children":' in self.shot3._cache_parent_child
		assert self.shot1._cache_parent_child \
		       == self.shot2._cache_parent_child \
		       == self.shot3._cache_parent_child
		assert sorted([s.id for s in self.shot1.children]) \
		       == [self.shot2.id,self.shot3.id]


		# unlink shots
		self.shot1.children = [self.shot2]
		assert self.shot2.parent == self.shot1
		assert self.shot3.parent is None
		assert self.shot3._cache_parent_child == ''

		for s in (self.shot1, self.shot2):
			jsondata = json.loads(s._cache_parent_child)
			assert jsondata == {'children': [{'code': 's2', 'id': self.shot2.id}],
				                'parent': {'code': 's1', 'id': self.shot1.id}}

	def test_1duplicate_shot(self):
		warnings.warn('Duplicate Shot has not been fully ported to Qshot 3')
		return
		from qshot.api import duplicate as dupe
		# api_duplicate.DuplicateShot(parent, code=childname)
		assert_raises(qshot.UniqueNameError,
		              dupe.DuplicateShot, self.shot1, code=self.shot1.code)

		s1b = dupe.DuplicateShot(self.shot1, code=self.shot1.code+'b')
		s1c = dupe.DuplicateShot(self.shot1, code=self.shot1.code+'c')
		s1b.execute()
		self.shot1.children = [s1b, s1c]
		s1b



def run():
	run_test(test_Shot2shot)

if __name__=='__main__':
	run()