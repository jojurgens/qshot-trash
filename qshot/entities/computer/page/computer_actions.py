from __future__ import print_function
import os
import qshot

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

def ssh(hosts, command=''):
	import os
	cmd = os.path.expandvars(u'start ssh admin@{}.qvisten.no'
							 ' -o UserKnownHostsFile=/dev/nul'
							 ' -o StrictHostKeyChecking=no'
							 ' -i %USERPROFILE%/.ssh/qvisten')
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
