import os, sys
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
_setup_testdata.create_current_user()
sys.path.pop(0)

from qshot.qsix import long
from qshot.api import db
import qshot.sql.model_sqlite as m
import qshot.api._base as base
import qshot.api.update as db
from qshot.lib.qdebug.helpers import assert_raises, run_test

class test_Api_Update(unittest.TestCase):


	def test_batch_update(self):
		proj =  m.Project('big_buck_bunny', brand='dISNEY')
		ass = m.Asset('rabbit', description='foobar', type='whatever', project=proj)
		proj.add_to_session(commit=True)

		update = [{
		    'entity_type': 'Project',
		    'id': proj.id,
		    'description': 'foobar'
		},{
		    'entity_type': 'Project',
		    'id': proj.id,
		    'technique': 'SM',
		    'brand': 'dISNEY'
		},{
		    'entity_type': 'Asset',
		    'id': ass.id,
		    'description': 'foobar',
		    'type': 'whatever'
		}]
		result = db.batch_update2(update, recycle=True)

		self.assertEqual(
			result['changed'][0]['columns'], {
				'description': {'new_value': 'foobar', 'old_value': ''},
				'technique': {'new_value': 'SM', 'old_value': ''},
			})

		self.assertEqual(
			result['changed'][1]['columns'],
			{'type': {'new_value': 'whatever', 'old_value': u'Whatever'}},
		)

		self.assertEqual(result['unchanged'][0]['columns'], {'brand': 'dISNEY'})
		self.assertEqual(result['unchanged'][1]['columns'], {'description': 'foobar'})

		assert proj.description=='foobar'
		assert proj.technique=='SM'
		assert ass.type=='Whatever'

def run():
	run_test(test_Api_Update)

if __name__=='__main__':
	run()