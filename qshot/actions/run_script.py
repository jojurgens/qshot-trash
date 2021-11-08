from __future__ import print_function

import os, sys
import subprocess

import qshot
from qshot import Path
NOTEBOOK_PATH = "C:/Python27/Scripts/jupyter-notebook.exe"

from qshot import loggers
LOG = loggers.getLogger(__name__)

def scan_versions(rows, steps='layout,block,anim,sim,render,comp'):
	project = rows[0]['sourcedata']['project']
	shots = []
	for row in rows:
		shots.append({'id': row['sourcedata']['id'],
		              'code': row['sourcedata']['code'],
		              'project': project})

	args = {'project': project,
		    'shots': shots,
	        'seqs': None,
	        'what': 'export_versions_dialog'}
	pickle = Path().tempfile(suffix='.pcl').write(args, pickle=True)

	command = ('{python} {root}/apps/footage/'
	           'scan_footage_window.pyw "{pickle}"').format(python = qshot._PYTHON,
	                                                        root = qshot.ROOT,
	                                                        pickle = pickle)

	_run(command)

def omniplan_dump(entity_type, projectname):
	command = os.path.normpath(
		('{python} {qshot_root}/apps/export_data/export_tasks/export_tasks.py'
		 ' -format omniplan'
		 ' -entity_type {entity_type}'
		 ' -project {projectname}'
		 ' -show'
		 ' -output_dir S:/schedule/qshot_dump')\
		.format(python=qshot._PYTHON, qshot_root=qshot.ROOT, **locals()))
	_run(command, start=True)

def kardemomme_asset_shots():
	command = os.path.normpath(
		('{python} {qshot_root}/apps/export_data/sylvias_csv_dump.py'
		.format(python=qshot._PYTHON, qshot_root=qshot.ROOT)))
	_run(command, start=True)

def bulk_create_tasks():
	command = os.path.normpath(qshot._PYTHON + ' ' + qshot.ROOT+ '/api/util/bulk_create_tasks.py')
	if len(sys.argv)>1:
		# append some default args, like -database
		import _qshot_bootstrap
		command += _qshot_bootstrap.simple_argstring()
	_run(command, start=True, append_default_args=True)

def maintenance(action):
	command = os.path.normpath(qshot._PYTHON + ' ' + qshot.ROOT +\
							   '/sql/_maintenance/run_maintenance.py ' + action)
	#if len(sys.argv)>1:
	#	# append some default args, like -database
	#	import _qshot_bootstrap
	#	command += _qshot_bootstrap.simple_argstring()
	_run(command, start=True, append_default_args=False)


def run_jupyter():
	path = os.path.normpath('%s/scripts/jupyter' % qshot.PACKAGE_ROOT)
	os.chdir(path)
	LOG.info(NOTEBOOK_PATH);
	_copy_command("os.chdir(r'%s');os.startfile(r'%s')" % (path, NOTEBOOK_PATH))
	os.startfile(NOTEBOOK_PATH)
jupyter = run_jupyter

def show_history(what, projectname):
	pyscript = os.path.normpath(qshot.ROOT + '/apps/history/history.py')
	_run(' '.join([qshot._PYTHONW, pyscript, what, projectname]))

#"C:\Program Files\VideoLAN\VLC\vlc.exe"   --loop --no-video-title-show  "N:\kardemommeby\feature\editorial\qshot_import\animatic00\q079.0_animatic00_v001\q079.0_animatic00_v001_h264.mov"
def play_in_vlc(movie, fullscreen=False, loop=True, show_title=False):
	for path in (r"C:\Program Files\VideoLAN\VLC\vlc.exe",
	             r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
	             r"C:\qvisten_pipeline\programfiles\video\vlc-win32\vlc.exe",
	             r"S:\pipeline\programfiles\video\VideoLAN\vlc.exe"):
		if os.path.exists(path):
			break
	movie = os.path.normpath(movie)

	cmd = ('"{vlc}" {fullscreen}{loop}{show_title} "{movie}"'
	       .format(vlc = path, movie = movie,
	               fullscreen = ' --fullscreen' if fullscreen else ' ',
	               loop = ' --loop' if loop else ' ',
	               show_title = ' ' if show_title else ' --no-video-title-show'))
	_run(cmd, start=False)

def _copy_command(command):
	from qshot.qt import QtGui
	if qshot.DEBUGMODE:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command.replace('START ', ''))

def kill_database_connections(instakill=False):
	instakill = ' -instakill 1' if instakill else ''
	command = ('python %s/scripts/kill_database_connections.py%s'
	           % (qshot.PACKAGE_ROOT, instakill))
	_run(command, True)

def submit_slapcomp(projectname, shotnames):
	if isinstance(shotnames, (list, tuple)):
		shotnames = ' '.join(shotnames)
	script = r'S:\pipeline\qscripts\qcache\qcache-dev\qcache\submit\submiters\submitSlapComp.py'
	command = (r'C:\Python27\python.exe %s %s %s'
			   % (script, projectname, shotnames))
	_run(command, start=True)

def sync_fm_users():
	pyscript = os.path.normpath(qshot.ROOT + r'\apps\fmsync\sync_entity_types\sync_users.py')
	command = r'C:\Python27\python.exe %s' % pyscript
	_run(command, start=True)

def _run(command, start=False, append_default_args=False):
	LOG._log(loggers.INFO, command, None)
	print(command)

	command = os.path.normpath(command)
	if append_default_args:
		# Append some default args to commandline, like -database
		# Make sure that the script that are being called support these arguments
		import _qshot_bootstrap
		command += _qshot_bootstrap.simple_argstring()

	# Copy command to clipboard
	_copy_command(command)

	if os.name=='nt' and start:
		# Open in command prompt. How do we do this on Linux?
		command = 'START '+command
	process = subprocess.Popen(command,
							   shell = start,
							   #stdin=subprocess.PIPE,
							   #stdout=subprocess.PIPE,
							   #stderr=subprocess.STDOUT,
							   creationflags=0x08000000)
	return process