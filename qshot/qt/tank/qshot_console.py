import sys
import qshot
from qshot.qt import QtGui
import qshot.icons2 as qicons
from qshot import Path
from console import console

CSS = (Path(__file__).parent / 'console/style.qss').read()
CSS_MINIMUM = (Path(__file__).parent / 'console/style_minimum.css').read()

class ConsoleWindow(QtGui.QMainWindow):
	def __init__(self, parent, app):
		super(ConsoleWindow, self).__init__(parent)
		self._console = QshotConsoleWidget(self, app)
		self._console.tabs.add_tab('Script 1')
		self.setCentralWidget(self._console)

		self.setWindowTitle('QScript Editor')
		self.setWindowIcon(qicons.icons.command_prompt_16.QIcon)

	def closeEvent(self, event):
		self.hide()
		event.ignore()

class QshotConsoleWidget(console.PythonConsoleWidget):
	def __init__(self, parent, app):
		super(QshotConsoleWidget, self).__init__(parent)
		self.app18 = qshot.connect_app2018(self)

		# add a welcome message to the output widget
		welcome_message = ("""
Welcome to the Qshot Python Console!
Python %s

The following global variables are available:

app/qs        The main app          {app}
gui           app.gui               {gui}
qshot         qshot package         {qshot}
page()        currently loaded page
data()        afffafa
subtabs()     {subtabs}
noteWidget()  noteWidget
controller()  controller
view()        view
viewManager() viewManager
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
		globs = self.app18.gui._shell_globals()
		globs['console'] = self
		globs['consoleTab'] = self.tabs.widget(tabIndex).output_widget
		return globs


def showInQshot(parent, app):
	con = ConsoleWindow(parent, app)
	con.resize(850, 600)
	qapp = QtGui.QApplication.instance()
	currentStyle = qapp.styleSheet()
	QtGui.QApplication.instance().setStyleSheet(currentStyle + CSS_MINIMUM)
	return con

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = ConsoleWindow(None)
	widget._console.setStyleSheet(CSS)
	widget.show()
	palette = widget.palette()
	#palette.
	import qshot.qt.darkscheme as ds
	ds.applyScheme(widget)
	qapp.exec_()