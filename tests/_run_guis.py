import os, sys
dirname = os.path.dirname

root = dirname(dirname(__file__))
if root=='':
	root = dirname(os.getcwd())

os.startfile(root + '/qshot/gui/manage.py')
os.startfile(root + '/qshot/apps/qclock/__main__.py')
os.startfile(root + '/packages/qload/launch.py')
os.startfile(root + '/qshot/apps/taskstatus/taskstatus.pyw')