# -*- coding: utf-8-*-

import unittest
import database_config
import qshot.sql.model_sqlite as m
#import qshot.sql.model as m
import qshot.sql.events 
#qshot.sql.events.NO_EVENTS2 = True
import qshot.api._base as api_base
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
		children = [self.shot2, self.shot3]
		self.shot1.children = children
		for s in children:
			assert s.parent_id is None
			assert '"children":' in s._cache_parent_child  
			
		self.shot1.commit()
		print 1, self.shot1._cache_parent_child
		print 2, self.shot2._cache_parent_child  
		print 3, self.shot3._cache_parent_child
		#self.shot1.children = [self.shot2]
		for s in children:
			assert s.parent_id == self.shot1.id
			#assert s._cache_parent_child == ''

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

		self.shot1.children = [self.shot2]
		assert self.shot2.parent == self.shot1
		assert self.shot3.parent is None

		assert '"children":' in self.shot1._cache_parent_child
		assert '"children":' in self.shot2._cache_parent_child
		assert self.shot3._cache_parent_child == ''
		
##		##self.shot1.commit()
##		
##		#shots = m.Shot.find(m.Shot.project_id==self.project.id)
##		#children = shots[0].children
##		assert sorted([s.id for s in self.shot1.children]) == [self.shot2.id,self.shot3.id]
##
##		assert self.shot1._cache_parent_child == self.shot2._cache_parent_child \
##		       == self.shot3._cache_parent_child
##
##
##
##		self.shot2.parent = None
##		assert len(self.shot1.children)==1 and self.shot1.children[0]==self.shot3
##		daddy
def run():
	run_test(test_Shot2shot)

if __name__=='__main__':
	run()