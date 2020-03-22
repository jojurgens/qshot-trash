import time
import pprint
tm = time.time()
from qshot.api import _fnd
from qshot.api.project import ProjectProperties
import _qshot_bootstrap

COLUMNS = ('code', 'name', 'id', 'technique',
		   'project_type', 'path_root', 'status',
		   'client', 'fps', 'resolution', '_thumbnail',
		   'properties')

NO_PROJECT = dict((k, '') for k in COLUMNS)
NO_PROJECT.update({
		'code': 'NO_PROJECT',
		'name': 'NO_PROJECT',
		'id': -1,
		'technique': 'NO_PROJECT',
		'properties': {},
		'project_type': '3d'
	})
PROJECTS = {
	'NO_PROJECT': NO_PROJECT}

PROJECTNAMES = ['NO_PROJECT', 'assetlib_demo', 'big_buck_bunny', 'elias', 'hakkebakke',
				 'knutsen', 'knutsen2', 'knutsen2', 'kutoppen', 'kutoppen2',
				 'mayarigs', 'odd', 'olsenbanden_2016', 'qshot_test_project',
				 'qvisten_assets', 'qvisten_characters', 'qvisten_stopmotion',
				 'reven', 'sabeltann', 'solan2', 'solan3']

if __name__=='__main__':
	db_projects = _fnd('Project', {'operator': 'any',
								   'conditions': [['code', 'is', PROJECTNAMES],
												  ['status', 'is', 'Active'],
												  ['year', 'is', [2018, 2019, 2020]]]})

	for prj in db_projects:
		PROJECTS[str(prj['code'])] = entry = {}
		for k in ('code', 'name', 'id', 'technique',
				  'project_type', 'path_root', 'status',
				  'client', 'fps', 'resolution', '_thumbnail',
				  'properties'):
			v = prj[k]
			if isinstance(v, unicode):
				try:
					v = str(v)
				except UnicodeEncodeError:
					pass
			elif isinstance(v, long):
				v = int(v)
			entry[k] = v
		entry['properties'] = prj.properties.overrides()

	print time.time()-tm
	from qshot import PACKAGE_ROOT, Path
	f = Path(PACKAGE_ROOT, '_qshot_projects.py')
	f.write('PROJECTS = %s' % pprint.pformat(PROJECTS))