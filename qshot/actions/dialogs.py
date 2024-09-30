import os
import qshot
from qshot.qt import QtGui, QtCore, Qt

class showScheduleWindow(qshot.Command):
	"""
	Combines shot_actions.showScheduleBoard() and actions.show_task_status_window(). Deprecated
	"""
	_lazy = False
	def __init__(self, parent, entity_type='', projectname='', forceTab=False):
		self.entity_type = entity_type
		self.projectname = projectname
		self.forceTab = forceTab
		self.window = None
		super(showScheduleWindow, self).__init__(parent)

	def main(self):
		mainWindow = self.parent

		mainWindow.setCursor(Qt.BusyCursor) # no workie
		QtCore.QTimer.singleShot(5000, lambda: mainWindow.setCursor(Qt.ArrowCursor))
		import qshot.apps.taskstatus.app as app
		taskStatusApp = app.StatusApp()
		window = taskStatusApp.build_gui(parent=mainWindow)

		#window = ts.main(mainWindow, show=False)
		self.registerGuiToMainWindow(qshot.constants.DLG_TASKSTATUS, window)

		# TaskStatus signals
		window.afterStatusGridSelectionChanged.connect(
			lambda *x: mainWindow._command_delegator(
		        'afterStatusGridSelectionChanged', x)) # @2qr2-1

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
				page.GRID._slectRowsById([shot['id']], emitSelectionChanged=True)

		else:
			args = {'sequences': [shot.seqname],
			        'shot_ids': [shot.id]}
			self.parent._command_delegator('setSelectedSequences', args)

	def shotUpdated(self, args):
		shotPage = self.shotPage()
		if shotPage:
			shotPage.GRID.inject_column('sched_date', {args['id']: args['sched_date']})
			shotPage.GRID.inject_column('sched_unit', {args['id']: args['sched_unit']})


def showCarlosWindow(parent):
	"""Generate thumbnail jpgs of all shots. Deprecatish"""
	import qshot.projects.solan3.carlos_thumbnails as carlos
	shots = parent.page().ENTITY_LIST2
	shots = [x['id'] for x in shots]
	parent._carlosWindow = carlos._showInQshot(parent, shots)
	#parent._carlosWindow.show()