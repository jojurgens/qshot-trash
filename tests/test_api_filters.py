
import os, sys
from fnmatch import fnmatch
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot
import qshot.api as api
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import assert_raises, run_test

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

def _very_simple_project():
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
	return prj
_PROJECT = _very_simple_project() # yeah, i know

class Test_api_filters(unittest.TestCase):

	def test_like(self):
		prj = _PROJECT.id #['project_id','is',self.project.id]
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
		prj = _PROJECT
		fltr = ['code','is','abc']
		q1 = api._fnd('Shot', fltr, project = prj)
		q2 = api._fnd('Shot', [fltr], project = prj)
		q3 = api._fnd('Shot', fltr, project = prj.id)
		q4 = api._fnd('Shot', fltr, project = {'id': prj.id})
		q5 = api._fnd('Shot', [fltr, ['project_id','is',prj.id]], project = {'id': prj.id})

		q6 = api._fnd('Shot', fltr, project = prj.code)
		q7 = api._fnd('Shot', [fltr, ['project_id','is',prj.id]], project = prj.code)

		for q in (q1,q2,q3,q4):
			wrongness = []
			expect = [
				"WHERE `Shot`.retired = ",
				"AND `Shot`.code = 'abc'",
				"AND `Shot`.project_id = %i" % prj.id,
				"ORDER BY `Shot`.code"]
			querystr = q._queryset.format_query()
			wrongness = [x for x in expect if x not in querystr]
			if wrongness:
				raise AssertionError('Expected %s' % wrongness)
		for q in (q6, q7):
			assert fnmatch(
				q._queryset.format_query(),
				'*AND `Shot`.code = \'abc\'*AND `Shot`.project_id = %i*' % prj.id
			)

	def __test_empty_value(self):
		def both(querystr):
			return (fnmatch(querystr, '*projectname IS NULL*')
				    and fnmatch(querystr, "*projectname = ''*"))
		def get_querystr(*args, **kwargs):
			q = api._fnd('Shot', *args, **kwargs)
			return q._queryset.format_query()

		assert both( get_querystr('Shot', [['projectname','is', '']]) )
		assert both( get_querystr('Shot', [['projectname','is', None]]) )

		bug1 = get_querystr('Shot', [['projectname','is', ['', None]]])
		assert "projectname IN ('$NULL', '')" in bug1

		bug2 = get_querystr('Shot', [['projectname','is', [None]]])
		assert 'AND `Shot`.projectname IS NULL' in bug2

		bug3 = get_querystr('Shot', [['projectname','is', ['']]])
		assert "AND `Shot`.projectname = ''" in bug3

		# keyword args are fucked
		assert both( get_querystr('Shot', projectname=None) )
		assert both( get_querystr('Shot', projectname='') )

	def test_kwargs(self):
		api._fnd('Project', code='big_buck_bunny')

	def test_textsearch(self):
		# Quick and dirty test of text search - we will clean up that code bugtime and write separate tests for it
		prj = m.Project('wsdjskjdksjdkjsd')
		S = m.Shot
		qvisten_shotnames = ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5',
		                     'q001.0_s002.0', 'q001.0_s003.0',  'q001.0_s004.0',
		                     'q001.0_s011.0', 'q001.0_s012.0',  'q001.0_s013.0',
		                     'q017.0_s001.0', 'q017.0_s001.5b', 'q017.0_s001.5', 'q017.0_s001.0']
		qvisten_shots = dict((code, S(code, project=prj)) for code in qvisten_shotnames)
		[s.add_to_session() for s in qvisten_shots.values()]
		m.commit()

		shots = api._fnd('Shot', text_search='1 1', order_by='code')
		assert [s.code for s in shots] ==  ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5']

		assert api._fnd('Shot', text_search='1 1b', order_by='code') == []

		shots = api._fnd('Shot', text_search='q*b', order_by='code')
		assert [s.code for s in shots] ==  [u'q001.0_s001.0b', u'q017.0_s001.5b']

def run():
	run_test(Test_api_filters)

if __name__=='__main__':
	run()