"""
Load methods for projects that use the new 2023 template, starting with Sabeltann2.
Spermageddon, Bukkene and older use the use the old 2020 template
"""
# DOC
from qshot.qsix import basestring, map2
import sys, time
from qshot.lib import qtemplates

import qshot
from qshot import constants as qc
from qshot import icons2 as qicons
from qshot import loggers, Path
from qshot.config.tasks.step import STEPS3
from qshot.qt import QtGui, Qt
from qshot.core import context as qs_context
from qshot.config.tasks import get_steps

if qshot._API2:
	from qshot import api2 as api
else:
	from qshot import api

from . import constants as c
from . import lib
from . import requests
from . import settings
from . import datatypes
from . import legacy

LOG = loggers.getLogger(__name__)


def load_filelist_2023(entities, filters, template=2023, order_by='code'):
	"""Assembles a list of `AssetVariant`s (with additional data for gui display)
	based on entities and filtering criteria.

	1. First, `get_default_paths_2023()` retrieves expected file paths for the
	   provided entities and their respective steps as a list of `AssetVariant` objects.
	   These paths are generated automatically based on the path template
	2. But then `get_default_paths_2023()` ALSO looks on disk for any additional variants
	3. And THEN it checks all paths on disk and retrieves stats for those files that do exist.

	Quite an amazing mess of tangled spaghetti!

	The result is returned to `load_filelist_2023()` and merged with
	registered `ProjectFiles` - meaning variants that have been saved to the
	database. As a lot of files aren't registered a lot of the time, we'll
	end up using a combination of default paths and registered ones.

	NOTE: The part above about `ProjectFiles` is a lie. That functionality
	must have fallen off the wagon at some point during some refactor. It's
	kind'a useles as it is now anyway, since not all files are registered to
	db

	We then apply filtering rules to the file list, and add additional
	metadata to each AssetVariant object for gui display.
	"""
	# Example locals, to help ChatGPT and CoPilot:
	"""
	{'entities': [
	    {'code': 'bird', 'entity_type': 'Asset','id': 14363, 'path_ref': None,
		'path_root': None, 'project': <ProjectEntity fullgass (1692)>,'type': 'Char'}],
	'filters': {'hide_missing': False, 'published_only': False, 'steps': None},
	'order_by': 'code','template': 2023}
	"""
	total_load_time = time.time()
	filters = filters or {}
	LOG.info(u'load_filelist_2023: %s, %s, %s' % (
		[x['code'] for x in entities], filters, template
	))

	"""
	`get_default_paths_2023()` retrieves expected file paths for the provided entities
	 and their respective steps as a list of `AssetVariant` objects.

	`AssetVariant` represents a variant of an asset/step. All asset steps have a default variant,
	but then there may be other versions of the same asset - for example *'wet_hair',
	'missing_left_leg', 'dressed_up_as_a_donkey'*, etc holding attributes for:

	- **File Paths & States:** `code`, `name`, `rootdir`, `full_path`, `dev`, `pub`.
	- **Entity Info:** `entity`, `entity_type`, `context_data`.
	- **Flags & Types:** `file_loaded_state`, `is_public`, `is_master`, `placeholder`.
	- **Utility Data:** `asset_type`, `assetname`, sizes, ages for dev and pub states.

	'"""
	# `paths.get_default_paths()` is the same as `Context.get_default_paths()` -
	# a cheap hack that returns all expected files on an asset
	default_paths = get_default_paths_2023(
	    entities, filters.get('steps'), template=template
	)
	# Example locals, to help ChatGPT and CoPilot:
	"""
	default_paths
	[<AssetVariant bird-model-default exists: False>,
	 <AssetVariant bird-look-default exists: False>,
	 <AssetVariant bird-cloth-default exists: False>,
	 <AssetVariant bird-groom-default exists: False>,
	 <AssetVariant bird-shapes-default exists: False>,
	 <AssetVariant bird-assfx-default exists: False>,
	 <AssetVariant bird-rig-default exists: False>,
	 <AssetVariant bird-setdress-default exists: False>]
	default_paths[0].__dict__
	{'asset_type': '',
	 'assetname': 'bird',
	 'code': 'N:/fullgass/feature/asset/char/bird/model/default/dev/bird-model-default.ma',
	 'context_data': {},
	 'dev': {'age': '4 months ago',
			 'created': datetime.datetime(2024, 7, 3, 10, 27, 59, 2),
			 'created_str': 'Jul 03, 10:27',
			 'created_str_short': 'Jul 03',
			 'exists': True,
			 'ext': 'ma',
			 'last_seen': datetime.datetime(2024, 11, 28, 23, 34, 30, 674000),
			 'modified': datetime.datetime(2024, 7, 3, 10, 27, 59, 2),
			 'modified_str': 'Jul 03, 10:27',
			 'modified_str_short': 'Jul 03',
			 'path': Path('N:/fullgass/feature/asset/char/bird/model/default/dev/bird-model-default.ma'),
			 'size_bytes': 3812828L,
			 'size_mb': 3L},
	 'dev_age': '',
	 'dev_created': ... same as all keys in 'dev' above, but with prefix
	 'entity': {'code': 'bird', ... same as entity above,
	 'entity_type': 'ProjectFile',
	 'exists': False,
	 'file_loaded_state': '',
	 'full_path': '',
	 'hello': 'lwikdioweuidujiweujdiuj',
	 'id': None,
	 'is_dir': False,
	 'is_file': False,
	 'is_master': False,
	 'is_public': False,
	 'link_code': 'bird',
	 'link_type': 'Asset',
	 'name': 'bird-model-default',
	 'placeholder': True,
	 'project': None,
	 'pub': {'age': '4 months ago',
			 'created': datetime.datetime(2024, 7, 3, 10, 27, 55, 2),
			 'created_str': 'Jul 03, 10:27',
			 'created_str_short': 'Jul 03',
			 'exists': True,
			 'ext': 'mb',
			 'last_seen': datetime.datetime(2024, 11, 28, 23, 34, 30, 677000),
			 'modified': datetime.datetime(2024, 7, 3, 10, 27, 55, 2),
			 'modified_str': 'Jul 03, 10:27',
			 'modified_str_short': 'Jul 03',
			 'path': Path('N:/fullgass/feature/asset/char/bird/model/default/pub/latest/bird-model-default-latest.mb'),
			 'size_bytes': 2631252L,
			 'size_mb': 2L},
	 'pub_age': '',
	 'pub_created': ... same for all keys in pub, with prefix
	 'rootdir': Path('N:/fullgass/feature/asset/char/bird'),
	 'step': 'setdress',
	 'thumbnail': 'thumbnail_path': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg'},
	 'usdfile': Path('N:/fullgass/feature/asset/char/bird/bird.usda')}
	"""
	# Actual comment:
	"""
	We will merge this `default_paths` with registered `ProjectFiles` -
	meaning variants that have been saved to the database - below. But as a
	lot of files aren't registered a lot of the time, we'll end up using a
	combination of default paths and registered ones.

	UPDATE: WHole database functionality is currently disabled


	# C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\packages\qload\_deprecated\paths.py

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
	"""

	db_files_by_entity = {}
	files2 = []
	filter_steps = filters.get('steps', [])
	# *.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.

	for f in default_paths:
		f = f # type: datatypes.AssetVariant

		if f.step=='design' or (filter_steps and f.step not in filter_steps):
			continue
		if (
		    filters.get('hide_missing')
		    and not f.dev['exists']
		    and not f.pub['exists']
		    ):
			continue

		if filters.get('published_only')  and not f.pub['exists']:
			continue

		# Add entries for any expected default file that is not included list of database ProjectFile records
		path_root = f.entity['project']['path_root']
		path_base = lib.clean_path(f.code, path_root)

		if path_base.lower() not in db_files_by_entity.get(f.entity['id'], {}):
			f.link_code = f.entity['code']
			f.assetname = f.entity['code']
			f.link_type = 'Asset'
			f.placeholder = True
			files2.append(f)
		else:
			f.placeholder = False

	files3 = []
	for f in files2:
		# Example locals:
		"""
		>>> f
		<AssetVariant bird-model-default exists: False>
		>>> f.step
		'setdress'
		>>> path_root
		'N:/fullgass/feature'
		>>> path_base
		'asset/char/bird/model/default/dev/bird-model-default.ma'
		>>> f.link_code
		''
		>>> f.assetname
		''
		>>> f.link_type
		''
		>>> f.placeholder
		False
		>>> files2

		>>> f[STEP]
		model
		>>> type(f[STEP])
		<class 'qshot.config.tasks.step.Step'>
		>>> f[STEP].__dict__
		{'code': 'setdress',
		 'icon': Icon('C:/qvisten_pipeline/qshot/qshot-stable/resources/icons/gui/grey_16.png'),
		 'id': 19,
		 'name': 'Model',
		 'parent_step': None,
		 'substep': False,
		 'used_in': 'Asset',
		 'weight': 19}

		"""
		only_pub_exists = not f.dev['exists'] and f.pub['exists']
		is_maya_file = f.get('file_ext','ma') in ('ma','mb')

		_thumbnail_hack(f, is_maya_file, only_pub_exists)

		# goddamn hacking:
		if 'file_ext' not in f:
			if only_pub_exists:
				f.name += '.' + Path(f.pub['path']).ext2
			else:
				f.name += '.' + Path(f.dev['path']).ext2
		else:
			f.name += '.' + f.file_ext

		STEP = qc.qload.pf_step
		f[STEP] = STEPS3['Asset'].get(f[STEP], f[STEP])

		#tasks_w_step = [t for t in entity['tasks'] if t['step']==f.step']]
		f.project =  f.entity['project']
		f.full_path = f.code

		if '\\' in f.project['path_root'] or '\\' in f.full_path:
			qshot.RAISE_HELL('slash')

		if f.project['path_root'].replace('\\','/') not in f.full_path.replace('\\','/'):
			# todo normpath
			f.full_path = f.project['path_root'] + '/' + f.full_path

		f.context_data = {
		    'filepath': f.code,
		    'entity': f.entity,
		    STEP: {'code': f[STEP], 'name': f.step.capitalize()},
		    'project': f.entity['project']
		}
		files3.append(f)

	"""HACKY CODE ALERT 2"""
	# TODO: Check file exists/date in thread if not filtering by file exists/published

	for f in files3:
		##step = f.step']
		try:
			weight = f.step.weight
		except AttributeError:
			weight = 666
		f.code = '%s/%04d' % (f.entity['code'].lower(), weight)

	if order_by:
		files3 = sorted(files3, key=lambda x: x[order_by])

	for f in files3:
		for k, v in f.dev.items():
			f['dev_' + k] = v
		for k, v in f.pub.items():
			f['pub_' + k] = v
		# asset.path_rooot, asset.path_ref were deprecated years ago!
		#for k in ('type', 'path_root', 'path_ref'):
		#	#if k in f.entity']:
		#	f.asset_' + k] = f.entity'][k]
		f.asset_type = f.entity['type']

		# If running in Maya, set some flags depending on whether current file
		# is referenced or loadedFile load state is determined based on whether the file is loaded or referenced in a host application.
		if lib.is_loaded_in_hostapp(f, caller='gui_display'):
			f.file_loaded_state = 'loaded_in_hostapp'
		elif lib.is_referenced_in_hostapp(f):
			if lib.reference_is_loaded(f):
				f.file_loaded_state = 'referenced'
			else:
				f.file_loaded_state = 'unloaded_reference'
		else:
			f.file_loaded_state = ''

	try:
		from .load_publishevents import fetch_latest_snapshot_thumbnail
		fetch_latest_snapshot_thumbnail(files3, inject=True)
	except Exception as err:
		print('thumb failure oh no:', repr(err))
	total_load_time = time.time() - total_load_time
	logIfSlow = loggers.chooseLevel(LOG, total_load_time, 0.1)
	logIfSlow('load_filelist_2023 took {:.1f} sec'.format(total_load_time))
	print('load_filelist_2023 took {:.1f} sec'.format(total_load_time))

	assert all([isinstance(ass, datatypes.AssetVariant) for ass in files3]) # ass = files3[0]
	return files3



