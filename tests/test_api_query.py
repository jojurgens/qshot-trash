# -*- coding: utf-8-*-
from __future__ import print_function


import os, sys
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import qshot.api
import qshot.sql
import qshot.sql.model_sqlite as m
import qshot.api as api
import qshot.api.query_condition as query_condition
import qshot.api.query_helpers as query_helpers
from qshot.lib.qdebug.helpers import assert_raises, run_test

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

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
		q = api._fnd('Shot', ['code','startswith','a'], project=prj)
		assert "code LIKE 'a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc']

		q = api._fnd('Shot', ['code','not_startswith','a'], project=prj)
		assert "code NOT LIKE 'a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['bac', 'bc', 'c']

		q = api._fnd('Shot', ['code','contains','a'], project=prj)
		assert "code LIKE '%a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc', 'bac']

		q = api._fnd('Shot', ['code','not_contains','a'], project=prj)
		assert "code NOT LIKE '%a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['bc', 'c']

		q = api._fnd('Shot', [['code','endswith','c'],
		                     ['project_id','is', prj]], project=prj)
		assert "code LIKE '%c'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['abc', 'bac', 'bc', 'c']

		q = api._fnd('Shot', [['code','not_endswith','c']], project=prj)
		assert "code NOT LIKE '%c'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab']

	def test_pass_project_and_fancyfilters(self):
		prj = self.project
		fltr = ['code','is','abc']
		q1 = api._fnd('Shot', fltr, project = prj)
		q2 = api._fnd('Shot', [fltr], project = prj)
		q3 = api._fnd('Shot', fltr, project = prj.id)
		q4 = api._fnd('Shot', fltr, project = {'id': prj.id})
		q5 = api._fnd('Shot', [fltr, ['project_id','is',prj.id]], project = {'id': prj.id})

		q6 = api._fnd('Shot', fltr, project = prj.code)
		q7 = api._fnd('Shot', [fltr, ['project_id','is',prj.id]], project = prj.code)

		for q in (q1, q2, q3, q4, q6, q7):
			querystr = ('WHERE `Shot`.retired = 0 '\
						'AND `Shot`.code = \'abc\' '
						'AND `Shot`.project_id = %i ORDER BY `Shot`.code') % prj.id
			if qshot.sql.SQA_1_4:
				querystr = ("WHERE `Shot`.retired = false AND `Shot`.code = 'abc' AND `Shot`.project_id = %i" % prj.id)
			assert querystr in q._queryset.format_query()
		#for q in (q6, q7):
		#	assert 'AND `Shot`.code = \'abc\' AND `Shot`.project_id = %i' % prj.id \
		#	       in q._queryset.format_query()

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

