from qshot.qt import QtGui, QtCore
from qshot.qt.qthelpers import makeAction

class Widget(QtGui.QWidget):
    def __init__(self, p):
        super(Widget, self).__init__(p)
        l = QtGui.QVBoxLayout()
        self.setLayout(l)
        
        action = QtGui.QAction(self)
        action.setShortcut('Ctrl+S')
        action.triggered.connect(self.shitbang)
        self.addAction(action)
        
##        action = QtGui.QAction(self)
##        action.setCheckable(True)
##        action.setShortcut('Ctrl+D')
##        action.triggered.connect(self.shitbang)
##        self.addAction(action)
##
##        self.butt1 = QtGui.QPushButton('a')
##        self.butt1.clicked.connect(self.shitbang)
##        l.addWidget(self.butt1)
##
##        self.butt2 = QtGui.QPushButton('b')
##        self.butt2.clicked.connect(self.shitbang)
##        self.butt2.setCheckable(True)
##        l.addWidget(self.butt2)
##
##        menu = QtGui.QMenu(self)
##        makeAction(menu, 'a', self.shitbang)
##        makeAction(menu, 'b', self.shitbang, checkable=True)
##                
##        self.butt3 = QtGui.QPushButton('b')
##        self.butt3.setMenu(menu)
##        l.addWidget(self.butt3)

    def shitbang(self, *x):
        print x

class Widget2(QtGui.QWidget):
    def __init__(self, p):
        super(Widget2, self).__init__(p)
        l = QtGui.QVBoxLayout()
        self.setLayout(l)
        
        action = QtGui.QAction(self)
        action.setShortcut('Ctrl+S')
        action.triggered[bool].connect(self.shitbang)
        self.addAction(action)
        
        action = QtGui.QAction(self)
        action.setCheckable(True)
        action.setShortcut('Ctrl+D')
        action.triggered[bool].connect(self.shitbang)
        self.addAction(action)

        self.butt1 = QtGui.QPushButton('a')
        self.butt1.clicked[bool].connect(self.shitbang)
        l.addWidget(self.butt1)

        self.butt2 = QtGui.QPushButton('b')
        self.butt2.clicked[bool].connect(self.shitbang)
        self.butt2.setCheckable(True)
        l.addWidget(self.butt2)

        menu = QtGui.QMenu(self)
        makeAction(menu, 'a', self.shitbang)
        makeAction(menu, 'b', self.shitbang, checkable=True)
                
        self.butt3 = QtGui.QPushButton('b')
        self.butt3.setMenu(menu)
        l.addWidget(self.butt3)
        
    def shitbang(self, *x):
        print x

if __name__=='__main__':
    app = QtGui.QApplication([])
    widget =  Widget(None)
    widget.show()
    app.exec_()
