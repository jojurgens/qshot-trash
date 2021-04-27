from __future__ import absolute_import
import os
from . import beta as _beta

_CHECK_DB_STUFF = {

}

link_asset_shot = ['big_buck_bunny', 'dmt', 'knerten_02', 'sabeltann', 'knutsen2',
                   'pombar_2010_watermonster', 'solan', 'solan2', 'solan3', 'reven',
                   'odd', 'solan2_animatic35', 'test_project', 'hakkebakke',
                   'hakkebakke_purgatory', 'elias', 'kutoppen2', 'reven', 'kardemommeby',
				   'momme']
link_asset_seq = ['knutsen', 'elias', 'kutoppen', 'qshot_test_project']

has_takes = ['solan', 'solan2', 'solan3', 'knerten4', 'knerten5', 'kardemommeby',
             'hakkebakke_pilot', 'hakkebakke', 'goretex_lucywalker',
             'hakkebakke_purgatory', 'solan3_purgatory']

has_old_shotform = []
##'solan2', 'solan3', 'hakkebakke', 'knutsen2', 'kutoppen2',
##					'hakkebakke_purgatory', 'solan3_purgatory', 'reven', 'sabeltann']

if _beta.PLAYLISTS:
	has_review = ['sabeltann', 'qshot_test_project', 'big_buck_bunny', 'knerten5',
				  'knutsen2', 'kutoppen2', 'kardemommeby', ]
else:
	has_review = []

if _beta.CUTLISTS:
	has_cutlists = ['sabeltann', 'qshot_test_project', 'big_buck_bunny',
					'knerten5', 'knutsen2', 'kutoppen2', 'kardemommeby', ]
else:
	has_cutlists = []

def show_movie_panel(pagetype, projectname):
	if pagetype == 'Movie':
		return True
	if pagetype != 'Shot':
		return False
	##if 'show_movie_panel' not in _CHECK_DB_STUFF:
	##	ids = [x['project_id'] for x in sqh._sq_exe('SELECT project_id FROM Movie GROUP BY project_id')]
	##	_CHECK_DB_STUFF['show_movie_panel'] = ids
	##return project_id in _CHECK_DB_STUFF['show_movie_panel']
	return True # fix this later - need to check which projects do have movies

def show_activity_panel(pagetype, project_id):
	from qshot import api
	if pagetype=='Task':
		return True
	if pagetype not in ('Asset', 'Sequence', 'Shot', 'Version', 'Version'):
		return False
	if 'show_activity_panel' not in _CHECK_DB_STUFF:
		querystr = 'SELECT project_id FROM Activity GROUP BY project_id'
		ids = [x['project_id'] for x in api.execute_query(querystr)]
		_CHECK_DB_STUFF['show_activity_panel'] = ids
	return project_id in _CHECK_DB_STUFF['show_activity_panel']


default_projects = {
    'NO_PROJECT': {
        'code': 'NO_PROJECT',
        'name': 'NO_PROJECT',
        'id': -1,
        'technique': 'NO_PROJECT',
        'config': {},
        'project_type': '3d',
        'hello238': 'qshot.config.default_projects'},

    'qshot_test_project': {
        'code': 'qshot_test_project',
        'id': 943,
        'name': "The Girl who Ate Hitler's Brain",
        'technique': '3d',
        'project_type': 'Commercial',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'big_buck_bunny': {
        'code': 'big_buck_bunny',
        'id': 98,
        'name': 'Big Buck Bunny',
        'technique': '3d',
        'project_type': 'Commercial',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'knutsen': {
        'code': 'knutsen',
        'id': 408,
        'name': 'Knutsen & Ludvigsen',
        'project_type': 'Feature Film',
        'technique': '3d',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'kutoppen2': {
        'code': 'kutoppen2',
        'id': 1202,
        'name': 'Kutoppen 2',
        'project_type': 'Feature Film',
        'technique': '3d',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'knutsen2': {
        'code': 'knutsen2',
        'id': 1005,
        'name': 'Knutsen & Ludvigsen 2',
        'project_type': 'Feature Film',
        'technique': '3d',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'kardemomme': {
        'code': 'kardemomme',
        'id': 1008,
        'name': 'Kardemommeby',
        'project_type': 'Feature Film',
        'technique': 'Stop Motion',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'reven': {
        'code': 'reven',
        'id': 1005,
        'name': 'Reven og Nissen',
        'project_type': 'Short Film',
        'technique': '3d',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'solan2': {
        'code': 'solan2',
        'id': 409,
        'name': 'Solan og Ludvig 2',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'solan3': {
        'code': 'solan3',
        'id': 1000,
        'name': 'Solan og Ludvig 3',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'hakkebakke': {
        'code': 'hakkebakke',
        'id': 958,
        'name': 'Hakkebakkeskogen',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'odd': {
        'code': 'odd',
        'id': 977,
        'name': 'Odd er et Egg',
        'technique': '3d',
        'project_type': 'Short Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Done'},

    'olsenbanden_2016': {
        'code': 'olsenbanden_2016',
        'id': 1160,
        'name': 'Olsenbanden 2016',
        'technique': '3d',
        'project_type': 'Commercial',
        'hello238': 'qshot.config.default_projects',
        'status': 'Done'},

    'elias': {
        'code': 'elias',
        'id': 1001,
        'name': 'Elias',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Done'},

    'kutoppen': {
        'code': 'kutoppen',
        'id': 999,
        'name': 'Kutoppen',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'sabeltann': {
        'code': 'sabeltann',
        'id': 1003,
        'name': 'Sabeltann',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'heltsuper': {
        'code': 'heltsuper',
        'id': 1003,
        'name': 'Helt SUper',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'kardemommeby': {
        'code': 'kardemommeby',
        'id': 1008,
        'name': 'Kardemommeby',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'qvisten_assets': {
        'code':'qvisten_assets',
        'name':'Qvisten',
        'id': 0,
        'project_type': 'Library',
        'technique': '3d',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects', },

    'qvisten_characters': {
        'code':'qvisten_characters',
        'name':'Qvisten Characters',
        'id': 0,
        'project_type': 'Library',
        'technique': '3d',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects', },

    'qvisten_stopmotion': {
        'code':'qvisten_stopmotion',
        'name':'Qvisten Stop Motion',
        'id': 0,
        'project_type': 'Library',
        'technique': 'Stop Motion',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects', },

    'mayarigs': {
        'code':'mayarigs',
        'name':'Maya Rigs',
        'id': 966,
        'project_type': 'Library',
        'technique': '3d',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects', },

    'assetlib_demo': {
        'code': 'assetlib_demo',
        'name': 'Blender Assets',
        'config': {},
        'id': 834,
        'technique': '3d',
        'project_type': 'Library',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

	'demo_project': {
		'code': 'demo_project',
		'name': 'Demo Project',
        'config': {},
        'id': 1,
        'technique': '3d',
        'project_type': 'Feature Film',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'
	}
}

for x in list(default_projects.values()):
	x['ID'] = {'code':x['code'],'id':x['id']}

# The project to load when starting Qshot for the first time
default_projects['default'] = default_projects['demo_project']
default_projects['default'] = default_projects['demo_project']


ASSETLIB_IGNORE = ('assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
                    'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
                    'solan2', 'solan3', 'solan', 'hakkebakke', 'dmt', 'DELETE',
                    'hakkebakke_pilot', 'mayarigs', 'matrevolusjon', 'mayarigs',
                    'elias_filmkam','elias_island', 'delete989898', 'extw_rigs',
                    'qshot_test_project', 'delete989898', 'kurt')