def get_default_paths_2023(entities, steps=None, template=2020):
	# type: (list[dict], list[str], bool) -> list[datatypes.AssetVariant]
	"""Generates default expected file paths for given entities and steps using the 2023 template.

	For each entity and step, it:

	 *  Calls `_get_usd__oh_i_dont_know()` to determine the
		 - **tpl_args** - For example `{'asset': 'chicken', 'projectdir': 'N:/fullgass/feature', 'step': model, 'template': 2023.0, 'type': 'char'}`
		 - **rootdir** - *N:/fullgass/feature/asset/char/chicken*
		 - **usdfile** - *N:/fullgass/feature/asset/char/chicken/chicken.usda*
		 - **stepdir** - *N:/fullgass/feature/asset/char/chicken/model*
	 *  Calls `_search_for_variants_on_disk()`, which searches for existing
		variants by looking into the step directory.
		 - If the step directory exists, it lists subdirectories (variants).
		 - If a variant's workfile exists, it adds that variant to the list.
	 *  For each variant, constructs the development (*dev*) and published (*pub*)
		file paths using the template system.
	* Populates an `AssetVariant` object with file data.
	* Retrives stats for each file (if they exist) using `api.publish.get_fucking_filedata()`
	* Returns a list of `AssetVariant` or `AssetMissingVariant` representing the shit that will show in the gui
	"""
	LOG.debug('get_default_paths')
	if not isinstance(entities, list):
		entities = [entities]

	paths = []
	_total_scan_time = []

	if isinstance(steps, basestring):
		steps = [steps]
	elif not steps:
		steps = [
			st for st in get_steps('Asset', entities[0]['project']['code'])
			if st!='design'
		] # eg [model, look, cloth, groom, shapes, assfx, rig, setdress]
	entities_variants = []
	for entity in entities:
		# Example locals:
		"""
		steps
		[model, look, cloth, groom, shapes, assfx, rig, setdress]
		entity
		{'code': 'bird',
		 'entity_type': 'Asset',
		 'id': 14363,
		 'project': <ProjectEntity fullgass (1692)>,
		 'type': 'Char'}
		tpl_args, rootdir, usdfile, stepdir
		({'asset': 'bird',
		  'projectdir': 'N:/fullgass/feature',
		  'step': model,
		  'template': 2023.0,
		  'type': 'char'},
		 Path('N:/fullgass/feature/asset/char/bird'),
		 Path('N:/fullgass/feature/asset/char/bird/bird.usda'),
		 Path('N:/fullgass/feature/asset/char/bird/model'))
		variant_names
		Traceback (most recent call last):
		  Debug Console, prompt 41, line 1
		NameError: name 'variant_names' is not defined
		template
		2023
		"""
		entity = {
			'code': entity['code'],
			'type': entity['type'],
			'id': entity['id'],
			'project': entity['project'],
			'entity_type': entity['entity_type'],
			#{	'path_root': entity['project']['path_root'],
			#	'path_template': entity['project']['path_template'],
			#
			#	'code':  entity['project']['path_root'] # 2020 tpl needs it
			#	}
			} # type: ignore # debug only, to see exactly which values we need

		for step in steps:
			tm = time.time()
			"""
			Get the qtemplates args that will be used further down when constructing
			more paths, along with
			 - **rootdir** - N:/fullgass/feature/asset/char/chicken
			 - **usdfile** - N:/fullgass/feature/asset/char/chicken/chicken.usda
			 - **stepdir** - N:/fullgass/feature/asset/char/chicken/model
			"""
			tpl_args, rootdir, usdfile, stepdir = _get_usd__oh_i_dont_know(entity, step)
			# Example locals:
			"""({'asset': u'bird',
			    'projectdir': 'N:/fullgass/feature',
			    'step': model,
			    'template': 2023.0,
			    'type': 'char'},
			    Path('N:/fullgass/feature/asset/char/bird'),
			    Path('N:/fullgass/feature/asset/char/bird/bird.usda'),
			    Path('N:/fullgass/feature/asset/char/bird/model'))
			"""
			# `variant_names` is list of all variants found in stepdir.
			# There will always be a 'default' variant
			variant_names =  ['default']
			if template==2023:
				# Search on disk for existing variants
				found = _search_for_variants_on_disk(stepdir, tpl_args)
				_total_scan_time.append(time.time()-tm)
				if found:
					variant_names.extend(found)

			entities_variants.append(
				datatypes.AssetPathData(
					entity=entity, step=step, tpl_args=tpl_args, rootdir=rootdir,
					usdfile=usdfile, stepdir=stepdir, variant_names=variant_names
				))

	for assdata in entities_variants:
		assdata = assdata # type:  AssetPathData
		if 1:
			for variant in variant_names:
			# Example locals:
				"""
				>>> assdata
				<AssetPathData bird, model, N:/fullgass/feature/asset/char/bird, variants: ['default']
				>>> assdata.__dict__
				{'entity': {'code': 'bird',
							'entity_type': 'Asset',
							'id': 14363,
							'project': <ProjectEntity fullgass (1692)>,
							'type': 'Char'},
				 'rootdir': Path('N:/fullgass/feature/asset/char/bird'),
				 'step': model,
				 'tpl_args': {'asset': 'bird',
							  'projectdir': 'N:/fullgass/feature',
							  'step': model,
							  'template': 2023.0,
							  'type': 'char'},
				 'usdfile': Path('N:/fullgass/feature/asset/char/bird/bird.usda'),
				 'variant_names': ['default']}
				>>> pub
				Path('N:/fullgass/feature/asset/char/bird/model/default/pub/latest/bird-model-default-latest.mb')
				>>> dev
				Path('N:/fullgass/feature/asset/char/bird/model/default/dev/bird-model-default.ma')

				>>> dev2
				{'age': '4 months ago',
				 'created': datetime.datetime(2024, 7, 3, 10, 27, 59, 2),
				 'created_str': 'Jul 03, 10:27',
				 'created_str_short': 'Jul 03',
				 'exists': True,
				 'ext': 'ma',
				 'last_seen': datetime.datetime(2024, 11, 28, 23, 47, 30, 333000),
				 'modified': datetime.datetime(2024, 7, 3, 10, 27, 59, 2),
				 'modified_str': 'Jul 03, 10:27',
				 'modified_str_short': 'Jul 03',
				 'path': Path('N:/fullgass/feature/asset/char/bird/model/default/dev/bird-model-default.ma'),
				 'size_bytes': 3812828L,
				 'size_mb': 3L}
				>>> pub2
				{'age': '4 months ago',
				 'created': datetime.datetime(2024, 7, 3, 10, 27, 55, 2),
				 'created_str': 'Jul 03, 10:27',
				 'created_str_short': 'Jul 03',
				 'exists': True,
				 'ext': 'mb',
				 'last_seen': datetime.datetime(2024, 11, 28, 23, 47, 30, 337000),
				 'modified': datetime.datetime(2024, 7, 3, 10, 27, 55, 2),
				 'modified_str': 'Jul 03, 10:27',
				 'modified_str_short': 'Jul 03',
				 'path': Path('N:/fullgass/feature/asset/char/bird/model/default/pub/latest/bird-model-default-latest.mb'),
				 'size_bytes': 2631252L,
				 'size_mb': 2L}
				>>> variant
				<AssetVariant bird-model-default exists: False>
				>>> variant.__dict__
				{'asset_type': '',
				 'assetname': '',
				 'code': 'N:/fullgass/feature/asset/char/bird/model/default/dev/bird-model-default.ma',
				 'context_data': {},
				 'dev': {'age': '4 months ago',
				...
				same as shown above
				"""
				tpl_args['variation'] = variant
				if template==2020:
					assdata.entity['entity_type'] = 'Asset'
					pub = legacy.path_from_entity(
						assdata.entity, assdata.step, default_pubfile=True
					)
					dev = legacy.path_from_entity(
						assdata.entity, assdata.step, default_devfile=True
					)
				else:
					pub = qtemplates._get_value(
						'asset_pubfile', version='latest', **assdata.tpl_args
					)
					dev = qtemplates._get_value(
						'asset_workfile', **assdata.tpl_args
					)

				for f in (dev, pub):
					f.step = str(step)
					f._is_file = True
					f._isdir = False
				dev.is_master = True
				dev.is_public = False
				pub.is_master = False
				pub.is_public = True

				# jeezus
				dev2 = api.publish.get_fucking_filedata(
					dev, check_file=settings.CHECK_FILE
				)
				pub2 = api.publish.get_fucking_filedata(
					pub, check_file=settings.CHECK_FILE
				)

				variant = datatypes.AssetVariant(
					thumbnail = c._DEFAULT_THUMBNAIL,
					entity_type = 'ProjectFile',
					code = dev.str,
					name = dev.stem,
					id = None,
					rootdir = assdata.rootdir,
					usdfile = assdata.usdfile,
					hello = 'lwikdioweuidujiweujdiuj',
					step = getattr(dev, 'step', '<step>'),
					entity = assdata.entity,
					dev = dev2,
					pub = pub2,
				)

				paths.append(variant)

	logIfSlow = loggers.chooseLevel(LOG, sum(_total_scan_time), 0.1)
	logIfSlow('get_default_paths_2023 took {:.1f} sec'.format(sum(_total_scan_time)))

	return paths


