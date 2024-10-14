# -*- coding: utf-8-*-
import os, sys
import unittest
from fnmatch import fnmatch

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
_setup_testdata.create_current_user()
sys.path.pop(0)

import qshot.sql.model as m
import qshot.sql.session
from qshot.lib.qdebug.helpers import assert_raises

if 'api2' in __file__:
	import qshot.api2 as api
	import qshot.api2.query_condition as query_condition
	import qshot.sql.session
	import qshot.api2.query_helpers as query_helpers
else:
	import qshot.api as api
	import qshot.api.query_condition as query_condition
	import qshot.api.query_helpers as query_helpers

def _make_funky_project():
	_setup_testdata.create_current_user()

	S = m.Shot
	prj = m.Project('prj')
	prj.add_to_session()
	shots = [
        S('abc', title='q', description='foo', project=prj),
        S('ab',  title='w', description='foo', project=prj),
        S('bc',  title='e', description='foo', project=prj),
        S('bac', title='r', description='bar', project=prj),
        S('c',   title='t', description='bar', project=prj),
        S('a',   title='y', description='bar', project=prj),
        S('A',   title='u', description='bar', project=prj)
    ]
	prj.commit()
	return prj

class test_Api_Query(unittest.TestCase):

	#def __init__(self, x):
	#	super(test_Api_Query, self).__init__(x)
	##	self.startSession()
    ##
	#def startSession(self):
	def setUp(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add some basic test data."""
		self._session = qshot.sql.session._setup_sqlite_session()
		_setup_testdata.create_current_user()
		self.project = _make_funky_project()
	"""
	def test_pass_project_and_fancyfilters(self):
		for q in (q1,q2,q3,q4):
			assert ('WHERE `Shot`.retired = 0 '\
			        'AND `Shot`.code = \'abc\' '
			        'AND `Shot`.project_id = %i ORDER BY `Shot`.code') % prj.id \
			       in q.format_query()
				querystr = ("WHERE `Shot`.retired = false AND `Shot`.code = 'abc' AND `Shot`.project_id = %i" % prj.id)
			assert querystr in q._queryset.format_query()
	"""

	def test_group_by(self):
		print('DISABLED test_group_by()')
		return
		shots = m.Shot.find()
		assert len(shots) == 7

		shots = api._fnd('Shot', qq_group_by=[m.Shot.description])
		assert len(shots) == 2
		assert len(api._fnd('Shot', qq_group_by=m.Shot.description)) == 2
		assert len(api._fnd('Shot', qq_group_by=['description'])) == 2
		assert len(api._fnd('Shot', qq_group_by='description')) == 2

	def test_order_by(self):
		import sqlalchemy
		titlesort = lambda shots: list([str(s.title) for s in shots])

		shots = api._fnd('Shot', qq_order_by=['title'])
		if sqlalchemy.__version__=='0.9.8':
			assert "ORDER BY title" in shots.format_query()
		else:
			assert "ORDER BY `Shot`.title" in shots.format_query()
		#assert titlesort(shots) == ['e', 'q', 'r', 't', 'u', 'w', 'y']

		# pass qq_order_by to api.Query
		assert titlesort(    api._fnd('Shot', qq_order_by=['title'])) \
		       ==  titlesort(api._fnd('Shot', qq_order_by=['title ASC'])) \
		       ==  titlesort(api._fnd('Shot', qq_order_by=['title ASC', 'project_id DESC'])) \
		       ==  titlesort(api._fnd('Shot', qq_order_by=[m.Shot.title])) \
		       ==  titlesort(api._fnd('Shot', qq_order_by=[m.Shot.title])) \
		       ==  titlesort(api._fnd('Shot', qq_order_by=[m.Shot.title.asc()])) \
		       == ['e', 'q', 'r', 't', 'u', 'w', 'y']

		assert titlesort(m.Shot.find(order_by='title')) \
			   == ['e', 'q', 'r', 't', 'u', 'w', 'y']

		# descending
		shots = api._fnd('Shot', qq_order_by=['title DESC'])
		assert fnmatch(shots.format_query(), '*ORDER BY *title* DESC')
		assert titlesort(shots) == ['y', 'w', 'u', 't', 'r', 'q', 'e']

		assert titlesort(api._fnd('Shot', qq_order_by=['title DESC'])) \
		       ==  titlesort(api._fnd('Shot', qq_order_by=['title DESC'])) \
		       ==  titlesort(api._fnd('Shot', qq_order_by=[m.Shot.title.desc()])) \
		       == ['y', 'w', 'u', 't', 'r', 'q', 'e']

		assert fnmatch(
			api._fnd('Shot', qq_order_by=['description', 'title dEsC']).format_query(),
			'*ORDER BY *description, *title DESC')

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
						 qq_order_by=['title'])
		assert [s.code for s in shots] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots2 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=('title',))
		assert [s.code for s in shots2] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots3 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=('title','id'))
		assert [s.code for s in shots3] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots4 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=('title','code'))
		assert [s.code for s in shots4] == ['s5', 's4',
											's2', 's6',  # !d
											's3', 's1']

	def test_order_by_asc_desc(self):
		shots1 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=[('title','asc')])
		assert [s.code  for s in shots1] == ['s5', 's4', 's6', 's2', 's3', 's1']
		assert [s.title for s in shots1] == ['012', '123', 'ABC', 'ABC', 'abc', 'eg']
		assert 'ORDER BY `Shot`.title ASC' in shots1._queryset.format_query()

		shots2 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=[('title','desc')])
		print([str(s.title) for s in shots2])
		assert [s.title for s in shots2] == ['eg', 'abc', 'ABC', 'ABC', '123', '012']
		assert [s.code for s in shots2] == ['s1', 's3', 's6', 's2', 's4', 's5']
		assert 'ORDER BY `Shot`.title DESC' in shots2._queryset.format_query()

		shots3 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=(('title','desc'), 'code'))
		assert [s.code for s in shots3] == ['s1', 's3', 's2', 's6', 's4', 's5']
		assert shots3._queryset.format_query().endswith('ORDER BY `Shot`.title DESC, `Shot`.code')

		shots4 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=(('title','desc'), ('code', 'desc')))
		assert [s.title for s in shots4] == ['eg', 'abc', 'ABC', 'ABC', '123', '012']
		assert [s.code  for s in shots4] == ['s1', 's3',  's6', 's2', 's4', 's5']
		assert shots4._queryset.format_query().endswith('ORDER BY `Shot`.title DESC, `Shot`.code DESC')

	def test_instrumented_attributes(self):
		api.query.QuerySet.order_by
		from qshot.lib.qdebug import wing
		wing()
		shots1 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=[m.Shot.title])
		assert shots1.format_query().endswith('ORDER BY `Shot`.title')
		assert [s.code  for s in shots1] == ['s5', 's4', 's6', 's2', 's3', 's1']

		shots2a = api.find('Shot', project_id=self.project.id,
						   qq_order_by=[(m.Shot.title, 'desc')])
		assert 'ORDER BY `Shot`.title DESC' in shots2a.format_query()
		assert [s.code for s in shots2a] == ['s1', 's3', 's6', 's2', 's4', 's5']

		shots2b = api.find('Shot', project_id=self.project.id,
						 qq_order_by=(m.Shot.title.desc(),))
		assert [s.code for s in shots2b] == ['s1', 's3', 's6', 's2', 's4', 's5']


		# edge case: User passing list of both expressions and strings
		# user shouldnt do that
		##shots3 = api.find('Shot', project_id=self.project.id,
		##				 qq_order_by=(m.Shot.title.desc(), 'code'))
		##assert [s.code for s in shots3] == ['s1', 's3', 's2', 's6', 's4', 's5']

		shots4 = api.find('Shot', project_id=self.project.id,
						 qq_order_by=(m.Shot.title.desc(), m.Shot.code.desc()))
		assert [s.title for s in shots4] == ['eg', 'abc', 'ABC', 'ABC', '123', '012']
		assert [s.code  for s in shots4] == ['s1', 's3',  's6', 's2', 's4', 's5']
		assert shots4._queryset.format_query().endswith('ORDER BY `Shot`.title DESC, `Shot`.code DESC')

	def test_stupid_input(self):
		# stupid input:
		assert_raises(qshot.exc.FilterError, api.find,
					  'Shot', project_id=self.project.id,
					  qq_order_by=[(m.Shot.title.desc(), 'asc')])

		assert_raises(qshot.exc.FilterError, api.find,
					  'Shot', project_id=self.project.id,
					  qq_order_by=('', None, 'title'))

class Test_GroupBy(unittest.TestCase):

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

class Test_query_helpers(unittest.TestCase):

	def test__searchstring_is_digits(self):
		if 'api2' in __file__:
			from qshot.api2.scratch import _searchstring_is_digits
		else:
			from qshot.api.scratch import _searchstring_is_digits
		assert _searchstring_is_digits('1')     == [1]
		assert _searchstring_is_digits('1,2')   == [1,2]
		assert _searchstring_is_digits('[1,2 ]')   == [1,2]
		assert _searchstring_is_digits('1 2')   == [] # too much magic otherwise
		assert _searchstring_is_digits('1\n2')  == [1,2]
		assert _searchstring_is_digits('1,\n2') == [1,2]
		assert _searchstring_is_digits('a,b')   == []

if __name__=='__main__':
	unittest.main()
