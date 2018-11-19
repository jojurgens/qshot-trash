__all__ = ['default_projects']

import os
from qshot.config.site.default.default_projects import default_projects

default_projects = default_projects.copy()
default_projects.update({
    'knutsen': {
        'code': 'knutsen',
        'id': 408,
        'name': 'Knutsen & Ludvigsen',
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
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'solan2': {
        'code': 'solan2',
        'id': 409,
        'name': 'Solan og Ludvig 2',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'solan3': {
        'code': 'solan3',
        'id': 1000,
        'name': 'Solan og Ludvig 3',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'sabeltann': {
        'code': 'sabeltann',
        'id': 1003,
        'name': 'Sabeltann',
        'technique': '3d',
        'project_type': 'Feature Film',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'hakkebakke': {
        'code': 'hakkebakke',
        'id': 958,
        'name': 'Hakkebakkeskogen',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'odd': {
        'code': 'odd',
        'id': 977,
        'name': 'Odd er et Egg',
        'technique': '3d',
        'project_type': 'Short Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'olsenbanden_2016': {
        'code': 'olsenbanden_2016',
        'id': 1160,
        'name': 'Olsenbanden 2016',
        'technique': '3d',
        'project_type': 'Commercial',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'qshot_test_project': {
        'code': 'qshot_test_project',
        'id': 943,
        'name': 'Qshot Test Project',
        'technique': '3d',
        'project_type': 'Commercial',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'elias': {
        'code': 'elias',
        'id': 1001,
        'name': 'Elias',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'},

    'kutoppen': {
        'code': 'kutoppen',
        'id': 999,
        'name': 'Kutoppen',
        'technique': '3d',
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
})

for x in default_projects.values():
	x['ID'] = {'code':x['code'],'id':x['id']}

# The project to load when starting Qshot for the first time
if os.getenv('QSHOT_SQLITE'):
	default_projects['default'] = default_projects['big_buck_bunny']
else:
	default_projects['default'] = default_projects['sabeltann']

import qshot
if qshot.LOCATION=='animando':
	default_projects['default'] = default_projects['elias']
