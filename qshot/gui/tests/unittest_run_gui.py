import unittest

class TestGui(unittest.TestCase):
	def test_gui(self):
		from qshot.gui.manage import launch
		self.x = launch()
		from qshot.qt import QtGui
		QtGui.QApplication.instance().exec_()

if __name__=='__main__':
	unittest.main()