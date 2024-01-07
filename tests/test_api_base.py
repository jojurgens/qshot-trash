# -*- coding: utf-8-*-

import os, sys
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import qshot
import qshot.sql.model_sqlite as m
import qshot.api._base as base
from qshot.lib.qdebug.helpers import assert_raises

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)


class test_Api_Resolve(unittest.TestCase):

	def test_resolve_one_entity(self):
		pr1 =  m.Project('big_buck_bunny')
		pr2 =  m.Project('some_movie')
		rabbit = m.Asset('rabbit', project=pr1)
		rabbit2 = m.Asset('rabbit', project=pr2)
		pr1.add_to_session()
		pr2.add_to_session()
		#pr1.commit()

		prj1 = base.resolve_one('Project', 'big_buck_bunny')
		prj2 = base.resolve_one('Project', pr1.id)
		prj3 = base.resolve_one('Project', pr1)

		assert prj1 is prj2 is prj2

		assert_raises(qshot.exc.NothingFoundError, base.resolve_one, 'Asset', 'booger')
		assert_raises(qshot.exc.FindOneError, base.resolve_one, 'Asset', 'rabbit')
		assert base.resolve_one('Asset', 'rabbit', 'big_buck_bunny') == rabbit
		assert base.resolve_one('Asset', 'rabbit', 'some_movie') == rabbit2


	def test_resolve_user(self):
		usr = m.User(firstname='Jo', lastname='Jurgens',
		             name='Jo Jurgens', shortname='Jo',
		             email='jo@qvisten.no')
		usr.add_to_session(commit=True)

		# note: Stupid SqLite is case sensitive, unlike MySql
		usr1 = base.resolve_one('User', 'Jo')
		usr2 = base.resolve_one('User', 'Jo Jurgens')
		usr3 = base.resolve_one('User', 'jo@qvisten.no')
		assert usr1 is usr2 is usr3


	def test_resolve_table(self):
		'''Assert that calling base.resolve_table with a class, instance or string
		(equivalent to Class.__tablename__) all resolve the correct class'''

		assert base.resolve_table(m.Asset) == m.Asset
		assert base.resolve_table(m.Asset(code='xxx')) == m.Asset
		assert base.resolve_table('Asset')== m.Asset

		class Monkey1(object):
			pass
		class Monkey2(object):
			__tablename__ = 'Monkey2'


		assert_raises(TypeError, base.resolve_table, Monkey1)
		base.resolve_table(Monkey2)

		assert_raises(KeyError, base.resolve_table, 'Skakk')
		assert_raises(TypeError, base.resolve_table, 123)


	def test_resolve_columns(self):
		"""Assert that base.resolve_columns returns an InstrumentedAttribute"""
		a = base.resolve_columns(m.Shot, 'code')
		assert a.key == 'code'

		a = base.resolve_columns('Shot', 'code')
		assert a.key == 'code'

		a = base.resolve_columns(m.Shot, a)
		assert a.key == 'code'

		b = base.resolve_columns(m.Shot, ['code','id', m.Shot.title])
		assert [b[0].key, b[1].key, b[2].key] == ['code','id','title']

		c = base.resolve_columns(m.Shot, m.Shot.code)
		assert c.key=='code'


if __name__=='__main__':
	unittest.main()