def _search_for_variants_on_disk(stepdir, tpl_args):
	"""Returns names of variants found on disk"""
	found = []
	if stepdir.exists():
		for subdir in stepdir.dirs():
			variant_name = subdir.name
			if variant_name != 'default':
				# Resolve full path to variant workfile, and add it to list of variants if it exists
				variant_workfile = qtemplates._get_value(
				    'asset_workfile', variation=variant_name, **tpl_args
				)
				if variant_workfile.exists():
					found.append(variant_name)
	return found


def _get_usd__oh_i_dont_know(entity, step):
	"""
	Retrieves the root folder, USD file, and step folder for an asset and step.

	For example, with arguments
	- **entity**: `{'code': 'chicken', 'type': 'Char', 'project': {'path_root': 'N:/fullgass/feature', 'path_template': 2023.0}}`
	- **step**: `'model'`

	`qtemplates.get()` is called with these arguments: ::
	```python
	  qtemplates.get(
		  key = 'assetdir',
		  type = 'char',
		  step = 'model',
		  asset = 'chicken',
		  projectdir = 'N:/fullgass/feature',
		  template = 2023.0
	  )
	```
	Which gives us the the path to the asset root folder - *'N:/fullgass/feature/asset/char/chicken'*

	We then construct the usd and step folder paths based on this and return...

	- **tpl_args** - `{'asset': 'chicken', 'projectdir': 'N:/fullgass/feature', 'step': model, 'template': 2023.0, 'type': 'char'}`
	- **rootdir** - `Qpath('N:/fullgass/feature/asset/char/chicken')`
	- **usdfile** - `Qpath('N:/fullgass/feature/asset/char/chicken/chicken.usda')`
	- **stepdir** - `Qpath('N:/fullgass/feature/asset/char/chicken/model')`

	-
	"""
	entity = {
		'code': entity['code'],
		'type': entity['type'],
		'project': {
			'path_root': entity['project']['path_root'],
			'path_template': entity['project']['path_template']
			}
		} # type: ignore # debug only, to see exactly which values we need
	tpl_args = {
		'template': entity['project']['path_template'],
		'asset': entity['code'],
		'type': entity['type'].lower(),
		'step': step,
		#'variation': '*',
		#'version': '*',
		'projectdir': entity['project']['path_root']
	   }
	# First get ALL available variants
	rootdir = qtemplates._get_value('assetdir', **tpl_args)
	usdfile = rootdir / entity['code'] + '.usda'
	stepdir = qtemplates._get_value('asset_stepdir', **tpl_args)
	return tpl_args, rootdir, usdfile, stepdir

