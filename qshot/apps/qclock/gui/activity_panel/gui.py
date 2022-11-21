# pyright: reportGeneralTypeIssues=false

from  __future__ import absolute_import
import pprint

import qshot
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
import qshot.qt.style as qtstyle
import qshot.qt.qtwidgets2 as qtw
from qshot.qt.projexui.widgets import xtreewidget
import qshot.icons2 as qicons
if qshot.__version__.startswith('3.8'):
	import qshot.qt.window2 as window
else:
	import qshot.qt.window as window
from qshot.qt.widgets.separator import Separator
BUTTON_CSS = qtstyle.STYLESHEET.BUTTON_CSS

try:
	from ...config import constants as const
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const

from . import listwidgets

if 0:# type checking helper hack
	from. import ActivityApp

SHOW_DEBUGPANEL = 'dev' in __file__.lower()

TOOLTIPS = {
    'copyPrevButton': 'Copy all task entries from the most recent week that has entries',
    'recentTasksCombo': "Add a task you've recently written hours on",
    'userTasksCombo': "Add a task that has been assigned to you in Qshot"
}

class ActivityDialog(window.FunkyDialog):
	somethingHappened = QtCore.Signal(str, dict)

	def __init__(self, parent, app, dont_close=False, build=True):
		super(ActivityDialog, self).__init__(parent, windowId='ActivityDialog')
		# Aboslutely not: self.setAttribute(Qt.WA_DeleteOnClose)
		self._dont_close = dont_close

		self.app = app
		self.app.connect(self)

		self._dialogs = {
			'recentTasks': None,
			'userTasks': None
		}

		if build:
			self.build()

	def build(self):
		self.buildWidgets()
		self.buildLayout()

	def buildWidgets(self):
		settings = self.settings()

		self.recentTasksButton = qtw.PushButton(
			self, '  Recent Tasks ',
			tip=("Add Qshot tasks you've logged hours on recently"),
			styleSheet = BUTTON_CSS['grey'],
			clicked = self.showRecentTasksDialog
		)

		self.userTasksButton = qtw.PushButton(
			self, '  My Tasks ',
			tip=('Add tasks that have been assigned to you'),
			styleSheet = BUTTON_CSS['grey'],
			clicked = self.showUserTasksDialog
		)

		self.copyButton = qtw.PushButton(
			self, '  Copy Previous Tasks',
			tip=('Copy Qshot tasks from previous week.'
				 ' Not implemented for Qore activities yet'),
			styleSheet = BUTTON_CSS['blue'],
			clicked = lambda: self.app.message_from_child(const.COPY_PREVIOUS_WEEK, {}))

		self.projectList = listwidgets.ProjectList(
			self, 'projects', 'name',
			guiState=settings.get('projectList'))
		self.projectList.build()

		self.activityList = listwidgets.ActivityList(
			self, 'activities', 'label',
			guiState=settings.get('activityList'))
		self.activityList.setMaximumWidth(300)
		self.activityList.build()

		self.taskList = listwidgets.TaskList(
			self, 'tasks', 'code',
			guiState=settings.get('taskList'))
		self.taskList.setMaximumWidth(200)
		self.taskList.build()

		if SHOW_DEBUGPANEL:
			self.toggleDebugPanelButton = qtw.PushButton(
				self, 'debug',
				icon = qicons.icons.bug.QIcon,
				size = (60, 20),
				clicked=self.toggleDebugPanel)

		self.debugBaby = DebugText(self, self.app)
		self.debugPanel = DebugPanel(self)
		self.debugPanel.hide()
		self.debugBaby.hide()

		self.megaButton = qtw.PushButton(
			self, 'Add Row',
			styleSheet = BUTTON_CSS['blue'],
			minimumWidth =100,
			minimumHeight = 30,
			clicked = self.accept)

		self.closeButton = qtw.PushButton(
			self, 'Close',
			styleSheet = BUTTON_CSS['grey'],
			minimumWidth =100,
			minimumHeight = 30,
			clicked = self.close)

	def buildLayout(self):
		with qtw.VBoxLayout(self) as self.mainLayout:
			spacer = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
									   QtGui.QSizePolicy.Minimum)
			toolbarWidgets = [spacer,
							  self.recentTasksButton,
							  self.userTasksButton,
							  self.copyButton]
			if qshot.DEV2022:
				toolbarWidgets.insert(0, self.toggleDebugPanelButton)
			qtw.HBoxLayout(children=toolbarWidgets)
			self.mainLayout.addWidget(Separator(self))

			with qtw.HBoxLayout(children=[self.projectList,
										  self.activityList,
										  self.taskList]):
				if SHOW_DEBUGPANEL:
					qtw.VBoxLayout(children=[self.debugBaby,
											 self.debugPanel])
			qtw.HBoxLayout(children=[self.closeButton,
									 self.megaButton])

	def accept(self):
		app = qshot.get_app(self) # type: ActivityApp
		app.message_from_child(const.ADD_ACTIVITY, {})

	def reject(self):
		pass

	def close(self):
		if self._dont_close:
			print('close')
			self.hide()
		else:
			super(ActivityDialog, self).close()

	def closeEvent(self, e):
		self.saveWindowSettings()
		if self._dont_close:
			self.hide()
		else:
			super(ActivityDialog, self).closeEvent(e)

	def guiState(self):
		data = {
			'projectList':  self.projectList.guiState,
			'activityList': self.activityList.guiState,
			'taskList':     self.taskList.guiState
		}
		return data

	def saveWindowSettings(self):
		qsettings = super(ActivityDialog, self).saveWindowSettings()
		for k, v in self.guiState().items():
			qsettings.setValue(k, v)
		return qsettings

	def restoreSettings(self, noDontActuallyDoIt=True):
		if not self._windowId:
			return
		qsettings = self.qsettings()
		qsettings.beginGroup("FunkyWindow")
		geometry = qsettings.value('geometry', None)
		if geometry:
			self.restoreGeometry(qsettings.value('geometry', None))
			if isinstance(self, QtGui.QMainWindow):
				self.restoreState(qsettings.value('state', 1))
		qsettings.endGroup()

	def _restoreListSelections(self):
		"""
		Runs when dialog is opened. This must happen AFTER context has been
		set. This is a very inelegant hack, but it works, so hey
		"""
		projectList, activityList, taskList \
			= self.projectList, self.activityList, self.taskList
		selectedProjects = projectList.guiState.get('selected')
		selectedActivities = self.activityList.guiState.get('selected')
		selectedTasks = self.taskList.guiState.get('selected')

		if selectedProjects:
			projectList.listWidget.selectByValue(selectedProjects)
			actuallySelected = projectList.listWidget.selectedData()
			if actuallySelected:
				self.app.message_from_child(
					const.ITEM_CLICKED,
					{'what': projectList._what,
				 'value': actuallySelected[0]})

				if selectedActivities:
					activityList.listWidget.selectByValue(selectedActivities)
					actuallySelected = activityList.listWidget.selectedData()
					if actuallySelected:
						self.app.message_from_child(
							const.ITEM_CLICKED,
							{'what': activityList._what,
							 'value': actuallySelected[0]})

						if selectedTasks:
							taskList.listWidget.selectByValue(selectedTasks)
							actuallySelected = taskList.listWidget.selectedData()
							if actuallySelected:
								self.app.message_from_child(
									const.ITEM_CLICKED,
									{'what': taskList._what,
									 'value': actuallySelected})

	def toggleDebugPanel(self):
		if self.debugPanel.isHidden():
			self.debugPanel.show()
			self.debugBaby.show()
			self.resize(self.width() + self.debugPanel.width(), self.height())
		else:
			self.resize(self.width() - self.debugPanel.width(), self.height())
			self.debugPanel.hide()
			self.debugBaby.hide()

	def showRecentTasksDialog(self):
		if 1 or not self._dialogs['recentTasks']:
			self._dialogs['recentTasks'] = RecentTasksDialog(self)
		self._dialogs['recentTasks'].moveToMouse()
		self._dialogs['recentTasks'].show()

	def showUserTasksDialog(self):
		if 1 or not self._dialogs['userTasks']:
			self._dialogs['userTasks'] = UserTasksDialog(self)
		self._dialogs['userTasks'].show()


