# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

from qshot import Path
import qshot.api.db as db
import qshot.projectpaths.assetpath2 as assetpath2

def get_asset_paths(entities, selected_task_step, default_devfile=False):
	paths = {}
	if not isinstance(entities, (list,tuple)):
		entities = [entities]
	for entity in entities:
		if entity['entity_type']=='Task':
			asset = db.execute('SELECT code from Asset WHERE id=%i' % entity['asset_id'])
			asset = asset[0]
			asset['id'] = entity['asset_id']
			step = entity['step']
		else:
			step = selected_task_step
			asset = entity
		# -------------------------
		if step=='proxy':
			step = 'model'
		if step=='sim':
			step = 'rig'

		path = assetpath2.ap2_assetdir_from_entity(asset, step,
		                                           default_devfile=default_devfile)
		paths[asset['code']] = [asset, step, path]
	return paths

def validate_create_stepfiles(asset, step): # migrate to asset_commands
	"""Assert that asset type has been set, and that asset.path_root is valid if it has been set"""
	if not asset['type'] and not asset['path_root']:
		message = ("Asset type has not been set. "
		           "Can't figure out path to asset folder.")
		return False, message, 'type'

	if asset['path_root']:
		illegal = ([x for x in asset['path_root'] if x in list('<>"|?*')]
		           or ':' in asset['path_root'][2:])

		if illegal :
			message = ("The Root Folder that has been defined in Qshot for\n"
			           "this asset contains one of the following illegal characters:\n"
			           "< > : \" | ? : *\n\n"
			           "Please correct the Root Folder path, then try again.")
			return False, message, 'path_root'
	return True, '', ''


def get_what_files_to_create(assetdir, step, assetname, default_create=True):
	default_files   = assetpath2.ap2_default_files(  assetdir, step, assetname, default_create=True)
	default_folders = assetpath2.ap2_default_folders(assetdir, step, assetname, default_create=True)

	# cheap hack to simpifly list
	if (default_files and step!='design'
	    and (len(default_folders) == 1
	         and all([x.startswith(default_folders[0]) for x in default_files]))):
		filesfolders = default_files
	else:
		filesfolders = sorted(default_folders + default_files)
	filesfolders = map(Path, filesfolders)

	create, exists = [], []
	for f in filesfolders:
		if f.exists():
			exists.append(f)
		else:
			create.append(f)
	return create, exists