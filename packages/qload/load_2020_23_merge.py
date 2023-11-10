"""
Load methods for projects that use the old 2020 template, up to Spermageddon and Bukkene.
Sabeltann 2 uses the newer template
"""
import qshot
from qshot import constants as qc
from qshot import loggers, Path
from qshot.config.tasks.step import STEPS3

from . import lib
from . import paths
from .paths import AssetMissingVariation
from . import load as load_2023

LOG = loggers.getLogger(__name__)

def load_filelist_merge(entities, filters=None, order_by='code', template=2023):
	# Good thing that Daniel is leaving, he would get a brain aneurysm if he saw this...

	filters = filters or {}
	LOG.info('load_filelist_2020 - %i entities (%i filters)'
	         % (len(entities), len([x for x in filters.values() if x])))

	# First get all default paths. We'll merge this with registered
	# ProjectFiles below, but simce a lot of files aren't registered a lot of
	# the time, we\ll end up using a combination of default paths and
	# registered ones
	# paths.get_default_paths is the same as ``Context.get_default_paths()`` -
	# cheap hack that returns all expected files on an asset
	if template==2023:
		from .load import get_default_paths_2023
		default_paths = get_default_paths_2023(entities,
											   filters.get('steps'),
											   template=2023)
		db_files_by_entity = {}
##		files2 = []
	else:
		default_paths = paths.get_default_paths(entities)

		# Get all database records for projectfiles linked to given assets.
		files1_db = paths.get_projectfiles2(entities, filters)

		db_files_by_entity, path_root, path_base = {}, '', ''
		for f in files1_db:
			# Arrange into dict, keyed by entity id and path to asset file
			db_files_by_entity.setdefault(f['asset_id'], {})
			path_root = f['entity']['project'].path_root
			path_base = lib.clean_path(f['path_base'], path_root) # 		tpl_resolve.split_project

			if path_root.endswith('/feature') and path_base.startswith('feature/'):
				# Ugly hack to deal with new style folder structure - like on Kardemomme
				# This should be handled by qtemplates, but no time to fix that at the moment
				path_base = path_base[len('feature/'):]
			db_files_by_entity[f['asset_id']][path_base.lower()] = f

		# Can't use context.get_default_paths(), since we may have
		# multiple entities selected
		#files2 = files1_db[:] # put each version of the file list into new vars, for debugging

	# *.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.

	filter_steps = filters.get('steps', [])
	files2 = []
	for f in default_paths:
		if f['step']=='design' or (filter_steps and f['step'] not in filter_steps):
			continue
		if filters.get('hide_missing') and not f['dev']['exists'] and not f['pub']['exists']:
			continue
		if filters.get('published_only')  and not f['pub']['exists']:
			continue
		# Add entries for any expected default file that is not included list of database ProjectFile records
		path_root = f['entity']['project'].path_root
		path_base = lib.clean_path(f['code'], path_root)
		if path_base.lower() not in db_files_by_entity.get(f['entity']['id'], {}):
			f['link_code'] = f['entity']['code']
			f['assetname'] = f['entity']['code']
			f['link_type'] = 'Asset'
			f['placeholder'] = True
		else:
			f['placeholder'] = False
		files2.append(f)

	if template==2020:
		"""HACKY CODE ALERT 1"""
		# Add entity to each file instance
		# Gonna do some fancy context stuff with this
		# This is just soooo hacky
	files3 = []
	for f in files2:
		only_pub_exists = not f['dev']['exists'] and f['pub']['exists']
		is_maya_file = f.get('file_ext','ma') in ('ma','mb')

		if template==2020:
			if filters.get('published'):
				if not f['pub']['exists']:
					continue
			if filters.get('exists'):
				if not f['dev']['exists'] and not f['pub']['exists']:
					continue

		load_2023._thumbnail_hack(f, is_maya_file, only_pub_exists)

		# goddamn hacking:
		if 'file_ext' not in f:
			if only_pub_exists:
				f['name'] += '.' + Path(f['pub']['path']).ext2
			else:
				f['name'] += '.' + Path(f['dev']['path']).ext2
		else:
			f['name'] += '.'+f['file_ext']

		entity = f['entity']
		STEP = qc.qload.pf_step
		f[STEP] = STEPS3['Asset'].get(f[STEP], f[STEP])

		#tasks_w_step = [t for t in entity['tasks'] if t['step']==f['step']]
		f['project'] =  entity['project']
		f['full_path'] = f['code']
		if f['project']['path_root'].replace('\\','/') not in f['full_path'].replace('\\','/'):
			# todo normpath
			f['full_path'] = f['project']['path_root'] + '/' + f['full_path']

		f['context_data'] = {
		    'filepath': f['code'],
		    'entity': entity,
		    STEP: {'code': f[STEP], 'name': f['step'].capitalize()},
		    'project': entity['project']
		}
		files3.append(f)

	"""HACKY CODE ALERT 2"""
	# TODO: Check file exists/date in thread if not filtering by file exists/published

	for f in files3:
		step = f['step']
		try:
			weight = f['step'].weight
		except AttributeError:
			weight = 666
		f['code'] = '%s/%04d' % (f['entity']['code'].lower(), weight)

	if order_by:
		files3 = sorted(files3,key=lambda x: x[order_by])

	for f in files3:
		for k, v in f['dev'].items():
			f['dev_'+k] = v
		for k,v in f['pub'].items():
			f['pub_'+k] = v
		for k in ('type','path_root','path_ref'):
			#if k in f['entity']:
			f['asset_'+k] = f['entity'][k]


	try:
		from .load_publishevents import fetch_latest_snapshot_thumbnail
		fetch_latest_snapshot_thumbnail(files3, inject=True)
	except Exception as err:
		print('thumb fail:', repr(err))

	if template==2023:
		return [AssetMissingVariation(**f) for f in files3]
	else:
		for i, f in enumerate(files3):
			if not isinstance(f, paths.AssetVariation):
				files3[i] = paths.AssetVariation(**f)
		return files3