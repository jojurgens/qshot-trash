"""
Clicked signals act differently in PySide2 than in Pyqt.Qt4, and may even cause
crashing if used incorrectly (at least with PySide2/Python27 on Windows).
Pyqt.Qt4 is a lot more forgiving
"""
import sys
PYSIDE = True
HOSTAPP = 'maya' in sys.executable or 'nuke' in sys.executable.lower()
if PYSIDE or HOSTAPP:
	import PySide2.QtWidgets as qt
else:
	import PyQt4.QtGui as qt

class ClickTest(qt.QDialog):
	def __init__(self, parent=None):
		super(ClickTest, self).__init__(parent)
		self.mainLayout = self.mainLayout = qt.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.mainLayout
		self.label = qt.QLabel('')
		self.mainLayout.addWidget(self.label)
		self.clickCount = 0

		self.buildWidgets(qt.QCheckBox)
		self.buildWidgets(qt.QRadioButton)
		self.buildWidgets(qt.QPushButton)

	def callbackNoArgs(self):
		self.clickCount += 1
		self.label.setText('%i - callbackNoArgs' % self.clickCount)

	def callbackWithArgs(self, arg):
		self.clickCount += 1
		self.label.setText('%i - callbackWithArgs: %s' % (self.clickCount, arg))

	def buildWidgets(self, widget):
		self.mainLayout.addWidget(qt.QLabel('.................................................................................'))

		cb1 = widget('No bool, connected to func without args')
		self.mainLayout.addWidget(cb1)
		cb1.clicked.connect(self.callbackNoArgs)

		cb2 = widget('No bool, connected to func with args - PYSIDE CRASH')
		cb2.setStyleSheet('color: red')
		self.mainLayout.addWidget(cb2)
		cb2.clicked.connect(self.callbackWithArgs)

		cb3 = widget('With bool, connected to func without args')
		self.mainLayout.addWidget(cb3)
		cb3.clicked[bool].connect(self.callbackNoArgs)

		cb4 = widget('With bool, connected to func WITH args')
		self.mainLayout.addWidget(cb4)
		cb4.clicked[bool].connect(self.callbackWithArgs)

if __name__=='__main__':
	if not HOSTAPP:
		qapp = qt.QApplication([])

	dialog = ClickTest()
	dialog.show()

	if not HOSTAPP:
		qapp.exec_()
		
# Old actions test
##from qshot.qt import QtGui, QtCore
##from qshot.qt.qthelpers import makeAction
##
##class Widget2(QtGui.QWidget):
##	def __init__(self, p):
##		super(Widget2, self).__init__(p)
##		l = QtGui.QVBoxLayout()
##		self.setLayout(l)
##
##		self.action1 = makeAction(self, 'action-S', lambda x: self.shitbang('S'), shortcut='Ctrl+S')
##		self.action2 = makeAction(self, 'action-D', lambda x: self.shitbang('D'), shortcut='Ctrl+D')
##
####        self.butt1 = QtGui.QPushButton('S')
####        self.butt1.clicked.connect(lambda x: shotbang('S'))
####        l.addWidget(self.butt1)
####
####        self.butt2 = QtGui.QPushButton('D')
####        self.butt2.clicked[bool].connect(lambda x: shotbang('D'))
####        self.butt2.setCheckable(True)
####        l.addWidget(self.butt2)
##
##
##		self.butt3 = QtGui.QPushButton('1')
##		menu = QtGui.QMenu(self)
##		menu.addAction(self.action1)
##		menu.addAction(self.action2)
##		self.butt3.setMenu(menu)
##		l.addWidget(self.butt3)
##
##		self.butt4 = QtGui.QPushButton('2')
##		menu = QtGui.QMenu(self)
##		menu.addAction(self.action1)
##		menu.addAction(self.action2)
##		self.butt4.setMenu(menu)
##		l.addWidget(self.butt4)
##
##	def shitbang(self, *x):
##		print x
##
##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	widget =  Widget2(None)
##	widget.show()
##	app.exec_()
