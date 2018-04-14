import qshot.sql.helpers as sqh
from qshot.api.cache import ProjectCache

_CHECK_DB_STUFF = {

}

def _get_db_stuff(en):
	querystr = 'SELECT project_id FROM %s GROUP BY project_id' % table
	ids = [x['id'] for x in sqh.execute(querystr)]
	#projects = ProjectCache.get_buncha_projects(ids)

link_asset_shot = ['big_buck_bunny', 'dmt', 'knerten_02',
                   'pombar_2010_watermonster', 'solan', 'solan2', 'solan3',
                   'odd', 'solan2_animatic35', 'test_project', 'hakkebakke',
                   'hakkebakke_purgatory','elias']
link_asset_seq = ['knutsen','elias', 'kutoppen','qshot_test_project']

has_takes = ['solan', 'solan2', 'solan3', 'knerten4',
             'hakkebakke_pilot', 'hakkebakke']

has_render = ['solan3','kutoppen']

def show_movie_panel(pagetype, projectname):
	if pagetype == 'Movie':
		return True
	if pagetype != 'Shot':
		return False
	##if 'show_movie_panel' not in _CHECK_DB_STUFF:
	##	ids = [x['project_id'] for x in sqh.execute('SELECT project_id FROM Movie GROUP BY project_id')]
	##	_CHECK_DB_STUFF['show_movie_panel'] = ids
	##return project_id in _CHECK_DB_STUFF['show_movie_panel']
	return True # fix this later - need to check which projects do have movies


def show_activity_panel(pagetype, project_id):
	if pagetype=='Task':
		return True
	if pagetype not in ('Asset','Sequence','Shot','Version','Version'):
		return False
	if 'show_activity_panel' not in _CHECK_DB_STUFF:
		ids = [x['project_id'] for x in sqh.execute('SELECT project_id FROM Activity GROUP BY project_id')]
		_CHECK_DB_STUFF['show_activity_panel'] = ids
	return project_id in _CHECK_DB_STUFF['show_activity_panel']