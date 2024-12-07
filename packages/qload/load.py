from qshot.qsix import basestring, map2, reload
import time
from random import randint
from qshot.lib import qtemplates

import qshot
from qshot import api
import qshot.sql.model as m
from qshot import constants as qc
from qshot import icons2 as qicons
from qshot import loggers, Path
from qshot.config.tasks.step import STEPS3
from qshot.qt import QtGui, Qt

from . import constants as c
from . import lib
from . import publish_scratch
from . import requests
from . import settings
from qshot.core import context as qs_context
from .datatypes import AssetVariant, AssetMissingVariant
from .load_2020 import load_filelist_2020
from .publish_scratch import MISSING_FILES_THUMBNAIL, _DEFAULT_THUMBNAIL

LOG = loggers.getLogger(__name__)


def load_filelist_2023(entities, filters, template=2023, order_by='code'):
	"""Goddamn hack"""
	total_load_time = time.time()
	filters = filters or {}
	LOG.info('load_filelist - %i entities (%i filters)'
	         % (len(entities), len([x for x in filters.values() if x])))
	LOG.info(u'load_filelist_2023: %s, %s, %s' % (
		[x['code'] for x in entities], filters, template
	))

	# First get all default paths. We'll merge this with registered
	# ProjectFiles below, but since a lot of files aren't registered a lot of
	# the time, we'll end up using a combination of default paths and
	# registered ones
	# `paths.get_default_paths()` is the same as `Context.get_default_paths()` -
	# a cheap hack that returns all expected files on an asset
	default_paths = get_default_paths_2023(entities,
										   filters.get('steps'),
										   template=2023)

	db_files_by_entity = {}
	files2 = []
	filter_steps = filters.get('steps', [])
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
			files2.append(f)
		else:
			f['placeholder'] = False

	files3 = []
	for f in files2:
		only_pub_exists = not f['dev']['exists'] and f['pub']['exists']
		is_maya_file = f.get('file_ext','ma') in ('ma','mb')

		_thumbnail_hack(f, is_maya_file, only_pub_exists)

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
		##step = f['step']
		try:
			weight = f['step'].weight
		except AttributeError:
			weight = 666
		f['code'] = '%s/%04d' % (f['entity']['code'].lower(), weight)

	if order_by:
		files3 = sorted(files3,key=lambda x: x[order_by])

	for f in files3:
		for k, v in f['dev'].items():
			f['dev_' + k] = v
		for k, v in f['pub'].items():
			f['pub_' + k] = v
		for k in ('type', 'path_root', 'path_ref'):
			if k in f['entity']:
				f['asset_' + k] = f['entity'][k]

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
		from .load_snapshots import fetch_latest_snapshot_thumbnail
		fetch_latest_snapshot_thumbnail(files3, inject=True)
	except Exception as err:
		print('thumb fail:', repr(err))

	total_load_time = time.time() - total_load_time
	logIfSlow = loggers.chooseLevel(LOG, total_load_time, 0.1)
	logIfSlow('load_filelist_2023 took {:.1f} sec'.format(total_load_time))
	print('load_filelist_2023 took {:.1f} sec'.format(total_load_time))

	return  files3 #[AssetMissingVariation(**f) for f in files3]


def get_default_paths_2023(entities, steps=None, template=2020):
	"""Same as ``Context.get_default_paths()`` - cheap hack that returns all expected files on an asset"""
	LOG.debug('get_default_paths')
	from qshot.config.tasks import get_steps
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
		]

	for entity in entities:
		for step in steps:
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
			variants =  ['default']
			tm = time.time()
			if stepdir.exists():
				for subdir in stepdir.dirs():
					variant_name = subdir.name
					if variant_name != 'default':
						# Resolve full path to variant workfile, and add it to list of variants if it exists
						variant_workfile = qtemplates._get_value('asset_workfile',
																 variation = variant_name,
																 **tpl_args)
						if variant_workfile.exists():
							variants.append(variant_name)
			_total_scan_time.append(time.time()-tm)

			for variant in variants:
				tpl_args['variation'] = variant

				pub = qtemplates._get_value('asset_pubfile', version='latest', **tpl_args)
				dev = qtemplates._get_value('asset_workfile', **tpl_args)

				for f in (dev, pub):
					f.step = str(step)
					f._is_file = True
					f._isdir = False
				dev.is_master = True
				dev.is_public = False
				pub.is_master = False
				pub.is_public = True

				entry = {
					'thumbnail': publish_scratch._DEFAULT_THUMBNAIL,
					'entity_type': 'ProjectFile',
					'code':        dev.str,
					'name':        dev.stem,
					'id':          None,
					'rootdir':     rootdir,
					'usdfile':     usdfile,
					qc.qload.pf_step: getattr(dev, 'step', '<step>'),
					#'master':      '.ma' in dev, # hacketi
					#'public':      '.mb' in dev, # hop
					#'category':    'Master' if dev.is_master else ('Public' if dev.is_public else ''),
					#'type':        'File' ,#if is_file else ('Folder' if is_dir else ''),
					#'path':         dev,
					#'hello':        'sodio9wsdo9',
					 #'_DEFAULT_PLACEHOLDER': True,
					#'obj':          dev,
					 'dev': api.publish.get_fucking_filedata(
						 dev, check_file=settings.CHECK_FILE
						 ),
					 'pub': api.publish.get_fucking_filedata(
						 pub, check_file=settings.CHECK_FILE
					 )
				}
				#if entry['master'] or True:
				entry['entity'] = entity
				if entry['dev']['exists'] or entry['pub']['exists']:
					entry = AssetVariant(exists=True, **entry)
				else:
					entry = AssetMissingVariant(exists=False, **entry)
				paths.append(entry)

	logIfSlow = loggers.chooseLevel(LOG, sum(_total_scan_time), 0.1)
	logIfSlow('get_default_paths_2023 took {:.1f} sec'.format(sum(_total_scan_time)))

	return paths # type: list[AssetVariant]

