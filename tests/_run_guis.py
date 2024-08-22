import os, sys
import unittest

class TestGui(unittest.TestCase):
	def test_gui(self):
		from qshot.gui.manage import launch
		self.x = launch()
		from qshot.qt import QtGui
		QtGui.QApplication.instance().exec_()

def launch_all():
	dirname = os.path.dirname

	root = dirname(dirname(__file__))
	if root=='':
		root = dirname(os.getcwd())

	os.startfile(root + '/qshot/gui/manage.py')
	os.startfile(root + '/qshot/apps/qclock/__main__.py')
	os.startfile(root + '/packages/qload/launch.py')
	os.startfile(root + '/qshot/apps/taskstatus/taskstatus.pyw')

if __name__=='__main__':
	unittest.main()