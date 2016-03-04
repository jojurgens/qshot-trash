import sys, time
import random
from qshot.qt import QtGui,QtCore
from qshot.qt.QtCore import QThreadPool, QObject, QRunnable, pyqtSignal

class WorkerSignals(QObject):
	result = pyqtSignal(dict)

class Worker(QRunnable):
	def __init__(self, task):
		super(Worker, self).__init__()

		self.task = task
		self.signals = WorkerSignals()

	def run(self):
		timeSleep = random.uniform(0.1,1)
		time.sleep(timeSleep)
		value = self.task['value'] + self.task['value']
		result = {'id': self.task['id'],
				  'value': value,
				  'debug': str(self).split(' ')[-1][:-1],
				  'time': round(timeSleep, 3),
		          'success': self.task['value'] not in ('f','p','F','P')}
		self.signals.result.emit(result)


class Tasks(QtCore.QThread):
	taskFinished = QtCore.Signal(object)
	queueFinished = QtCore.Signal()

	def __init__(self, parent, worker, tasks, threadCount=5):
		super(Tasks, self).__init__(parent)
		self.tasks = tasks
		self.worker = worker
		self.pool = QThreadPool()
		self.pool.setMaxThreadCount(threadCount)

	def process_result(self, entry):
		self.taskFinished.emit(entry)

	def run(self):
		for entry in self.tasks:
			w = self.worker(entry)
			w.signals.result.connect(self.process_result)

			self.pool.start(w)

		self.pool.waitForDone()
		self.queueFinished.emit()


class ResultList(QtGui.QTreeWidget):
	def __init__(self, parent, tasks):
		super(ResultList, self).__init__(parent)
		self.setColumnCount(3)
		for i, (label, width) in enumerate([('Id',40),
			                                ('Value',50),
			                                ('Thread',120),
			                                ('Time',50)]):
			self.headerItem().setText(i, label)
			self.header().resizeSection(i, width)

	def onTaskFinished(self, result):
		item = QtGui.QTreeWidgetItem(self)
		item.setText(0, str(result['id']))
		item.setText(1, result['value'])
		item.setText(2, result['debug'])
		item.setText(3, str(result['time']))
		if not result['success']:
			for i in range(self.columnCount()):
				item.setTextColor(i, QtGui.QColor(200,0,0))
		self.scrollToBottom()


class OutputWidget(QtGui.QWidget):
	def __init__(self, parent, treeClass, tasks):
		super(OutputWidget, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)
		self.treeWidget = treeClass(self, tasks)
		layout.addWidget(self.treeWidget)
		self.button = QtGui.QPushButton('Running')
		self.button.setDisabled(True)
		layout.addWidget(self.button)

	def onTasksFinished(self):
		self.button.setText('Done')
		self.button.clicked.connect(self.close)
		self.button.setEnabled(True)

class TaskList(QtGui.QTreeWidget):
	def __init__(self, parent, tasks):
		super(TaskList, self).__init__(parent)
		self.setColumnCount(5)
		self.itemlist = {}

		# add headers
		for i, (label, width) in enumerate([('Id',40),
			                                ('Value',50),
			                                ('Result',50),
			                                ('Thread',120),
			                                ('Time',50)]):
			self.headerItem().setText(i, label)
			self.header().resizeSection(i, width)

		# add list of jobs
		for i, task in enumerate(tasks):
			item = QtGui.QTreeWidgetItem(self)
			item.setText(0, str(task['id']))
			item.setText(1, str(task['value']))
			print str(task['id']), task
			self.itemlist[task['id']] = (item, task)


	def onTaskFinished(self, result):
		item, task = self.itemlist[result['id']]
		item.setText(2, result['value'])
		item.setText(3, result['debug'])
		item.setText(4, str(result['time']))
		if not result['success']:
			for i in range(self.columnCount()):
				item.setTextColor(i, QtGui.QColor(200,0,0))
		self.scrollToBottom()


if __name__=='__main__':
	abcdefg = list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
	tasks = [{'id':i, 'value':x} for i,x in enumerate(abcdefg)]
	qapp = QtGui.QApplication([])

	taskWindow1 = OutputWidget(None, TaskList, tasks)
	taskWindow1.resize(350, 900)
	taskWindow1.move(100, 100)
	taskWindow1.show()

	tasks1 = Tasks(taskWindow1.treeWidget, Worker, tasks, 5)
	tasks1.taskFinished.connect(taskWindow1.treeWidget.onTaskFinished)
	tasks1.queueFinished.connect(taskWindow1.onTasksFinished)
	tasks1.start()

	taskWindow2 = OutputWidget(None, ResultList, tasks)
	taskWindow2.resize(240, 500)
	taskWindow2.move(500, 100)
	taskWindow2.show()

	# Use 20 workers, so tasks will finish much faster than tasks1
	tasks2 = Tasks(taskWindow2.treeWidget, Worker, tasks, 20)
	tasks2.taskFinished.connect(taskWindow2.treeWidget.onTaskFinished)
	tasks2.queueFinished.connect(taskWindow2.onTasksFinished)
	tasks2.start()
	qapp.exec_()

'''
   def scrollTo(self, index, hint=QtGui.QAbstractItemView.EnsureVisible):
        """Scroll the view to make the node at index visible.

        Overriden to stop autoScroll from horizontally jumping when selecting
        nodes.
        Arguments:
            index -- the node to be made visible
            hint -- where the visible item should be
        """
        horizPos = self.horizontalScrollBar().value()
        super().scrollTo(index, hint)
        self.horizontalScrollBar().setValue(horizPos)
'''