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
		                lambda x: actions.ssh([c['code'] for c in self.selectedEntities()]),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("qshot update",
		                lambda x: actions.ssh([c['code'] for c in self.selectedEntities()], 'qshot update'),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("qshot swith master",
		                lambda x: actions.ssh([c['code'] for c in self.selectedEntities()], 'qshot update'),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("qshot swith beta",
		                lambda x: actions.ssh([c['code'] for c in self.selectedEntities()], 'qshot update'),
		                icon = qicons.icons.command_prompt_16)
		self.makeAction("git pull",
		                lambda x: actions.ssh([c['code'] for c in self.selectedEntities()], 'git pull'),
		                icon = qicons.icons.command_prompt_16)
		self.addSeparator()
		self.makeAction('Open in Explorer',
		                lambda x: actions.explorer([c['code'] for c in self.selectedEntities()], self),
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
		names = [x['code'] for x in self.selectedEntities()]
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


def __executeCommand(self):
	names = [x['code'] for x in self.selectedEntities()]
	self.dialog = Example(self.parent())
	self.dialog.show()

	def do_it(text):
		print text
		for name in names:
			print (text.replace('$$', name))
	self.dialog.go.connect(do_it)
##if 0:
##	import multiprocessing as mp
##	import time
##
##	def __foo_pool(x):
##		time.sleep(2)
##		return x*x
##
##	result_list = []
##	def log_result(result):
##		# This is called whenever __foo_pool(i) returns a result.
##		# result_list is modified only by the main process, not the pool workers.
##		result_list.append(result)
##
##	def apply_async_with_callback():
##		pool = mp.Pool()
##		for i in range(10):
##			pool.apply_async(__foo_pool, args = (i, ), callback = log_result)
##		pool.close()
##		pool.join()
##		print(result_list)

##if __name__ == '__main__':
##	apply_async_with_callback()

import subprocess
from multiprocessing import Pool

class __PythonPoolThread(QtCore.QThread):
	didThing = QtCore.pyqtSignal(tuple)

	def __init__(self, parent, names):
		super(__PythonPoolThread, self).__init__(parent)
		self.names = names[:]

	def callback(self, result):
		self.didThing.emit(result)

	def run(self):
		pool = Pool(processes=10)
		for name in self.names:
			pool.apply_async(__foo_pool, args = (name, ),# callback = callback)
				             callback = self.callback)

		pool.close()
		pool.join()


def __foo_pool(name):
	try:
		process = subprocess.Popen(r'"C:\qvisten_pipeline\qshot-dev\qshot\entities\computer\scripts\listdirs.py" '+name, shell=True)
		result = 'comunicate',name,':', process.communicate()
		return (name, True)
##		print '-'*80
##		print 'FINISHED', name,'\n\n'
##		if result[0] or result[1]:
##			print result
	except Exception as err:
		return (name, False)
		#print 'FAIL', repr(err)
	#return name

def __executeListdir(self):
	def callback(result):
		print 'QTHREAD', result
	names = [x['code'] for x in self.selectedEntities()]
	self.thread = __PythonPoolThread(self, names)
	self.thread.didThing.connect(callback)
	self.thread.run()
##	def callback(result):
##		pass#print 'callback', result
##
##	finished = []
##
##
##	pool = Pool(processes=10)
##	for name in names:
##		pool.apply_async(__foo_pool, args = (name, ),# callback = callback)
##		                 callback = lambda n=name: callback(n))
##
##	pool.close()
##	pool.join()

##	import subprocess
##	for name in names:
##		print 'executing listdir '+name
##		process = subprocess.Popen(r'"C:\qvisten_pipeline\qshot-dev\qshot\entities\computer\scripts\listdirs.py" '+name, shell=True)
##		print process.communicate()
##		print '-'*80


##	#self.dialog.exec_()
##	dlg =  QtGui.QInputDialog(self)
##	dlg.setInputMode( QtGui.QInputDialog.TextInput)
##	dlg.setLabelText("Paste Script:")
##	dlg.resize(400,500)
##	ok = dlg.exec_()
##	url = dlg.textValue()
##	print url

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = Example(None)
	widget.show()
	qapp.exec_()