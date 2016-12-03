# -*- coding: utf-8-*-
import os
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import datetime
from qshot.api import find
import qshot.sql.model_sqlite as m
import qshot.api.find as find
from qshot.lib.helpers import assert_raises, run_test



class test_Api_bbb_Task(unittest.TestCase):
	def test_conditions_1(self):
		query1 = find('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                              ['link_type', 'is', 'Shot'],
		                              #['usernames', 'is', [u'Frode']]
		                              ]})
		assert '08_a-team_019_comp' in [x.code for x in query1._queryset.query]

	def test_conditions_2(self):
		query2 = find('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is', ['ip']],
		                              ['link_type', 'is', 'Shot'],
		                              ['usernames', 'is', [u'Rasmus']]]})
		assert query2._queryset.query.one().code=='09_tree_trunk_003_comp'

	def test_conditions_3(self):
		query3 = find('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                              ['link_type', 'is', 'Shot']]},
		              dates = {'date': datetime.date(2013, 10, 3),
		                       'what': 'ip',
		                       'when': 'on'})
		assert [t.code for t in query3._queryset.query.all()] == [u'09_tree_trunk_009_comp', u'fx']

	def test_conditions_4(self):
		query4 = find('Task',
		              {'operator': 'and',
		               'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                              ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '$NULL', '-1']],
		                              ['link_type', 'is', 'Shot']]},
		              dates = {'date': datetime.date(2013, 10, 3),
		                       'what': 'end',
		                       'when': 'on'})

def run():
	run_test(test_Api_bbb_Task)

if __name__=='__main__':
	run()