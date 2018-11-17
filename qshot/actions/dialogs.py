import os
import qshot
from qshot.qt import QtGui, QtCore, Qt

class showScheduleWindow(qshot.Command):
	"""
	Combines shot_actions.showScheduleBoard() and actions.show_task_status_window()
	"""
	def __init__(self, parent, entity_type='', projectname='', forceTab=False, lazy=False):
		super(showScheduleWindow, self).__init__(parent, lazy=True)
		self.entity_type = entity_type
		self.projectname = projectname
		self.forceTab = forceTab
		self.window = None
		if not lazy:
			self.main()

	def main(self):
		mainWindow = self.parent

		mainWindow.setCursor(Qt.BusyCursor) # no workie
		QtCore.QTimer.singleShot(5000, lambda: mainWindow.setCursor(Qt.ArrowCursor))
		import qshot.apps.taskstatus.app as app
		taskStatusApp = app.StatusApp()
		window = taskStatusApp.build_gui(parent=mainWindow)

		#window = ts.main(mainWindow, show=False)
		self.registerGuiToMainWindow('TaskStatus', window)

		# TaskStatus signals
		window.afterSelectionChanged.connect(
			lambda *x: mainWindow._command_delegator(
		        'TaskStatuSelectionChanged', x)) # @2qr2-1

		window.signal_loadShot.connect(lambda x: self.shotBoxSelected(x))
		window.signal_shotUpdated.connect(lambda x: self.shotUpdated(x))

		if self.entity_type:
			window.selectTab(self.entity_type, self.projectname, self.forceTab)

		window.show()
		mainWindow.setCursor(Qt.ArrowCursor) # no workie
		self.window = window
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


def showCarlosWindow(parent):
	import qshot.projects.solan3.carlos_thumbnails as carlos
	shots = parent.app.page().ENTITY_LIST2
	shots = [x['id'] for x in shots]
	parent._carlosWindow = carlos._showInQshot(parent, shots)
	#parent._carlosWindow.show()

def extractXsheetDialogue():
	# This belongs somewhere else
	os.startfile(qshot.ROOT + '/programs/dragon/xsheeet_extract.py')
