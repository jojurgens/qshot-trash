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

	def add_items(self):
		self.makeAction('Copy Emails', self.copyEmails, qshot.icons2.actions.mail)
		self.addSeparator()
		self.makeAction("Delete Computer",
		                self.retire,
		                icon = qicons.actions.kill)

		self.addSeparator()
		self.makeAction("ssh",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()]),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("qshot update",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()],
											  r'C:\qvisten_pipeline\qshot\qshot.bat update'),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("save_hostinfo",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()],
											  r'C:\qvisten_pipeline\qshot\qshot.bat update'),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("git cleanup",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()],
											  r'qshot save_hostinfo'),
		                icon = qicons.icons.command_prompt_16)
##		self.makeAction("rv update",
##		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()],
##											  r'C:\qvisten_pipeline\qshot\qshot.bat rvupdate'),
##		                icon = qicons.icons.command_prompt_16)
##		self.makeAction("qshot swith master",
##		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], r'C:\qvisten_pipeline\qshot\qshot.bat update'),
##		                icon = qicons.icons.command_prompt_16)
##		self.makeAction("qshot swith beta",
##		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'qshot update'),
##		                icon = qicons.icons.command_prompt_16)
		self.makeAction("git log",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'git log'),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("git pull",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'git pull'),
		                icon = qicons.icons.command_prompt_16)
		self.addSeparator()
		self.makeAction('Open in Explorer',
		                lambda x: actions.explorer([c['code'] for c in self._menuSelectedEntities()], self),
						qshot.icons2.folder_open)

	def retire(self):
		from qshot.api import find, resolve_entities
		names = [x['code'] for x in self._menuSelectedEntities()]
		computers = find('Computer', [['code','is', names]])
		computers = resolve_entities('Computer', computers)
		for puter in computers:
			puter.retired = True
		puter.commit()
		self.signal_reloadData.emit()

	def copyEmails(self):
		usernames = []
		for pooter in self.selectedEntities():
			usernames.append(pooter['primary_owner_name'])

		from qshot.api import resolve_user
		mails, wrongenesses = [], []
		for usrname in usernames:
			if usrname.lower() in ('admin', 'unit'):
				continue
			user = resolve_user(usrname, errors='ignore')
			if user and user.email and user.email not in mails:
				mails.append(user.email)
			else:
				wrongenesses.append(usrname)
		if wrongenesses:
			QtGui.QMessageBox.warning(self, 'Wrongnesses',
									  u'Failed on %s' % ', '.join(sorted(set(wrongenesses))))
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(', '.join(mails))
		print(mails)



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
