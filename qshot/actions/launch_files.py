from __future__ import print_function
import os, time
import subprocess
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt

def launch_files(projectname, filepaths, parent=None):
	filepath = Path(filepaths[0])
	if filepath.ext2 in ('ma', 'mb', 'nk', 'hip', 'usd'):
		qstart_command(projectname, filepath)
	else:
		filepath.startfile()

def mayascene(projectname, filepath, parent=None):
	# old load used qload, but it's not really working, and ought to use the
	# qstart command in any casem like here
	##import qload.constants as c
	##app = qshot.core.get_app_from_parent(self)
	###from qshot.actions.launch_files import launch_mayafile
	###launch_mayafile(fname)
	##if 'maya' in sys.executable.lower():
	##	operation = c.HOOKS.open_file
	##else:
	##	operation = c.HOOKS.launch_file
	##app.execute_command(operation,
	##					{'filepath': fnames[0],
	##					 'pass_filepath_to_integrator': True})
	cmd = 'qstart maya %s -file "%s"' % (projectname, filepath)
	print(cnd)
	process = subprocess.Popen(cmd, shell=True)

def cache_usd(shot, parent=None):
	path = ('{projectdir}/output/cache_anim/{seq}/shots/{shot}/{layer}/'
			'{version}/cache/anim.usd'.format(projectdir=shot['project']['path_root'],
											  seq = shot['seqname'],
											  shot = shot['code'],
											  layer = 'main',
											  version = 'v001'))
	if os.path.exists(path):
		cmd = 'qstart usdview %s -file %s' % (shot['projectname'], path)
		print(cmd)
		process = subprocess.Popen(cmd, shell=True)
		# Take a timeout to make it feel like stuff is happening
		# (UsdView doesnt have a splashscreen)
		time.sleep(2)
	else:
		QtGui.QMessageBox.warning(parent, 'Could not find file: %s' % path)

def assetsim_houdini(shot, parent=None):
	# //qfile02.qvisten.no/kardemommeby/feature/footage/q012.0/assetSim/q012.0_s003.0.assetsim.v001.hip
	#'                  N:/kardemommeby/feature/footage/q012.0/assetSim/q012.0_s000.5.assetsim.v001.hip
	path = ('{projectdir}/footage/{seq}/assetSim/{shot}.assetsim.v001.hip'
			.format(projectdir=shot['project']['path_root'],
					seq = shot['seqname'],
					shot = shot['code']))
	if os.path.exists(path):
		cmd = 'qstart houdini %s -file %s' % (shot['projectname'], path)
		print(cmd)
		process = subprocess.Popen(cmd, shell=True)
		# Take a timeout to make it feel like stuff is happening
		time.sleep(2)
	else:
		QtGui.QMessageBox.warning(parent, 'Missing file', 'Could not find file: %s' % path)