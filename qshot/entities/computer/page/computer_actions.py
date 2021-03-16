from __future__ import print_function
import os
import qshot

def save_qube_config(widget=None, outpath='', wait_for_it=False):
	if not outpath:
		outpath = selectOutputPath(widget)
	if os.path.isdir(outpath):
		return
	command = (r'C:\python27\python.exe "S:\pipeline\qscripts\qblib\qblib\wrkconf_util\wrkconf_util.py"'
			   r' update -i "\\qfile02\qb_logs_v7\qbwrk.conf" -o "%s"'
			   ' --overwrite'
			   ' --no-diff'
			   ' --no-update-only-existing') % outpath

	print(command)
	# Copy command to system clipboard
	#if qshot.DEBUGMODE:
	#	clipboard = Qtg.QApplication.clipboard()
	#	clipboard.setText(command)
	if wait_for_it:
		import subprocess
		process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
		stdout, stderr = process.communicate()
		if stderr:
			if widget:
				from qshot.qt import QtGui
				QtGui.QMessageBox.critical(widget, 'Total fail', stderr,
										   QtGui.QMessageBox.Ok)
			print(stderr)
			raise RuntimeError('save_qube_config')

	else:
		os.system('START '+command)

def selectOutputPath(widget, fileMode='AnyFile', startdir=r'\\qfile02\qb_logs_v7'):
	if os.path.exists(startdir):
		os.chdir(str(startdir))

	from qshot.qt import QtGui
	fd = QtGui.QFileDialog(widget, 'Select output file or write the name of a new one', startdir)
	fd.setFileMode(QtGui.QFileDialog.AnyFile)
	fd.setViewMode(QtGui.QFileDialog.Detail)
	#fd.setOption(QtGui.QFileDialog.DontUseNativeDialog, False)

	fd.exec_()
	selected = fd.selectedFiles()

	if selected:
		if isinstance(selected, list):
			return selected[0]
		else:
			return selected

def sync_computer_info(widget=None):
	if widget:
		from qshot.qt import QtGui
		QtGui.QMessageBox.information(widget, 'Boom Dah Boom',
		                              "A command prompt should open now. Please refresh the page when it's done",
		                              QtGui.QMessageBox.Ok)
	import qshot.entities.computer
	script = os.path.normpath(os.path.dirname(qshot.entities.computer.__file__)
							  + '/scripts/sync_computer_info.py')
	cmd = 'START python %s' % script
	print(cmd)
	os.system(cmd)

def ssh_reconfigure_qube(widget=None):
	save_qube_config(widget, r'\\qfile02\qb_logs_v7\qbwrk.conf', wait_for_it=True)
	cmd = os.path.expandvars('ssh root@qube.qvisten.no -i %USERPROFILE%/.ssh/qube')
	os.system('start '+cmd)
	if widget:
		from qshot.qt import QtGui
		msg = ("If SSH has been set up on your machine, a command window will open now.",
			   "Please type... ",
			   "\n    qbadmin worker --reconfigure\n",
			   "...and hit Enter.",
			   "If it worked, it should say 'supervisor re-reading global config file'",
			   "",
			   "Then refresh Qube and check if everything looks correct in the Workers tab",
			   "If not, SCREAM for help and send a screenshot of the ssh output to Andreas"),
		QtGui.QMessageBox.warning(widget, 'Danger Zone!', '\n'.join(*msg),
								  QtGui.QMessageBox.Ok)


def ssh(hosts, command=''):
	import os
	cmd = os.path.expandvars('start ssh admin@{}.qvisten.no -i %USERPROFILE%/.ssh/qvisten')
	if command:
		cmd += ' -t '+command
	for host in hosts:
		print(cmd.format(host))
		os.system(cmd.format(host))

def explorer(hosts, widget=None):
	missing = []
	for host in hosts:
		if os.path.exists('\\\\'+host+'\\qvisten_pipeline'):
			os.startfile('\\\\'+host+'\\qvisten_pipeline')
		else:
			missing.append(host)
	if missing:
		msg = 'Could not find\n%s' % '\n'.join(missing)
		if widget:
			from qshot.qt import QtGui
			QtGui.QMessageBox.warning(widget, 'Missing Puters', msg, QtGui.QMessageBox.Ok)
		else:
			raise OSError(msg)
