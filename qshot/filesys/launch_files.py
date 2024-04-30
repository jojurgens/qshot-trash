import os
from datetime import datetime
import subprocess
import qshot
from qshot.qsix import basestring
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib import qtemplates as qtpl
import qshot.config.environment as qenv


def launch_files(projectname, files, program='', parent=None):
	if isinstance(files, basestring):
		files = [files] # we're meant to support opening multiple files here
	filepath = Path(files[0])

	if program:
		qstart_command(program, projectname, filepath, '', parent)
	elif filepath.ext2 in ('ma', 'mb'): # , 'nk', 'hip', 'usd'):
		qstart_command('maya', projectname, filepath, '', parent)
	elif filepath.ext2 == 'hip':
		qstart_command('houdini', projectname, filepath, '', parent)
	elif filepath.ext2 == 'nk':
		qstart_command('nuke', projectname, filepath, '', parent)
	elif filepath.ext2 in ('usd', 'usda'):
		qstart_command('usdview', projectname, filepath, '-studio dev', parent)
	else:
		filepath.startfile()


def qstart_command(app, projectname, filepath, arguments='', parent=None, show_popup=True):
	cmd = 'qstart %s %s -file "%s"' % (app, projectname, filepath)
	if arguments:
		cmd += ' ' + arguments.strip()
	print(cmd + ' qshot.filesys.launch_files.qstart_command()')
	subprocess.Popen(cmd, shell=True)
	if parent and show_popup:
		qshot.get_app(parent).window.showPopup(
		    'Opening %s' % app.capitalize(), 1000, aboveMouse=True
		)


def mayascene(projectname, filepath, parent=None):
	qstart_command('maya', projectname, filepath)


def asset_usd(step, asset, smartass=False, parent=None):
	"""
	model, rig - 2020 template
	{projectdir}/assets/{assettype}/{assetname}/{step}/{assetname}_{step}.usd

	look - 12023 template
	{projectdir}/assets/{assettype}/{assetname}/look/{variation}/{version}/{assetname}_standin.usd

	all steps, 2023 template
	{projectdir}/asset/{type}/{asset}/{step}/{variant}/pub/{version}/{asset}-{step}-{variant}-{version}-{extra}.{ext}


	"""
	if asset['project']['path_template'] == 2023:
		path = qtpl._get_value(
			'asset_smartass' if smartass else 'asset_pubfile',
			template = 2023,
			asset = asset['code'],
			type = asset['type'].lower(),
			version = 'latest',
			step = step,
			ext = 'usd',
			projectdir = asset['project']['path_root']
		)
	else:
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

	_launch_usdview(parent, asset, path)


def cache_usd(operation, entity, step, parent):
	"""
	Launches a file in UsdView if `operation` is *'launch'* or opens the parent folder.
	If file or folder can't be found, displays a dialog if `parent` is given; otherwise raises error.
	"""
	if not entity['project'].path_template or entity['project'].path_template < 2023:
		return cache_usd_2020(operation, entity, parent=None)

	if entity['entity_type']=='Shot':
		seqname = entity['seqname']
		shotname = entity['code']
	elif entity['entity_type']=='Task':
		# fiuxme api.find Task join shot blablabla
		seqname = entity['code'].split('_')[0] # pray
		shotname = '_'.join(entity['code'].split('_')[:2]) # pray
	else:
		raise NotImplemented('cache_usd for entity type %s' % entity['entity_type'])

	from qshot.lib.qtemplates.pathobject import PathTemplate
	tpl = PathTemplate(entity['project']['path_root'])
	path = tpl.cache(
		step = step,
		seq = seqname,
		shot = shotname,
		layer = 'main',
		version = 'latest',
		#ext = 'usda' if step=='slaprender' else 'usda'
	)

	if operation in ('open_cachedir', 'open_dir'):
		path = path.parent

	if path.exists():
		if operation in ('open_cachedir', 'open_dir'):
			path.startfile()
		else:
			_launch_usdview(parent, entity, path)
	elif parent:
		qshot._PY3_ERRORS.append('crashes on multiple shows')
		QtGui.QMessageBox.warning(
			parent, 'No such luck', 'Could not find ' + path
		)
	else:
		raise OSError('Could not find ' + path)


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
					_launch_usdview(parent, entity, path)
					return
	if parent:
		qshot._PY3_ERRORS.append('crashes on multiple shows')
		QtGui.QMessageBox.warning(
		    parent, 'No such luck',
		    'Could not find any cache versions in ' + cache_rootdir,
		)


