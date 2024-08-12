# -*- coding: utf-8-*-

from __future__ import print_function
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
import qshot.sql.model as m
from qshot.lib.qdebug.helpers import assert_raises, run_test

if 'api2' in __file__:
	from qshot.api2 import db
	from qshot import api2 as api
else:
	from qshot.api import db
	from qshot import api


class test_Api_Update(unittest.TestCase):
	def _do_test(self, project, asset, data):
		result = api.batch_update(data)

		assert result['changed'][0]['columns'] \
		       == {'description': {'new_value': 'foobar', 'old_value': ''},
		           'technique': {'new_value': 'SM', 'old_value': ''}}

		assert result['changed'][1]['columns'] \
		       == {'type': {'new_value': 'whatever', 'old_value': u'Whatever'}}

		assert result['unchanged'][0]['columns'] == {'brand': 'dISNEY'}
		assert result['unchanged'][1]['columns'] == {'description': 'foobar'}

		assert project.description=='foobar'
		assert project.technique=='SM'
		assert asset.type=='Whatever'

	def test_dicts(self):
		project =  m.Project('test_dicts-project', brand='dISNEY')
		asset = m.Asset('test_dicts-asset', description='foobar',
		                type='whatever', project=project)
		project.add_to_session(commit=True)

		data = [{
		    'entity_type': 'Project',
		    'id': project.id,
		    'description': 'foobar'
		    },{
		    'entity_type': 'Project',
		    'id': project.id,
		    'technique': 'SM',
		    'brand': 'dISNEY'
		    },{
		    'entity_type': 'Asset',
		    'id': asset.id,
		    'description': 'foobar',
		    'type': 'whatever'
		    }]
		self._do_test(project, asset, data)

	def test_lists(self):
		project =  m.Project('test_lists-project', brand='dISNEY')
		asset = m.Asset('test_lists-asset', description='foobar',
		                type='whatever', project=project)
		project.add_to_session(commit=True)

		data = [
			('Project', project.id, 'description', 'foobar'),
			('Project', project.id, 'technique',   'SM'),
			('Project', project.id, 'brand',      'dISNEY'),
			('Asset',   asset.id,   'description', 'foobar'),
			('Asset',   asset.id,   'type',        'whatever')]
		self._do_test(project, asset, data)

	def test_update_w_activity(self):
		project =  m.Project('activity-project')
		assets = dict((code, m.Asset(code, project=project))
		              for code in ['billy', 'bobby', 'benny'])
		project.add_to_session(commit=True)

		update = [{
		    'entity_type': 'Asset',
		    'id': list(assets.values())[i].id,
		    'description': 'This is %s' % code.capitalize()
		    } for i, code in enumerate(['billy', 'bobby', 'benny'])]

		# And another change listed separately
		update.append({
		    'entity_type': 'Asset',
		    'id': list(assets.values())[0].id,
		    'tagstr': 'my_tag'
		})

		ac = 'Changed description on assets'
		result = api.batch_update(update,
		                          batch_update_activity='Changed description on assets')
		result
		expect = {
		    'code': 'update assets',
		    'group': 'update',
		    'name': 'Changed description on assets',
		    'project_id': project.id,
		    'projectname': u'activity-project'
		}
		yeah = True
		for k, v in expect.items():
			if result['activity'][0][k] != v:
				print('Mismatch %s: Expected %s, got %s' % (k, v, result['activity'][0][k]))
				yeah = False
		if not yeah:
			raise AssertionError('shit flew west')

		assert isinstance(result['activity'][0]['id'], (int, long))
		assert all([x in result['activity'][0]['data']['changes'].values()
		            for x in ({'description': 'This is Billy', 'tagstr': 'my_tag'},
		                      {'description': 'This is Bobby'},
		                      {'description': 'This is Benny'} )])

	def test_batch_update__QS3(self):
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
		result = db.batch_update(update)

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


