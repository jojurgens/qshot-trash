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

def ssh(hosts, command=''):#, check_output=False):
	# msg /SERVER:%COMPUTERNAME% * /TIME:0 "hello there"
	# git config --global --add safe.directory C:/qvisten_pipeline/qshot && git pull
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

	#if check_output:
	#	if len(hosts)>1:
	#		warnings.warn(
	#			'Only running command on first host in list of %i: %s' % (len(hosts), hosts[0])
	#		)
	#		foo = subprocess.check_output(cmd.format(hosts[0]))
	#		return foo
	for host in hosts:
		try:
			print(cmd.format(host))
			os.system('start ' + cmd.format(host))
		except UnicodeEncodeError:
			print('UnicodeEncodeError')


def get_gpu(hosts, parent=None):
	# fuckit:
	"""
	results = {}
	for h in hosts:
		text = ssh(h, 'wmic path win32_VideoController get name', check_output=True)
		print(text)
		results[h] = text
	if parent:
		from qshot.qt import QtGui
		text = []
		for h, res in results:
			text.append('{h}: {res}'.format(**locals()))
		QtGui.QMessageBox.information(
			parent, 'GP Goooo', '\n'.join(sorted(text))
		)
	"""
	from qshot.qt import setPasteBuffer
	setPasteBuffer('wmic path win32_VideoController get name')
	QtGui.QMessageBox.information(
			parent, 'GP Goooo', (
				'Copied command to clipboard (Sorry, man - this was too much hassle):\n'
				'wmic path win32_VideoController get name'
			)
		)

def explorer(hosts, widget=None):
	for host in hosts:
		cmd = (r'start explorer \\%s\qvisten_pipeline' % host)
		print(cmd)
		os.system(cmd)
	"""
	missing = []
	for host in hosts:
		if not os.path.exists('\\\\'+host+'\\qvisten_pipeline'):
			os.system('start explorer \\%s\qvisten_pipeline' % host)
		else:
			missing.append(host)
	if missing:
		msg = 'Could not find\n%s' % '\n'.join(missing)
		if widget:
			from qshot.qt import QtGui
			QtGui.QMessageBox.warning(widget, 'Missing Puters', msg, QtGui.QMessageBox.Ok)
		else:
			raise OSError(msg)
	"""


def pdq_copy_names(hostnames):
	template = """
	<Target>
		<Name>{}</Name>
		<TargetType>PackageComputer</TargetType>
	</Target>
	"""

	targets = "\n".join(template.format(hostname) for hostname in hostnames)

	xml_str = """
		<AdminArsenal.Export Code="PDQDeploy" Name="PDQ Deploy">
		%s
		</AdminArsenal.Export>
		""" % targets

	# Copy to clipboard
	qapp = QtGui.QApplication.instance()
	clipboard = qapp.clipboard()
	clipboard.setText(xml_str)