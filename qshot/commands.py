"""Misc commands called from gui. Unlike actions; these are not dependent on the gui"""

from qshot import Path
import qshot.projectpaths.projectpaths as prp


def open_dir(entity_type, entity, projectpaths=None, callback=None):
	if entity_type == 'Shot':
		path = get_shotdir(entity, projectpaths)
	if entity_type == 'Version':
		path = get_versiondir(entity)
	if not path.exists():
		if callback:
			return callback(entity_type, entity, projectpaths, path, False)
		else:
			raise OSError(path)

	if path not in ('','.',None):
		path.startfile()

	if callback:
		return callback(entity_type, entity, projectpaths, path, True)
	return path



def get_shotdir(shot, projectpaths=None):
	if shot.get('path_root'):
		return Path(shot['path_root'])
	else:
		projectpaths = prp.ProjectPaths(shot['projectname'], shot['seqname'], shot['code'])
		return projectpaths.get('shotdir')

def get_versiondir(version, *x, **xx):
	return Path(version['path_root'], version['path_base']).parent

