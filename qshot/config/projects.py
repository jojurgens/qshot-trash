from __future__ import absolute_import
import os
from qshot.qsix import range2

_CHECK_DB_STUFF = {

}

link_asset_seq = ['knutsen', 'elias', 'kutoppen', 'qshot_test_project']

has_takes = ['solan', 'solan2', 'solan3', 'knerten4', 'knerten5', 'kardemommeby',
             'hakkebakke_pilot', 'hakkebakke', 'goretex_lucywalker',
             'hakkebakke_purgatory', 'solan3_purgatory']

##has_cutlists = ['sabeltann', 'qshot_test_project', 'big_buck_bunny', 'knerten5', 'knutsen2', 'kutoppen2', 'kardemommeby', ]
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
	from qshot import api, _FEED
	if pagetype=='Task':
		return True
	if pagetype not in ('Asset', 'Sequence', 'Shot', 'Version', 'Version'):
		return False
	if 'show_activity_panel' not in _CHECK_DB_STUFF:
		table = 'Feed' if _FEED else 'Activity'
		querystr = 'SELECT project_id FROM %s GROUP BY project_id' % table
		ids = [x['project_id'] for x in api.execute_query(querystr)]
		_CHECK_DB_STUFF['show_activity_panel'] = ids
	return project_id in _CHECK_DB_STUFF['show_activity_panel']




# Values and icons for various project columns used in gui
# Should probably put this in the database
import qshot as _qshot
import qshot.icons2 as _qicons
_icons = _qicons._ROOT

def _return_values(values, as_dict):
	for i, x in enumerate(values):
		x['order'] = i # do we care?
	if as_dict:
		for i, x in enumerate(values):
			x['weight'] = i # backw compatibility
		values = {x['code']: x for x in values}
	return values


def project_statuses(as_dict=False):
	# This will eventually be moved to the database
	values =  [
		{'code': 'Pitch',        'icon': _icons + "icons/silly/if_Smile_SH_131553.png"},
		{'code': 'Active',       'icon': _qicons.shotgun.ip},
		{'code': 'On Hold',      'icon': _qicons.shotgun.hld},
		{'code': 'Done',         'icon': _qicons.shotgun.fin},
		{'code': 'Cleanup',      'icon': _icons + "icons/tasks/cleanup_12.png"},
		{'code': 'Archive',      'icon': _icons + "icons/actions/archive.png"},
		{'code': 'Test',         'icon': _icons + "icons/firebug_16.png"}
	]
	return _return_values(values, as_dict)

def statuses(as_dict=False):
	#_qshot.RAISE_HELL('statuses > project_statuses')
	return project_statuses(as_dict)


def project_stage(as_dict=False):
	# This will eventually be moved to the database
	values =  [
		{'code': 'Pitch'         },
		{'code': 'Financing'     },
		{'code': 'Screenplay'    },
		{'code': 'Design'        },
		{'code': 'PreProduction' },
		{'code': 'Asset'         },
		{'code': 'Animation'     },
		{'code': 'PostProduction'},
		{'code': 'Marketing'     },
	]
	return _return_values(values, as_dict)

def project_types(as_dict=False):
	# This will eventually be moved to the database
	values = [
		{'code': 'Commercial',   'icon': _icons+'qshot/project/project_type/commercial.png'},
		{'code': 'Feature Film', 'icon': _icons+'qshot/project/project_type/feature_film.png'},
		{'code': 'Pitch/Development','icon': _qicons.shotgun.Launch},
		{'code': 'Short Film',   'icon': _icons+'qshot/project/project_type/short_film.png'},

		{'code': 'Admin',        'icon': _icons+'qshot/icons/icons/silly/cow.png'},
		{'code': 'Design',       'icon': _icons+'qshot/project/project_type/design.png'},
		{'code': 'Illustration', 'icon': _icons+'qshot/project/project_type/illustration.png'},
		{'code': 'Misc',         'icon': _icons+'qshot/project/project_type/misc.png'},
		{'code': 'Music Video',  'icon': _icons+'qshot/project/project_type/music_video.png'},
		{'code': 'Promotion',    'icon': _icons+'qshot/project/project_type/promotion.png'},
		{'code': 'Qore',         'icon': _icons+'qshot/project/project_type/web_app.png'},
		{'code': 'Qvisten',      'icon': _qicons.qvisten.qvisten_white_16},
		{'code': 'Reversioning', 'icon': _icons+'qshot/project/project_type/reversioning.png'},
		{'code': 'Stills',       'icon': _icons+'qshot/project/project_type/stills.png'},
		{'code': 'Tv Series',    'icon': _icons+'qshot/project/project_type/tv_series.png'},
		{'code': 'Web/App',      'icon': _icons+'qshot/project/project_type/web_app.png'},
		{'code': 'Qore',         'icon': _icons+'qshot/project/project_type/web_app.png'},
		{'code': 'Qvisten',      'icon': _icons+'qshot/project/project_type/web_app.png'},
	]
	return _return_values(values, as_dict)

