# -*- coding: utf-8-*-

from __future__ import print_function
import os, sys
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

if 'api2' in __file__:
	import qshot.api2 as api
	import qshot.api2.shot as api_shot
else:
	import qshot.api as api
	import qshot.api.shot as api_shot


class Test_api_ShotName(unittest.TestCase):
	# 21 s01*
	# 21 1* - not 10 11 2
	# 6.5
	TESTDATA = [
		['1*1'     ,  '1*1'      ,  [    '1*1',   ''],   '*1*1*'        ,['q100.0_s001.0'],
		                                                                 ['q001.0_s001.0', 'q001.0_s010.0']],
		['q1*s1'   ,  'q1*s1'    ,  [  'q1*s1',   ''],   '*1*1*'        ,['q100.0_s001.0'],
		                                                                 ['q001.0_s001.0', 'q001.0_s010.0']],
		['00*'     ,  '00*'      ,  [    '00*',   ''],   'q00*'         , None, None],
		['00*01*'  ,  '00*01*'   ,  [ '00*01*',   ''],   'q*01*'        , None, None],
		['00*s01*' ,  '00*s01*'  ,  ['00*s01*',   ''],   'q00*_s1*'     , None, None],
		['s*1.1'   ,  's*1.1'    ,  [  's*1.1',   ''],   '*s*1.1'       , None, None],
		['q1*s*1'  ,  'q1*s*1'   ,  [ 'q1*s*1',   ''],   'q1*_s*1.*'    , None, None],
		['q1*s1'   ,  'q1*s1'    ,  [  'q1*s1',   ''],   'q1*_s001*'    , None, None],
		['q*1 1'   ,  'q*1 1'    ,  [  'q*1 1',   ''],   'q*1.*_s001*'  , None, None],

		['s001'    ,  's001'     ,  [     '',    '1'],   '*s001*'       , ['q001.0_s001.0','q001.0_s001.1','q002.0_s001.0'],
		                                                                  ['q001.0','q001.0_s002.0']],
		['s1'      ,  's1'       ,  [     '',    '1'],   '*s001*'       , None, None],
		['q1s1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q1.1s1'  ,  'q1.1 s1'  ,  [  '1.1',    '1'],   'q001.1_s001*' , None, None],
		['q1 1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q1 s1'   ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q1_s1'   ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		[' q1 s1 ' ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q1_s1 '  ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q1__s1 ' ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q1_001'  ,  'q1 s001'  ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q01 s01' ,  'q01 s01'  ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['q1.2s1'  ,  'q1.2 s1'  ,  [  '1.2',    '1'],   'q001.2_s001*' , None, None],
		['q1.2 1'  ,  'q1.2 s1'  ,  [  '1.2',    '1'],   'q001.2_s001*' , None, None],
		['q1.2 1.1',  'q1.2 s1.1',  [  '1.2',  '1.1'],   'q001.2_s001.1', None, None],
		['q1 1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['1 1'     ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['1 s1'    ,  'q1 s1'    ,  [    '1',    '1'],   'q001*_s001*'  , None, None],
		['1'       ,  'q1'       ,  [    '1',     ''],   'q001*'        , None, None],

		['q'       ,  'q'        ,  [     '',     ''],   ''             , None, None],
		['s'       ,  's'        ,  [     '',     ''],   ''             , None, None],

		['q1. 1.'   ,  'q1. s1.' ,  [    '1',    '1'],   'q001*_s001*'  , None, None],

		['6.5 1'   ,  'q6.5 s1'  ,  [  '6.5',    '1'],   'q006.5_s001*'  , None, None],
	]
	def test_clean_searchtext(self):
		for i, (pattern, expect_cleaned, [expect_seq, expect_shot],
			    expect_wildcardstring,  _match, _dontmatch) in enumerate(self.TESTDATA):

			cleaned  =  api_shot._ShotNameMatch._clean_searchtext(pattern)

			if  expect_cleaned != cleaned:
				# Debug hack: Do it again, in case we want to set a breakpoint here
				api_shot._ShotNameMatch._clean_searchtext(pattern)
				raise AssertionError("%i: Passed '%s' - expected cleaned string %s; got '%s'"
					                 % (i, pattern, expect_cleaned, cleaned))

	def test_split_seq_shot(self):
		for i, (pattern, expect_cleaned, [expect_seq, expect_shot],
			    expect_wildcardstring,  _match, _dontmatch) in enumerate(self.TESTDATA):

			cleaned = api_shot._ShotNameMatch._clean_searchtext(pattern)
			seq, shot =  api_shot._ShotNameMatch._split_seq_shot(cleaned)

			if  [expect_seq, expect_shot] != [seq, shot]:
				# Debug hack: Do it again, in case we want to set a breakpoint here
				api_shot._ShotNameMatch._split_seq_shot(cleaned)
				raise AssertionError("%i: Passed '%s' - expected seq/shot %s; got '%s'"
					                 % (i, pattern, [expect_seq, expect_shot], [seq, shot]))


	def test_wildcard_text(self, print_=False):
		for (pattern, expect_cleaned, [expect_seq, expect_shot],
			 expect_wildcardstring,  _match, _dontmatch) in self.TESTDATA:

			cleaned = api_shot._ShotNameMatch._clean_searchtext(pattern)
			seq, shot =  api_shot._ShotNameMatch._split_seq_shot(cleaned)
			wildcardstring = api_shot._ShotNameMatch._wildcard_text(seq, shot)

			if print_:
				def ljust(x):
					return ("'%s'" % x).ljust(13)
				def rjust(x):
					return ("'%s'" % x).rjust(9)

				print("%s%s[%s, %s] '%s' - %s" % (ljust(pattern), ljust(cleaned),
					                         rjust(seq), rjust(shot),
					                         wildcardstring, fnmatch('q001.1_s001.0', wildcardstring)))

		##if  expect_wildcardstring != wildcardstring:
		##	api_shot._ShotNameMatch._wildcard_text(seq, shot)
		##	raise AssertionError("Passed '%s' - expected wildcard string %s; got '%s' - %s"
		##	                     % (pattern, expect_wildcardstring, wildcardstring,
		##	                        (expect_wildcardstring != wildcardstring)))
		##
		##if _match:
		##	for match in _match:
		##		assert fnmatch(match, wildcardstring)
		##if _dontmatch:
		##	for dontmatch in _dontmatch:
		##		assert not fnmatch(dontmatch, wildcardstring)