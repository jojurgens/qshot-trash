
import os
import datetime as dt
from fnmatch import fnmatch
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot
import qshot.api as api
import qshot.api.find as api_find
import qshot.sql.model as m
from qshot.lib.helpers import assert_raises, run_test

import _setup_testdata
_setup_testdata.create_current_user()

class Test_api_filters(unittest.TestCase):

	def test_empty_value(self):
		def both(querystr):
			return (fnmatch(querystr, '*projectname IS NULL*')
				    and fnmatch(querystr, "*projectname = ''*"))
		def get_querystr(*args, **kwargs):
			q = api.find('Shot', *args, **kwargs)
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
		api.find('Project', code='big_buck_bunny')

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

		shots = api.find('Shot', text_search='1 1', order_by='code')
		assert [s.code for s in shots] ==  ['q001.0_s001.0', 'q001.0_s001.0b', 'q001.0_s001.5']

		assert api.find('Shot', text_search='1 1b', order_by='code') == []

		shots = api.find('Shot', text_search='q*b', order_by='code')
		assert [s.code for s in shots] ==  [u'q001.0_s001.0b', u'q017.0_s001.5b']

def run():
	run_test(Test_api_filters)

if __name__=='__main__':
	run()