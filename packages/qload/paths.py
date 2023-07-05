from __future__ import division, print_function # has division
from qshot.qsix import basestring, map2

import os
from random import randint

import qshot
from qshot import loggers
import qshot.constants as c
from qshot import Path
import qshot.api as api
import qshot.sql.model as m
from qshot import filesys

from . import settings
from . import publish_scratch
from . import requests

LOG = loggers.getLogger(__name__)


class AssetVariation(qshot.sdict):
	def __init__(self, *args, **kwargs):
		super(AssetVariation, self).__init__(*args, **kwargs)
		self.is_public = None
		self.is_master = None
		self.is_file = True
		self.is_dir = False
		if self.id is None:
			self.id = randint(-9999999999, -1000000000)

	def __repr__(self):
		return '<%s %s %s>' % (self.__class__.__name__, self.entity['code'], self.step)


class AssetMissingVariation(AssetVariation):
	pass


def get_projectfiles2(entities, filters):
	""" Get all database records for projectfiles linked to given assets.

	`filters`: Dict with options for *exists*, *published* *step*
	"""
	# called by:
	# import qload.load; qload.load_2020.load_filelist_2020

	filters = filters or {}
	entities_by_id = dict((int(x['id']),x) for x in entities)
	_ids = list(entities_by_id.keys())
	ProjFile = m.ProjectFile

	LOG.debug('get_projectfiles from db for %i entities (%i filters)'
			  % (len(entities), len([x for x in filters.values() if x])))

	_ids = list(entities_by_id.keys())

	query = (ProjFile.query(ProjFile,
							m.Asset.code.label('asset_path_root'),
							m.Asset.code.label('asset_path_base'),
							m.Asset.code.label('assetname'),
							m.Asset.id.label('asset_id'))
					.join((m.Asset, ProjFile.assets))
					.filter(m.Asset.id.in_(_ids))
					)

	# filter hack @9e4901
	if 'step' in filters:
		if isinstance(filters['step'], basestring):
			qshot.RAISE_HELL('step argument should be list')
			query = query.filter(ProjFile.step==filters['step'])
		else:
			query = query.filter(ProjFile.step.in_(filters['step']))

	querystr = m.sqh.format_query(query)
	all_files = requests.execute_query(querystr)


	if 'dev' in __file__ and not qshot.sql.SQA_1_4:
		file_ids = sorted([int(x['id']) for x in all_files])
		if _ids == [9868]: # baker
			if file_ids != [4696, 4697, 4698, 4804]:
				qshot.RAISE_HELL('sql no fun')
		if _ids == [9870]: # bastianMs
			if file_ids != [4621, 4622]:
				qshot.RAISE_HELL('yet another hack that came back and bit me in the ass')

		# Very cheap hack that broke in SqlAlchemy 1.4
		# Just testing that new version works the same
		qshot._PY3_SQA_ERRORS.append('sqa14 ProjFile.query id=_ids')
		ugly_query = (ProjFile.query(ProjFile,
									 m.Asset.code.label('asset_path_root'),
									 m.Asset.code.label('asset_path_base'),
									 m.Asset.code.label('assetname'),
									 m.Asset.id.label('asset_id'))
							 .join((m.Asset, ProjFile.assets))
							 .filter(ProjFile.assets.any(id=_ids))
							 )

		# filter hack @9e4901
		if 'step' in filters:
			if isinstance(filters['step'], basestring):
				qshot.RAISE_HELL('step argument should be list')
				ugly_query = ugly_query.filter(ProjFile.step==filters['step'])
			else:
				ugly_query = ugly_query.filter(ProjFile.step.in_(filters['step']))

		ugly_querystr = api.format_query(query)
		ugly_querystr = ugly_querystr.replace('`Asset`.id = [','`Asset`.id IN (')\
							         .replace(']))',')))')
		ugly_files = requests.execute_query(ugly_querystr)
		assert all_files == ugly_files

	# make sure results from both queries are the same
	file_ids = sorted([int(x['id']) for x in all_files])
	if _ids == [9868]: # baker
		if file_ids != [4696, 4697, 4698, 4804]:
			qshot.RAISE_HELL('sql no fun')
	if _ids == [9870]: # bastianMs
		if file_ids != [4621, 4622]:
			qshot.RAISE_HELL('yet another hack that came back and bit me in the ass')


	entities = dict((x['id'],x) for x in entities)
	for f in all_files:
		f['HORE'] = 'siduejhde39'
		f['entity'] = entities[f['asset_id']]
		f['entity_type'] = 'ProjectFile'

		# fuck me, what a hack - faen3812
		# set file_exists, file_created, etc for dev file
		f['dev'] = api.publish.get_fucking_filedata(f['code'], check_file=settings.CHECK_FILE)

		# Same for published file
		mb = f['code'].replace('/dev/','/').replace('.ma','.mb')
		f['pub'] = api.publish.get_fucking_filedata(mb, check_file=settings.CHECK_FILE)

		# HACK HACK HACK @faen3812
		# This shit is done on default (none existing) paths as well
	return map2(qshot.sdict, all_files)



