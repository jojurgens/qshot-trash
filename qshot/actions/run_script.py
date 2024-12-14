import os, sys
import subprocess

import qshot
import _qshot_bootstrap
import qshot.config.environment as qenv

NOTEBOOK_PATH = "C:/Python27/Scripts/jupyter-notebook.exe"

from qshot import loggers
LOG = loggers.getLogger(__name__)

def bid_days_command(projectcode, sequences='', steps='layout,anim', get_calculations=False, start=True):
	"""
	Generate and execute a command to calculate bid days for a project and sequences.
	"""
	command = (
		'{python} {script}'
		' -project {projectcode} {sequences_flag}'
		' -steps {steps}'
		' -keep_open'
		'{get_calculations_str}'
		' {standard_args}'
	).format(
		python = qenv.PYTHON3,
		qshot_root = qshot.ROOT,
		script = os.path.normpath(qshot.ROOT + '/apps/bid_days/sequence_bid_days.py'),
		sequences_flag = '-sequences %s' % sequences if sequences else '',
		standard_args = _qshot_bootstrap.simple_argstring(),
		get_calculations_str = ' -get_calculations' if get_calculations else '',
		**locals()
	)
	if start:
		_run(command, start=start)
	return command

def apply_bid_days_command(projectcode, sequence, step, value, sequence_code_oh_for_fucks_sake):
	"""
	Generate and execute a command to apply bid days calculation for a specific sequence and step.
	"""
	command = (
		'{python} {script}'
		' -step {step} -sequence {sequence} -value {value}'
		' -keep_open {standard_args}'.format(
			python = qenv.PYTHON3,
			script = os.path.normpath(qshot.ROOT + '/apps/bid_days/apply_bid.py'),
			standard_args = _qshot_bootstrap.simple_argstring(),
			**locals()
		)
	)
	_run(command, start=True)

def omniplan_dump(entity_type, projectname):
	"""
	Export project tasks data in Omniplan format to the specified output directory.
	"""
	command = os.path.normpath(
		'{python} {qshot_root}/apps/export_data/export_tasks/export_tasks.py'
		 ' -format omniplan'
		 ' -entity_type {entity_type}'
		 ' -project {projectname}'
		 ' -show'
		 ' -output_dir S:/schedule/qshot_dump'
		 ' -append_date'
		 ' -project_subfolder'
		 .format(python=qenv.PYTHON2, qshot_root=qshot.ROOT, **locals())
		)
	_run(command, start=True)

def bulk_create_tasks():
	"""
	Create multiple tasks in qshot by running a bulk creation script with appended arguments.
	"""
	command = os.path.normpath(
		qenv.PYTHON2 + ' ' + qshot.ROOT+ '/api/util/bulk_create_tasks.py'
	)
	if len(sys.argv)>1:
		# append some default args, like -database
		import _qshot_bootstrap
		command += _qshot_bootstrap.simple_argstring()
	_run(command, start=True, append_default_args=True)

def maintenance(action):
	"""
	Run a maintenance action such as optimizing or clearing caches for the database.
	"""
	command = os.path.normpath(qenv.PYTHON2 + ' ' + qshot.ROOT +\
							   '/sql/_maintenance/run_maintenance.py ' + action)
	#if len(sys.argv)>1:
	#	# append some default args, like -database
	#	import _qshot_bootstrap
	#	command += _qshot_bootstrap.simple_argstring()
	_run(command, start=True, append_default_args=False)

def run_jupyter():
	"""
	Launch a Jupyter Notebook server from qshot/scripts/jupyter folder.
	"""
	path = os.path.normpath('%s/scripts/jupyter' % qshot.PACKAGE_ROOT)
	os.chdir(path)
	LOG.info(NOTEBOOK_PATH);
	_copy_command("os.chdir(r'%s');os.startfile(r'%s')" % (path, NOTEBOOK_PATH))
	os.startfile(NOTEBOOK_PATH)
jupyter = run_jupyter

def show_history(what, projectname):
	"""Show the EVentLog gui for tasks or editorial vchanges on given project."""
	pyscript = os.path.normpath(qshot.ROOT + '/apps/history/history.py')
	_run(' '.join([qenv.PYTHONW3, pyscript, what, projectname]))

#"C:\Program Files\VideoLAN\VLC\vlc.exe"   --loop --no-video-title-show  "N:\kardemommeby\feature\editorial\qshot_import\animatic00\q079.0_animatic00_v001\q079.0_animatic00_v001_h264.mov"
def play_in_vlc(movie, fullscreen=False, loop=True, show_title=False):
	"""
	Play a specified movie file in VLC media player with optional fullscreen, loop, and title settings.
	"""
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
	"""
	Copy the provided command to the clipboard if DEBUGMODE is active.
	"""
	from qshot.qt import QtGui
	if qshot.DEBUGMODE:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command.replace('START ', ''))

def kill_database_connections(instakill=False):
	"""
	Terminate active database connections, with an option for forceful termination.
	"""
	instakill = ' -instakill 1' if instakill else ''
	command = ('python %s/scripts/kill_database_connections.py%s'
	           % (qshot.PACKAGE_ROOT, instakill))
	_run(command, True)

def submit_slapcomp(projectname, shotnames):
	"""
	Submit a SlapComp task for the specified project and shots.
	"""
	if isinstance(shotnames, (list, tuple)):
		shotnames = ' '.join(shotnames)
	script = r'S:\pipeline\qscripts\qcache\qcache-dev\qcache\submit\submiters\submitSlapComp.py'
	command = (r'C:\Python27\python.exe %s %s %s'
			   % (script, projectname, shotnames))
	_run(command, start=True)

def show_cfx_manager(projectcode):
	"""
	Launch the CFX Manager application for managing per-asset CFX settings.
	"""
	command = (
		r'C:\Python37\python.exe %s\qshot\apps\cfx_manager\main.py %s'
		% (qshot.PACKAGE_ROOT, projectcode)
	)
	_run(command, start=True)

def _run(command, start=False, append_default_args=False, copy_to_clipboard=qshot.DEBUGMODE):
	"""
	Execute a command as a subprocess with logging, optionally in a new terminal window.
	"""
	LOG._log(loggers.INFO, command, None)
	print(command)

	command = os.path.normpath(command)
	if append_default_args:
		# Append some default args to commandline, like -database
		# Make sure that the script that is being called supports these arguments
		import _qshot_bootstrap
		command += _qshot_bootstrap.simple_argstring()

	# Copy command to clipboard
	if copy_to_clipboard:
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
