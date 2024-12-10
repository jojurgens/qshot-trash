from __future__ import print_function

import os
from qshot import Path
from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config.tasks as config_tasks
import qshot.entities.computer.page.computer_actions as actions

from qshot import loggers

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def addItems(self):
		self.makeAction(
			'Copy Emails',
			lambda: actions.copy_emails(
				parent = qshot.get_app(self).window,
				entities = self._menuSelectedEntities()
			),
			qshot.icons2.actions.mail
		)
		self.addSeparator()

		self.makeAction(
			"Delete Computer",
			lambda: actions.retire_pooter(
				qshot.get_app(self).window,
				entities = self._menuSelectedEntities(),
				callback = self.signal_reloadData.emit
			),
			icon = qicons.actions.kill
		)

		self.addSeparator()
		self.makeAction(
			"SSH",
			lambda x: actions.ssh(self._codes()),
			icon = qicons.icons.command_prompt_16
		)

		self.makeAction(
			"Qshot Update",
			lambda x: actions.ssh(
				self._codes(), r'C:\qvisten_pipeline\qshot\qshot.bat update'
				),
			icon = qicons.icons.command_prompt_16
		)
		self.addSeparator()
		self.makeAction(
			"Copy Names to PDQ",
			lambda x: actions.pdq_copy_names(self._codes())
		)
		self.addSeparator()
		self.makeAction(
			"Save Hostinfo",
			lambda x: actions.ssh(
				self._codes(),
				r'python C:\qvisten_pipeline\qshot\scripts\save_hostinfo.py -ssh'
			),
			icon = qicons.icons.command_prompt_16
		)
		self.makeAction(
			"Get GPU",
			lambda x: actions.get_gpu(self._codes(), self.parentPage.widget),
			icon = qicons.icons.command_prompt_16
		)
		self.addSeparator()
		self.makeAction(
			"Git Cleanup",
			lambda x: actions.ssh(self._codes(), r'qshot save_hostinfo'),
			icon = qicons.icons.command_prompt_16
		)
		self.makeAction(
			"Git Log",
			lambda x: actions.ssh(self._codes(), 'git log'),
			icon = qicons.icons.command_prompt_16
		)
		self.addSeparator()
		self.makeAction(
			'Open in Explorer',
			lambda x: actions.explorer(self._codes(), self.parent()),
			qshot.icons2.folder_open
		)
		self.makeAction(
			"Print Diskspace",
			lambda x: actions.ssh(
				self._codes(), r'"C:\qvisten_pipeline\qshot\qshot-master\scripts\computer\print_local_drives.py"'
				),
			icon = qicons.icons.command_prompt_16
		)

	def _codes(self):
		return [c['code'] for c in  self._menuSelectedEntities()]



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

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = Example(None)
	widget.show()
	qapp.exec_()
