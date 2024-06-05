# pyright: reportGeneralTypeIssues=false

from __future__ import print_function, absolute_import
import time
import pprint

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.style as qtstyle
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons
import qshot.qt.window as qtwindow
from qshot.qt.widgets.separator import Separator
from qshot.apps.qproject.gui.pages.taskgroup.form import taskgroup_form
from qshot.gui.widgets.projectmenu import ProjectMenuButton
from qshot import loggers

LOG = loggers.getLogger(__name__)
_PREFSLOG = loggers.getLogger('qshot.PREFS.qclock')

BUTTON_CSS = qtstyle.STYLESHEET.BUTTON_CSS

try:
	from ...config import constants as const, columnkeys as _
	from .create_activity_panel import CreateActivityApp, _ACTIVITY_PAGE
except:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const, columnkeys as _
	from qshot.apps.qclock.gui.create_activity_panel.create_activity_panel \
		 import CreateActivityApp, _ACTIVITY_PAGE

from . import listwidgets

SHOW_DEBUGPANEL = False

TOOLTIPS = {
    'copyPrevButton': 'Copy all task entries from the most recent week that has entries',
    'recentTasksCombo': "Add a task you've recently written hours on",
    'userTasksCombo': "Add a task that has been assigned to you in Qshot"
}

class CreateActivityDialog(qtwindow.FunkyDialog):
	somethingHappened = QtCore.Signal(str, dict)

	def __init__(self, parent, app, build=True, **kwargs):
		super(CreateActivityDialog, self).__init__(
			parent,
			windowId='CreateCreateActivityDialog',
			windowTitle = 'Create Activities',
			autoRestoreSettings = True,
			autoSaveSettings = True,
			defaultSize = kwargs.pop('defaultSize', (1000, 900)),
			**kwargs
		)
		# Absolutely not: self.setAttribute(Qt.WA_DeleteOnClose)

		self.app = app
		self.app._app_connect(self) #  type: CreateActivityApp

		self._dialogs = {
			'recentTasks': None,
			'userTasks': None
		}

		if self.app._i_am_important_enough_to_do_this:
			if build:
				self.build()
		else:
			with qtw.VBoxLayout(self) as self.mainLayout:
				qtw.Label('Nothing here, sorry. Talk to Arnfinn abouut getting access')

	def build(self):
		self.buildWidgets()
		self.buildLayout()

	def buildWidgets(self):
		settings = self.settings()

		tm = time.time()
		self.categoryList = listwidgets.CategoryList(
			parent = self,
			what = 'categories',
			columnName = 'pp_name',
			guiState = settings.get('categoryList')
		)
		self.categoryList.build()
		self.categoryList.setMaximumWidth(300)
		LOG.debug('Built CategoryList in {:1f} sec'.format(time.time()-tm))

		tm = time.time()
		self.taskGroupDefaultList = listwidgets.TaskGroupDefaultList(
			parent = self,
			what = 'activities',
			columnName = 'tgrp_code',
			guiState = settings.get('taskGroupDefaultList')
		)
		self.taskGroupDefaultList.build()
		LOG.debug('Built TaskGroupDefaultList in {:1f} sec'.format(time.time()-tm))

		tm = time.time()
		if _ACTIVITY_PAGE:
			from qshot.apps.qproject.gui.pages.taskgroup import taskgroup_page
			from qshot.config.projects import default_projects
			#self.taskPage =
			self.taskList = taskgroup_page.Page(
				self, self.app,
				objectName2018 = 'fuckDolly',
				project = default_projects['NO_PROJECT'],
				has_sidebar = False
			)
			self.taskList.buildPage()
			LOG.debug('Built taskgroup_page in {:1f} sec'.format(time.time()-tm))
		else:
			self.taskList = ActivityForm(self, self.app)
			LOG.debug('Built ActivityForm in {:1f} sec'.format(time.time()-tm))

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

		tm = time.time()
		self.projectButton = ProjectMenuButton(self)
		self.projectButton.changed.connect(self.projectSelected)
		LOG.debug('Built ProjectMenuButton in {:1f} sec'.format(time.time()-tm))

		self.addButton = AddButton(
			self, text='Add Activity to Project',
			tip = 'Add selected NFI Activities to current project',
			styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
			#width = 30,
			clicked = self.addActivity
		)

	def buildLayout(self):
		def spacer(width, height):
			return QtGui.QSpacerItem(
				width, height, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum
			)
		with qtw.VBoxLayout(self) as self.mainLayout:
			spacer = QtGui.QSpacerItem(
				1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum
			)
			toolbarWidgets = [
				spacer,
				#self.recentTasksButton,
				#self.userTasksButton,
				#self.copyButton
			]
			if SHOW_DEBUGPANEL:
				toolbarWidgets.insert(0, self.toggleDebugPanelButton)

			qtw.HBoxLayout(children=toolbarWidgets)
			self.mainLayout.addWidget(Separator(self))

			margins = {'contentsMargins': (0, 0, 0, 0)}

			with qtw.Widget(maximumWidth=200, margins=(0, 0, 0, 0)) as categoryWidget:
				with qtw.VBoxLayout(**margins) as lay:
					qtw.Label(
						'NFI Categories',
						styleSheet='font-size:14px;font-weight:bold'
					)
					lay.addWidget(self.categoryList)

			with qtw.Widget(maximumWidth=300, **margins) as activityWidget:
				with qtw.VBoxLayout(**margins) as lay:
					qtw.Label(
						'NFI Activities',
						styleSheet='font-size:14px;font-weight:bold'
					)
					lay.addWidget(self.taskGroupDefaultList)

			with qtw.Widget(margins=(0, 0, 0, 0)) as projectActivityWidget:
				with qtw.VBoxLayout(**margins) as lay:
					qtw.Label(
						'Project Activity',
						styleSheet='font-size:14px;font-weight:bold'
					)
					lay.addWidget(self.projectButton)
					if _ACTIVITY_PAGE:
						lay.addWidget(self.taskList.widget)
					else:
						lay.addWidget(self.taskList.widget)
					#with qtw.HBoxLayout() as lay2:
					#	lay2.addWidget(self.projectButton)
					#	lay2.addWidget(self.addButton)
					lay.addWidget(self.addButton)

			with qtw.HBoxLayout(
				children=[categoryWidget, activityWidget, projectActivityWidget]
				):
				if SHOW_DEBUGPANEL:
					qtw.VBoxLayout(children=[self.debugBaby, self.debugPanel])

	def addActivity(self):
		app = qshot.get_app(self) # type: CreateActivityApp
		app.message_from_child(const.ADD_ACTIVITY, {})

	def projectSelected(self, project):
		app = qshot.get_app(self) # type: CreateActivityApp
		app.message_from_child('projectSelEcTed', {'project': project})

	def reject(self):
		pass

	def close(self):
		if self._dont_close:
			print('close')
			self.hide()
		else:
			super(CreateActivityDialog, self).close()

	def guiState(self):
		if not self.app._i_am_important_enough_to_do_this:
			return {}
		data = {
			'categoryList':  self.categoryList.guiState,
			'taskGroupDefaultList':  self.taskGroupDefaultList.guiState,
			'taskList':      self.taskList.guiState if _ACTIVITY_PAGE else None
		}
		return data

	def saveWindowSettings(self):
		_PREFSLOG.debug('[shutdown]: create_activity_panel.CreateActivityDialog.saveWindowSettings()')
		qsettings = super(CreateActivityDialog, self).saveWindowSettings()
		for k, v in self.guiState().items():
			qsettings.setValue(k, v)
		return qsettings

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
		if not self.app._i_am_important_enough_to_do_this:
			return
		categoryList, taskGroupDefaultList, taskList \
			= self.categoryList, self.taskGroupDefaultList, self.taskList
		selectedProjects = categoryList.guiState.get('selected')
		selectedActivities = self.taskGroupDefaultList.guiState.get('selected')
