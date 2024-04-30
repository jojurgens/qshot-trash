import os
from datetime import datetime
import subprocess
import qshot
from qshot.qsix import basestring
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib import qtemplates as qtpl
import qshot.config.environment as qenv
from . import launch_files

def asset_usd_2020(step, asset, parent=None):
	"""
	model, rig - 2020 template
	{projectdir}/assets/{assettype}/{assetname}/{step}/{assetname}_{step}.usd

	look - 12023 template
	{projectdir}/assets/{assettype}/{assetname}/look/{variation}/{version}/{assetname}_standin.usd

	all steps, 2023 template
	{projectdir}/asset/{type}/{asset}/{step}/{variant}/pub/{version}/{asset}-{step}-{variant}-{version}-{extra}.{ext}


	"""
	from qshot.filesys import PROJECTPATHS_NEEDFIX
	look_tpl = (
		'{project[path_root]}/asset/{type}/{code}/look/{variation}/'
		'{version}/{code}_standin.usd'
	)
	model_rig_tpl = '{project[path_root]}/asset/{type}/{code}/{step}/{code}_{step}.usd'
	path_tpl = look_tpl if step=='look' else model_rig_tpl

	if step=='look':
		variation = '__default'
		# cheap hack
		lookdir = path_tpl.split('{variation}')[0] + '/__default'
		lookdir = Path(lookdir.format(**asset))
		if lookdir.exists():
			subdirs = [p.name for p in lookdir.dirs()]
			versions = [x for x in subdirs if x.startswith('v')]
			if versions:
				version = versions[-1]
			else:
				version = 'UNKNOWN'
		else:
			version = 'UNKNOWN'
	else:
		variation = version = ''
	path = path_tpl.format(step=step, version=version, variation=variation, **asset)

	launch_files._launch_usdview(parent, asset, path)


def cache_usd_2020(what, entity, parent=None):
	if entity['entity_type']=='Shot':
		seqname = entity['seqname']
		shotname = entity['code']
	elif entity['entity_type']=='Task':
		# fiuxme api.find Task join shot blablabla
		seqname = entity['code'].split('_')[0] # pray
		shotname = '_'.join(entity['code'].split('_')[:2]) # pray
	else:
		raise NotImplemented('cache_usd for entity type %s' % entity['entity_type'])

	from .path_template import PathTemplate
	from qshot.filesys import constants as ppk

	ptp = PathTemplate(project=entity['project'])
	cache_rootdir = Path(
	    ptp._ppget(
	        ppk.IMSEQ_CACHE, seqname=seqname, shotname=shotname, version='SPLOINK'
	        ).split('SPLOINK')[0]
	)
	if 'main' not in cache_rootdir:
		cache_rootdir += '/main' # stupid old template

	if cache_rootdir.exists():
		cache_version_dirs = cache_rootdir.listdir('v0*')
		cache_version_dirs.reverse()

		for cache_version_dir in cache_version_dirs:
			if what == 'open_cachedir':
				cachedir = Path(cache_version_dir, 'cache')
				if cachedir.exists() and cachedir.files('*.us*'):
					cachedir.startfile()
					return
			else:
				path = cache_version_dir + '/cache/%s.usd' % what
				if not path.exists():
					path += 'a'
				if path.exists():
					launch_files._launch_usdview(parent, entity, path)
					return
	if parent:
		qshot._PY3_ERRORS.append('crashes on multiple shows')
		QtGui.QMessageBox.warning(
		    qshot.get_app(parent).window,
			'No such luck',
		    'Could not find any cache versions in ' + cache_rootdir,
		)