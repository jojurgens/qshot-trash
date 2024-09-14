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
from qshot.qt import QtGui, QtCore, Qt, QT_VERSION, _PYQT4
from qshot.qt import all  as qt

from qshot import Path
import qshot.apps.myspace.gui.myspace_ui as ui
from qshot.sql.model import Project
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.project.form.project_form as form
from qshot.filesys.stuff import open_projectdir
from qshot.gui.pages import get_page_module
from qshot.core import app_2022
from . import statistiscs

if qshot.TYPE_CHECKING:
	import qshot.core.preferences
	import qshot.gui.main_config

class Context:
	def __init__(self):
		self.currentUser = qshot.LoggedInUser.user


class MySpaceApp(app_2022.CoreApp):
	_name = 'MySpaceApp'
	_version = 1
	_minor_version = 0

	def __init__(self, *args, **kwargs):
		super(MySpaceApp, self).__init__(*args, **kwargs)
		self._parent_app  = self._parent_app # type: app_2022.CoreApp
		self.window = self._parent_app.window

		# Stupid Qshot compatibility
		self.preferences2018 = self._parent_app.preferences2018 # type: qshot.core.preferences # type:
		self.global_config = self._parent_app.global_config # type: qshot.gui.main_config.GuiConfig

		self.context = Context()
		self.project = None

	def message_from_child(self, message, *args, **kwargs):
		if message == 'userSelected':
			self.context.currentUser = args[0]


class Page(entity_page.EntityPage):
	page_type = 'MySpace'

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

		self.parent_app = self.app
		self.app = MySpaceApp(parent_app=self.parent_app, running_gui=True)

		self._filebrowser_startdir = ''
		if Path('S:/').exists():
			self._filebrowser_startdir = 'S:/'
		self.sidebar = None
		self.context = Context()
		self.buildPage()

	def buildPage(self):
		#super(Page, self).buildPage()
		if hasattr(self, 'gui'):
			return
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self.widget)
		self.gui.userBUtton.setup(hohey=True)

		def userSelected(user):
			self._mainWindow.gui.onUserSelected(user, setUser=True)
			self.app.message_from_child('userSelected', user)
			adjustUserButton()

		def adjustUserButton():
			import qshot, qshot.gui.widgets.loginWidget
			button = self.gui.userBUtton
			username = qshot.LoggedInUser.shortname.capitalize()
			button.setText(username)

			font = button.font()
			fontMetrics = QtGui.QFontMetrics(font)
			textWidth = fontMetrics.width(username)
			button.setMinimumWidth(50+textWidth)
			qshot.gui.widgets.loginWidget._setUserToolTip(button)

		self.gui.userBUtton.userSelectedSignal.connect(userSelected)
		adjustUserButton()

		self.widget.daddy = self

		from . import boobs
		self.taskPane = boobs.TaskPanel(self.widget, self, self.app)
		self.gui.taskBoxLayout.addWidget(self.taskPane)

		self.notePane = boobs.NotePanel(self.widget, self, self.app)
		self.gui.noteBoxLayout.addWidget(self.notePane)

		if sys.version_info.major==3:
			self.taskPie = statistiscs.TaskPie(
				self.widget, [
					("Tasks Ready", 12),
					("Tasks In Progress", 5),
					("Tasks To Approval", 3),
				])
			self.gui.taskStatsLayout.addWidget(self.taskPie)

			self.notePie = statistiscs.TaskPie(
				self.widget, [
					("Unread Notes", 5),
					("Open Notes", 15),
					("Urgent/ASAP/Prio", 3),
				])
			self.gui.taskStatsLayout.addWidget(self.notePie)

			self.ballPie = statistiscs.TaskPie(
				self.widget, [
					("Hairy Balls", 5),
					("Shaved Balls", 8),
					("Bally Balls", 4),
				])
			self.gui.taskStatsLayout.addWidget(self.ballPie)
		else:
			self.gui.headerWidget.hide()

		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, qt.QPushButton) and name.startswith('tab_'):
				widget.setAutoFillBackground(True)

	def saveSettings(self):
		pass


from qshot.entities.task.page import task_page
from qshot.entities.note.page import note_page

##class TaskBoxPage(task_page.Page):
##
##	_config_overrides = {
##	    'gridConfig2017': {
##	        'initialView': 'cardView',
##	        'defaultGrouping': 'step', # qclock
##	        'thumbnailRatio': 1.77777777
##	    }
##	}
##
##	def __init__(self, parent, what, )
class NoteBoxPage(note_page.Page):
	pass

