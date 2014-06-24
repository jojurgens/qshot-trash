import sip
sip.setapi(u'QDate', 2)
sip.setapi(u'QDateTime', 2)
sip.setapi(u'QString', 2)
sip.setapi(u'QTextStream', 2)
sip.setapi(u'QTime', 2)
sip.setapi(u'QUrl', 2)
sip.setapi(u'QVariant', 2)

import PyQt4
import MySQLdb
from PyQt4 import QtGui, QtCore

try:
	from rv.rvtypes import MinorMode
except:
	class MinorMode(QtGui.QMainWindow):
		def init(self, *args):
			pass
		def toggleWidget(self):
			pass

#import qshot.entities.task.page.task_sidebar as task_sidebar
import qshot.gui.main as gui

class HelloRV(MinorMode):
##	        self.init("py-mystuff-mode",
##                  [ ("key-down-->", self.faster, "speed up fps"),
##                    ("key-down--<", self.slower, "slow down fps") ],
##                  None,
##                  [ ("MyStuff",
##                     [ ("Increase FPS", self.faster, "=", None),
##                       ("Decrease FPS", self.slower, "-", None)] )] )

	def __init__(self):
		MinorMode.__init__(self)
		#QtGui.QApplication.instance().dark = True

		self.init("HelloRV", None, [("key-down--X", self.toggleWidget, "X Key")])
		print("HelloRV", None, [("key-down--X", self.toggleWidget, "X Key")])

##		top_level_widgets = QtGui.QApplication.topLevelWidgets()
##		self.main_window = None
##		for widget in top_level_widgets:
##			if isinstance(widget, QtGui.QMainWindow):
##				self.main_window = widget
##
##
##		self.dock_left = QtGui.QDockWidget(self.main_window)
##		self.main_window.addDockWidget(QtCore.Qt.LeftDockWidgetArea, self.dock_left)
##		self.dock_left.show()
##
##		layout = QtGui.QVBoxLayout(self.dock_left)
##		self.dock_left.setLayout(layout)
##		label = QtGui.QLabel("Fitte")
##		layout.addWidget(label)
##
##		#QSHOT.set_page(QSHOT.config_global.initial_project,'Task')


		##	def show(self):
##		self.RV_WIDGET = QtGui.QWidget()
##		layout = QtGui.QVBoxLayout()
##		self.RV_WIDGET.setLayout(layout)
##		page = self.current_page()
##		#page.tear_off_grid(layout)
##		layout.addWidget(page.view().parent())
##		layout.addWidget(page.sidebar)
##		layout.addWidget(page.sidebar)
##		self.RV_WIDGET.show()
##		QtGui.QApplication.processEvents()
##		super(RvQshot, self).show()

##		#widget = QtGui.QWidget()
##		#self.setCentralWidget(widget)
##		self.sidebar = task_sidebar.SideBar(self.main_window,
##			                        config_page={'projectname':
##			                                     'test', 'name':'kkdkdk',
##			                                     'page_type':'dkdkdkd'})
##		#layout.addWidget(self.sidebar)

	def toggleWidget(self, event):
		return
		if self.dock_left.isHidden():
			print 'SHOW'
			self.QSHOT = gui.QshotWindow()
			self.PAGE = self.QSHOT.current_page()
			self.dock_left.setWidget(PAGE)
			self.dock_left.show()
		else:
			print 'HIDE'
			self.dock_left.close()



##class RvQshot(main.QshotWindow):
##	def show(self):
##		self.RV_WIDGET = QtGui.QWidget()
##		layout = QtGui.QVBoxLayout()
##		self.RV_WIDGET.setLayout(layout)
##		page = self.current_page()
##		#page.tear_off_grid(layout)
##		layout.addWidget(page.view().parent())
##		layout.addWidget(page.sidebar)
##		layout.addWidget(page.sidebar)
##		self.RV_WIDGET.show()
##		QtGui.QApplication.processEvents()
##		super(RvQshot, self).show()

if __name__=='__main__':
	#from qshot.qt.darkscheme import applyScheme
	app = QtGui.QApplication([])
	#QtGui.QApplication.instance().dark = True
	#applyScheme(app)
	gui = HelloRV()
	#gui.set_project('rulletrappen')
	#gui.pages.set_page('rulletrappen', 'Shot')
	gui.show()
	app.exec_()



"""
import os, sys, time
from socket import gethostname
print sys.api_version

class SwallowStdOut:
	def write(self, string):
		pass
	def close(self):
		pass
	def flush(self):
		pass
logdir = os.path.dirname(__file__)

logdir = os.path.dirname(__file__) # qshot.__version__
fname =  '%s/qshot_rv_XXX_%s.txt' %\
    (logdir, time.strftime("%Y-%m-%d %I-%M%p"))
sys.stdout = open(fname.replace('XXX', 'stdout'), 'w')
sys.stderr = open(fname.replace('XXX', 'stderr'), 'w')

#import wing

sys.path.append(r'C:\Program Files\Tweak\RV-4.0.9-64')
sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_0')
import struct
print 'strict', struct.calcsize("P") * 8

print 'fisse'
print '\n'.join(sys.path)
import PyQt4
print 'PyQt4', PyQt4
import MySQLdb
print MySQLdb
from PyQt4 import QtGui, QtCore, Qt
print QtGui
from rv import rvtypes

import qshot.gui.qshot_rv as qshot_rv

####class HelloRV(rvtypes.MinorMode):
####    def __init__(self):
####        rvtypes.MinorMode.__init__(self)
####        self.init("HelloRV", None, [("key-down--X", self.toggleWidget, "X Key")])
####        top_level_widgets = QtGui.QApplication.topLevelWidgets()
####        self.main_window = None
####        for widget in top_level_widgets:
####            if isinstance(widget, QtGui.QMainWindow):
####                self.main_window = widget
####        self.dock_left = QtGui.QWidget(self.main_window)
####        layout = QtGui.QVBoxLayout(self.dock_left)
####        self.dock_left.setLayout(layout)
####        label = QtGui.QLabel(" ")
####        layout.addWidget(label)
####        #self.main_window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.dock_left)
####        #self.dock_left.close()
####        self.dock_left.show()
####    def toggleWidget(self, event):
####        if self.dock_left.isHidden():
####            print 'SHOW'
####            self.dock_left.show()
####        else:
####            print 'HIDE'
####            self.dock_left.close()

def createMode():
	return qshot_rv.HelloRV()


'''
Create the package.

The RvPckg is simply a zip file with the extension rvpck. Why not call it zip then?

Make sure that it contains it the name contains a version number, in the format PACKAGE-1.0

Once you load the package in Rv Preferences, the Python file is copied to
RV-4.0.9-64\plugins\Python\. Why not put it there in the first place, and not
have to mess with zip files with made up file extensions

While Python 26 (why not 27, like the current versions of Maya and Nuke?) can
be found in LLALAL ,a nd it has the lib/site-packages folder like any
standard Python install, that folder is not part of the sys.path,. So you
need to add it manually if you want to put PyQt/PySide there, like youre
supposed to do.

'''


if __name__=='__main__':
	import os
	os.startfile(r"C:\Program Files\Tweak\RV-4.0.9-64\bin\rv.exe")
"""