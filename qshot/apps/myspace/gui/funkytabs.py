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


class Underline(QtWidgets.QWidget):
	def __init__(self, parent=None):
		super(Underline, self).__init__(parent)
		self.setFixedHeight(2)  # Set the height of the underline
		self._color = QtGui.QColor("#0000FF")  # Blue color for the underline
		self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
		self.hide()  # Hide until ready to show

	def paintEvent(self, event):
		painter = QtGui.QPainter(self)
		painter.fillRect(self.rect(), self._color)

class MMenuTabWidget(QtWidgets.QWidget):
	"""MMenuTabWidget provides a custom tab navigation with an animated underline indicating the selected tab."""

	def __init__(self, orientation=QtCore.Qt.Horizontal, parent=None):
		# type: (QtCore.Qt.Orientation, QtWidgets.QWidget) -> None
		super(MMenuTabWidget, self).__init__(parent=parent)

		# Initialize the button group which will manage the tabs
		self.tool_button_group = MBlockButtonGroup(tab=self, orientation=orientation)

		# Set up layout based on the orientation of the tabs (Horizontal or Vertical)
		if orientation == QtCore.Qt.Horizontal:
			self._bar_layout = QtWidgets.QHBoxLayout()
			self._bar_layout.setContentsMargins(10, 0, 10, 0)  # Margins for horizontal layout
		else:
			self._bar_layout = QtWidgets.QVBoxLayout()
			self._bar_layout.setContentsMargins(0, 0, 0, 0)  # Margins for vertical layout

		# Add the button group to the layout and stretch the remaining space
		self._bar_layout.addWidget(self.tool_button_group)
		self._bar_layout.addStretch()

		# Create a parent widget (bar_widget) for the buttons and underline
		self.bar_widget = QtWidgets.QWidget()
		self.bar_widget.setObjectName("bar_widget")
		self.bar_widget.setLayout(self._bar_layout)
		self.bar_widget.setAttribute(QtCore.Qt.WA_StyledBackground)

		# Create the underline widget but hide it initially until a button is selected
		self.underline = Underline(self.bar_widget)
		self.underline.hide()

		# Main layout for the entire widget
		main_lay = QtWidgets.QVBoxLayout()
		main_lay.setContentsMargins(0, 0, 0, 0)
		main_lay.setSpacing(0)
		main_lay.addWidget(self.bar_widget)

		# Add a divider if the orientation is horizontal
		if orientation == QtCore.Qt.Horizontal:
			main_lay.addWidget(MDivider())

		# Add some spacing between the divider and other elements
		main_lay.addSpacing(5)
		self.setLayout(main_lay)

		self._dayu_size = dayu_theme.large  # Set default size for the tab buttons

		# Connect the signal emitted when a button is clicked to the underline movement handler
		self.tool_button_group.sig_checked_changed.connect(self._moveUnderline)

		# Initialize the underline position after the event loop starts
		QtCore.QTimer.singleShot(0, self._initializeUnderline)

	def _initializeUnderline(self):
		# type: () -> None
		"""Initializes the position of the underline based on the initially selected button."""
		# Check if there is already a selected button
		checked_button = self.tool_button_group._button_group.checkedButton()
		if not checked_button:
			# If no button is selected, default to the first button
			buttons = self.tool_button_group._button_group.buttons()
			if buttons:
				checked_button = buttons[0]
				checked_button.setChecked(True)

		# Move the underline to the position of the checked button without animation
		if checked_button:
			index = self.tool_button_group._button_group.id(checked_button)
			self._moveUnderline(index, animate=False)  # Set animate to False here
			self.underline.show()

	def _moveUnderline(self, index, animate=True):
		# type: (int) -> None
		"""Moves and animates the underline to the selected tab."""
		button = self.tool_button_group._button_group.button(index)
		if not button:
			return  # Do nothing if the button doesn't exist

		# Get the button's position relative to the underline's parent (bar_widget)
		button_pos = button.mapTo(self.underline.parent(), QtCore.QPoint(0, 0))
		button_width = button.width()
		underline_width = button_width
		underline_x = button_pos.x()
		# Position the underline just below the button
		underline_y = button_pos.y() + button.height() - self.underline.height()

		if animate:
			# Start animation from current position to the new position
			start_geometry = self.underline.geometry()
			end_geometry = QtCore.QRect(underline_x, underline_y, underline_width, self.underline.height())

			# Animate the underline to smoothly transition to the selected tab
			self.animation = QtCore.QPropertyAnimation(self.underline, b"geometry")
			self.animation.setDuration(200)  # Animation duration in milliseconds
			self.animation.setStartValue(start_geometry)
			self.animation.setEndValue(end_geometry)
			self.animation.setEasingCurve(QtCore.QEasingCurve.InOutQuad)  # Smooth animation effect
			self.animation.start()
		else:
			# Move the underline immediately without animation
			self.underline.setGeometry(underline_x, underline_y, underline_width, self.underline.height())

	def showEvent(self, event):
		self._moveUnderline(0)
		super(MMenuTabWidget, self).showEvent(event)

	def tool_bar_append_widget(self, widget):
		# type: (QtWidgets.QWidget) -> None
		"""Adds the given widget to the rightmost part of the toolbar layout."""
		self._bar_layout.addWidget(widget)

	def tool_bar_insert_widget(self, widget):
		# type: (QtWidgets.QWidget) -> None
		"""Inserts the given widget at the leftmost part of the toolbar layout."""
		self._bar_layout.insertWidget(0, widget)

	def add_menu(self, data_dict, index=None):
		# type: (dict, int) -> None
		"""Adds a new tab to the menu using the given data dict."""
		self.tool_button_group.add_button(data_dict, index)

	def get_dayu_size(self):
		# type: () -> int
		"""
		Returns the current size of the menu tabs.
		:return: integer representing the size of the menu tabs
		"""
		return self._dayu_size

	def set_dayu_size(self, value):
		# type: (int) -> None
		"""
		Sets the size of the menu tabs and applies it to the tab buttons.
		:param value: The desired size for the menu tabs
		"""
		self._dayu_size = value
		self.tool_button_group.update_size(self._dayu_size)
		self.style().polish(self)  # Force the widget to reapply its style

	# Property to get/set the size of the tabs
	dayu_size = QtCore.Property(int, get_dayu_size, set_dayu_size)