class RecentTasksDialog(window.FunkyDialog):
	what = const.ADD_RECENT_TASK
	taskSelectedSignal = QtCore.Signal(object)

	def __init__(self, parent):
		super(RecentTasksDialog, self).__init__(parent)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.tree = xtreewidget.XTreeWidget2(self)
			self.mainLayout.addWidget(self.tree)

			header = xtreewidget.XTreeWidgetItem(['Name'])
			self.tree.setHeaderItem(header)
			self.tree.header().hide()
			self.tree.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

			qtw.PushButton(self, 'Do it!',
						   styleSheet=BUTTON_CSS['blue'],
						   clicked = self.heyHoLetsGo)
		self.populate()
		self.resize(300, 400)

	def populate(self):
		entries = self.getData()

		for entry in entries:
			item = xtreewidget.XTreeWidgetItem(self.tree, [self._label(entry)])
			item.setData(xtreewidget.XTreeWidget2._dataColumn,
			             Qt.UserRole, entry)
			icon =  self.getIcon(entry)
			if icon:
				item.setIcon(0, icon)

	def getData(self):
		app = qshot.get_app(self) # type: ActivityApp
		return app.api.get_recent_tasks(qshot.LoggedInUser.id)

	def getIcon(self, entry):
		return qshot.api.project.get_project_icon(
			{'id': entry['project_id'],
			 'code': entry['projectname']}).QIcon

	def _label(self, data):
		return '{projectname}: {code} {step}'.format(**data)

	def heyHoLetsGo(self):
		app = qshot.get_app(self) # type: ActivityApp
		selected = self.tree.selectedData()
		app.message_from_child(self.what, [x['task_id'] for x in selected])

