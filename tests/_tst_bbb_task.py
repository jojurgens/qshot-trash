# -*- coding: utf-8-*-

import unittest
import datetime
import qshot.sql.model_sqlite as m
import qshot.api.find as api_find
import qshot.api.task as api_task
from qshot.lib.helpers import assert_raises, run_test

NEW_FIND = True
def route_find(*args, **kwargs):
	if NEW_FIND:
		return api_find.find('Task', *args, **kwargs)
	else:
		return api_task._find(*args, **kwargs)



class test_Api_bbb_Task(unittest.TestCase):
	def test_conditions(self):
		query1 = route_find(conditions={'operator': 'and',
		                                'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                                               ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '', '-1']],
		                                               ['link_type', 'is', 'Shot'],
		                                               ['usernames', 'is', [u'Frode']]]})
		assert query1._queryset.query.one().code == '08_a-team_019_comp'

		query2 = route_find(conditions={'operator': 'and',
		                                'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                                               ['status', 'is', ['ip']],
		                                               ['link_type', 'is', 'Shot'],
		                                               ['usernames', 'is', [u'Rasmus']]]})
		assert query2._queryset.query.one().code=='09_tree_trunk_003_comp'

		query3 = route_find(conditions={'operator': 'and',
		                                'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                                               ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '', '-1']],
		                                               ['link_type', 'is', 'Shot']]},
		                    dates = {'date': datetime.date(2013, 10, 3),
		                             'what': 'ip',
		                             'when': 'on'})
		assert [t.code for t in query3._queryset.query.all()] == [u'09_tree_trunk_009_comp', u'fx']

		query4 = route_find(conditions={'operator': 'and',
		                                'conditions': [['projectname', 'is', [u'big_buck_bunny']],
		                                               ['status', 'is_not', ['omt', 'hld', 'fin', 'cmpt', '', '-1']],
		                                               ['link_type', 'is', 'Shot']]},
		                    dates = {'date': datetime.date(2013, 10, 3),
		                             'what': 'end',
		                             'when': 'on'})

def run():
	run_test(test_Api_bbb_Task)

if __name__=='__main__':
	run()