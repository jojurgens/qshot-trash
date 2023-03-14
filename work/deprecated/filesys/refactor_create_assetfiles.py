from . import paths as qlpaths
import qtemplates as qtpl
import qshot
from qshot import Path
from qshot import api
from qshot.actions import bloody_mess
import qshot.projectpaths.assetpath2 as assetpath




def default_assetfiles(assetdir, step, assetname, assettype, safe=True, default_create=True):
	if PRINT:
		print('pp: default_assetfiles')
	paths = assetpath.ap2_default_files(assetdir, step, assetname, safe, default_create)
	if UPPERCASE:
		paths = [p.upper() for p in paths]
	paths2 = qtpl._get_value('default_assetdirs', asset=assetname, step=step, type=assettype)
	return paths # type: list[Path]

def default_assetfiles2(asset, steps):
	if PRINT:
		print('pp: default_assetfiles2')
	paths = assetpath.ap2_default_files2(asset, steps).upper()
	if UPPERCASE:
		paths = [p.upper() for p in paths]
	return paths # type: dict

def default_assetdirs(assetdir, step, assetname, assettype, default_create=True):
	if PRINT:
		print('pp: default_assetdirs')
	paths = assetpath.ap2_default_folders(assetdir, step, assetname, default_create=True) # type: list[Path]
	if UPPERCASE:
		paths = [p.upper() for p in paths]
	return paths # type: list[Path]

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




"""
def _OLD_get_what_files_to_create(assetdir, step, assetname, default_create=True):
	default_files   = qlpaths.default_assetfiles(  assetdir, step, assetname, default_create=True)
	default_folders = qlpaths.default_assetdirs(assetdir, step, assetname, default_create=True)
	return _OLD_get_what_files_to_create_deprecating_this_crap(step, default_files, default_folders)

def _OLD_get_what_files_to_create_deprecating_this_crap(step, default_files, default_folders):
	# cheap hack to simpifly list
	if (default_files and step!='design'
	    and (len(default_folders) == 1
	         and all([x.startswith(default_folders[0]) for x in default_files]))):
		filesfolders = default_files
	else:
		filesfolders = sorted(default_folders + default_files)
	filesfolders = map2(Path, filesfolders)

	create, exists = [], []
	for f in filesfolders:
		if f.exists():
			exists.append(f)
		else:
			create.append(f)
	return create, exists
"""