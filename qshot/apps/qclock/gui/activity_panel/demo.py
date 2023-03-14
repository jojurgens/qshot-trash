from  __future__ import absolute_import

from __future__ import division
import os, sys
import qshot
from qshot.qsix import reload

if __name__=='__main__':
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__))) # py3 go to hell
	from activity_panel import demo
from activity_panel import activity_panel, gui


def run():
	from qshot.qt import QtGui
	from qshot.lib.qdebug import widgets as debugwidgets
	qapp = QtGui.QApplication.instance()
	if not qapp:
		qapp = QtGui.QApplication([])
		from qshot.qt.style import applyStyle
		applyStyle()

	def makeDialog(parent):
		reload(activity_panel)
		reload(gui) # this is for testing ,okay?

		activity_app = activity_panel.ActivityApp()
		dialog = gui.ActivityDialog(parent, activity_app)
		if gui.SHOW_DEBUGPANEL:
			dialog.resize(900, 500)
		else:
			dialog.resize(650, 500)

		resolution = QtGui.QDesktopWidget().screenGeometry()
		x = (resolution.width() // 2) - (dialog.frameSize().width() // 2)
		y = (resolution.height() // 2) - (dialog.frameSize().height() // 2)
		dialog.move(x, y)

		dialog.show()
		activity_panel.window = dialog
		activity_app.set_context()

	widget = QtGui.QWidget()
	lay = QtGui.QHBoxLayout(widget)
	butt = QtGui.QPushButton('New Dialog')
	lay.addWidget(butt)
	debugBar = debugwidgets.build_debugbar(widget)
	lay.addWidget(debugBar)
	debugwidgets.make_debug_hotkeys(widget)
	butt.clicked.connect(lambda *x: makeDialog(widget))

	makeDialog(widget)
	widget.move(100, 100)
	widget.show()
	qapp.exec_()



if __name__=='__main__':
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__))) # py3 go to hell
	from activity_panel import demo
	demo.run()