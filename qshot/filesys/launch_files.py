from __future__ import print_function
import os, time
from datetime import datetime
import subprocess
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
from qshot.qsix import basestring

def launch_files(projectname, files, program='', parent=None):
	if isinstance(files, basestring):
		files = [files] # we're meant to support opening multiple files here
	filepath = Path(files[0])

	if program:
		qstart_command(program, projectname, filepath)
	elif filepath.ext2 in ('ma', 'mb'):#, 'nk', 'hip', 'usd'):
		qstart_command('maya', projectname, filepath)
	elif filepath.ext2 == 'hip':
		qstart_command('houdini', projectname, filepath)
	elif filepath.ext2 == 'nk':
		qstart_command('nuke', projectname, filepath)
	elif filepath.ext2 in ('usd', 'usda'):
		qstart_command('usdview', projectname, filepath)
	else:
		filepath.startfile()

def qstart_command(app, projectname, filepath, parent=None, show_popup=True):
	cmd = 'qstart %s %s -file "%s"' % (app, projectname, filepath)
	print(cmd)
	subprocess.Popen(cmd, shell=True)
	if parent and show_popup:
		parent.app.gui.showPopupThing('Opening %s' % app.capitalize(), 1000, aboveMouse=True)

def mayascene(projectname, filepath, parent=None):
	qstart_command('maya', projectname, filepath)

def asset_usd(step, asset, parent=None):
	"""
	model, rig
	{projectdir}/assets/{assettype}/{assetname}/{step}/{assetname}_{step}.usd

	look
	{projectdir}/assets/{assettype}/{assetname}/look/{variation}/{version}/{assetname}_standin.usd
	"""
	from qshot.config.debug2 import PROJECTPATHS_REFACTOR # need fix - use projectpaths here!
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
	_launch_usdview(parent, asset, path)

def cache_usd(what, entity, parent=None):
	if entity['entity_type']=='Shot':
		seqname = entity['seqname']
		shotname = entity['code']
	elif entity['entity_type']=='Task':
		# fiuxme api.find Task join shot blablabla
		seqname = entity['code'].split('_')[0] # pray
		shotname = '_'.join(entity['code'].split('_')[:2]) # pray
	else:
		raise NotImplemented('cache_usd for entity type %s' % entity['entity_type'])

	from qshot.projectpaths import ProjectPaths
	from qshot.filesys import constants as ppk
	prp = ProjectPaths(project=entity['project'])
	cache_rootdir = Path(
		prp._ppget(ppk.IMSEQ_CACHE, seqname=seqname,
				   shotname=shotname, version='VERSION').split('VERSION')[0]
	)
	if 'main' not in cache_rootdir:
		cache_rootdir += '/main' # stupid old template

	if cache_rootdir.exists():
		cache_version_dirs = cache_rootdir.listdir('v0*')
		cache_version_dirs.reverse()

		for cache_version_dir in cache_version_dirs:
			if what=='open_cachedir':
				cachedir = (cache_version_dir + '/cache')
				if (cachedir.exists()
					and (cachedir.files('*.us*'))):
					cachedir.startfile()
					return
			else:
				path = cache_version_dir + '/cache/%s.usd' % what
				if not path.exists():
					path += 'a'
				if path.exists():
					_launch_usdview(parent, entity, path)
					return
	if parent:
		QtGui.QMessageBox.warning(
			parent, 'no such luck',
			'Could not find any cache versions in ' + cache_rootdir
		)

def _launch_usdview(parent, asset, path):
	if os.path.exists(path):
		cmd = 'start qstart usdview %s -file %s' % (asset['project']['code'], path)
		print(cmd)
		process = subprocess.Popen(cmd, shell=True)

		app = qshot.core.get_app_from_parent(parent)
		app.gui.showPopupThing('Opening %s' % parent, 2000, aboveMouse=True)
	else:
		QtGui.QMessageBox.warning(parent, 'Damn', 'Could not find file: %s' % path)

def assetsim_houdini(which_houdini, shot, parent=None):
	script = ("import qudini.build_scene.build_scene as bs\n"
			  "bs.build_scene_helper('%s', saveFile=True)") % shot['code']
	tempfile = Path().tempfile(prefix='houdini_assetsim-', suffix='.py')
	tempfile.write(script)

	cmd = 'qstart %s %s -file %s' % (which_houdini, shot['projectname'], tempfile)
	subprocess.Popen(cmd, shell=True)

	app = qshot.core.get_app_from_parent(parent)
	app.gui.showPopupThing('Opening Houdini...', 1000, aboveMouse=True)

	# Delete older houdini py tempfiles - but not the most recent ones,
	# in case user is launching several Harrys
	for f in Path().gettempdir().files('houdini_assetsim*'):
		mod = f.modified()
		if (datetime.now() - mod.datetime).seconds > 300:
			f.remove()