class UserTasksDialog(RecentTasksDialog):
	what = const.ADD_USER_TASK

	def getData(self):
		app = qshot.get_app(self) # type: ActivityApp
		return app.api.get_user_tasks(qshot.LoggedInUser.id)

	def _label(self, data):
		return '{projectname}: {code}'.format(**data)

	def heyHoLetsGo(self):
		app = qshot.get_app(self) # type: ActivityApp
		selected = self.tree.selectedData()
		app.message_from_child(self.what, [x['id'] for x in selected])


class RecentTasksCombo(qtw.Combo):
	what = const.ADD_RECENT_TASK
	taskSelectedSignal = QtCore.Signal(object)

	def __init__(self, parent):
		qtw.Combo.__init__(self, parent, objectName=self.__class__.__name__)
		self.view().setMinimumWidth(250)
		self.setFixedWidth(75)
		self.currentIndexChanged.connect(self._selectionChanged)
		self.app = qshot.get_app(self) # type: ActivityApp
		self.setup()

	def setup(self):
		self.blockSignals(True)
		entries = self.getData()

		self.clear()
		item = QtGui.QStandardItem('')
		self.model().appendRow(item)
		for entry in entries:
			item = QtGui.QStandardItem(self._label(entry))
			icon = qshot.api.project.get_project_icon({'id': entry['project_id'],
			                                           'code': entry['projectname']})
			if icon:
				item.setIcon(icon.getQIcon())
			item.setData(entry, Qt.UserRole)
			self.model().appendRow(item)
		self.blockSignals(False)

	def getData(self):
		return self.app.api.get_recent_tasks(qshot.LoggedInUser.id)

	def _label(self, data):
		return '{projectname}: {code} {step}'.format(**data)

	def _selectionChanged(self, num):
		data = self.itemData(num)
		self.app.message_from_child(self.what, data['task_id'])
		self.blockSignals(True)
		self.setCurrentIndex(0)
		self.blockSignals(True)


class UserTasksCombo(RecentTasksCombo):
	what = const.ADD_USER_TASK

	def getData(self):
		return self.app.api.get_user_tasks(qshot.LoggedInUser.id)

	def _label(self, data):
		return '{projectname}: {code}'.format(**data)

	def getData(self):
		return self.app.api.get_user_tasks(qshot.LoggedInUser.id)

class DebugText(QtGui.QTextEdit):
	def __init__(self, parent, app):
		super(DebugText, self).__init__(parent)
		self.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.app = app.connect(self)

	def contextChanged(self, context):
		text = [repr(context)]
		html = ['<h4>%s</h4>' % repr(context).replace('<', '&lt;').replace('>', '&gt;')]
		if context.active_project:
			text.append(u'PROJECT:\n id: {id}, name: {name}, state: {state}'
						.format(**context.active_project))
			html.append(u'PROJECT:<br>\n'
						' <b>id:</b> {id}, <b>name:</b> {name}, <b>state:</b> {state}'
						'\n\n'
						.format(**context.active_project))
		if context.active_activity:
			text.append(u'ACTIVITY:\nid: {id}, label: {label}, ended_task: {ended_task}'
						.format(**context.active_activity))
			html.append(u'<br>ACTIVITY:<br>\n'
						' <b>id:</b> {id}, <b>label:</b> {label}, <b>ended_task:</b> {ended_task}'
						'\n\n'
						.format(**context.active_activity))
		if context.active_tasks:
			text.append(u'TASKS:\n')
			html.append(u'<br>TASKS:\n')
			for task in context.active_tasks:
				text.append(u'\nid: {id}, code: {code}, status: {status}'
							.format(**task))
				html.append(u'<b>id:</b> {id}, <b>code:</b> {code}, <b>status:</b> {status}'
							.format(**task))
		html.append('<pre>%s</pre>' % pprint.pformat(self.parent().guiState()))
		self.setHtml('\n<br>'.join(html))


class DebugPanel(qtw.Widget):
	def __init__(self, parent):
		super(DebugPanel, self).__init__(parent)
		from .activity_panel import get_app
		self.app = get_app(self) # type: ActivityApp
		self.app.connect(self)
		self.setMinimumWidth(300)

		callback = self.app.message_from_child
		with qtw.VBoxLayout():
			qtw.PushButton(self, 'Refresh Projects',
						   clicked = lambda *x: callback(const.REFRESH_PROJECTLIST, {}))
			qtw.PushButton(self, 'Select Activity',
						   clicked = lambda *x: callback(const.ADD_ACTIVITY, {}))