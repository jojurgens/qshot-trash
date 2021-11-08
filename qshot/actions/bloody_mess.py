# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

import os
from qshot import Path, api
import qshot.api.db as db
import qshot.projectpaths.assetpath2 as assetpath2


def _submit_cache__build_command(projectname, shitBalls, options, env, qcache_version,
								 FLAGS, QCACHE_DEFAULT_VERSION):
	flags = [x for x in FLAGS if options.get(x) and x!='assets']
	argstring = '--' + (' --'.join(flags)) if flags else ''

	commands = []
	for scenePath, shots in sorted(shitBalls.items()):
		env = env.copy()
		env['QCACHE_VERSION'] = qcache_version or QCACHE_DEFAULT_VERSION
		submitscript = (r'{MAIN_SCRIPTDIR}\qcache\qcache-{QCACHE_VERSION}'
						r'\qcache\submit\submit_cache_to_qube.py').format(**env)
		#submitscript = "S:\pipeline\qscripts\qcache\qcache_1.6.2\scripts\submit_cache.py"

		if not os.path.exists(submitscript):
			return ["QCache %s could not be found. Please select another version" % qcache_version]

		if options.get('assets'):
			assets = options.get('assets').strip().replace(' ',',').replace(',,',',')
			assets = ' --assets %s ' % assets
		else:
			assets = ''
		cmd = [r'c:\python27\python.exe {submitscript}',
			   (' --projectname "{project}"' if qcache_version != '1.7.6' else ''),
			   ' --shots "{shots}"',
			   ' --animfile "{scene}"',
			   ' {flags}{assets}']
		cmd = ' '.join(cmd).format(submitscript = submitscript,
								   project = projectname,
								   shots =  ','.join([s['code'] for s in shots]),
								   flags = argstring,
								   scene = scenePath,
								   assets = assets)
		if qcache_version != '1.7.6':
			cmd += ' --bootstrap'
		commands.append(str(cmd))
	return commands


def resolve_asset_db_path(asset, assetdir_only=False):
	# This only uses path info stored on asset
	# todo: Misc overriding project root location though env vars
	if not asset['path_root'] and not asset['path_ref']:
		return ''
	projectdir = asset['project']['path_root'].replace('\\', '/')
	root =  asset['path_root'].replace('\\', '/') if asset['path_root'] else ''
	rig =  asset['path_ref'].replace('\\', '/') if asset['path_ref'] else ''
	if not root.startswith(projectdir) and ':' not in root:
		root = projectdir + '/' + root

	path = ''
	if assetdir_only:
		path = root
	else:
		if ':' in rig:
			# Avoid silliness when both root and rig are complete filepaths. If so, rig wins
			root = ''
		if root and rig:
			path = root + '/' + rig
		elif root:
			path = root
		elif rig:
			path = rig
	if path:
		path = os.path.normpath(path)
	return path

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
	return get_what_files_to_create_deprecating_this_crap(step, default_files, default_folders)

def get_what_files_to_create_deprecating_this_crap(step, default_files, default_folders):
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