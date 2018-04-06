from fnmatch import fnmatch
import unittest
import qshot
import qshot.api as api
import qshot.api.find as api_find
import qshot.sql.model as m
from qshot.lib.helpers import assert_raises, run_test


class Test_api_filters(unittest.TestCase):

	def test_empty_value(self):
		test_empty_value()

def test_empty_value():
	def both(querystr):
		return (fnmatch(querystr, '*projectname IS NULL*')
		        and fnmatch(querystr, "*projectname = ''*"))
	def find(*args, **kwargs):
		q = api.find('Shot', *args, **kwargs)
		return q._queryset.format_query()

	assert both( find('Shot', [['projectname','is', '']]) )
	assert both( find('Shot', [['projectname','is', None]]) )

	bug1 = find('Shot', [['projectname','is', ['', None]]])
	assert "projectname IN ('$NULL', '')" in bug1

	bug2 = find('Shot', [['projectname','is', [None]]])
	assert 'AND `Shot`.projectname IS NULL' in bug2

	bug3 = find('Shot', [['projectname','is', ['']]])
	assert "AND `Shot`.projectname = ''" in bug3

	# keyword args are fucked
	assert both( find('Shot', projectname=None) )
	assert both( find('Shot', projectname='') )


def test_kwargs():
	api.find('Project', code='big_buck_bunny')

def run():
	run_test(Test_api_filters)

if __name__=='__main__':
	#test_kwargs()
	test_empty_value()
	run()