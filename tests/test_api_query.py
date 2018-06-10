# -*- coding: utf-8-*-

import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import _setup_testdata
import qshot.api
qshot.api.RETURN_TYPE = 2
import qshot.sql.model_sqlite as m
import qshot.api as api
import qshot.api.query_condition as query_condition

from qshot.lib.helpers import assert_raises, run_test
_setup_testdata.create_current_user()

class test_Api_Query(unittest.TestCase):

	def __init__(self, x):
		super(test_Api_Query, self).__init__(x)
		S = m.Shot
		prj = m.Project('prj')
		prj.add_to_session()
		S('abc', project=prj)
		S('ab', project=prj)
		S('bc', project=prj)
		S('bac', project=prj)
		S('c', project=prj)
		S('a', project=prj)
		S('A', project=prj)
		prj.commit()
		self.project = prj

	def test_like(self):
		# this test doesnt belong here at all
		prj = self.project.id #['project_id','is',self.project.id]
		q = api.find('Shot', ['code','startswith','a'], project=prj)
		assert "code LIKE 'a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc']

		q = api.find('Shot', ['code','not_startswith','a'], project=prj)
		assert "code NOT LIKE 'a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['bac', 'bc', 'c']

		q = api.find('Shot', ['code','contains','a'], project=prj)
		assert "code LIKE '%a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc', 'bac']

		q = api.find('Shot', ['code','not_contains','a'], project=prj)
		assert "code NOT LIKE '%a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['bc', 'c']

		q = api.find('Shot', [['code','endswith','c'],
		                     ['project_id','is', prj]], project=prj)
		assert "code LIKE '%c'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['abc', 'bac', 'bc', 'c']

		q = api.find('Shot', [['code','not_endswith','c']], project=prj)
		assert "code NOT LIKE '%c'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab']

	def test_pass_project_and_fancyfilters(self):
		prj = self.project
		fltr = ['code','is','abc']
		q1 = api.find('Shot', fltr, project = prj)
		q2 = api.find('Shot', [fltr], project = prj)
		q3 = api.find('Shot', fltr, project = prj.id)
		q4 = api.find('Shot', fltr, project = {'id': prj.id})
		q5 = api.find('Shot', [fltr, ['project_id','is',prj.id]], project = {'id': prj.id})

		q6 = api.find('Shot', fltr, project = prj.code)
		q7 = api.find('Shot', [fltr, ['project_id','is',prj.id]], project = prj.code)

		for q in (q1,q2,q3,q4):
			assert ('WHERE `Shot`.retired = 0 '\
			        'AND `Shot`.code = \'abc\' '
			        'AND `Shot`.project_id = %i ORDER BY `Shot`.code') % prj.id \
			       in q._queryset.format_query()
		for q in (q6,q7):
			assert 'AND `Shot`.code = \'abc\' AND `Shot`.project_id = %i' % prj.id \
			       in q._queryset.format_query()

	def test_textsearch(self):
		# Quick and dirty test of text search - we will clean up that code buigtime and write separate tests for it
		S = m.Shot
		qvisten_shotnames = ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
		                     'q001.0_s002.0', 'q001.0_s003.0',  'q001.0_s004.0',
		                     'q001.0_s011.0', 'q001.0_s012.0',  'q001.0_s013.0',
		                     'q017.0_s001.0', 'q017.0_s001.5b', 'q017.0_s001.5', 'q017.0_s001.0']
		qvisten_shots = dict((code, S(code, project=self.project)) for code in qvisten_shotnames)

		shots = api.find('Shot', text_search='1 1', order_by='code')
		assert [s.code for s in shots] ==  ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5']

		assert api.find('Shot', text_search='1 1b', order_by='code') == []

		shots = api.find('Shot', text_search='q*b', order_by='code')
		assert [s.code for s in shots] ==  [u'q001.0_s001.0b', u'q017.0_s001.5b']

import sqlalchemy.sql.elements
class Test_ManyToOne(unittest.TestCase):
	def __init__(self, x):
		records = _setup_testdata.project_seq_shots(True)
		self.__dict__.update(records)
		super(Test_ManyToOne, self).__init__(x)

	def test__one_to_many_function(self):
		expression1 = query_condition._one_to_many(m.Shot, 'sequence', 'is',
		                                          [{'entity_type': 'Sequence', 'id': self.seq1.id}])
		assert str(expression1) == '"Shot".sequence_id = :sequence_id_1'
		assert expression1.right.value == self.seq1.id

		expression2 = query_condition._one_to_many(m.Shot, 'sequence', 'is',
		                                          {'entity_type': 'Sequence', 'id': self.seq1.id})
		assert str(expression2) == '"Shot".sequence_id = :sequence_id_1'
		assert expression2.right.value == self.seq1.id

		expression3 = query_condition._one_to_many(m.Shot, 'sequence', 'is', self.seq1.id)
		assert str(expression2) == '"Shot".sequence_id = :sequence_id_1'
		assert expression2.right.value == self.seq1.id

	def test_1many_to_many(self):
		1



##if is_m2o(E, field):
##
##(<class 'qshot.sql.model.Shot'>,
## 'sequence',
## 'is',
## [{'code': u'q012.0', 'entity_type': 'Sequence', 'id': 2615}])


def run():
	run_test(Test_ManyToOne)
	run_test(test_Api_Query)

if __name__=='__main__':
	run()