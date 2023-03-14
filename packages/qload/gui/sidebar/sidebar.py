import qshot
from qshot.entities.task.page.task_columns import TaskStepColumn, TaskUserColumn
from qshot.gui.columns.status import StatusColumn
from qshot.qt import QtGui, QtCore
from qshot.qt import qtwidgets2 as qtw
from qshot import qgrid
from . import assetlist



class SideBar(qtw.Widget):
	entitySelected = QtCore.Signal(list)
	taskSelected = QtCore.Signal(object)

	def __init__(self, parent, app):
		super(SideBar, self).__init__(parent)
		with qtw.VBoxLayout(self, objectName='mainLayout') as self.mainLayout:
			self.setLayout(self.mainLayout)

			self.entityListWidget = assetlist.AssetSidebarTab(self, app)
			self.entityListWidget.selectionChanged.connect(self.onAssetSelectionChanged)
			self.entityListWidget.selectionChanged.connect(self.onFiltersChanged)
			self.mainLayout.addWidget(self.entityListWidget)

			self.taskListWidget = TaskList(self, app)
			self.taskListWidget.selectionChanged.connect(
				self.onFiltersChanged)#lambda t: app.set_task(t))
			#self.taskListWidget.setMaximumWidth(230)
			self.taskListWidget.setMaximumHeight(200)
			self.mainLayout.addWidget(self.taskListWidget)

		self.setContentsMargins(10,5,5,0)
		self.setFixedWidth(275)

	def setProject(self, project):
		self.taskListWidget.clear()
		self.entityListWidget.setProject(project)

	def onAssetSelectionChanged(self, entities):
		self.entitySelected.emit(entities)

	def onFiltersChanged(self, entities):
		self.taskListWidget.setEntity(entities)
		app = qshot.get_app(self)
		args = {
			'entities': entities,
			'steps': self.taskListWidget.selectedSteps()
		}
		app.megaRefactorMethod('selectedStuffHoHey', args)


class TaskList(QtGui.QWidget):
	selectionChanged = QtCore.Signal(list)

	def __init__(self, parent, app):
		super(TaskList, self).__init__(parent)
		#self.statuses = qshot.config.tasks.get_all_statuses()
		#self.steps = qshot.config.tasks.get_steps_all()
		self.app = app
		lay = QtGui.QHBoxLayout(self)
		self.grid = self.addGrid()
		lay.addWidget(self.grid.VIEW)
		self.setContentsMargins(0,0,0,0)

	def addGrid(self):
		grid = qgrid.Controller(self,
								APPX = self.app,
								objectName2018 = 'se1e1-21e1e',
								sort2016 = 'c',
								columnConfig = [
									TaskStepColumn(width=74),
									TaskUserColumn(width=55),
									StatusColumn(width=66),
									{'code': 'bid',    'datatype': 'float', 'hidden': True},
									{'code': 'worked', 'datatype': 'float', 'hidden': True},
								])
		grid.signal_afterGridSelectionChanged.connect(self._onTaskSelected)
		return grid

	def _onTaskSelected(self, tasks):
		app = qshot.get_app(self)
		app.megaRefactorMethod('tasksSelected',
							   {'tasks': tasks['selectedRowsData']})

	def selectedSteps(self):
		return sorted([x['step'] for x in self.grid.selectedData()])

	def clear(self):
		self.grid._loadGrid([])
