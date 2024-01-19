# pyright: reportGeneralTypeIssues=false

from  __future__ import absolute_import, division
import os, sys
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	import _qshot_bootstrap # type: ignore
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__))) # py3 go to hell
	from activity_panel import _demo
	sys.path.pop(0)
	#print('\m'.join(sys.path))

from qshot.qsix import reload
from activity_panel import activity_panel, gui

class DemoApp(object):
	class context(object):
		week = 10
		user = 'bobby'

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
		reload(gui) # this is for testing, okay?

		activity_app = activity_panel.ActivityApp(parent_app=DemoApp())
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
	from activity_panel import _demo
	_demo.run()