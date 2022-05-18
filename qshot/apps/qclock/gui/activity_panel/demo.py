import time

import qshot
from qshot import loggers
LOG = loggers.getLogger(__name__)

def demo():
	from qshot.qt import QtGui
	from qshot.lib.qdebug import widgets as debugwidgets
	qapp = QtGui.QApplication.instance()
	if not qapp:
		qapp = QtGui.QApplication([])
		from qshot.qt.style import applyStyle
		applyStyle()

	def makeDialog(parent):
		import app, gui # py3 absolute imports can go to hell
		reload(app)
		reload(gui)
		app = app.ActivityApp()
		dialog = gui.ActivityDialog(parent, app)
		dialog.resize(900, 500)
		dialog.show()
		app.set_context()

	widget = QtGui.QWidget()
	lay = QtGui.QHBoxLayout(widget)
	butt = QtGui.QPushButton('New Dialog')
	lay.addWidget(butt)
	debugBar = debugwidgets.build_debugbar(widget)
	lay.addWidget(debugBar)
	debugwidgets.make_debug_hotkeys(widget)
	butt.clicked.connect(lambda *x: makeDialog(widget))

	makeDialog(widget)
	widget.show()
	qapp.exec_()



if __name__=='__main__':
	demo()