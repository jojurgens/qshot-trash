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
		timeSleep = random.uniform(0.1,2)
		time.sleep(timeSleep)
		result = {'value': self.task,
				  'result': str(self).split(' ')[-1][:-1],
				  'time': round(timeSleep, 3),
		          'success': self.task not in ('f','p','F','P')}
		self.signals.result.emit(result)


class Tasks(QtCore.QThread):
	taskFinished = QtCore.Signal(object)
	queueFinished = QtCore.Signal()
	def __init__(self, parent, worker, tasks,
	             threadCount=5, sleepWhenDone=0):
		super(Tasks, self).__init__(parent)
		self.tasks = tasks
		self.worker = worker
		self.pool = QThreadPool()
		self.pool.setMaxThreadCount(threadCount)
		self.sleepWhenDone = sleepWhenDone

	def process_result(self, entry):
		#print 'Receiving', entry
		self.taskFinished.emit(entry)

	def run(self):
		for entry in self.tasks:
			w = self.worker(entry)
			w.signals.result.connect(self.process_result)

			self.pool.start(w)

		self.pool.waitForDone()
		time.sleep(self.sleepWhenDone)
		self.queueFinished.emit()


class ResultList(QtGui.QTreeWidget):
	def __init__(self, parent):
		super(ResultList, self).__init__(parent)
		self.setColumnCount(3)
		for i, (label, width) in enumerate([('Value',50),
			                                ('Thread',120),
			                                ('Time',50)]):
			self.headerItem().setText(i, label)
			self.header().resizeSection(i, width)

	def onTaskFinished(self, result):
		item = QtGui.QTreeWidgetItem(self)
		item.setText(0, result['value'])
		item.setText(1, result['result'])
		item.setText(2, str(result['time']))
		if not result['success']:
			for i in range(4):
				item.setTextColor(i, QtGui.QColor(200,0,0))
		self.scrollToBottom()


if __name__=='__main__':
	app = QtGui.QApplication([])
	resultList = ResultList(None)
	resultList.resize(240, 400)
	resultList.show()

	items = list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')
	tasks = Tasks(resultList, Worker, items, 20, 1)
	tasks.taskFinished.connect(resultList.onTaskFinished)
	tasks.queueFinished.connect(lambda: resultList.close())

	tasks.start()
	app.exec_()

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