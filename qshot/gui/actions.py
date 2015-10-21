import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
from qshot.qt.qtwidgets import FlatHoverButt2
from qshot import Path
import qshot.config as CONFIG

def show_task_status_window(mainWindow, entity_type, projectname):
	windowList = mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT
	
##	if 'TaskStatus' in windowList:
##		window = windowList['TaskStatus']
##	else:
	import qshot.apps.task_status
	window = qshot.apps.task_status.main(mainWindow)
	windowList['TaskStatus'].append(window)
	window.afterSelectionChanged.connect(
        lambda *x: mainWindow._command_delegator('TaskStatuSelectionChanged', x)) # @2qr21
	if entity_type and projectname:
		window.selectTab(entity_type, projectname)
	window.show()

def onTaskStatusSelectionChangedLaidiDai(entity_type, projectname, steps_statuses):
	print 'LAIDIDAI', entity_type, projectname, steps_statuses

def _showTaskStatusAction(parent, actionType, 
                          entity_type, projectname, text='', mainWindow=None):
	mainWindow = mainWindow or parent.mainWindow()
	if actionType=='button':
		b = widgets.FlatHoverButt(parent)
		b.clicked.connect(
            lambda: show_task_status_window(mainWindow, entity_type, projectname))
		b.setFlat(True)
		b.setText(text or 'Task Status')
		if parent:
			parent.addWidget(b)
	else:
		b = QtGui.QAction(parent)
		b.triggered.connect(
            lambda: show_task_status_window(mainWindow, entity_type, projectname))
		b.setText(text or 'Task Status...')
		if parent:
			parent.addAction(b)
	b.setToolTip('Show task status summary')
	b.setStatusTip('Show task status summary')
	b.setIcon(qicons2.view.bar_chart_grey.getQIcon())
	return b
