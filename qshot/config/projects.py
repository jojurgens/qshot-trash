from __future__ import absolute_import
import os
from qshot.qsix import range2
import os
import sys
import qshot as _qshot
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
	import qshot.icons2 as _qicons
	_icons = _qicons._ROOT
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
	import qshot.icons2 as _qicons
	_icons = _qicons._ROOT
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
	]
	return _return_values(values, as_dict)

HAS_FOOTAGE = ['Commercial', 'Feature Film', 'Short Film', 'Music Video', 'Tv Series']

def techniques(as_dict=False):
	# This will eventually be moved to the database
	import qshot.icons2 as _qicons
	_icons = _qicons._ROOT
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
	#if sys.platform=='darwin' or _qshot.REST_NO_SQLA:
	#	return [
	#		{'label': 'Drift', 'value': 1},
	#		{'label': 'Drama', 'value': 2},
	#		{'label': 'XTND', 'value': 3},
	#		{'label': 'Games', 'value': 4}
	#	]
	#else:
	#	from qshot.api.cache import GigaCache
	#	return GigaCache.get_column_defaults(None, 'Project', 'department')
	return [
		{'label': 'Drama', 'order': 1, 'value': 2},
		{'label': 'Xtnd',  'order': 2, 'value': 3},
		{'label': 'Games', 'order': 3, 'value': 4},
		{'label': 'Drift', 'order': 4, 'value': 1},
	]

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
	if sys.platform=='darwin' or _qshot.REST_NO_SQLA:
		return ['1440x778',
				'1440x811',
				'1858x778',
				'1920x1080',
				'1998x1080',
				'2048x1152',
				'2048x858']
	else:
		from qshot.api import GigaCache
		return GigaCache.get_column_defaults(None, 'Project', 'resolution')

def fps():
	if sys.platform=='darwin' or _qshot.REST_NO_SQLA:
		return [24, 25, 30]
	else:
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
        'hello238': 'qshot.config.default_projects'
	},
    'qshot_test_project': {
        'code': 'qshot_test_project',
        'id': 943,
        'name': "The Girl who Ate Hitler's Brain",
        'technique': '3d',
        'project_type': 'Commercial',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'
	},
    'big_buck_bunny': {
        'code': 'big_buck_bunny',
        'id': 98,
        'name': 'Big Buck Bunny',
        'technique': '3d',
        'project_type': 'Commercial',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'
	},
	'kardemommeby': {
        'code': 'kardemommeby',
        'id': 1008,
        'name': 'Kardemommeby',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active'
        },
    'bukkene': {
        'code': 'bukkene',
        'id': 1010,
		'fm': 275,
        'name': 'Bukkene Bruse',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active',
		'path_root': 'N:/bukkene/feature'
	},
    'spermageddon': {
        'code': 'spermageddon',
        'id': 1439,
		'fm': 395,
        'name': 'Spermageddon',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active',
		'path_root': 'N:/spermageddon/feature'
	},
	'sabeltann2': {
        'code': 'sabeltann2',
        'id': 1476,
        'name': 'Sabeltann 2',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active',
		'path_root': 'N:/sabeltann2/feature',
		'path_template': 2023
	},
	'fullgass': {
        'code': 'fullgass',
        'id': 1692,
        'name': 'Klypa',
        'technique': '3d',
        'project_type': 'Feature Film',
        'hello238': 'qshot.config.default_projects',
        'status': 'Active',
		'path_root': 'N:/fullgass/feature',
		'path_template': 2023
	},
    'qvisten_assets': {
        'code':'qvisten_assets',
        'name':'Qvisten',
        'id': 0,
        'project_type': 'Library',
        'technique': '3d',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects'
	},
    'all_versions': {
        'code':'all_versions',
        'name': 'All Versions',
        'id': 0,
        'project_type': 'Library',
        'technique': '3d',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects'
	},
    'qvisten_characters': {
        'code':'qvisten_characters',
        'name':'Qvisten Characters',
        'id': 0,
        'project_type': 'Library',
        'technique': '3d',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects'
	},
    'qvisten_stopmotion': {
        'code':'qvisten_stopmotion',
        'name':'Qvisten Stop Motion',
        'id': 0,
        'project_type': 'Library',
        'technique': 'Stop Motion',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects'
	},
    'mayarigs': {
        'code':'mayarigs',
        'name':'Maya Rigs',
        'id': 966,
        'project_type': 'Library',
        'technique': '3d',
        'status': 'Done',
        'HELLO': 'qshot.config.default_projects'
	},
    'assetlib_demo': {
        'code': 'assetlib_demo',
        'name': 'Blender Assets',
        'config': {},
        'id': 834,
        'technique': '3d',
        'project_type': 'Library',
        'status': 'Done',
        'config': {},
        'hello238': 'qshot.config.default_projects'
	},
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
	if 'path_template' not in x:
		x['path_template'] = 2020

# The project to load when starting Qshot for the first time
# If alternate is supplied, clicking the logo button on the left in the header
# will toggle between the default and the alternmate
import _qshot_bootstrap
if '-sqlite' in sys.argv or 'sqlite_file' in sys.argv:
	import logging
	logging.getLogger(__name__).warn(
		'Running with SQlite. Stetting default project to `demo_project`'
	)
	default_projects['default'] = default_projects['demo_project']
	default_projects['alternate'] = default_projects['demo_project']
else:
	default_projects['default'] = default_projects['spermageddon']
	default_projects['alternate'] = default_projects['sabeltann2']


ASSETLIB_IGNORE = (
	'assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
	'big_buck_bunny', 'sintel', 'test_project',
	'solan2', 'solan3', 'solan', 'hakkebakke', 'dmt', 'DELETE',
	'hakkebakke_pilot', 'mayarigs', 'matrevolusjon',
	'elias_filmkam','elias_island', 'delete989898', 'extw_rigs',
	'qshot_test_project', 'delete989898', 'kurt', 'solan2_animatic',
	'pipepath', 'qshot_testproject', 'big_buck_bunny'
)


if __name__=='__main__':
	for what, values in [
		('status', statuses()),
		('technique', techniques()),
		('project_type', project_types())]:
		for entry in values:
			if not os.path.exists(entry['icon']):
				print('Missing {code}: {icon}'.format(**entry))