import os, sys

def startup():
	dirname = os.path.dirname
	qshot_dir = dirname(dirname(__file__))
	qscripts_dir = dirname(dirname(dirname(qshot_dir)))

	for i, p in enumerate(sys.path):
		if 'qshot' in p:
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
	if not os.path.exists('S:/pipeline'):
		from qshot.qt import QtGui
		QtGui.QMessageBox.critical(mainWindow, 'Error', 
		            ('Could not connect to the S drive. This will make parts of '
		             'Qshot fail. Please double click the S drive in My Computer. '
		             'If you can\'t get in, try to restart your computer, then '
		             'send a mail to it@qvisten.no if it still doesn\'t work.'),
		            QtGui.QMessageBox.Ok)


if __name__=='__main__':
	startup()