class test_Api_SetAttr(unittest.TestCase):

	def _do_test(self, strategy):
		db_project = m.Project('boffboff')
		db_asset = m.Asset('thing', project=db_project)
		db_project.add_to_session(commit=True)

		api_project = api.find_one('Project', id=db_project.id)
		if strategy=='setattr':
			api_project.setattr('name', strategy+': My Funky Project')
			api_project.assets[0].setattr('description', strategy+': A very nice thing')
			api_project.assets[0].setattr('tagstr', strategy+': tag')
		else:
			api_project.name = strategy+': My Funky Project'
			api_project.assets[0].description = strategy+': A very nice thing'
			api_project.assets[0].tagstr = strategy+': tag'

		key_project, key_asset = ('Project', db_project.id), ('Asset', db_asset.id)
		expect = {
		    key_project: {'entity_type': 'Project',
		                  'id': db_project.id,
		                  'name': strategy+': My Funky Project'},
		    key_asset: {'description': strategy+': A very nice thing',
		                'entity_type': 'Asset',
		                'id': db_asset.id,
		                'tagstr': strategy+': tag'}}
		assert len(api_project._UPDATES) == len(expect)
		assert api_project._UPDATES[key_project] == expect[key_project]
		assert api_project._UPDATES[key_asset] == expect[key_asset]

		id_updates = id(api_project._UPDATES)
		api_project.commit()

		assert api_project._UPDATES == {}
		assert id(api_project._UPDATES) == id_updates

	def test_setattr(self):
		self._do_test('setattr')

	def test_setters(self):
		self._do_test('setters')

class test_Api_SetRelations(unittest.TestCase):

	def _create_records(self, prefix):
		db_project = m.Project(prefix+'-project')
		db_project.add_to_session()

		db_assets = [m.Asset(prefix+'-'+code) for code in ['billy', 'bobby', 'benny']]
		[ass.add_to_session() for ass in db_assets]
		db_project.commit()

		assert all([ass.id is not None for ass in db_assets])
		assert all([ass.project_id is None for ass in db_assets])

		api_project = api.find_one('Project', id=db_project.id)
		api_assets  = api._fnd('Asset', id=[ass.id for ass in db_assets])
		assets = dict((ass.code.replace(prefix+'-', ''), ass) for ass in api_assets)
		return db_project, db_assets, api_project, api_assets

	def _assign_assets_to_project(self, prefix):
		db_project, db_assets, api_project, api_assets = self._create_records(prefix)
		api_project.assets = api_assets
		api_project.commit()
		return db_project, db_assets, api_project, api_assets

	def test_assign_assets_to_project(self):
		db_project, db_assets, api_project, api_assets = \
		    self._assign_assets_to_project('assign_assets_to_project')
		assert db_project.assets == db_assets
		assert len(api_project.assets) == 3

	def test_remove_assets_from_project(self):
		db_project, db_assets, api_project, api_assets = \
		    self._assign_assets_to_project('assign_assets_to_project')
		assert db_project.assets == db_assets

		assert api_project._UPDATES == {}
		api_project.assets = None
		key = ('Project', api_project.id)
		assert api_project._UPDATES == {key: {'assets': None,
		                                      'entity_type': 'Project',
		                                      'id': api_project.id}}
		assert_raises(TypeError, api_project.commit,
		              error_message = 'Incompatible collection type: None is not list-like')

	def test_empty_entitylist(self):
		db_project, db_assets, api_project, api_assets = \
		    self._assign_assets_to_project('assign_assets_to_project')
		assert db_project.assets == db_assets

		empty_assetlist = api.AssetList(empty=True)
		api_project.assets = empty_assetlist

		key = ('Project', api_project.id)
		assert api_project._UPDATES == {key: {'assets': empty_assetlist,
		                                      'entity_type': 'Project',
		                                      'id': api_project.id}}
		result = api_project.commit()
		assert result['changed'][0]['columns']['assets']['new_value'] == []
		assert len(api_project.assets) == 0

		project_api2 = api.find_one('Project', id=db_project.id)
		assert len(project_api2.assets) == 0


def run():
	run_test(test_Api_SetRelations)
	run_test(test_Api_Update)
	run_test(test_Api_SetAttr)

if __name__=='__main__':
	run()