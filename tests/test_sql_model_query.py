import os
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import qshot.sql.model as m
import qshot.sql.helpers as sqh
from qshot.lib.qdebug.helpers import assert_raises, run_test


class test_Model_Query(unittest.TestCase):

	def test_defer(description):
		querystr = sqh.format_query(m.Shot.query())
		assert '`Shot`.code' in querystr

		m.Shot.query(defer=[])
		m.Shot.query(defer=[], undefer=[])
		assert '`Shot`.code' in querystr

		querystr = sqh.format_query(m.Shot.query(defer='code'))
		assert '`Shot`.code' not in querystr

		q = m.Shot.query(defer=['code', m.Shot.id],
		                 undefer=['cut_data', 'fps'])
		querystr = sqh.format_query(q)
		assert '`Shot`.code' not in querystr
		assert '`Shot`.cut_data' in querystr
		assert '`Shot`.fps' in querystr

	def __test_undefer(description):
		querystr = sqh.format_query(m.Shot.query())
		assert '`Shot`.cut_data' not in querystr
		assert '`Shot`.fps' not in querystr

		querystr = sqh.format_query(m.Shot.query(undefer='cut_data'))
		assert '`Shot`.cut_data' in querystr
		assert '`Shot`.fps' not in querystr

		undefer_shot = ['cut_data', 'fps','has_dialogue','rotate','screenplay']
		querystr = sqh.format_query(m.Shot.query(undefer=undefer_shot))
		assert all(['`Shot`.%s'%x in querystr for x in undefer_shot])

		querystr = sqh.format_query(m.Shot.query(undefer=m.Shot.cut_data))
		assert '`Shot`.cut_data' in querystr
		assert '`Shot`.fps' not in querystr

		querystr = sqh.format_query(m.Shot.query(undefer=[m.Shot.cut_data, m.Shot.fps]))
		assert '`Shot`.cut_data' in querystr
		assert '`Shot`.fps' in querystr

		querystr = sqh.format_query(m.Shot.query(undefer=['cut_data', m.Shot.fps]))
		assert '`Shot`.cut_data' in querystr
		assert '`Shot`.fps' in querystr

	def __test_order_by(self):
		querystr = sqh.format_query(m.Shot.query())
		assert 'ORDER BY' not in querystr

		q = m.Shot.query(order_by='code')
		querystr = sqh.format_query(q)
		assert 'ORDER BY code' in querystr.replace('`Shot`.','')

		q = m.Shot.query(order_by=('projectname','code'))
		querystr = sqh.format_query(q)
		assert 'ORDER BY projectname, code' in querystr.replace('`Shot`.','')

		q = m.Shot.query(order_by=(m.Shot.projectname,'CODE'))
		querystr = sqh.format_query(q)
		assert 'ORDER BY projectname, CODE' in querystr.replace('`Shot`.','')

		q = m.Shot.query(defer='code', order_by='cut_data')
		querystr = sqh.format_query(q)
		assert 'code' not in querystr.replace('`Shot`.','')
		assert 'ORDER BY cut_data' in querystr.replace('`Shot`.','')


def run():
	run_test(test_Model_Query)

if __name__=='__main__':
	run()