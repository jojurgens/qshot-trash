#!/usr/bin/python
# -*- coding: utf-8-*-

from __future__ import print_function
import os
os.environ['QSHOT_SQLITE'] = 'True'

import unittest
import doctest
import os, sys
from random import randint
from qshot.lib.helpers import raises, run_test
from qshot.lib.qpath import Path1, Path2


class TestBackSlashes(unittest.TestCase):
	def setUp(self):
		self.wrongness = []
		
	def compare(self, cls, i, backslash, expect, *args):	
		if not args:
			print('')
			return
		result = cls(backslash=backslash, *args)
		happy = result.exactly(expect)
		print("{i:<3} {same:>10}{args:>20} {backslash:<10} {expect:<10} {result:<10}"
			  .format(same=str(happy), **locals()))
		if not result.exactly(expect):
			self.wrongness.append((i, args, backslash, expect, result))
		return result
	
	def _do_test(self, entries, qpath_version):
		print('')		
		cls = Path1 if qpath_version==1 else Path2
		for i, (args, bs, expect_old, expect_new) in enumerate(entries):
			if qpath_version==1:
				self.compare(Path1, i, None, expect_old, *args)
			else:
				self.compare(Path2, i, bs, expect_new, *args)

	# --------------------------------------------------------------------------	
	def _no_slashes_in_args(self):	
		skdskdjksjd = r'a\b' if os.name=='nt' else 'a/b'
		edkjekdjedc = r'a:\b' if os.name=='nt' else 'a/b'
		return [
			[('a', 'b'), Path2.bs_convert,   r'a/b', r'a/b'     ],
			[('a', 'b'), Path2.bs_force,     r'a/b', r'a\b'     ],
			[('a', 'b'), Path2.bs_preserve,  r'a/b', skdskdjksjd],
			[('a', 'b'), Path2.bs_smart,     r'a/b', r'a/b'     ],
			['','','', ''],                                         
			[('a:', 'b'), Path2.bs_convert,  r'a:b', r'a:/b'    ],
			[('a:', 'b'), Path2.bs_force,    r'a:b', r'a:\b'    ],
			[('a:', 'b'), Path2.bs_preserve, r'a:b', edkjekdjedc],
			[('a:', 'b'), Path2.bs_smart,    r'a:b', r'a:/b'    ],
			]		
	
	def test_Path1_no_slashes_in_args(self):
		entries = self._no_slashes_in_args()
		self._do_test(entries, 1)
		if self.wrongness:
			raise AssertionError('%i errors in %i attempts' % (len(self.wrongness), len(entries)))
	
	def test_Path2_no_slashes_in_args(self):
		entries = self._no_slashes_in_args()
		self._do_test(entries, 2)
		if self.wrongness:
			raise AssertionError('%i errors in %i attempts' % (len(self.wrongness), len(entries)))
	# --------------------------------------------------------------------------
		    
	def _starting_args_with_slash(self):
		ksjdkjskd = r'a\b' if os.name=='nt' else 'a/b'
		return [
		    [('a',  'b'),        Path2.bs_convert,      r'a/b'   ,  r'a/b'    ],                                                             
		    [('a',  '/b'),       Path2.bs_convert,      r'/b'    ,  r'a/b'    ],                                                             
		    [('/a', 'b'),        Path2.bs_convert,      r'/a/b'  ,  r'/a/b'   ],                                                        
		    [('a',  'b', '/c'),  Path2.bs_convert,      r'/c'    ,  r'a/b/c'  ],                                                         
		    [('a:',  'b', '/c'), Path2.bs_convert,      r'a:/c'  ,  r'a:/b/c' ],                                                          
		    ['','','',''],                                                                       
		    [('a',  'b'),        Path2.bs_preserve,     r'a/b'   ,   ksjdkjskd ],                                                           
		    [('a',  '/b'),       Path2.bs_preserve,     r'/b'    ,   r'a/b'    ],                                                       
		    [('a',  '\\b'),      Path2.bs_preserve,     r'\b'   ,   r'a\b'    ],                                                       
		    [('/a', 'b'),        Path2.bs_preserve,     r'/a/b'  ,   r'/a/b'   ],                                                        
		    [('a',  'b', '/c'),  Path2.bs_preserve,     r'/c' ,   r'a/b/c'  ],                                                         
		    [('a:',  'b', '/c'), Path2.bs_preserve,     r'a:/c',   r'a:/b/c' ],                                                          
		    [('a:',  'b', '\c'), Path2.bs_preserve,     r'a:\c',   r'a:\b\c' ],                                                         
		    ['','','',''],                                                                        
		    [('a',  'b'),        Path2.bs_force,        r'a/b'   ,   r'a\b'    ],                                                       
		    [('a',  '/b'),       Path2.bs_force,        r'/b'   ,   r'a\b'    ],                                                       
		    [('/a', 'b'),        Path2.bs_force,        r'/a/b'  ,   r'\a\b'   ],                                                        
		    [('a',  'b', '/c'),  Path2.bs_force,        r'/c' ,   r'a\b\c'  ],                                                         
		    [('a:',  'b', '/c'), Path2.bs_force,        r'a:/c',   r'a:\b\c' ],                                                          
		    ['','','',''],                                                                             
		    [('a',  'b'),        Path2.bs_smart,        r'a/b'   ,   r'a/b'    ],                                                       
		    [('a',  '/b'),       Path2.bs_smart,        r'/b'   ,   r'a/b'    ],                                                       
		    [('a',  '\\b'),      Path2.bs_smart,        r'\b'   ,   r'a\b'    ],                                                       
		    [('a:\\', '/b'),     Path2.bs_smart,        r'a:\b'  ,   r'a:\b'   ],                                                        
		    [('a',  'b', '/c'),  Path2.bs_smart,        r'/c' ,   r'a/b/c'  ],                                                         
		    [('a:',  'b', '/c'), Path2.bs_smart,        r'a:/c',   r'a:/b/c' ],                                                        
		    [(r'\\server\\foo\\\\\\bart\\',), Path2.bs_convert, r'\\server\\foo\\\\\\bart\\',  '//server/foo/bart/' ],                                                         
		    ]
	
	def test_Path1_starting_args_with_slash(self):
		entries = self._starting_args_with_slash()
		self._do_test(entries, 1)
		if self.wrongness:
			raise AssertionError('%i errors in %i attempts' % (len(self.wrongness), len(entries)))
	
	def test_Path2_starting_args_with_slash(self):
		entries = self._starting_args_with_slash()
		self._do_test(entries, 2)
		if self.wrongness:
			raise AssertionError('%i errors in %i attempts' % (len(self.wrongness), len(entries)))
			
			
	def test_slash_in_wrong_place(self):
		for i, (args, bs, expect) in enumerate([
	        [('a',  '/b'),        Path2.bs_convert, r'a/b'],
	        [('a',  '\\b'),       Path2.bs_convert, r'a/b'],
	        [('/a', 'b'),         Path2.bs_convert, r'/a/b'],
	        [('a',  'b', '/c'),   Path2.bs_convert, r'a/b/c'],
	        [('a:',  'b', '/c'),  Path2.bs_convert, r'a:/b/c'],

	        ]):
			self.compare(Path2, i,bs, expect, *args)
		if self.wrongness:
			raise AssertionError('%i errors in %i attempts' % (len(self.wrongness), i+1))

	# --------------------------------------------------------------------------	
	def _slash_in_wrong_place(self):
		return [
		    [('a',  '/b'),        Path2.bs_convert, r'/b'   , r'a/b'   ],
		    [('a',  '\\b'),       Path2.bs_convert, r'\b'   , r'a/b'   ],
		    [('/a', 'b'),         Path2.bs_convert, r'/a/b'  , r'/a/b'  ],
		    [('a',  'b', '/c'),   Path2.bs_convert, r'/c' , r'a/b/c' ],
		    [('a:',  'b', '/c'),  Path2.bs_convert, r'a:/c', r'a:/b/c']]	
	
	def test_Path1_slash_in_wrong_place(self):
		entries = self._slash_in_wrong_place()
		self._do_test(entries, 1)
		if self.wrongness:
			raise AssertionError('%i errors in %i attempts' % (len(self.wrongness), len(entries)))
	
	def test_Path2_slash_in_wrong_place(self):
		entries = self._slash_in_wrong_place()
		self._do_test(entries, 2)
		if self.wrongness:
			raise AssertionError('%i errors in %i attempts' % (len(self.wrongness), len(entries)))	
		
def run():
	run_test(TestBackSlashes)

if __name__=='__main__':
	unittest.main(verbosity=2)