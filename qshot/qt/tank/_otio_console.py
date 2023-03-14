from __future__ import absolute_import
import sys
import qshot
from qshot.qt import QtGui
import qshot.icons2 as qicons
from qshot import Path
from .console import console

CSS = (Path(__file__).parent / 'console/style.qss').read()
CSS_MINIMUM = (Path(__file__).parent / 'console/style_minimum.css').read()

class ConsoleWindow(QtGui.QMainWindow):
	def __init__(self, parent, console_class=None, **kwargs):
		super(ConsoleWindow, self).__init__(parent)
		self._console = console_class(self, **kwargs)

		self._console.tabs.add_tab('Script 1')
		self.setCentralWidget(self._console)

		self.setWindowTitle('QScript Editor')
		self.setWindowIcon(qicons.icons.command_prompt_16.QIcon)

	def closeEvent(self, event):
		self.hide()
		event.ignore()

class OtioConsole(console.PythonConsoleWidget):
	"""Embed a console in a Pixar OpenTimeLine gui"""
	def __init__(self, parent, timeline=None):
		super(OtioConsole, self).__init__(parent)
		if timeline:
			self.timeline = timeline

		# add a welcome message to the output widget
		welcome_message = ("""
Welcome to the OTIO Python Console!
Python %s

The following global variables are available:


console       this console widget
consoleTab    current console tab
"""% sys.version).strip()

		add_sg_globals = lambda i: \
            self.tabs.widget(i).input_widget.add_globals(self._get_sg_globals(i))

		# lambda to add the welcome message to a tab at a given index
		add_welcome_msg = lambda i: \
            self.tabs.widget(i).output_widget.add_input(welcome_message, prefix=None)

		# set globals as new tabs are created
		self.tabs.tab_added.connect(add_sg_globals)

		# when a new tab is added, add the welcome message
		self.tabs.tab_added.connect(add_welcome_msg)

	def _get_sg_globals(self, tabIndex):
		"""
		Returns a dict of sg globals for the current app.
		"""
		globs = {}
		globs['console'] = self
		globs['consoleTab'] = self.tabs.widget(tabIndex).output_widget
		return globs


def embed(parent, layout, timeline):
	widget = ConsoleWindow(parent, OtioConsole, timeline=timeline)
	widget._console.setStyleSheet(CSS)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = ConsoleWindow(None, OtioConsole)
	widget._console.setStyleSheet(CSS)
	widget.show()
	palette = widget.palette()
	#palette.
	import qshot.qt.darkscheme as ds
	ds.applyScheme(widget)
	qapp.exec_()