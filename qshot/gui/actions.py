import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.gui.widgets as widgets
from qshot import Path
import qshot.config as CONFIG

class showScheduleWindow(qshot.Command):
	"""
	Combines shot_actions.showScheduleBoard() and actions.show_task_status_window()
	"""
	def main(self, entity_type='', projectname='', what=''):
		mainWindow = self.parent

		mainWindow.setCursor(Qt.BusyCursor) # no workie
		QtCore.QTimer.singleShot(5000, lambda: mainWindow.setCursor(Qt.ArrowCursor))
		import qshot.apps.task_status

		window = qshot.apps.task_status.main(mainWindow)
		self.registerGuiToMainWindow('TaskStatus', window)

		# TaskStatus signals
		window.afterSelectionChanged.connect(
			lambda *x: mainWindow._command_delegator(
		        'TaskStatuSelectionChanged', x)) # @2qr2-1

		window.signal_loadShot.connect(lambda x: self.shotBoxSelected(x))
		window.signal_shotUpdated.connect(lambda x: self.shotUpdated(x))

		if entity_type and projectname:
			window.selectTab(entity_type, projectname)
		window.show()
		mainWindow.setCursor(Qt.ArrowCursor) # no workie
		return window

	def shotPage(self):
		page = self.parent.page()
		if page.page_type == 'Shot' and page.projectname == 'hakkebakke':
			return page

	def shotBoxSelected(self, shots):
		shot = shots[0]
		if not shot:
			return
		page = self.parent.page()
		if page.page_type == 'Shot' and page.projectname == 'hakkebakke'\
			and shot['id'] in [x['id'] for x in page.ENTITY_LIST2]:
				page.GRID.select_rows_by_id([shot['id']],
				                             emit_selection_changed=True)

		else:
			args = {'sequences': [shot.seqname],
			        'shot_ids': [shot.id]}
			self.parent._command_delegator('jump_to', args)

	def shotUpdated(self, args):
		shotPage = self.shotPage()
		if shotPage:
			shotPage.GRID.inject_column('sched_date', {args['id']: args['sched_date']})
			shotPage.GRID.inject_column('sched_unit', {args['id']: args['sched_unit']})


def show_task_status_window(mainWindow, entity_type, projectname):
	windowList = mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT

##	if 'TaskStatus' in windowList:
##		window = windowList['TaskStatus']
##	else:
	import qshot.apps.task_status
	window = qshot.apps.task_status.main(mainWindow)
	windowList['TaskStatus'].append(window)
	window.afterSelectionChanged.connect(
        lambda *x: mainWindow._command_delegator('TaskStatuSelectionChanged', x)) # @2qr2-1

	#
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
