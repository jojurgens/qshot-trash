import os
from qshot.qt import QtGui
from qshot.qt.window import MainWindow
import qshot.projects.rulletrappen.rvio_seq_export_ui as ui

class ExportGui(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(ExportGui, self).__init__(parent)
		self.gui = ui.Ui_MainWindow()
		self.gui.setupUi(self)

		self.gui.pushButton.clicked[bool].connect(self.run)

	def run(self):
		items = [it.text() for it in self.gui.listWidget.selectedItems()]
		for it in items:
			if 'q' in it:
				os.startfile(r"N:\rulletrappen\editorial\rv\submit_qube_sequences\%s_anim.py"%it)
			else:
				os.startfile(r"N:\rulletrappen\editorial\rv\submit_qube_sequences\movie_anim.py")

if __name__=='__main__':
	import sys
	qapp = QtGui.QApplication([])
	MainWindow = ExportGui()
	MainWindow.show()
	sys.exit(qapp.exec_())