# Favorites, recent, references. Currenty disabled
"""
def load_custom_filelist(app, what, template=2023):
	# Load favorites etc. Not in use at the moment...
	LOG.info('load_custom_filelist %s' % what)
	if what=='Recent':
		files = []
		for f in [x[0] for x in app.preferences2018.recent_files(app.project.id)]:
			if f not in files:
				files.append(f)
	elif what=='Favorites':
		files = app.preferences2018.favorites(app.project.id)
	else:
		if c.MAYA:
			import pymel.core as pc
			refs = [ref.path for ref in pc.listReferences()]
			files = map2(str, sorted(set(refs)))
		else:
			return []

	entries = []
	for f in files:
		try:
			ctx = qs_context.context_from_path(f)
			if template==2020:
				from . import load_2020
				ctx_files = load_2020.load_filelist_2020(
				    [ctx.entity], filters={'step': [ctx.step]}
				)
			else:
				ctx_files = load_filelist_2023(
				    [ctx.entity], filters={'step': [ctx.step]}
				)
			entries.extend(ctx_files)
		except qshot.exc.FindOneError:
			qshot.report_exception()
	if what!='Recent':
		entries = sorted(entries, key=lambda x: x['dev_path'])
	return entries
"""

def _thumbnail_hack(f, is_maya_file, only_pub_exists):
	# type: (datatypes.AssetVariant, bool, bool) -> None
	if f.thumbnail:
		current_thumbnail = Path(f.thumbnail['thumbnail_path'])
		default_thumbnail = current_thumbnail.name in (
			Path(c._DEFAULT_THUMBNAIL['thumbnail_path']).name,
			Path(c.MISSING_FILES_THUMBNAIL['thumbnail_path']).name
		)
	else:
		current_thumbnail, default_thumbnail = None, True

	if is_maya_file:
		if only_pub_exists and default_thumbnail:
			f.thumbnail = c._DEFAULT_THUMBNAIL
		elif not f.dev['exists']:
			f.thumbnail = c.MISSING_FILES_THUMBNAIL

