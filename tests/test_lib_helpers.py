# -*- coding: utf-8-*-

import unittest
import qshot.lib.helpers as h
from qshot.lib.helpers import assert_raises, run_test



class test_Helpers(unittest.TestCase):
	def test_str_safe(self):
		assert h.str_safe('abc') == 'abc'
		assert h.str_safe('abc def') == 'abc_def'
		assert h.str_safe('abc, def') == 'abc__def'
		assert h.str_safe(u'Elkjøp').lower() == 'elkjop'
		assert h.str_safe(u'Elkjøp', scandinavian=False).lower() == 'elkjoep'

def run():
	run_test(test_Helpers)

if __name__=='__main__':
	run()