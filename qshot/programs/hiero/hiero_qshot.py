import sys
if 'hiero' in sys.executable:
	if r'C:\qvisten_pipeline\python\py26-x64' not in sys.path:
		sys.path.insert(0, r'C:\qvisten_pipeline\python\py26-x64')
	import MySQLdb
	import _pyqt
import qshot.gui.main as qshot_main
import weakref

class HieroQshot(qshot_main.QshotWindow):
	pass

def main():
	#import wing
	import hiero.ui as hiero_ui
	if hasattr(hiero_ui, 'QSHOT'):
		hiero_ui.QSHOT.setVisible(True)
	else:
		gui = HieroQshot()
		hiero_ui.QSHOT = weakref.proxy(gui)
		gui.show()

if __name__=='__main__':
	import qshot
	qshot.EXECUTABLE = 'hiero'
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = HieroQshot()
	widget.show()
	app.exec_()