def _launch_usdview(parent, asset, path):
	parent = qshot.get_app(parent).window
	if os.path.exists(path):
		cmd = 'qstart usdview %s -studio dev -file %s' % (asset['project']['code'], path)
		print(cmd)
		subprocess.Popen(cmd, shell=True)

		app = qshot.core.get_app_from_parent(parent)
		app.gui.showPopupThing(
			'Opening %s...' % path, #.replace('asset/', 'asset/<br>').replace('cache/', 'cache/<br>').replace('output/', 'output/<br>'),
			4000, aboveMouse=True
		)
	else:
		QtGui.QMessageBox.warning(
			parent, 'Damn', 'Could not find file: %s' % path
		)


def assetsim_houdini(which_houdini, shot, parent=None):
	script = (
	    "import qudini.build_scene.build_scene as bs\n"
	    "bs.build_scene_helper('%s', saveFile=True)"
	    ) % shot['code']
	tempfile = Path().tempfile(prefix='houdini_assetsim-', suffix='.py')
	tempfile.write(script)

	cmd = 'qstart %s %s -file %s' % (which_houdini, shot['projectname'], tempfile)
	subprocess.Popen(cmd, shell=True)

	app = qshot.core.get_app_from_parent(parent)
	app.gui.showPopupThing('Opening Houdini...', 2000, aboveMouse=False)

	# Delete older houdini py tempfiles - but not the most recent ones,
	# in case user is launching several Harrys
	for f in Path().gettempdir().files('houdini_assetsim*'):
		mod = f.modified()
		if (datetime.now() - mod.datetime).seconds > 300:
			f.remove()



def launch_galleryfile(entity, force_external_app=False, rv=False,
	                   parent_widget=None, show_gui_warning=False):

	# Only used by gallery
	import os
	import subprocess
	from qshot import Path
	import qshot.config.environment as qenv
	import qshot.lib.qtemplates as qtp

	path = Path(entity['path'])

	if path.ext2.lower()=='rv':
		cmd = 'start "%s" %s' % (qenv.get_rv(), path)
		os.system(cmd)
		return 'launched', path

	elif rv or str(entity['format']) == 'imseq':
		rv = qenv.get_rv()
		if str(entity['format']) == 'imseq':
			path = qtp.join_rootdir(
			    entity['project']['path_root'], entity['path_origin']
			)
		if Path(path).exists():
			if str(entity['format']) == 'imseq':
				path = Path(path).splitnum('%', join=True)
			subprocess.Popen('"%s" "%s"' % (rv, path))
			return 'launched', path
		else:
			if show_gui_warning and parent_widget:
				from qshot.gui.widgets import filepath_widgets

				filepath_widgets.show_missing_file_warning(
					parent = parent_widget,
					path = path,
					what = entity['format'],
					showing_cache = False
				)
			return 'missing', path

	elif entity['format'] == 'movie' and force_external_app:
		if not path.exists():
			if not entity['path_origin']:
				return 'missing', path

			path = Path(qtp.join_rootdir(entity['project'], entity['path_origin']))
			if not path.exists():
				return 'missing', path

		import qshot.actions.run_script as acrun

		acrun.play_in_vlc(path)
		return True, path

	elif force_external_app:
		os.startfile(path)
		return True, path

	return False, path
