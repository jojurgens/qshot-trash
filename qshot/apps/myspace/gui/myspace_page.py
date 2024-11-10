# -*- coding: utf-8-*-

import sys

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.myspace(
	    conditions = {},
	    has_sidebar=False,
	    has_movie=False,
	    auto_load=False,
	    has_subtabs=False
	)
	sys.exit(0)

import qshot
from qshot.qt import all  as qt

from qshot import Path
import qshot.apps.myspace.gui.myspace_ui as ui
import qshot.gui.pages.entity_page as entity_page
from qshot.core import app_2022
from . import statistiscs

if qshot.TYPE_CHECKING:
	import qshot.core.preferences
	import qshot.gui.main_config
	import qshot.application

class Context:
	def __init__(self):
		self.user = qshot.LoggedInUser.user

	def __getitem__(self, item):
		return self.__dict__[item]

	def __setitem__(self, item, value):
		self.__dict__[item] = value

	def set_user(self, user):
		self.user = user




class MySpaceApp(app_2022.CoreApp):
	_name = 'MySpaceApp'
	_version = 1
	_minor_version = 0

	def __init__(self, *args, **kwargs):
		super(MySpaceApp, self).__init__(*args, **kwargs)
		self._parent_app  = self._parent_app # type: qshot.application.QshotApp
		self.window = self._parent_app.window

		# Stupid Qshot compatibility
		self.preferences2018 = self._parent_app.preferences2018 # type: qshot.core.preferences
		self.global_config = self._parent_app.global_config # type: qshot.gui.main_config.GuiConfig

		self.context = Context()
		self.project = None

	def message_from_child(self, message, *args, **kwargs):
		if message == 'userSelected':
			self.context.set_user(args[0])
		self.push_context()


class Page(entity_page.EntityPage):
	page_type = 'MySpace'

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

		self.parent_app = self.app # type: qshot.application.QshotApp

		self.app = MySpaceApp(parent_app=self.parent_app, running_gui=True)
		self.app._app_connect(self)

		self._filebrowser_startdir = ''
		if Path('S:/').exists():
			self._filebrowser_startdir = 'S:/'
		self.sidebar = None
		self.context = Context()
		self.buildPage()

	def contextChanged(self, context):
		context

	def propsChanged(self, props):
		props

	def buildPage(self):
		if hasattr(self, 'gui'):
			return
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self.widget)
		self.gui.userBUtton.setup(hohey=True)

		self.gui.userBUtton.userSelectedSignal.connect(
			lambda usr: self.app.message_from_child('userSelected', usr)
		)
		self.widget.daddy = self

		from . import panels
		self.taskPane = panels.TaskPanel(self.widget, self, self.app)
		self.gui.taskBoxLayout.addWidget(self.taskPane)

		self.notePane = panels.NotePanel(self.widget, self, self.app)
		self.gui.noteBoxLayout.addWidget(self.notePane)

		if sys.version_info.major==3:
			self.taskPie = statistiscs.TaskPie(
				self.widget, [
					(" Tasks Ready", 12),
					(" Tasks In Progress", 5),
					(" Tasks To Approval", 3),
				])
			self.gui.taskStatsLayout.addWidget(self.taskPie)

			self.notePie = statistiscs.TaskPie(
				self.widget, [
					(" Unread Notes", 5),
					(" Open Notes", 15),
					(" Urgent/ASAP/Prio", 3),
				])
			self.gui.taskStatsLayout.addWidget(self.notePie)

			self.ballPie = statistiscs.TaskPie(
				self.widget, [
					(" Big Number", 25),
					(" Medium Number", 14),
					(" Small Number", 4),
				])
			self.gui.taskStatsLayout.addWidget(self.ballPie)
		else:
			self.gui.headerWidget.hide()

		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, qt.QPushButton) and name.startswith('tab_'):
				widget.setAutoFillBackground(True)

	def saveSettings(self):
		pass
