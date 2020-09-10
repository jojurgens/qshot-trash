import os
from qshot import Path
from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config.tasks as config_tasks
import qshot.entities.computer.page.computer_actions as actions

from qshot.loggers2 import getLogName, getLogger
_LOGNAME = getLogName(__file__)
debug = getLogger(_LOGNAME).debug

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__debug = getLogger(_LOGNAME+'.ViewContextMenu').debug
	def add_items(self):
		self.addSeparator()
		self.makeAction("Open SpiceWorks web page",
		                self.openWebPage,
		                icon = qicons.icons.publish)
		self.addSeparator()
		self.makeAction("Delete Computer",
		                self.retire,
		                icon = qicons.actions.kill)

##		menu = QtGui.QMenu('Deploy Qshot')
##		self.addMenu(menu)
##		qth.makeAction(menu, "Qshot 2.7.8")
##		qth.makeAction(menu, "Qshot 2.7.9")
##		qth.makeAction(menu, "Qshot 3.0 beta51")
##		qth.makeAction(menu, "Qshot 3.0 beta52")
##		self.makeAction("asdfasdfsdf",
##		                self.retire,
##		                icon = qicons.actions.kill)

		self.addSeparator()
		self.makeAction("ssh",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()]),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("qshot update",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'qshot update'),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("rv update",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'qshot rvupdate'),
		                icon = qicons.icons.command_prompt_16)
##		self.makeAction("qshot swith master",
##		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'qshot update'),
##		                icon = qicons.icons.command_prompt_16)
##		self.makeAction("qshot swith beta",
##		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'qshot update'),
##		                icon = qicons.icons.command_prompt_16)
		self.makeAction("git pull",
		                lambda x: actions.ssh([c['code'] for c in self._menuSelectedEntities()], 'git pull'),
		                icon = qicons.icons.command_prompt_16)
		self.addSeparator()
		self.makeAction('Open in Explorer',
		                lambda x: actions.explorer([c['code'] for c in self._menuSelectedEntities()], self),
						qshot.icons2.folder_open)
##
##		self.makeAction("Execute listdir",
##		                lambda x: __executeListdir(self),
##		                icon = qicons.icons.command_prompt_16)

	def openWebPage(self):
		url = 'http://helpdesk:9675/inventory/groups/devices/%s' \
		    % self.first.sourcedata['spiceworks_id']
		self.load_url(url)

	def retire(self):
		from qshot.api import find, resolve_entities
		names = [x['code'] for x in self._menuSelectedEntities()]
		computers = find('Computer', [['code','is', names]])
		computers = resolve_entities('Computer', computers)
		for puter in computers:
			puter.retired = True
		puter.commit()
		self.signal_reloadData.emit()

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