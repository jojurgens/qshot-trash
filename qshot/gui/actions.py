import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
from qshot.qt.widgets.misc import FlatHoverButt
from qshot import Path
import qshot._config as CONFIG

def show_task_status_window(mainWindow, entity_type, projectname):
	if 'TaskStatus' in mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT:
		window = mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['TaskStatus']
	else:
		import qshot.apps.task_status
		window = qshot.apps.task_status.main(mainWindow)
		mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['TaskStatus'] = window
		window.afterSelectionChanged.connect(
		    lambda *x: mainWindow._command_delegator('TaskStatuSelectionChanged', x)) # @2qr21
	if entity_type and projectname:
		window.selectTab(entity_type, projectname)
	window.show()

def onTaskStatusSelectionChangedLaidiDai(entity_type, projectname, steps_statuses):
	print 'LAIDIDAI', entity_type, projectname, steps_statuses

def _show_task_status_action(parent, qtype, entity_type, projectname, text=''):
	if qtype=='button':
		b = FlatHoverButt(parent)
		b.clicked.connect(
            lambda: show_task_status_window(parent, entity_type, projectname))
		b.setFlat(True)
		b.setText(text or 'Task Status')
	else:
		b = QtGui.QAction(parent)
		# triggered bool huh?
		b.triggered.connect(
            lambda: show_task_status_window(parent, entity_type, projectname))
		b.setText(text or 'Task Status...')
	b.setToolTip('Show task status summary')
	b.setStatusTip('Show task status summary')
	b.setIcon(qicons2.view.bar_chart_grey.getQIcon())
	return b