class Test_OrderBy(unittest.TestCase):
	_xx = api.query.QuerySet.order_by
	def setUp(self):
		self.project = m.Project('prj')
		m.Shot('s4', title='123', project=self.project)
		m.Shot('s1', title='eg',  project=self.project)
		m.Shot('s3', title='abc', project=self.project)
		m.Shot('s5', title='012', project=self.project)
		m.Shot('s6', title='ABC', project=self.project)
		m.Shot('s2', title='ABC', project=self.project)
		self.project.add_to_session(True)

	def test_default_sort(self):
		shots = api.find('Shot', project_id=self.project.id)
		assert [s.code for s in shots] == ['s1', 's2', 's3', 's4', 's5', 's6']

	def test_order_by(self):
		shots = api.find('Shot', project_id=self.project.id,
						 order_by='title')
		assert [s.code for s in shots] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots2 = api.find('Shot', project_id=self.project.id,
						 order_by=('title',))
		assert [s.code for s in shots2] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots3 = api.find('Shot', project_id=self.project.id,
						 order_by=('title','id'))
		assert [s.code for s in shots3] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots4 = api.find('Shot', project_id=self.project.id,
						 order_by=('title','code'))
		assert [s.code for s in shots4] == ['s5', 's4',
											's2', 's6',  # !d
											's3', 's1']

	def test_order_by_asc_desc(self):
		shots1 = api.find('Shot', project_id=self.project.id,
						 order_by=('title','asc'))
		assert [s.code  for s in shots1] == ['s5', 's4', 's6', 's2', 's3', 's1']
		assert [s.title for s in shots1] == ['012', '123', 'ABC', 'ABC', 'abc', 'eg']
		assert 'ORDER BY `Shot`.title ASC' in shots1._queryset.format_query()

		shots2 = api.find('Shot', project_id=self.project.id,
						 order_by=('title','desc'))
		print([str(s.title) for s in shots2])
		assert [s.title for s in shots2] == ['eg', 'abc', 'ABC', 'ABC', '123', '012']
		assert [s.code for s in shots2] == ['s1', 's3', 's6', 's2', 's4', 's5']
		assert 'ORDER BY `Shot`.title DESC' in shots2._queryset.format_query()

		shots3 = api.find('Shot', project_id=self.project.id,
						 order_by=(('title','desc'), 'code'))
		assert [s.code for s in shots3] == ['s1', 's3', 's2', 's6', 's4', 's5']
		assert shots3._queryset.format_query().endswith('ORDER BY `Shot`.title DESC, `Shot`.code')

		shots4 = api.find('Shot', project_id=self.project.id,
						 order_by=(('title','desc'), ('code', 'desc')))
		assert [s.title for s in shots4] == ['eg', 'abc', 'ABC', 'ABC', '123', '012']
		assert [s.code  for s in shots4] == ['s1', 's3',  's6', 's2', 's4', 's5']
		assert shots4._queryset.format_query().endswith('ORDER BY `Shot`.title DESC, `Shot`.code DESC')

	def test_instrumented_attributes(self):
		api.query.QuerySet.order_by
		from qshot.lib.qdebug import wing
		wing()
		shots1 = api.find('Shot', project_id=self.project.id,
						 order_by=m.Shot.title)
		assert [s.code  for s in shots1] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots2a = api.find('Shot', project_id=self.project.id,
						 order_by=(m.Shot.title, 'desc'))
		assert [s.code for s in shots2a] == ['s1', 's3', 's6', 's2', 's4', 's5']

		shots2b = api.find('Shot', project_id=self.project.id,
						 order_by=(m.Shot.title.desc()))
		assert [s.code for s in shots2b] == ['s1', 's3', 's6', 's2', 's4', 's5']


		shots3 = api.find('Shot', project_id=self.project.id,
						 order_by=(m.Shot.title.desc(), 'code'))
		assert [s.code for s in shots3] == ['s1', 's3', 's2', 's6', 's4', 's5']

		shots4 = api.find('Shot', project_id=self.project.id,
						 order_by=(m.Shot.title.desc(), m.Shot.code.desc()))
		assert [s.title for s in shots4] == ['eg', 'abc', 'ABC', 'ABC', '123', '012']
		assert [s.code  for s in shots4] == ['s1', 's3',  's6', 's2', 's4', 's5']
		assert shots4._queryset.format_query().endswith('ORDER BY `Shot`.title DESC, `Shot`.code DESC')

	def test_stupid_input(self):
		# stupid input:
		assert_raises(qshot.exc.FilterError, api.find,
					  'Shot', project_id=self.project.id,
					  order_by=(m.Shot.title.desc(), 'asc'))

		assert_raises(qshot.exc.FilterError, api.find,
					  'Shot', project_id=self.project.id,
					  order_by=('', None, 'title'))

class Test_GroupBY(unittest.TestCase):

	def test_assetInfo(self):
		project = m.Project(
			'prjA',
			assets = [
				m.Asset(code='ass1a', type='a1', subtype='bar'),
				m.Asset(code='ass1b', type='a2', subtype='foo'),
				m.Asset(code='ass1c', type='a3', subtype= None),
			]
		)
		project.add_to_session(True)

		from qshot.entities.asset.page.asset_columns import _get_asset_columnvalues
		assert _get_asset_columnvalues('subtype', project.id) == ['bar', 'foo']


if __name__=='__main__':
	unittest.main()
