import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.gui.widgets as widgets
from qshot import Path
import qshot.config as CONFIG

def show_task_status_window(entity_type, projectname):
	import subprocess
	pyfile = qshot.rootdir + '/apps/task_status.pyw'
	cmd = '%s %s %s' % (pyfile, entity_type, projectname)
	process = subprocess.Popen(cmd,shell=True)
	print cmd#, process.communicate()

def _show_task_status_action(parent, qtype, entity_type, projectname, text=''):
	if qtype=='button':
		b = widgets.FlatHoverButt(parent)
		b.clicked.connect(
            lambda: show_task_status_window(entity_type, projectname))
		b.setFlat(True)
	else:
		b = QtGui.QAction(parent)
		b.triggered.connect(
            lambda: show_task_status_window(entity_type, projectname))
	b.setToolTip('Show task status summary')
	b.setStatusTip('Show task status summary')
	b.setIcon(qicons2.view.bar_chart_grey.getQIcon())
	b.setText(text or 'Task Status')
	return b