def techniques(as_dict=False):
	# This will eventually be moved to the database
	values = [
		{'code': '3d',           'icon': _icons+'qshot/project/technique/3d.png'},
		{'code': '2d Digital',   'icon': _icons+'qshot/project/technique/2d_digital.png'},
		{'code': '2d Hand Drawn','icon': _icons+'qshot/project/technique/2d_hand_drawn.png'},
		{'code': 'Editorial',    'icon': _icons+'qshot/project/technique/editorial.png'},
		{'code': 'Misc',         'icon': _icons+'qshot/project/technique/misc.png'},
		{'code': 'Stop Motion',  'icon': _icons+'qshot/project/technique/stop_motion.png'}
	]
	return _return_values(values, as_dict)


def project_departments():
	from qshot.api.cache import GigaCache
	return GigaCache.get_column_defaults(None, 'Project', 'department')

def years():
	"""What years to show in project page combo and sidebar"""
	# similar but not:
	#   qshot.config.projects.years()
	#   qshot.gui.widgets.value_widget_getters.years()
	import datetime as _dt
	years = [str(y) for y in range2(1993, _dt.datetime.now().year+2)]
	years.reverse()
	years.append('')
	return years

def resolutions():
	from qshot.api import GigaCache
	return GigaCache.get_column_defaults(None, 'Project', 'resolution')

def fps():
	from qshot.api import GigaCache
	return GigaCache.get_column_defaults(None, 'Project', 'fps')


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

    'kutoppen3': {
        'code': 'kutoppen2',
        'id': 1415,
        'name': 'Kutoppen 3',
        'project_type': 'Feature Film',
        'technique': '3d',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'},

    'kutoppen2': {
        'code': 'kutoppen2',
        'id': 1202,
        'name': 'Kutoppen 2',
        'project_type': 'Feature Film',
        'technique': '3d',
        'status': 'Done',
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
		'fm': 138,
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
        'status': 'Done',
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
        'status': 'Done'},

    'sabeltann': {
        'code': 'sabeltann',
        'id': 1003,
        'name': 'Sabeltann',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Done'},

    'heltsuper': {
        'code': 'heltsuper',
        'id': 1007,
		'fm': 191,
        'name': 'Helt Super',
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

    'all_versions': {
        'code':'all_versions',
        'name': 'All Versions',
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
	x['entity_type'] = 'Project'

# The project to load when starting Qshot for the first time
import _qshot_bootstrap
if _qshot_bootstrap.simple_argparse().get('sqlite'):
	default_projects['default'] = default_projects['demo_project']
else:
	default_projects['default'] = default_projects['kutoppen3']
	default_projects['alternate'] = default_projects['kardemommeby']


ASSETLIB_IGNORE = ('assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
                    'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
                    'solan2', 'solan3', 'solan', 'hakkebakke', 'dmt', 'DELETE',
                    'hakkebakke_pilot', 'mayarigs', 'matrevolusjon', 'mayarigs',
                    'elias_filmkam','elias_island', 'delete989898', 'extw_rigs',
                    'qshot_test_project', 'delete989898', 'kurt', 'solan2_animatic')


if __name__=='__main__':
	for what, values in [
		('status', statuses()),
		('technique', techniques()),
		('project_type', project_types())]:
		for entry in values:
			if not os.path.exists(entry['icon']):
				print('Missing {code}: {icon}'.format(**entry))