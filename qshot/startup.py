import os, sys

def startup():
	dirname = os.path.dirname
	qshot_dir = dirname(dirname(__file__))
	qscripts_dir = dirname(dirname(dirname(qshot_dir)))

	for i, p in enumerate(sys.path):
		if 'qshot' in p and 'external' not in p:
			sys.path.pop(i)

	sys.path.insert(0, qshot_dir)

	for i, p in enumerate(sys.path):
		if os.path.basename(p) == 'qscripts'  and p != qscripts_dir:
			sys.path[i] = qscripts_dir
			break
	if not any([(os.path.basename(x) == 'qscripts') for x in sys.path]):
		# oh what the fuck, this no good with new folder strucvture
		if qscripts_dir != 'C:\\':
			sys.path.insert(1, qscripts_dir)


def check_drive_mapping(mainWindow): # qvisten specific
	import socket
	missing = []
	import qshot
	check_drives = ('S:/','G:/','N:/','P:/')
	if qshot.LOCATION=='grini':
		check_drives = ('S:/','G:/','N:/')
	if socket.gethostname()=='joju': # testing at home
		check_drives = ('S:/','N:/')
	for drive in check_drives:
		if not os.path.exists(drive):
			missing.append(drive)
	if missing:
		message = (('Could not connect to some drives (%s). This will make parts of '
		           'Qshot fail, including Rv playback.\n\n'
		           'Please go to My Computer in Windows Explorer and double click '
		           'all drives that have a red cross on them.\n\n'
		           'If you can\'t connect to the drives, try to restart your computer -  '
		           'then send a mail to it@qvisten.no if it still doesn\'t work.')\
		           % (' '.join(missing)))
		from qshot.qt import QtGui
		QtGui.QMessageBox.critical(mainWindow, 'Error', message,
		            QtGui.QMessageBox.Ok)

"""
if __name__=='__main__':
	from qshot.qt import QtGui
	import qshot.qt.darkscheme
	app = QtGui.QApplication([])
	qshot.qt.darkscheme.applyScheme(app)
	check_drive_mapping(None)
	app.exec_()
"""


if __name__=='__main__':
	startup()