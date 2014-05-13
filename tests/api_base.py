# -*- coding: utf-8-*-

import unittest
from qshot.lib.helpers import assert_raises, run_test
import qshot.sql.config
qshot.sql.config.DATABASE = 'sqlite'
qshot.sql.config.IN_MEMORY = True

import qshot.api._base as base
import qshot.sql.model as m


class test_Api_base(unittest.TestCase):

	def test_resolve_entity(self):
		prj1 = base.resolve_entity('Project', 'big_buck_bunny')
		prj2 = base.resolve_entity('Project', prj1.id)
		prj3 = base.resolve_entity('Project', prj1)

		assert prj1 is prj2 is prj2

		assert_raises(base.FindNothing, base.resolve_entity, 'Asset', 'rabbitXXX')
		assert_raises(base.FindOneError, base.resolve_entity, 'Asset', 'rabbit')
		base.resolve_entity('Asset', 'rabbit', 'big_buck_bunny')

		usr1 = base.resolve_entity('User', 'jo')
		usr2 = base.resolve_entity('User', 'jo jurgens')
		assert usr1 is usr2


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

		b = base.resolve_columns(m.Shot, ['code','id', m.Shot.sg])
		assert [b[0].key,b[1].key,b[2].key] == ['code','id','sg']

		c = base.resolve_columns(m.Shot, m.Shot.code)
		assert c.key=='code'

def _run():
	run_test(test_Api_base)

if __name__=='__main__':
	_run()