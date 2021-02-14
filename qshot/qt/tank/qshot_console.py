import sys
import qshot
from qshot.qt import QtGui
import qshot.icons2 as qicons
from qshot import Path
from console import console

CSS = (Path(__file__).parent / 'console/style.qss').read()
CSS_MINIMUM = (Path(__file__).parent / 'console/style_minimum.css').read()

class ConsoleWindow(QtGui.QMainWindow):
	def __init__(self, parent, app=None, host='qshot'):
		super(ConsoleWindow, self).__init__(parent)
		if host=='standalone':
			self._console = console.PythonConsoleWidget(self)
			self.setWindowTitle('Python Script Editor')
		elif host=='rv':
			self._console = RvConsoleWidget(self)
			self.setWindowTitle('Rv Script Editor')
		else:
			self._console = QshotConsoleWidget(self, app)
			self.setWindowTitle('Qshot Script Editor')

		self._console.tabs.add_tab('Script 1')
		self.setCentralWidget(self._console)

		self.setWindowIcon(qicons.icons.command_prompt_16.QIcon)
		self.setStyleSheet(CSS)

	def closeEvent(self, event):
		self.hide()
		event.ignore()

class QshotConsoleWidget(console.PythonConsoleWidget):
	def __init__(self, parent, app=None):
		super(QshotConsoleWidget, self).__init__(parent)
		if app:
			self.app18 = qshot.connect_app2018(self)
		else:
			self.app18 = None

		add_sg_globals = lambda i: \
            self.tabs.widget(i).input_widget.add_globals(self._get_sg_globals(i))

		# lambda to add the welcome message to a tab at a given index
		add_welcome_msg = lambda i: \
            self.tabs.widget(i).output_widget.add_input(self._welcome_msg_text(),
		                                                prefix=None)

		# set globals as new tabs are created
		self.tabs.tab_added.connect(add_sg_globals)

		# when a new tab is added, add the welcome message
		self.tabs.tab_added.connect(add_welcome_msg)

	def _welcome_msg_text(self):
		globs, doc = self.app18.gui._shell_globals(get_doc=True)
		doc.extend([
		    'refreshGlobals() - Update globals in shell',
		    'console          - this console widget',
		    'consoleTab       - Current console tab'])

		return  ("""
Welcome to the Qshot Python Console!
Python %s

The following global variables are available:

%s

""") % (sys.version.strip(), '\n'.join(doc))


	def _get_sg_globals(self, tabIndex):
		"""
		Returns a dict of sg globals for the current app.
		"""
		globs = self.app18.gui._shell_globals(get_doc=False)
		globs['console'] = self
		globs['consoleTab'] = self.tabs.widget(tabIndex).output_widget
		return globs


class RvConsoleWidget(QshotConsoleWidget):

	def _welcome_msg_text(self):
		return  ("""
Welcome to the Rv Python ScriptEditor!
Python %s

The following global variables are available:


console       this console widget
consoleTab    current console tab
rvc           rv.commands
rve           rv.extra_commands
"""% sys.version).strip()

	def _get_sg_globals(self, tabIndex):
		"""
		Returns a dict of sg globals for the current app.
		"""
		import rv.commands, rv.extra_commands
		globs = {}
		globs['rvc'] = rv.commands
		globs['rve'] = rv.extra_commands
		globs['consoleTab'] = self.tabs.widget(tabIndex).output_widget
		return globs


def showInQshot(parent, app):
	con = ConsoleWindow(parent, app)
	con.resize(850, 600)
	qapp = QtGui.QApplication.instance()
	currentStyle = qapp.styleSheet()
	QtGui.QApplication.instance().setStyleSheet(currentStyle + CSS_MINIMUM)
	return con

def showInRv(parent=None):
	if parent is None:
		import rv.qtutils
		parent = rv.qtutils.sessionWindow()
	con = ConsoleWindow(parent, host='rv')
	con.resize(850, 600)
	return con

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = ConsoleWindow(None, host='standalone')
	widget._console.setStyleSheet(CSS)
	widget.show()
	palette = widget.palette()
	#palette.
	import qshot.qt.darkscheme as ds
	ds.applyScheme(widget)
	qapp.exec_()