# S:/pipeline/test_projects/pipepath/FeaTurE/asset/animal/angryOctopus/look/VAR/dev/angryOctopus-look-VAR.ma

def load_custom_filelist(app, what):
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
			files = ['N:/kutoppen2/asset/char/gauteWinter/rig/gauteWinter_rig.mb',
			         'N:/kutoppen2/asset/char/horseyHorseson/rig/horseyHorseson_rig.mb',
			         'N:/kutoppen2/asset/char/moskWinter/rig/moskWinter_rig.mb',
			         'N:/kutoppen2/asset/vehicle/carMorKari/rig/carMorKari_rig.mb',
			         'N:/kutoppen2/asset/vehicle/tractor/rig/tractor_rig.mb']

	entries = []
	for f in files:
		try:
			ctx = qs_context.context_from_path(f)
			ctx_files = load_filelist([ctx.entity],
				                      filters={'step': [ctx.step]})
			entries.extend(ctx_files)
		except qshot.exc.FindOneError:
			qshot.report_exception()
	if what!='Recent':
		entries = sorted(entries, key=lambda x: x['dev_path'])
	return entries


def _thumbnail_hack(f, is_maya_file, only_pub_exists):
	if f.get('thumbnail'):
		current_thumbnail = Path(f['thumbnail']['thumbnail_path'])
		default_thumbnail = current_thumbnail.name in (Path(_DEFAULT_THUMBNAIL['thumbnail_path']).name,
		                                               Path(MISSING_FILES_THUMBNAIL['thumbnail_path']).name)
	else:
		current_thumbnail, default_thumbnail = None, True

	if is_maya_file:
		if only_pub_exists and default_thumbnail:
			f['thumbnail'] = _DEFAULT_THUMBNAIL
		elif not f['dev']['exists']:
			f['thumbnail'] = MISSING_FILES_THUMBNAIL

if 1:
	def loadSnapshotList(sourceData, just_the_path=False,
	                     fuckingHackOhMyGod=None, map_entity=None):
		if settings.SCAN_SNAPSHOT_DIR:
			from . import load_snapshots
			return load_snapshots.loadSnapshotList(
				sourceData, just_the_path, fuckingHackOhMyGod, map_entity
			)
##		publishevents1 = []
##		dirpath_relative = None
		path_full = None

		if isinstance(sourceData, basestring):
			path_full = sourceData
		else:
			path_full = sourceData['full_path']

		path_full = Path(path_full).fslash
		if path_full.isfile():
			path_full = path_full.parent
		LOG.debug('loadSnapshotList for "%s"' % path_full)

		#publishevents2 = m.PublishEvent.find(#    m.PublishEvent.path_full.like('%s%%' % path_full))
		publishevents = requests.publishevents_by_path(path_full)

		# infinite recurse on extract() - fuck it
		if publishevents:
			if isinstance(publishevents[0], m.PublishEvent):
				qshot.RAISE_HELL('PublsihEvent is sql record')
				publishevents = [x.__dict__.copy() for x in publishevents]
			elif not isinstance(publishevents[0], dict):
				publishevents = [x.DATA for x in publishevents]

		for x in publishevents:
			x['entity_type'] = 'PublishEvent'
			x['PROJECTFILE_WHORE_HACK'] = sourceData
			x['fuckingHackOhMyGod'] = fuckingHackOhMyGod
		return publishevents
		#-----------------------------------------------------------------------
		##""" HACKY CODE ALERT - PublishEvents sorting"""
		### `code` column is replaced with a number counting from newest record and down
		### worst hack of the week, to get sorting to work
		##shatapp = dict((x['sourcefile_date'], x) for x in publishevents)
		###-----------------------------------------------------------------------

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
