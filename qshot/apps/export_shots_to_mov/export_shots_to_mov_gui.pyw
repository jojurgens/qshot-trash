import os,sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

from qshot.qt import uic, QtCore, QtGui

class Window(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(Window, self).__init__(parent)
		self.gui = uic.loadUi('export_shots_to_mov.ui')
		self.gui.DICT = self.gui.__dict__

if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	#ui = uic.loadUi('export_shots_to_mov.ui')
	Form = Window()
	#Form.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())