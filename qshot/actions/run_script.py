import os
import subprocess
import qshot
from qshot import Path
NOTEBOOK_PATH = "C:/Python27/Scripts/jupyter-notebook.exe"

import qshot.loggers2
LOG = qshot.loggers2.getLogger(qshot.loggers2.getLogName(__file__))

def scan_versions(rows, steps='layout,block,anim,sim,render,comp'):
	LOG.info('')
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

	LOG.info(command)
	_run(command)

def tripletex_sync(projectname):
	LOG.info('')
	path = os.path.normpath('%s/apps/schedule/tripletex/import_%s.py'
	                         % (qshot.ROOT, projectname))
	if os.path.exists(path):
		command = ('%s %s' % (qshot._PYTHON, path))
	else:
		command = ('%s %s/apps/schedule/tripletex/importer.py "%s"'
		           % (qshot._PYTHON, qshot.ROOT, projectname))
	LOG.info(command)
	_run(command, start=True)

def omniplan_dump(entity_type, projectname):
	command = os.path.normpath(
		('{python} {qshot_root}/apps/export_data/export_tasks/export_tasks.py'
		 ' omniplan {entity_type} {projectname} S:/schedule/qshot_dump')\
		.format(python=qshot._PYTHON, qshot_root=qshot.ROOT, **locals()))
	print(command)
	LOG.info(command)
	_run(command, start=True)

def kardemomme_asset_shots():
	command = os.path.normpath(
		('{python} {qshot_root}/apps/export_data/sylvias_csv_dump.py'
		.format(python=qshot._PYTHON, qshot_root=qshot.ROOT)))
	print(command)
	LOG.info(command)
	_run(command, start=True)

def bulk_create_tasks():
	command = os.path.normpath(qshot._PYTHON + ' ' + qshot.ROOT+ '/api/util/bulk_create_tasks.py')
	print(command)
	LOG.info(command)
	_run(command, start=True)

def knutsen_to_google(*x):
	# C:/qvisten_pipeline/qshit-dev/qshot/apps/export_tasks/export_gspread.py
	path = os.path.normpath('%s/apps/export_tasks/export_gspread.py' % qshot.ROOT)
	command = ('%s %s' % (qshot._PYTHON, path))
	LOG.info(command);
	_run(command, start=True)

def msproject_sync():
	LOG.info('')
	os.startfile(qshot.ROOT + '/apps/ms_project_sync/MAIN.pyw')

def run_jupyter():
	LOG.info('')

	path = os.path.normpath('%s/scripts/jupyter' % qshot.PACKAGE_ROOT)
	os.chdir(path)
	LOG.info(NOTEBOOK_PATH);
	_copy_command("os.chdir(r'%s');os.startfile(r'%s')" % (path, NOTEBOOK_PATH))
	os.startfile(NOTEBOOK_PATH)
jupyter = run_jupyter

def show_history(what, projectname):
	LOG.info('')
	pyscript = os.path.normpath(qshot.ROOT + '/apps/history/history.py')
	_run(' '.join([qshot._PYTHONW, pyscript, what, projectname]))

def extractXsheetDialogue():
	# This belongs somewhere else
	os.startfile(qshot.ROOT + '/programs/dragon/xsheeet_extract.py')

def play_in_vlc(movie, fullscreen=False, loop=True, show_title=False):
	for path in (r"C:\Program Files\VideoLAN\VLC\vlc.exe",
	             r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
	             r"C:\qvisten_pipeline\programfiles\video\vlc-win32\vlc.exe",
	             r"S:\pipeline\programfiles\video\VideoLAN\vlc.exe"):
		if os.path.exists(path):
			break
	movie = os.path.normpath(movie)

	cmd = ('"{vlc}" "{movie}" {fullscreen}{loop}{show_title}'
	       .format(vlc = path, movie = movie,
	               fullscreen = ' --fullscreen' if fullscreen else ' ',
	               loop = ' --loop' if loop else ' ',
	               show_title = ' ' if show_title else ' --no-video-title-show'))
	_run(cmd, start=True)

def create_git_issue():
	script = qshot.ROOT + '/apps/bug_report/git_issue.py'
	_run('{} {}'.format(qshot._PYTHON, script), start=True)

def _copy_command(command):
	from qshot.qt import QtGui
	if qshot.DEV or os.getenv('USERNAME', os.getenv('USER')) in ('jo','joju'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command.replace('START ', ''))
		LOG.nag('Copied command to clipboard')

def kill_database_connections(instakill=False):
	instakill = ' -instakill 1' if instakill else ''
	command = ('python %s/scripts/kill_database_connections.py%s'
	           % (qshot.PACKAGE_ROOT, instakill))
	_run(command, True)


def _run(command, start=False):
	command = os.path.normpath(command)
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