class TaskListWidget(QtWidgets.QWidget):
	def __init__(self, parent=None):
		super(TaskListWidget, self).__init__(parent)
		layout = QtWidgets.QVBoxLayout()
		label = QtWidgets.QLabel("Task List")
		layout.addWidget(label)
		self.setLayout(layout)


class TaskBoardWidget(QtWidgets.QWidget):
	def __init__(self, parent=None):
		super(TaskBoardWidget, self).__init__(parent)
		layout = QtWidgets.QVBoxLayout()
		label = QtWidgets.QLabel("Task Board")
		layout.addWidget(label)
		self.setLayout(layout)


class ScheduleWidget(QtWidgets.QWidget):
	def __init__(self, parent=None):
		super(ScheduleWidget, self).__init__(parent)
		layout = QtWidgets.QVBoxLayout()
		label = QtWidgets.QLabel("Schedule")
		layout.addWidget(label)
		self.setLayout(layout)


class SubscribedWidget(QtWidgets.QWidget):
	def __init__(self, parent=None):
		super(SubscribedWidget, self).__init__(parent)
		layout = QtWidgets.QVBoxLayout()
		label = QtWidgets.QLabel("Subscribed")
		layout.addWidget(label)
		self.setLayout(layout)


class TaskPanel(QtWidgets.QWidget):

	def __init__(self, parent=None):
		super(TaskPanel, self).__init__(parent)
		self.build()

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
		self.tool_bar = MMenuTabWidget()
		self.tool_bar.tool_bar_insert_widget(MLabel("Tasks:").h4().secondary().strong())

		# Create stack widget
		self.stack_widget = QtWidgets.QStackedWidget()

##	def build2(self, parentPage):


##		import qshot.apps.myspace.gui.pages as pages
		# Placeholder widgets for each tab
		self.taskList = TaskListWidget()
		self.taskBoard = TaskBoardWidget()
		self.schedule = ScheduleWidget()
		self.subscribed = SubscribedWidget()
		self.tab_widgets = [self.taskList, self.taskBoard, self.schedule, self.subscribed]

		for index, data_dict in enumerate(self.itemList()):
			self.tool_bar.add_menu(data_dict, index)
			self.stack_widget.addWidget(self.tab_widgets[index])

		main_lay = QtWidgets.QVBoxLayout()
		main_lay.setContentsMargins(0, 0, 0, 0)
		main_lay.addWidget(self.tool_bar)
		main_lay.addWidget(self.stack_widget)
		self.setLayout(main_lay)
		self.tool_bar.tool_button_group.set_dayu_checked(0)

		dayu_theme.apply(self)
		self.set_active_tab(0)

	def on_tab_change(self, index):
		self.stack_widget.setCurrentIndex(index)

	def get_active_tab(self):
		return self.stack_widget.currentIndex()

	def set_active_tab(self, index):
		self.stack_widget.setCurrentIndex(index)
		self.tool_bar.tool_button_group.set_dayu_checked(index)
		self.tool_bar._moveUnderline(index)


class NotePanel(TaskPanel):

	def itemList(self):
		return [
			{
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


if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	from dayu_widgets import dayu_theme
	from dayu_widgets.qt import application

	test = TaskPanel()
	dayu_theme.apply(test)
	test.show()
	print('Loaded in {0:.2f} seconds'.format(time.time()-tm))
	qapp.exec_()
