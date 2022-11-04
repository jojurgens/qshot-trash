from __future__ import print_function
import time
tm = time.time()

import sys
from qshot.qt import QtCore, QtGui, Qt

from cement.core.foundation import CementApp
from cement.core.controller import CementBaseController, expose
from cement.core import handler
from cement.utils.misc import init_defaults

# define our default configuration options
defaults = init_defaults('MainApp')
defaults['MainApp']['debug'] = True
defaults['MainApp']['some_param'] = 'some value'

class MainController(CementBaseController):
	class Meta:
		label = 'base'
		description = "My Application does amazing things!"
		arguments = [
			( ['-f', '--foo'],
			  dict(action='store', help='the notorious foo option') ),
			( ['-C'],
			  dict(action='store_true', help='the big C option') ),
		]

##    def __init__(self):
##        super(MainController, self).__init__()
##        self.qshot()

	@expose(hide=True)
	def default(self):
		self.app.log.info('Inside MainController.default()')
		if self.app.pargs.foo:
			print("Recieved option: foo => %s" % self.app.pargs.foo)

		qapp = QtGui.QApplication([])
		self.qshot()      
		qapp.exec_()

	@expose(help="Load Qshot window")
	def qshot(self):
		print('ARGS:', self.app.pargs._get_kwargs())
		import qshot.gui.main as main
		self.GUI = main.QshotWindow(APP=self.app)
		self.GUI.bump_to_parent.connect(lambda *x: self.add_from_gui(*x))
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(self.GUI)
		self.GUI.show()
		self

	@expose(aliases=['cmd2'], help="more of nothing")
	def command2(self):
		self.app.log.info("Inside MainController.command2()")

	def add_from_gui(self, what, thing):
		print('add_from_gui', what, thing)
		self.app.THINGS[what] = thing



class MySecondController(CementBaseController):
	class Meta:
		label = 'second'
		stacked_on = 'base'

	@expose(help='this is some command', aliases=['some-cmd'])
	def second_cmd1(self):
		self.app.log.info("Inside MySecondController.second_cmd1")


class MainApp(CementApp):
	class Meta:
		label = 'MainApp'
		base_controller = 'base'
		handlers = [MainController, MySecondController]

	def __init__(self, qt_parent=None, *args, **kwargs):
		self.THINGS = {}
		self.PAGES = {}
		self.SUBPAGES = {}
		super(MainApp, self).__init__('qshot', *args, **kwargs)

	def windows(self):
		"""Returns top level widgets, except QFrame and QMenu instances"""
		from qshot.qt import QtGui
		qapp = QtGui.QApplication.instance()
		vagina = {} 
		for w in qapp.topLevelWidgets():
			if isinstance(w, (QtGui.QFrame, QtGui.QMenu)):
				continue
			objname = '#'
			class_ = w.__class__.__module__
			if hasattr(w, 'objectName'):
				objname = w.objectName()
			##	if not objname:
			##		try:
			##			objname = 'daddy: %s' % w.parent().objectName()
			##		except:
			##			pass
			key = '%s/%s - %s' % (objname, class_, w)
			##if key.startswith('/ - <QMenu '):
			##	continue
			vagina[key.replace('PyQt4.QtGui.','').replace('PyQt4.QtGui','')] = w
		return vagina


	def orphans(self):
		for w in qapp.topLevelWidgets():
			if not w.parent():
				print(w)
			

	def qapp(self):
		from qshot.qt import QtGui
		return QtGui.QApplication.instance() 

# ------------------------------------------------------------------------------


##class EngineConntroller(CementBaseController):
##    class Meta:
##        label = 'engine'##
##
##class Engine(CementApp):
##    class Meta:
##        label = 'Engine'
##        base_controller = 'engine'
##        handlers = [EngineConntroller]


if __name__=='__main__':
	from qshot.qt import QtGui

	with MainApp() as app:
		app.run()