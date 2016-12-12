"""Misc commands called from gui. Unlike actions; these are not dependent on the gui"""

from qshot import Path
import qshot.projectpaths.projectpaths as prp


def open_dir(entity_type, entity, projectpaths=None, callback=None):
	if entity_type == 'Shot':
		path = get_shotdir(entity, projectpaths)
	if entity_type == 'Version':
		import qshot.projectpaths.version_path as vpath
		path = vpath.get_path(entity).parent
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


##def get_versiondir(version, *x, **xx):
##	return Path(version['path_root'], version['path_base']).parent


def export_webpage(what, entities):
	entity_type = entities[0]['entity_type']
	import qshot.apps.print_list as print_list

	if what == 'export_entity_gallery_webpage':
		print_list.print_shot_gallery(entities)

	elif entity_type in ('Shot','Sequence') and what == 'export_entitylist_webpage':
		print_list.print_shotlist(entities)

	elif entity_type == 'Asset' and what == 'export_entitylist_webpage':
		print_list.print_assetlist(entities)

	else:
		raise Exception('Unsupported entity type')


def export_excel(what, headers, data, callback=None):
	import qshot.apps.print_list.export_excel as export_excel
	rowdata_new = []
	for row in data:
		for i, col in enumerate(row):
			if len(col)>2 and col[0] == '"' and col[-1]=='"':
				row[i] = col[1:-1]
	result = export_excel.write_excel(headers, data)
	if callback:
		callback(result)