def get_default_paths(entities, steps=None):
	"""Same as ``Context.get_default_paths()`` - cheap hack that returns all expected files on an asset"""
	LOG.debug('get_default_paths')
	paths = []
	from qshot.config.tasks import get_steps

	if isinstance(steps, basestring):
		steps = [steps]
	elif not steps:
		steps = get_steps('Asset', entities[0]['project']['code'])

	for i, entity in enumerate(entities):
		for y, step in enumerate(steps):
			pub = filesys.path_from_entity(
				entity, step, default_pubfile=True
			)
			dev = filesys.path_from_entity(
				entity, step, default_devfile=True
			)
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
				    c.qload.pf_step: getattr(dev, 'step', '<step>'),
				    #'master':      '.ma' in dev, # hacketi
				    #'public':      '.mb' in dev, # hop
				    #'category':    'Master' if dev.is_master else ('Public' if dev.is_public else ''),
				    #'type':        'File' ,#if is_file else ('Folder' if is_dir else ''),
				    #'path':         dev,
				    #'hello':        'sodio9wsdo9',
					 #'_DEFAULT_PLACEHOLDER': True,
				    #'obj':          dev,
					 'dev':          api.publish.get_fucking_filedata(dev, check_file=settings.CHECK_FILE),
					 'pub':          api.publish.get_fucking_filedata(pub, check_file=settings.CHECK_FILE)
			}
			#if entry['master'] or True:
			entry['entity'] = entity
			entry = AssetVariation(**entry)
			paths.append(entry)
	LOG.debug('Got %i paths with filesys.path_from_entity()' % len(paths))
	return paths # type: list[AssetVariation]



def size_pretty(path, size=None):
	'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
	size = size and size or os.path.getsize(path)
	suffixes = [("bytes",2**10), ("kb",2**20), ("mb",2**30), ("gb",2**40), ("tb",2**50)]
	for suf, lim in suffixes:
		if size > lim:
			continue
		else:
			value = round(size / (lim / 2**10), 1)
			if suf in ('bytes','kb') or value > 100:
				value = int(value)
			return '%s %s' % (value, suf)

def setExplorerWidgetPath(panel, context, itemData):
	LOG.debug('setExplorerWidgetPath')
	if not itemData:
		panel.hide_widgets()
	else:
		path = Path(context.filepath)
		requested = parent = path.parent
		select_file = path
		warning = ''
		if not parent.exists() and parent.endswith('/dev'):
			parent = parent.parent
			select_file = path.replace('/dev/','/').replace('.ma','.mb')
			if not parent.exists():
				warning = 'Showing nearest existing parent folder'

		panel.do_set_folder_refactoring(parent, select_file,
		                                warning_text=warning)
		panel.show_widgets()
