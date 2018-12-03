import os
import subprocess
import qshot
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

	LOG.info(command); _copy_command(command)
	process = subprocess.Popen(command,
	                           stdin=subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.STDOUT,
	                           creationflags=0x08000000)

def tripletex_sync(projectname):
	path = os.path.normpath('%s/apps/schedule/tripletex/import_%s.py'
	                         % (qshot.ROOT, projectname))
	command = (    'START %s %s' % (qshot._PYTHON, path))
	LOG.info(command); _copy_command(command)
	_run_command(command)

def msproject_sync():
	root = r'C:/qvisten_pipeline/qshot_testing/qshot-3/qshot/apps/ms_project_sync'
	os.startfile(r'C:/qvisten_pipeline/qshot_testing/qshot-3/qshot/apps/ms_project_sync/MAIN.pyw')

def run_jupyter():
	LOG.debug('')

	path = os.path.normpath('%s/scripts/jupyter' % qshot.ROOT_PACKAGE)
	os.chdir(path)
	LOG.info(NOTEBOOK_PATH);
	_copy_command("os.chdir(r'%s');os.startfile(r'%s')" % (path, NOTEBOOK_PATH))
	os.startfile(NOTEBOOK_PATH)

def _copy_command(command):
	from qshot.qt import QtGui
	if qshot.DEV or os.getenv('USERNAME', os.getenv('USER')) in ('jo','joju'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command.replace('START ', ''))
		LOG.nag('Copied command to clipboard')

def _run_command(command):
	if os.name=='nt':
		os.system('START '+command)
	else:
		# FIXME: No idea what the Linux/Mac equivalent to START is
		os.system(command)