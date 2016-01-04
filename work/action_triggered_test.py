from qshot.qt import QtGui, QtCore
from qshot.qt.qthelpers import makeAction

class Widget2(QtGui.QWidget):
    def __init__(self, p):
        super(Widget2, self).__init__(p)
        l = QtGui.QVBoxLayout()
        self.setLayout(l)

        self.action1 = makeAction(self, 'action-S', lambda x: self.shitbang('S'), shortcut='Ctrl+S')
        self.action2 = makeAction(self, 'action-D', lambda x: self.shitbang('D'), shortcut='Ctrl+D')

        self.butt1 = QtGui.QPushButton('S')
        self.butt1.clicked.connect(lambda x: shotbang('S'))
        l.addWidget(self.butt1)

        self.butt2 = QtGui.QPushButton('D')
        self.butt2.clicked[bool].connect(lambda x: shotbang('D'))
        self.butt2.setCheckable(True)
        l.addWidget(self.butt2)


        self.butt3 = QtGui.QPushButton('1')
        menu = QtGui.QMenu(self)
        menu.addAction(self.action1)
        menu.addAction(self.action2)
        self.butt3.setMenu(menu)
        l.addWidget(self.butt3)

        self.butt4 = QtGui.QPushButton('2')
        menu = QtGui.QMenu(self)
        menu.addAction(self.action1)
        menu.addAction(self.action2)
        self.butt4.setMenu(menu)
        l.addWidget(self.butt4)

    def shitbang(self, *x):
        print x

if __name__=='__main__':
    app = QtGui.QApplication([])
    widget =  Widget2(None)
    widget.show()
    app.exec_()
