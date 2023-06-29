try:
	import qtemplates
except:
	try:
		from qshot.lib import qtemplates
	except:
		# Lots of stuff will actually break if QTemplates is missing, but at
		# least we'll be able to actually launch QShot. Last saw this when
		# missing `pyaml` in Python 3.11
		print('# EROER 3826: Failed to import qtemplates')

from qshot import loggers
LOG = loggers.getLogger(__name__)

import qshot
if qshot.TYPE_CHECKING:
	from qshot.sql.model import Asset
	from qshot.api import AssetEntity, AssetList
	from qshot import Path

PRINT = False

class PathsRefactorError(Exception):
	pass

def path_from_entity(entity, # type: dict | Asset | AssetEntity | AssetList
                     step = '',
					 variation = '',
					 version = None,
                     default_devfile = False,
                     default_pubfile = False,
					 latest = True,
					 db = True,
					 logging=True):
	"""
	This function generates a path for a Qshot asset, based on the path template system.
	Only asset paths supported at this point - it's possible this function will support
	shots, seqs and versions later on - or there may be separate functions.

	Parameters:
		entity:            The entity dictionary.
		step:              The task step (optional).
		variation/variant: The asset variant.
		version:           The version of the asset.
		default_devfile:   If True, default dev file path is used.
		default_pubfile:   If True, default published file path is used.
		latest:            If getting default_pubfile, get path to the symlinked file
		                   rather than the versioned file - if the latest system is
						   supported on the project the asset belongs to
		db (bool, optional): If True, fetches data from the database.

	Returns:
		str|Path: The generated path.
	"""

	if not PRINT:
		print('pp: path_from_entity')
	result = ''
	if entity['entity_type'] == 'Asset':
		"""
		# Legacy old school
		prp_args = {
		    'asset': entity,
		    'step': step,
		    'default_devfile': default_devfile,
		    'default_pubfile': default_pubfile,
		    'db': db
		}
		prp_path = assetpath.assetpath_from_entity(**prp_args)
		"""
		qtemplates_args = {
			 'asset': entity['code'],
			 'type': entity['type'].lower(),
			 'step': step,
			 'projectdir': entity['project']['path_root']
		}
		what = 'assetdir'
		if step:
			if default_devfile:
				what = 'asset_workfile'
			elif default_pubfile:
				what = 'asset_pubfile'
			else:
				what = 'asset_stepdir'

		# The new funky
		qtp_path = qtemplates._get_value(what, **qtemplates_args)
		#if qtp_path != prp_path and step not in ('look', 'groom'):
		#	print('Mismatch: %s - old: %s' % (what, prp_path))
		#	print('Mismatch: %s - new: %s' % (what, qtp_path))
		#	raise PathsRefactorError(what)
		result = qtp_path

	if logging:
		LOG.nag(
			'Got path {result} ({ent}, {step}, {variation}, {default_devfile}, {default_pubfile}'
			.format(ent = qshot._entity_hash(entity, include_projectname=False), **locals())
		)
	return result # type: Path

def default_assetfiles(entities, # type: list[dict] | list[Asset] | list[AssetEntity] | AssetList
					   step = '',
					   existing_only=False,
					   missing_only=False,
					   **kwargs):
	"""
	Gets default paths for a list of entities.

	Parameters:
		entities: List of entities.
		step: The task step.
		existing_only (bool, optional): If True, returns only existing paths.
		missing_only (bool, optional): If True, returns only missing paths.
		**kwargs: Other parameters to be used in path generation.

	Returns:
		list[Path]: The list of paths for default asset files.
	"""
	paths = []
	if entities[0]['entity_type']=='Task':
		# If the entities are of type Task, fetch the corresponding assets
		asset_ids = [e['asset_id'] for e in entities]
		from qshot import api
		entities = api.find('Asset', id=asset_ids, map_entity=False)
	for entity in entities:
		if entity['entity_type'] != 'Asset':
			raise NotImplementedError(entity['entity_type'])
		kwargs.update({
			'asset': entity['code'],
			'type': entity['type'].lower(),
			'step': step,
			'projectdir': entity['project']['path_root'],
			'projectdir': entity['project']['path_root'],
			'ext': 'ma',
			'template': entity['project']['path_template']
		})
		default_dirs  = qtemplates._get_value('default_assetdirs', **kwargs)
		default_files = qtemplates._get_value('default_assetfiles', **kwargs)
		paths.extend(default_dirs + default_files)

	if existing_only or missing_only:
		existing, missing = [], []
		for p in sorted(paths):
			if p.exists():
				existing.append(p)
			else:
				missing.append(p)
		if existing_only:
			result = existing
		else:
			result = missing
	else:
		result = paths
	return sorted(result) # type: list[Path]