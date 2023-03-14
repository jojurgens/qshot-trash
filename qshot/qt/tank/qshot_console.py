from __future__ import absolute_import
import sys
import qshot
from qshot.qt import QtGui
import qshot.icons2 as qicons
from qshot import Path
from qshot.qt.tank import console

CSS = (Path(__file__).parent / 'console/style.qss').read()
CSS_MINIMUM = (Path(__file__).parent / 'console/style_minimum.css').read()

class ConsoleWindow(QtGui.QMainWindow):
	def __init__(self, parent, namespace=None, docs=None, host='qshot'):
		super(ConsoleWindow, self).__init__(parent)
		if host=='standalone':
			self._console = console.PythonConsoleWidget(self)
			self.setWindowTitle('Python Script Editor')
		elif host=='rv':
			self._console = RvConsoleWidget(self)
			self.setWindowTitle('Rv Script Editor')
		else:
			self._console = QshotConsoleWidget(self, namespace, docs)
			self.setWindowTitle('Qshot Script Editor')

		self._console.tabs.add_tab('Script 1')
		self.setCentralWidget(self._console)

		self.setWindowIcon(qicons.icons.command_prompt.QIcon)
		self.setStyleSheet(CSS)

	def closeEvent(self, event):
		self.hide()
		event.ignore()

class QshotConsoleWidget(console.PythonConsoleWidget):
	def __init__(self, parent, namespace=None, docs=None):
		super(QshotConsoleWidget, self).__init__(parent)
		namespace = namespace or {}
		docs = docs or []
		self._namespace = namespace.copy() or {}
		self._docs = docs or []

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
		docs = self._docs[:]
		docs.extend([
		    'console          - this console widget',
		    'consoleTab       - Current console tab'])

		return  ("""
Welcome to the Qshot Python Script Editor!
Python %s

The following global variables are available:

%s

""") % (sys.version.strip(), '\n'.join(docs))


	def _get_sg_globals(self, tabIndex):
		"""
		Returns a dict of sg globals for the current app.
		"""
		namespace = self._namespace.copy()
		namespace['console'] = self
		namespace['consoleTab'] = self.tabs.widget(tabIndex).output_widget
		return namespace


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


def showInQshot(parent, namespace=None, docs=None):
	con = ConsoleWindow(parent, namespace, docs)
	con.resize(850, 600)
	qapp = QtGui.QApplication.instance()
	if hasattr(qapp, 'styleSheet'):
		currentStyle = qapp.styleSheet()
	else:
		currentStyle = ''
	QtGui.QApplication.instance().setStyleSheet(currentStyle + CSS_MINIMUM)
	return con

def showInRv(parent=None):
	if parent is None:
		import rv.qtutils
		parent = rv.qtutils.sessionWindow()
	con = ConsoleWindow(parent, host='rv')
	con.resize(850, 600)
	return con

def console(parent=None):
	if parent is None and not qshot.EXECUTABLE.startswith('python'):
		from qshot.qt import getMainWindow
		parent = getMainWindow()
	from qshot.qt.tank import qshot_console as cns
	dialog = cns.ConsoleWindow(parent)
	dialog.show()
	return dialog


'''
def showInHoudini(parent=None):
	"""
	import sys
	sys.path.append(r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev')
	from qshot.qt.tank.qshot_console import console; console()
	"""
##	if parent is None:
##		#from hutil.Qt import QtCore
##		#parent = hutil.qt.mainWindow()
##		#from hutil.Qt import QtCore
##		#dialog = MyDialog()
##		#dialog.setParent(hou.qt.mainWindow(), QtCore.Qt.Window)
##		#dialog.show()
##		import hou
##		parent = hou.qt.mainWindow()


import hou
window = hou.qt.mainWindow()
from qshot.qt.tank import qshot_console as console
console = ConsoleWindow(window)
console.show()



	console = ConsoleWindow(parent)
	if parent is None:
		import hou
		from hutil.Qt import QtCore
		console.setParent(hou.qt.mainWindow(), QtCore.Qt.Window)
	console.resize(850, 600)
	console.show()
	return con
'''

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