def load_assetlist(self, projectname, show_quicklinks=True):
	LOG.info("AssetTocWidget.load('%s')" % projectname)

	# hackety hock - we set task/asset id on each item, then we'll use
	# these two dicts to get hold of actual entity data
	self.lazyAssModelHack = {}

	self.projectname = projectname
	widget = self
	widget.clear()
	assets_sorted = fetch_assets_tasks(projectname)
	if not assets_sorted:
		return []

	if show_quicklinks:
		for k in ('Favorites', 'Recent', 'References'):
			assetItem = QtGui.QTreeWidgetItem(widget)
			assetItem.setIcon(0, {'Favorites': qicons.icons.heart.QIcon,
								  'Recent': qicons.icons.history.QIcon,
								  'References': qicons.qshot.maya3_reference.QIcon}[k])
			widget.setFirstItemColumnSpanned(assetItem, True)
			assetItem.setData(0, Qt.DisplayRole, k)
			assetItem.setData(1, Qt.DisplayRole, k)

	for asstype in sorted(assets_sorted.keys()):
		assets = assets_sorted[asstype]
		typeItem = QtGui.QTreeWidgetItem(widget, [asstype])
		widget.setFirstItemColumnSpanned(typeItem, True)

		for ass in assets:
			stupidHack = ('Asset',ass['id'],ass['code'])
			assetItem = QtGui.QTreeWidgetItem(typeItem)
			assetItem.setData(1, Qt.DisplayRole, ass['code'])
			assetItem.setData(1, Qt.EditRole, stupidHack)
			self.lazyAssModelHack[stupidHack] = ass

	widget.expandToDepth(0)
	return assets

USE_CACHE = None
def fetch_assets_tasks(projectname):
	LOG.info('')
	# caching assets, used when developing gui
	if USE_CACHE:
		cache = Path(r'C:\qvisten_pipeline\qshot\.cache\assets_pickle_%s.pcl' % projectname)
		try:
			assets_sorted = cache.read(pickle=True)
			return assets_sorted
		except:
			pass

	assets = requests.fetch_assets_tasks(projectname)

	assets_sorted = dict((x['type'], []) for x in assets)
	for x in assets:
		assets_sorted[x['type']].append(x)

	if USE_CACHE:
		cache = Path(r'C:\qvisten_pipeline\qshot\.cache\assets_pickle_%s.pcl' % projectname)
		cache.write(assets_sorted, pickle=True)
	return assets_sorted
