# pyright: reportGeneralTypeIssues=false

import datetime as dt
import pprint

import qshot
import qshot.config
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.style as qtstyle
import qshot.qt.qtwidgets2 as qtw
from qshot.qt.projexui.widgets import xtreewidget
import qshot.icons2 as qicons
import qshot.qt.window as qtwindow
from qshot.qt.widgets.separator import Separator
BUTTON_CSS = qtstyle.STYLESHEET.BUTTON_CSS
from qshot import loggers

try:
	from ...config import constants as const
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const

from . import listwidgets

if qshot.TYPE_CHECKING:
	from . import ActivityApp

SHOW_DEBUGPANEL = qshot.DEBUGMODE

TOOLTIPS = {
    'copyPrevButton': 'Copy all task entries from the most recent week that has entries',
    'recentTasksCombo': "Add a task you've recently written hours on",
    'userTasksCombo': "Add a task that has been assigned to you in Qshot"
}

_PREFSLOG = loggers.getLogger('qshot.SETTINGS')

class ActivityDialog(qtwindow.FunkyDialog):
	somethingHappened = QtCore.Signal(str, dict)

	def __init__(self, parent, app, dont_close=False, build=True):
		super(ActivityDialog, self).__init__(parent, windowId='ActivityDialog')
		# Absolutely not: self.setAttribute(Qt.WA_DeleteOnClose)
		self._dont_close = dont_close

		self.app = app
		self.app._app_connect(self) #  type: ActivityApp

		self._dialogs = {
			'recentTasks': None,
			'userTasks': None
		}

		if build:
			self.build()

		if qshot.LoggedInUser._userdata['code']=='unknown_user':
			self.setDisabled(True)

	def build(self):
		self.buildWidgets()
		self.buildLayout()

	def buildWidgets(self):
		settings = self.settings()

		self.recentTasksButton = qtw.PushButton(
			self, '  Recent Tasks ',
			tip=("Add Qshot tasks you've logged hours on recently"),
			#styleSheet = BUTTON_CSS['grey'],
			clicked = self.showRecentTasksDialog,
			enabled = False
		)
		self.recentTasksButton.hide()

		self.userTasksButton = qtw.PushButton(
			self, '  My Tasks ',
			tip=('Add tasks that have been assigned to you'),
			#styleSheet = BUTTON_CSS['grey'],
			clicked = self.showUserTasksDialog,
			enabled = False
		)
		self.userTasksButton.hide()

		self.ammeFriButton = qtw.PushButton(
			self, 'Leave/Time Off',
			clicked = self._requestAmmefri,
			styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['grey'],
		)

		self.copyButton = qtw.PushButton(
			self, '  Copy Previous Tasks',
			tip=('Copy Qshot tasks from previous week.'
				 ' Not implemented for Qore activities yet'),
			styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
			clicked = lambda: self.app.message_from_child(const.COPY_PREVIOUS_WEEK, {}),
			enabled = True
		)
		self.copyButton.hide()

		import qshot.config
		self.createActivityWindow = qtw.PushButton(
			self, '  Add New Activities to Projects',
			tip=('Dijng dang dong'),
			styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['grey'],
			clicked = lambda: self.app.message_from_child(
				const.SHOW_CREATE_ACTIVITIES_DIALOG, {},
				called_from = 'ActivityDialog createActivityWindow button'
				),
			enabled = True,
			visible = (
				qshot.LoggedInUser._userdata['login']
				in qshot.config.Permissions.create_taskgroups
			)
		)

		self.projectList = listwidgets.ProjectList(
			parent = self,
			what = 'projects',
			columnName = 'pp_name',
			guiState = settings.get('projectList', {})
		)
		self.projectList.build()

		self.activityList = listwidgets.ActivityList(
			parent = self,
			what = 'activities',
			columnName = 'tgrp_code',
			guiState = settings.get('activityList')
		)
		self.activityList.setMaximumWidth(300)
		self.activityList.build()

		self.taskList = listwidgets.TaskList(
			parent = self,
			what = 'tasks',
			columnName = 'tt_code',
			guiState = settings.get('taskList')
		)
		self.taskList.setMaximumWidth(200)
		self.taskList.build()

		self.helpPanel = HelpText(self, self.app)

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
			self, 'Add Activity to QClock',
			styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
			minimumWidth =100,
			minimumHeight = 30,
			clicked = self.accept)

		self.closeButton = qtw.PushButton(
			self, 'Close',
			styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['grey'],
			minimumWidth =100,
			minimumHeight = 30,
			clicked = self.close)

	def buildLayout(self):
		with qtw.VBoxLayout(self) as self.mainLayout:
			spacer = QtGui.QSpacerItem(
				1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum
			)

			# top toolbar buttons
			toolbarWidgets = [
				spacer,
				self.recentTasksButton,
				self.userTasksButton,
				self.copyButton,
				self.ammeFriButton
			]
			if qshot.DEV2022 and hasattr(self, 'toggleDebugPanelButton'):
				toolbarWidgets.insert(0, self.toggleDebugPanelButton)
			qtw.HBoxLayout(children=toolbarWidgets)
			self.mainLayout.addWidget(Separator(self))

			# Central area with list widgets
			with qtw.HBoxLayout(
				children=[
					self.projectList,
					self.activityList,
					self.taskList,
					self.helpPanel
				]):
				if SHOW_DEBUGPANEL:
					qtw.VBoxLayout(
						children=[
							self.debugBaby,
							self.debugPanel
					])

			# Bottom horizontal area with buttons
			qtw.HBoxLayout(
				children=[
					self.createActivityWindow,
					self.closeButton,
					self.megaButton
				])

	def accept(self):
		app = qshot.get_app(self) # type: ActivityApp
		app.message_from_child(
			const.ADD_ACTIVITY, {}, called_from='ActivityDialog.accept()')

	def reject(self):
		pass
	def close(self, force=False):
		if not force and self._dont_close:
			self.hide()
		else:
			super(ActivityDialog, self).close()

	def closeEvent(self, e):
		_PREFSLOG.debug('[shutdown]: %s closeEvent' % self.__class__.__name__)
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
		_PREFSLOG.debug('[shutdown]: ActivityDialog.saveWindowSettings()')
		qsettings = super(ActivityDialog, self).saveWindowSettings()
		for k, v in self.guiState().items():
			qsettings.setValue(k, v)
		qsettings.setValue('saved', str(dt.datetime.now()))
		qsettings.setValue(
			'hello', 'qshot.apps.qclock.gui.activity_panel.gui.ActivityDialog.saveWindowSettings'
		)

	@qshot.catch_errors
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

	@qshot.catch_errors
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
					 'value': actuallySelected[0]},
					called_from='ActivityDialog._restoreListSelections() #1'
				)

				if selectedActivities:
					activityList.listWidget.selectByValue(selectedActivities)
					actuallySelected = activityList.listWidget.selectedData()
					if actuallySelected:
						self.app.message_from_child(
							const.ITEM_CLICKED,
							{'what': activityList._what,
							 'value': actuallySelected[0]},
							called_from='ActivityDialog._restoreListSelections() #2'
						)

						if selectedTasks:
							taskList.listWidget.selectByValue(selectedTasks)
							actuallySelected = taskList.listWidget.selectedData()
							if actuallySelected:
								self.app.message_from_child(
									const.ITEM_CLICKED,
									{'what': taskList._what,
									 'value': actuallySelected},
									called_from='ActivityDialog._restoreListSelections() #3'
								)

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
		if not self._dialogs['recentTasks']:
			self._dialogs['recentTasks'] = RecentTasksDialog(self)
		self._dialogs['recentTasks'].moveToMouse()
		self._dialogs['recentTasks'].show()

	def showUserTasksDialog(self):
		if not self._dialogs['userTasks']:
			self._dialogs['userTasks'] = UserTasksDialog(self)
		self._dialogs['userTasks'].show()

	def _requestAmmefri(self):
		app = qshot.get_app(self) # type: ActivityApp
		app.message_from_child(
			const.REQUEST_AMMEFRI, {},
			called_from='ActivityDialog._requestAmmefri()'
		)


