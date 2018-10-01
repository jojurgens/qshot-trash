# -*- coding: utf-8-*-

import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import qshot.sql.model_sqlite as m
import qshot.api._base as base
import qshot.api.update as db
from qshot.lib.helpers import assert_raises, run_test
import _setup_testdata
_setup_testdata.create_current_user()


class test_Api_Update(unittest.TestCase):

	def test_batch_update(self):
		proj =  m.Project('big_buck_bunny', client='dISNEY')
		#pr2 =  m.Project('some_movie')
		ass = m.Asset('rabbit', description='foobar', type='whatever', project=proj)
		#rabbit2 = m.Asset('rabbit', project=pr2)
		#pr1.add_to_session()
		#pr2.add_to_session()
		proj.add_to_session(True)

		update = [{
		    'entity_type': 'Project',
		    'id': proj.id,
		    'description': 'foobar'
		},{
		    'entity_type': 'Project',
		    'id': proj.id,
		    'technique': 'SM',
		    'client': 'dISNEY'
		},{
		    'entity_type': 'Asset',
		    'id': ass.id,
		    'description': 'foobar',
		    'type': 'whatever'
		}]
		result = db.batch_update2(update)

		assert result['changed'][0]['columns'] \
		       == {'description': {'new_value': 'foobar', 'old_value': None},
		           'technique': {'new_value': 'SM', 'old_value': None}}

		assert result['changed'][1]['columns'] \
		       == {'type': {'new_value': 'whatever', 'old_value': u'Whatever'}}

		assert result['unchanged'][0]['columns'] == {'client': 'dISNEY'}
		assert result['unchanged'][1]['columns'] == {'description': 'foobar'}

		assert proj.description=='foobar'
		assert proj.technique=='SM'
		assert ass.type=='Whatever'

def run():
	run_test(test_Api_Update)

if __name__=='__main__':
	run()