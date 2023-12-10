from __future__ import print_function
import os
import qshot
from qshot.qt import QtGui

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

def copy_emails(parent, entities):
	# type: (QtGui.QWidget, list[dict]) -> None
	usernames = []
	for pooter in entities:
		usernames.append(pooter['primary_owner_name'])

	from qshot.api import resolve_user
	mails, wrongenesses = [], []
	for usrname in usernames:
		if usrname.lower() in ('admin', 'unit'):
			continue
		user = resolve_user(usrname, errors='ignore')
		if user and user.email and user.email not in mails:
			mails.append(user.email)
		else:
			wrongenesses.append(usrname)
	if wrongenesses:
		QtGui.QMessageBox.warning(
			parent,
			'Wrongnesses',
			u'Failed on %s' % ', '.join(sorted(set(wrongenesses)))
		)
	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText(', '.join(mails))
	print(mails)

def retire_pooter(parent, entities, callback=None):
	if QtGui.QMessageBox.question(
		parent,
		'Bye bye puter',
		'Sure you wanna?',
		QtGui.QMessageBox.Yes | QtGui.QMessageBox.No
		) == QtGui.QMessageBox.Yes:
		from qshot.api.retire import retire
		retire('Computer', entities)

	if callback:
		callback()


def ssh(hosts, command=''):
	# msg /SERVER:%COMPUTERNAME% * /TIME:0 "hello there"
	import os
	cmd = os.path.expandvars(
		'ssh qshotdeploy@{}.qvisten.no'
		' -o UserKnownHostsFile=/dev/null'
		' -o StrictHostKeyChecking=no'
		' -i %USERPROFILE%\\.ssh\\id_ed25519'
	)
	if command:
		cmd += ' -t '+command
	else:
		cmd += ' -t "cd C:\qvisten_pipeline\qshot && cmd.exe"'
	for host in hosts:
		print(cmd.format(host))
		os.system('start ' + cmd.format(host))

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
