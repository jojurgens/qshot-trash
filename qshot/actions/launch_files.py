from __future__ import print_function
import os, time
from datetime import datetime
import subprocess
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt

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
	process = subprocess.Popen(cmd, shell=True)
	if parent and show_popup:
		parent.app.gui.showPopupThing('Opening %s' % app.capitalize(), 1000, aboveMouse=True)

def mayascene(projectname, filepath, parent=None):
	qstart_command('maya', projectname, filepath)

def cache_usd(what, entity, parent=None):
	if entity['entity_type']=='Shot':
		seqname = entity['seqname']
		shotname = entity['code']
	elif entity['entity_type']=='Task':
		# fiuxme api.find Task join shot blablabla
		seqname = entity['code'].split('_')[0] # pray
		shotname = '_'.join(entity['code'].split('_')[:2]) # pray
	else:
		raise NotImplemented('cache+_usd for entity type %s' % entity['entity_type'])

	path = ('{projectdir}/output/cache_anim/{seq}/shots/{shot}/{layer}/'
			'{version}/cache/{what}.usd'.format(projectdir=entity['project']['path_root'],
											  seq = seqname,
											  shot = shotname,
											  what = what,
											  layer = 'main',
											  version = 'v001'))
	if not os.path.exists(path):
		path += 'a'
	if os.path.exists(path):
		cmd = 'qstart usdview %s -file %s' % (entity['project']['code'], path)
		print(cmd)
		process = subprocess.Popen(cmd, shell=True)

		app = qshot.core.get_app_from_parent(parent)
		app.gui.showPopupThing('Opening UsdView...', 1000, aboveMouse=True)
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