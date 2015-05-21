# -*- coding: utf-8-*-

import unittest
import qshot.api
qshot.api.RETURN_TYPE = 2
import qshot.sql.model_sqlite as m
import qshot.api.find as ff
from qshot.lib.helpers import assert_raises, run_test


class test_Api_Query(unittest.TestCase):

	def test_like(self):
		"""Assert that we can't create multiple assets on same project with same code"""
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

		q = ff.find('Shot', ['code','startswith','a'])
		assert "code LIKE 'a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc']

		q = ff.find('Shot', ['code','not_startswith','a'])
		assert "code NOT LIKE 'a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['bac', 'bc', 'c']

		q = ff.find('Shot', ['code','contains','a'])
		assert "code LIKE '%a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab', 'abc', 'bac']

		q = ff.find('Shot', ['code','not_contains','a'])
		assert "code NOT LIKE '%a%'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['bc', 'c']

		q = ff.find('Shot', ['code','endswith','c'])
		assert "code LIKE '%c'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['abc', 'bac', 'bc', 'c']

		q = ff.find('Shot', ['code','not_endswith','c'])
		assert "code NOT LIKE '%c'" in  q._queryset.format_query()
		assert [s.code for s in q] == ['A', 'a', 'ab']

def run():
	run_test(test_Api_Query)

if __name__=='__main__':
	run()