##		selectedTasks = self.taskList.guiState.get('selected')

		if selectedProjects:
			categoryList.listWidget.selectByValue(selectedProjects)
			actuallySelected = categoryList.listWidget.selectedData()
			if actuallySelected:
				self.app.message_from_child(
					const.ITEM_CLICKED, {
						_.args_refreshWhat: categoryList._what,
						'value': actuallySelected[0],
						'called_from': self.__class__.__name__ + '._restoreListSelections() #1'
					})

				if selectedActivities:
					taskGroupDefaultList.listWidget.selectByValue(selectedActivities)
					actuallySelected = taskGroupDefaultList.listWidget.selectedData()
					if actuallySelected:
						self.app.message_from_child(
							const.ITEM_CLICKED, {
								_.args_refreshWhat: taskGroupDefaultList._what,
								'value': actuallySelected,
								'called_from': self.__class__.__name__ + '._restoreListSelections() #2'
							})

##						if selectedTasks:
##							taskList.listWidget.selectByValue(selectedTasks)
##							actuallySelected = taskList.listWidget.selectedData()
##							if actuallySelected:
##								self.app.message_from_child(
##									const.ITEM_CLICKED,
##									{'what': taskList._what,
##									 'value': actuallySelected})

	def toggleDebugPanel(self):
		if self.debugPanel.isHidden():
			self.debugPanel.show()
			self.debugBaby.show()
			self.resize(self.width() + self.debugPanel.width(), self.height())
		else:
			self.resize(self.width() - self.debugPanel.width(), self.height())
			self.debugPanel.hide()
			self.debugBaby.hide()


