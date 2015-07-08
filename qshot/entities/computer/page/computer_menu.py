from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot._config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.assetfile.page.assetfile_actions as actions
import qshot.entities.assetfile.page.assetfile_types as assetfile_types
from qshot import Path

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
debug = register_logger(_LOGNAME).debug

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__debug = register_logger(_LOGNAME+'.ViewContextMenu').debug
	def add_items(self):

		self.makeAction("Execute Command",
		                lambda x: executeCommand(self),
		                icon = qicons.icons.command_prompt_16)

		self.makeAction("Execute listdir",
		                lambda x: executeListdir(self),
		                icon = qicons.icons.command_prompt_16)


class Example(QtGui.QDialog):
	go = QtCore.Signal(str)
	def __init__(self, parent):
		super(Example, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.le = QtGui.QTextEdit(self)

		lay.addWidget(QtGui.QLabel('Enter single line Python code, bitch'))
		lay.addWidget(QtGui.QLabel('Use $$ as substitution string for computer name'))
		lay.addWidget(QtGui.QLabel(r"For example: import os; os.listdir(r'\\$$\qvisten_pipeline')"))

		self.btn = QtGui.QPushButton('Execute', self)
		self.btn.clicked.connect(self.ok)

		lay.addWidget(self.le)
		lay.addWidget(self.btn)

		self.setGeometry(300, 300, 290, 150)
		self.setWindowTitle('Python Command')

	def ok(self, *x):
		text = self.le.toPlainText()
		self.go.emit(text)
		self.close()


def executeCommand(self):
	names = [x['code'] for x in self.selectedEntities()]
	self.dialog = Example(self.parent())
	self.dialog.show()

	def do_it(text):
		print text
		for name in names:
			print (text.replace('$$', name))
	self.dialog.go.connect(do_it)


def executeListdir(self):
	import subprocess
	names = [x['code'] for x in self.selectedEntities()]


##	#self.dialog.exec_()
##	dlg =  QtGui.QInputDialog(self)
##	dlg.setInputMode( QtGui.QInputDialog.TextInput)
##	dlg.setLabelText("Paste Script:")
##	dlg.resize(400,500)
##	ok = dlg.exec_()
##	url = dlg.textValue()
##	print url

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = Example(None)
	widget.show()
	app.exec_()