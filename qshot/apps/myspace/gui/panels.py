import os, sys, time

import functools

from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.qtawesome import icon

tm = time.time()
sys.path.append(r'C:\qvisten_pipeline\qshot\vendor')
sys.path.append(r'S:\pipeline\qscripts\vendor\python')

os.environ['QT_PREFERRED_BINDING'] = 'PySide2'

import dayu_widgets # type: ignore
os.environ.pop('QT_PREFERRED_BINDING')

examples_syspath = os.path.dirname(dayu_widgets.__file__)
if examples_syspath not in sys.path:
	sys.path.insert(0, examples_syspath)
from examples import demo # type: ignore
sys.path.pop(0)
from dayu_widgets import dayu_theme # type: ignore


from dayu_widgets import dayu_theme
##from dayu_widgets.badge import MBadge
from dayu_widgets.label import MLabel
from dayu_widgets.menu_tab_widget import MBlockButtonGroup
from dayu_widgets import dayu_theme
from dayu_widgets.button_group import MButtonGroupBase
from dayu_widgets.divider import MDivider
from dayu_widgets.tool_button import MToolButton

from PySide2 import QtWidgets

import qshot.apps.myspace.gui.funkytabs as funkytabs

class PlaceHolderWidget(QtWidgets.QWidget):
	def __init__(self, parent, name):
		super(PlaceHolderWidget, self).__init__(parent)
		layout = QtWidgets.QVBoxLayout()
		label = QtWidgets.QLabel(name)
		layout.addWidget(label)
		self.setLayout(layout)


import qshot.apps.myspace.gui.pages as pages
class TaskPanel(QtWidgets.QWidget):
	_labelText = "Tasks:"

	def __init__(
		    self,
		    parent,
		    page,
		    app
		):
		super(TaskPanel, self).__init__(parent)
		self.page = page
		self.app = app
		self.build()
####		self.app._app_connect(self)
##		self.app.subscribe(self, 'user')
##		self.build()
##
##	def contextChanged(self, context):
##		context
##
##	def propsChanged(self, props):
##		props

	def itemList(self):
		return [{
			"text": "Task List",
			"icon": icon('fa.list'),
			"clicked": functools.partial(self.on_tab_change, 0),
		},
		{
			"text": "Task Board",
			"icon": icon('fa.columns'),
			"clicked": functools.partial(self.on_tab_change, 1),
		},
		{
			"text": "Schedule",
			"icon": icon('ei.align-left'),
			"clicked": functools.partial(self.on_tab_change,2),
		},
		{
			"text": "Subscribed",
			"icon": icon('ei.eye-open'),
			"clicked": functools.partial(self.on_tab_change, 3),
		}
	]

	def build(self):

		# Create menu tab widget
		self.tool_bar = funkytabs.MMenuTabWidget()
		self.tool_bar.tool_bar_insert_widget(MLabel(self._labelText).h4().secondary().strong())

		# Create stack widget
		self.stack_widget = QtWidgets.QStackedWidget()

		self._addPanels()

		for index, data_dict in enumerate(self.itemList()):
			self.tool_bar.add_menu(data_dict, index)
			self.stack_widget.addWidget(self.tab_widgets[index])

		self.mainLayout = QtWidgets.QVBoxLayout()
		self.mainLayout.setContentsMargins(0, 0, 0, 0)
		self.mainLayout.addWidget(self.tool_bar)
		self.mainLayout.addWidget(self.stack_widget)
		self.setLayout(self.mainLayout)
		self.tool_bar.tool_button_group.set_dayu_checked(0)

		dayu_theme.apply(self)

		self.set_active_tab(0)
		self.tab_widgets[0].build()
		self.tab_widgets[0].load()

	def _addPanels(self):
		self.taskList = pages.TaskList(self, self.page, self.app)
		self.taskBoard = pages.TaskBoard(self, self.page, self.app)
		self.schedule = pages.ImageWindow(self)
		self.subscribed = PlaceHolderWidget(self, "Subscribed")
		self.tab_widgets = [self.taskList, self.taskBoard, self.schedule, self.subscribed]

	def on_tab_change(self, index):
		self.stack_widget.setCurrentIndex(index)

	def get_active_tab(self):
		return self.stack_widget.currentIndex()

	def set_active_tab(self, index):
		self.stack_widget.setCurrentIndex(index)
		self.tool_bar.tool_button_group.set_dayu_checked(index)
		self.tool_bar._moveUnderline(index)


class NotePanel(TaskPanel):
	_labelText = "Notes:"

	def itemList(self):
		return [{
				"text": "My Notes",
				"icon": icon('ei.inbox'),
				"clicked": functools.partial(self.on_tab_change, 0),
			},
			{
				"text": "Sent Notes",
				"icon": icon('fa.send'),
				"clicked": functools.partial(self.on_tab_change, 1),
			},
			{
				"text": "Watching",
				"icon": icon('ei.eye-open'),
				"clicked": functools.partial(self.on_tab_change, 2),
			}
		]

	def _addPanels(self):
		self.userNotes = pages.NoteTab(self, self.page, self.app)
		self.sentNotes = pages.NoteTab(self, self.page, self.app)
		self.subscribed = PlaceHolderWidget(self, "Sent Notes")

		self.tab_widgets = [self.userNotes, self.sentNotes, self.subscribed]


if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	from dayu_widgets import dayu_theme
	from dayu_widgets.qt import application

	test = TaskPanel()
	dayu_theme.apply(test)
	test.show()
	print('Loaded in {0:.2f} seconds'.format(time.time()-tm))
	qapp.exec_()