class AddButton(qtw.PushButton):
	def __init__(self, parent, **kwargs):
		super(AddButton, self).__init__(parent, **kwargs)
		self.setObjectName('CreateActivityPanel/AddButton')
		app = qshot.get_app(self) # type: CreateActivityApp
		app._app_connect(self)

	def contextChanged(self, context):
		enable = all(
			[context.active_taskgroup_default and context.active_taskgroup_default]
		)
		self.setEnabled(enable)
		if enable:
			self.setStyleSheet(qtstyle.STYLESHEET.BUTTON_CSS['blue'])
		else:
			#self.setText('No Project Selected')
			self.setStyleSheet(qtstyle.STYLESHEET.BUTTON_CSS['disabled'])


class DebugText(QtGui.QTextEdit):
	def __init__(self, parent, app):
		super(DebugText, self).__init__(parent)
		self.setWordWrapMode(QtGui.QTextOption.NoWrap)
		app._connect_child(self)

	def contextChanged(self, context):
		text = [repr(context)]
		html = ['<h4>%s</h4>' % repr(context).replace('<', '&lt;').replace('>', '&gt;')]
		if context.active_category:
			text.append(u'CATEGORY:\n id: {id}, name: {category_label}, number: {category_number}'
						.format(**context.active_category))
			html.append(u'CATEGORY:<br>\n'
						' <b>id:</b> {id}, <b>name:</b> {category_label}, <b>number:</b> {category_number}'
						'\n\n'
						.format(**context.active_category))
		if isinstance(context.active_taskgroup_default, dict):
			text.append(u'ACTIVITY:\nid: {id}, label: {_qore_activity_name},'
						' ended_task: {ended}'
						.format(**context.active_taskgroup_default))
			html.append(u'<br>ACTIVITY:<br>\n'
						' <b>id:</b> {id}, <b>label:</b> {_qore_activity_name},'
						' <b>ended_task:</b> {ended}\n\n'
						.format(**context.active_taskgroup_default))
		if context.active_tasks:
			text.append(u'TASKS:\n')
			html.append(u'<br>TASKS:\n')
			for task in context.active_tasks:
				text.append(u'\nid: {tt_id}, code: {tt_code}, status: {tt_status}'
							.format(**task.__dict__))
				html.append(u'<b>id:</b> {tt_id}, <b>code:</b> {tt_code}, <b>status:</b> {tt_status}'
							.format(**task.__dict__))
		html.append('<pre>%s</pre>' % pprint.pformat(self.parent().guiState()))
		self.setHtml('\n<br>'.join(html))


class DebugPanel(qtw.Widget):
	def __init__(self, parent):
		super(DebugPanel, self).__init__(parent)
		from .create_activity_panel import get_app
		self.app = get_app(self) # type: CreateActivityApp
		self.app._connect_child(self)
		self.setMinimumWidth(300)

		callback = self.app.message_from_child
		with qtw.VBoxLayout():
			qtw.PushButton(self, 'Refresh Projects',
						   clicked = lambda *x: callback(const.REFRESH_PROJECTLIST, {}))
			qtw.PushButton(self, 'Select Activity',
						   clicked = lambda *x: callback(const.ADD_ACTIVITY, {}))


class ActivityForm(taskgroup_form.Form):
	def __init__(self, *args, **kwargs):
		super(ActivityForm, self).__init__(*args, **kwargs)
		app = qshot.get_app(self) # type: CreateActivityApp
		app._app_connect(self)
		self._currentActivity = None
		self._currentProject = None
		#app.subscribe(self, ['active_taskgroup_default', 'active_project'])

	def contextChanged(self, context):
		if not context.active_taskgroup_default or not context.active_project:
			self.clearForm()
			self.widget.setDisabled(True)
			return

		if (self._currentActivity==context.active_taskgroup_default
			and self._currentProject==context.active_project):
			return

		self._currentActivity = context.active_taskgroup_default
		self._currentProject = context.active_project

		self.widget.setEnabled(True)

		## Do this properly later. Quedrying api directly from gui is bad
		tgdef =  qshot.api.find_one(
			'TaskGroupDefault',
			[['id', 'is', context.active_taskgroup_default['id']]],
			map_entity = False
		)
		loadData = tgdef.copy()
		loadData['category'] = loadData.pop('category_label')
		loadData['label'] = loadData.pop('label')
		loadData.update({
			'tgdef.'+k: v for k, v in tgdef.items()
		})
		loadData['tgdef.id'] = loadData.pop('id')
		self.loadForm([loadData])


