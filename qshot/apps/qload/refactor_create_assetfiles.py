from . import paths as qlpaths
import qtemplates as qtpl
import qshot
from qshot import Path
from qshot import api
from qshot.actions import bloody_mess
import qshot.projectpaths.assetpath2 as assetpath

# 2022-12-kill
'''
def taskMenu_getAssetFilesToCreate(entities, step):
	"""
	Called by

	 taskMenu_assetFileFolderCommands() in order to get list of existing and
	 missing files, which decides the enable state on the actions

	create_asset_step_files() - gets what to create and displays dialog and stuff.
	"""
	files_missing, files_exists = [], []

	# OLD STYLE
	assetpaths = []
	if entities[0]['entity_type']=='Task':
		for task in entities:
			asset = api.resolve('Asset', task['asset_id'])
			stepdir = qlpaths.path_from_entity(asset, step)
			assetpaths.append((asset['code'], asset['type'], stepdir))
	else:
		assetpaths = [(ass['code'], ass['type'], qlpaths.path_from_entity(ass, step))
						  for ass in entities]

	for (assetname, assettype, stepdir) in  assetpaths:
		create, exists = bloody_mess.get_what_files_to_create(stepdir, step, assetname,
																				assettype, default_create=True)
		files_missing.extend(create)
		files_exists.extend(exists)

	#...........................................................................
	# NEWER STYLE

	files_missing2, files_exists2 = _REFACTOR_get_all_assetfiles_to_create(entities, step)
	if files_missing != files_missing2:
		qshot.RAISE_HELL('files_missing mismatch')
	if files_exists != files_exists2:
		qshot.RAISE_HELL('files_exists mismatch')

	return stepdir, files_exists, files_missing


def _REFACTOR_get_all_assetfiles_to_create(entities, step, default_create=True):
	assetpaths = []
	if entities[0]['entity_type']=='Task':
		for task in entities:
			asset = api.resolve('Asset', task['asset_id'])
			stepdir = qlpaths.path_from_entity(asset, step)
			assetpaths.append((asset['code'], asset['type'], stepdir))
	else:
		assetpaths = [(ass['code'], ass['type'], qlpaths.path_from_entity(ass, step))
						  for ass in entities]

	files_missing, files_exists = [], []

	for (assetname, assettype, stepdir) in  assetpaths:

		#create, exists = bloody_mess.get_what_files_to_create(stepdir, step, assetname,
		#													  default_create=True)
		#files_missing.extend(create)
		#files_exists.extend(exists)

		#assetdir = path_from_entity(asset)
		default_files   = qlpaths.default_assetfiles(stepdir, step, assetname, assettype, default_create=True)
		default_folders = qlpaths.default_assetdirs( stepdir, step, assetname, assettype, default_create=True)

		# cheap hack to simpifly list
		if (default_files and step!='design'
			 and (len(default_folders) == 1
					and all([x.startswith(default_folders[0]) for x in default_files]))):
			filesfolders = default_files
		else:
			filesfolders = sorted(default_folders + default_files)
		#filesfolders = map(Path, filesfolders)

		for f in map(Path, filesfolders):
			if f.exists():
				files_exists.append(f)
			else:
				files_missing.append(f)
		return files_missing, files_exists
'''

def default_assetfiles_so_fucking_deprecated(asset, steps=None,
															flatten=False, serializable=False):
	#if PRINT:
	#	print('pp: default_assetfiles_so_fucking_deprecated')
	paths = assetpath.default_files_so_fucking_deprecated(asset, steps, flatten, serializable)
	return paths # type: dict
