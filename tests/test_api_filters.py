
import os
import datetime as dt
from fnmatch import fnmatch
import unittest

##os.environ['QSHOT_SQLITE'] = 'True'
##os.environ['RUNNING_UNITTEST'] = 'True'

import qshot
import qshot.api as api
import qshot.api.find as api_find
import qshot.sql.model as m
from qshot.lib.helpers import assert_raises, run_test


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

	def test_datefilters(self):
		"""This test dos NOT work with SqLite, as it doesn't have a datetime datatype"""
		#if not api.find_one('Version', [['code', 'is', 'a']])
		precommit = qshot.C.precommit
		qshot.C.precommit = False
		if not api.find('Version', [['code', 'is', 'date_unittest-a']]):
			versions = {
		        '2030-04-10 22:15':    m.Version('date_unittest-a', newest=dt.datetime(2030, 4, 10, 22, 15)),
		        '2030-04-11':          m.Version('date_unittest-b', newest=dt.datetime(2030, 4, 11)),
		        '2030-04-11 09:09:09': m.Version('date_unittest-c', newest=dt.datetime(2030, 4, 11, 9, 9, 9)),
		        '2030-04-11 10:11:12': m.Version('date_unittest-d', newest=dt.datetime(2030, 4, 11, 10, 11, 12)),
		        '2030-04-12 00:00:01': m.Version('date_unittest-e', newest=dt.datetime(2030, 4, 12, 0, 0, 1)),
		    }
			for v in versions.values():
				v.add_to_session()
			m.Version.commit()
		else:
			versions = api.find('Version', ['code', 'startswith','date_unittest-'])
			versions = dict((v.code, v) for v in versions)

		assert api.find_one('Version', [['code', 'is', 'date_unittest-a']])

		assert 1 == len(api.find('Version', [['newest', 'is', '2030-4-11 09:09:09']]))
		assert 1 == len(api.find('Version', [['newest', 'is', '2030-4-11']]))
		assert 3 == len(api.find('Version', [['newest', 'on', '2030-4-11']]))
		assert 3 == len(api.find('Version', [['newest', 'on', '2030-4-11 09:09:09']]))
		assert 4 == len(api.find('Version', [['newest', 'larger_or_equal', '2030-4-11']]))
		assert 3 == len(api.find('Version', [['newest', 'larger_or_equal', '2030-4-11 09:09:09']]))
		assert 2 == len(api.find('Version', [['newest', 'larger', '2030-4-11 09:09:09']]))
		assert 1 == len(api.find('Version', [['newest', 'smaller', '2030-4-11'],
	                                         ['code','startswith','date_unittest']]))
		# When filtering by `larger than` with just a date, the query will return
		# other dates from the same day that do have timestamps. Not perfectly intuitive,
		# perhaps, but so be it
		assert 3 == len(api.find('Version', [['newest', 'larger', '2030-4-11']]))

	def test_kwargs(self):
		api.find('Project', code='big_buck_bunny')

def run():
	run_test(Test_api_filters)

if __name__=='__main__':
	run()