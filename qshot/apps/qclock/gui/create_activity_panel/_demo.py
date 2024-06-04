# pyright: reportGeneralTypeIssues=false

from  __future__ import absolute_import, division
import os, sys
if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__))) # py3 go to hell
	from create_activity_panel import _demo
	sys.path.pop(0)
	#print('\m'.join(sys.path))

from qshot.qsix import reload
from create_activity_panel import create_activity_panel as activity_panel, gui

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

		activity_app = activity_panel.CreateActivityApp(parent_app=DemoApp())
		dialog = gui.CreateActivityDialog(parent, activity_app)
		dialog.app = activity_app
		activity_app.window = dialog
		activity_app.gui = dialog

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
	from create_activity_panel import _demo
	_demo.run()