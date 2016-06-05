# -*- coding: utf-8-*-

import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import qshot.lib.helpers as h
from qshot.lib.helpers import assert_raises, run_test



class test_Helpers(unittest.TestCase):
	def test_str_safe(self):
		assert h.str_safe('abc') == 'abc'
		assert h.str_safe('abc def') == 'abc_def'
		assert h.str_safe('abc, def') == 'abc__def'
		assert h.str_safe(u'Elkjøp').lower() == 'elkjop'
		assert h.str_safe(u'Elkjøp', scandinavian=False).lower() == 'elkjop'
		assert h.str_safe(u'Elkjøp', scandinavian=True).lower() == 'elkjoep'

	def test_natural_sort(self):
		data = 'a01 a002 a3 a0004a a05 a05.5 a06a a7a'.split(' ')
		assert h.natural_sort(data) == ['a01', 'a002', 'a3', 'a0004a', 'a05',
		                                'a05.5', 'a06a', 'a7a']

	def test_group_ranges(self):
		assert h.group_ranges([1,2,3,6,7,8,11]) == [[1, 2, 3], [6, 7, 8], [11]]

	def test_range_str(self):
		assert h.range_str([1,7], 11,12, [18,19,20]) == '1, 7, 11-12, 18-20'
		assert h.range_str([1,2,3,4,10,11,12]) == '1-4, 10-12'
		assert h.range_str(1,4, [2,3], [5, 11,10]) == '1-5, 10-11'
		assert h.range_str(1,6, [2,3], [5, [11,10]]) == '1-3, 5-6, 10-11'

##	def test_unicode_hack(self):
##		assert h.unicode_hack(u'Øgg') == '#gg'

def run():
	run_test(test_Helpers)

if __name__=='__main__':
	run()