from  __future__ import absolute_import
import pprint

import qshot
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
import qshot.qt.qtwidgets2 as qtw
from . import listwidgets
if 'dev' in __file__:
	reload(listwidgets) # yeah, I know


class ActivityDialog(QtGui.QDialog):
	somethingHappened = QtCore.Signal(str, dict)

	def __init__(self, parent, app, dont_close=False, build=True):
		super(ActivityDialog, self).__init__(parent)
		self.setAttribute(Qt.WA_DeleteOnClose)
		self._dont_close = dont_close

		self.app = app
		self.app.connect(self)
		if build:
			self.build()

	def build(self):
		self.buildWidgets()
		self.buildLayout()

	def buildWidgets(self):
		self.projectList = listwidgets.ProjectList(self, 'projects', 'name')
		self.projectList.setMaximumWidth(175)
		self.projectList.build()

		self.activityList = listwidgets.ActivityList(self, 'activities', 'label')
		self.activityList.setMaximumWidth(200)
		self.activityList.build()

		self.taskList = listwidgets.TaskList(self, 'tasks', 'code')
		self.taskList.setMaximumWidth(200)
		self.taskList.build()

		self.commandPanel = CommandPanel(self)
		self.debugBaby = DebugText(self, self.app)

	def buildLayout(self):
		self.mainLayout = QtGui.QHBoxLayout()
		self.setLayout(self.mainLayout)
		self.mainLayout.addWidget(self.projectList)
		self.mainLayout.addWidget(self.activityList)
		self.mainLayout.addWidget(self.taskList)
		layout2 = QtGui.QVBoxLayout()
		self.mainLayout.addLayout(layout2)
		layout2.addWidget(self.debugBaby)
		layout2.addWidget(self.commandPanel)

	def close(self):
		if self._dont_close:
			self.hide()
		else:
			super(ActivityDialog, self).close()


	def reject(self):
		self.close()

##	def closeEvent(self, event):
##		if self._dont_close:
##			self.hide()
##			event.ignore()
##		else:
##			super(ActivityDialog, self).closeEvent(event)


class DebugText(QtGui.QTextEdit):
	def __init__(self, parent, app):
		super(DebugText, self).__init__(parent)
		self.setWordWrapMode(QtGui.QTextOption.NoWrap)
		app.connect(self)

	def contextChanged(self, context):
		text = ['<h4>%s</h4>' % repr(context).replace('<', '&lt;').replace('>', '&gt;')]
		if context.active_project:
			text.append(u'PROJECT:<br>'
						' <b>id:</b> {id}, <b>name:</b> {name}, <b>state:</b> {state}'
						'<br><br>'
						.format(**context.active_project))
		if context.active_activity:
			text.append(u'ACTIVITY:<br>'
						' <b>id:</b> {id}, <b>label:</b> {label}, <b>ended_task:</b> {ended_task}'
						'<br><br>'
						.format(**context.active_activity))
		if context.active_task:
			text.append(u'TASK:<br>'
						' <b>id:</b> {id}, <b>code:</b> {code}, <b>status:</b> {status}'
						'<br><br>'
						.format(**context.active_task))
		self.setHtml('\n'.join(text))


class CommandPanel(qtw.Widget):
	def __init__(self, parent):
		super(CommandPanel, self).__init__(parent)
		from .app import get_app
		self.app = get_app(self)
		self.app.connect(self)

		callback = self.app.message_from_child
		with qtw.VBoxLayout():
			qtw.PushButton(self, 'Refresh Projects',
						   clicked = lambda *x: callback('refresh_projectlist', {}))
			qtw.PushButton(self, 'Select Activity',
						   clicked = lambda *x: callback('add_activity', {}))