class RecentTasksDialog(qtwindow.FunkyDialog):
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
		self.setWindowTitle('Recent Tasks'
							if self.what==const.ADD_RECENT_TASK else 'My Tasks')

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
		icon = qshot.api.project.get_project_icon({
			'id': entry['project_id'],
			 'code': entry['projectname']
		})
		if icon:
			return icon.QIcon

	def _label(self, data):
		return '{projectname}: {code} {step}'.format(**data)

	def heyHoLetsGo(self):
		app = qshot.get_app(self) # type: ActivityApp
		selected = self.tree.selectedData()
		app.message_from_child(
			self.what,
			{'tasks': [x['task_id'] for x in selected]},
			called_from='RecentTasksDialog.heyHoLetsGo()'
		)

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
		app.message_from_child(
			self.what,
			{'tasks': [x['id'] for x in selected]},
			called_from='UserTasksDialog.heyHoLetsGo()'
		)


class HelpText(QtGui.QTextEdit):
	def __init__(self, parent, app):
		super(HelpText, self).__init__(parent)
		app._connect_child(self)
		self.setText("""
Freelancers - meaning those that invoice (fakturerer),
should only log '11 Off Work (freelancers)' and do not need to log
vacation days.

Everyone who is full time or part time employed - should
log all time off.


Sykdom = Sick
Egenmelding = Self certification
Avspasering = Compensatory time off
Permisjon = Leave of absence/time off
Ammefri - Breast feeding""")

		self.hide()
		self.setMaximumWidth(200)
		self.setStyleSheet('color:yellow')

	def contextChanged(self, context):
		if not context or not context.active_project:
			self.hide()
		else:
			self.setVisible(context.active_project['code']=='ferie_fravaer')


