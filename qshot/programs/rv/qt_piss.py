import sys
print sys.api_version
sys.path.append(r'C:\Program Files\Tweak\RV-4.0.9-64')
import struct
print struct.calcsize("P") * 8
#prinxt '\n'.join(sys.path)
import PyQt4
import MySQLdb
from PyQt4 import QtGui, QtCore
from rv import rvtypes
class HelloRV(rvtypes.MinorMode):
    def __init__(self):
        rvtypes.MinorMode.__init__(self)
        self.init("HelloRV", None, [("key-down--X", self.toggleWidget, "X Key")])
        top_level_widgets = QtGui.QApplication.topLevelWidgets()
        self.main_window = None
        for widget in top_level_widgets:
            if isinstance(widget, QtGui.QMainWindow):
                self.main_window = widget

        self.dock_left = QtGui.QDockWidget()
        label = QtGui.QLabel(" ")
        self.dock_left.setWidget(label)
        self.main_window.addDockWidget(QtCore.Qt.LeftDockWidgetArea, self.dock_left)
        self.dock_left.show()

        self.dock_right = QtGui.QDockWidget()
        label = QtGui.QLabel(" ")
        self.dock_right.setWidget(label)
        self.main_window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.dock_right)
        self.dock_right.show()

        self.dock_bottom = QtGui.QDockWidget()
        label = QtGui.QLabel(" ")
        self.dock_bottom.setWidget(label)
        self.main_window.addDockWidget(QtCore.Qt.BottomDockWidgetArea, self.dock_bottom)
        self.dock_bottom.show()


    def toggleWidget(self, event):
        if self.dock_left.isHidden():
            print 'SHOW'
            self.dock_left.show()
        else:
            print 'HIDE'
            self.dock_left.close()

##class HelloRV(rvtypes.MinorMode):
##    def __init__(self):
##        rvtypes.MinorMode.__init__(self)
##        self.init("HelloRV", None, [("key-down--X", self.toggleWidget, "X Key")])
##        top_level_widgets = QtGui.QApplication.topLevelWidgets()
##        self.main_window = None
##        for widget in top_level_widgets:
##            if isinstance(widget, QtGui.QMainWindow):
##                self.main_window = widget
##        self.dock_left = QtGui.QWidget(self.main_window)
##        layout = QtGui.QVBoxLayout(self.dock_left)
##        self.dock_left.setLayout(layout)
##        label = QtGui.QLabel(" ")
##        layout.addWidget(label)
##        #self.main_window.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.dock_left)
##        #self.dock_left.close()
##        self.dock_left.show()
##    def toggleWidget(self, event):
##        if self.dock_left.isHidden():
##            print 'SHOW'
##            self.dock_left.show()
##        else:
##            print 'HIDE'
##            self.dock_left.close()

def createMode():
    return HelloRV()


"""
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

"""