class DebugText(QtGui.QTextEdit):
	def __init__(self, parent, app):
		super(DebugText, self).__init__(parent)
		self.setWordWrapMode(QtGui.QTextOption.NoWrap)
		app._connect_child(self)

	def contextChanged(self, context):
		try:
			text = [repr(context)]
			html = ['<h4>%s</h4>' % repr(context).replace('<', '&lt;').replace('>', '&gt;')]
			if context.active_project:
				text.append(
					u'PROJECT:\n id: {pp_id}, name: {pp_name}, status: {pp_status}'
					.format(**context.active_project)
				)
				html.append(
					u'PROJECT:<br>\n'
					u' <b>id:</b> {pp_id}, <b>name:</b> {pp_name}, <b>status:</b> {pp_status}'
					u'\n\n'
					.format(**context.active_project)
				)
			if isinstance(context.active_activity, dict):
				text.append(
					u'ACTIVITY:\nid: {id}, label: {_qore_activity_name},'
					' ended_task: {ended}'
					.format(**context.active_activity)
				)
				html.append(
					u'<br>ACTIVITY:<br>\n'
					u' <b>id:</b> {id}, <b>label:</b> {_qore_activity_name},'
					u' <b>ended_task:</b> {ended}\n\n'
					.format(**context.active_activity)
				)
			if context.active_tasks:
				text.append(u'TASKS:\n')
				html.append(u'<br>TASKS:\n')
				for task in context.active_tasks:
					text.append(
						u'\nid: {tt_id}, code: {tt_code}, status: {tt_status}'
						.format(**task.__dict__)
					)
					html.append(
						u'<b>id:</b> {tt_id}, <b>code:</b> {tt_code}, <b>status:</b> {tt_status}'
						.format(**task.__dict__)
					)
			html.append(
				'<pre>%s</pre>' % pprint.pformat(self.parent().guiState())
			)
			self.setHtml('\n<br>'.join(html))
		except Exception as err:
			self.setHtml('<pre>%s</pre>' % repr(err))



class DebugPanel(qtw.Widget):
	def __init__(self, parent):
		super(DebugPanel, self).__init__(parent)
		from .activity_panel import get_app
		self.app = get_app(self) # type: ActivityApp
		self.app._connect_child(self)
		self.setMinimumWidth(300)

		callback = self.app.message_from_child
		with qtw.VBoxLayout():
			qtw.PushButton(
				self, 'Refresh Projects',
				clicked = lambda *x: callback(
					const.REFRESH_PROJECTLIST, {}, called_from='DebugPanel #1'
				)
			)
			qtw.PushButton(
				self, 'Select Activity',
				clicked = lambda *x: callback(
					const.ADD_ACTIVITY, {}, called_from='DebugPanel #2'
				)
			)
