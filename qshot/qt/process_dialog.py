"""
http://stackoverflow.com/questions/22069321/realtime-output-from-a-subprogram-to-stdout-of-a-pyqt-widget

Note: In order to show Python output while the script is running, you must add
sys.stdout.flush() after print statements.

http://www.qtcentre.org/threads/23273-pyqt-4-readyReadStandardOutput-singal-only-emits-after-subprocess-completes
"""

import sys, time

if __name__ == '__main__':
	if len(sys.argv)>1:
		from sys import stderr, stdout
		for i in range(5):
			print sys.argv[1], i
			#stdout.flush()
			time.sleep(0.1)
		print '-'*80
		#stdout.flush()
		sys.exit(0)

import qshot
from qshot.qt import QtGui, QtCore

class ProcessWidget(QtGui.QWidget):
	finished = QtCore.Signal()

	_buttonStyleSheet = """QPushButton {
	                         padding: 7px;
	                         width: 57px;
	                         font-weight: bold;
	                         background: #4479BA;
	                         color:  white;
	                         border: solid 1px #20538D;
	                         border-radius: 4px;}
	                     QPushButton::hover {
	                         background: orange;
	                         color: black;}
	                     QPushButton::disabled {
	                         background:  rgb(85,85,85);
	                         color:  rgb(125,125,125);}"""
	def __init__(self, parent,
	             commands = None,
	             executable = qshot.PYTHON,
	             startImmediately = False,
	             showStartButton = None):
		super(ProcessWidget, self).__init__(parent)
		self.executable = executable
		if not commands:
			startImmediately = False

		if not commands or startImmediately:
			showStartButton = False
		else:
			showStartButton = True

		self.build(showStartButton)

		if commands:
			self.setCommands(commands)
		if commands and startImmediately:
			self.run(self.commands.pop(0))

	def setCommands(self, commands):
		self.commands = commands
		self.count = len(self.commands)
		self.progressBar.setMaximum(self.count)

	def build(self, showStartButton=True):
		centralWidget = self#QtGui.QWidget(self)
		#centralWidget.setLayout(self.verticalLayout)
		#self.setCentralWidget(centralWidget)

		self.horizontalLayout = QtGui.QHBoxLayout(centralWidget)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.horizontalLayout.addLayout(self.verticalLayout)

		self.runButton = QtGui.QPushButton('Start')
		self.runButton.setStyleSheet(self._buttonStyleSheet)
		if showStartButton:
			self.runButton.clicked.connect(
			    lambda: self.run(self.commands.pop(0)))
		else:
			self.runButton.hide()

		# output text edit
		self.output = QtGui.QTextEdit()
		self.output.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.output.setFont(QtGui.QFont('courier'))

		# progressBar
		self.progressLabel = QtGui.QLabel()
		self.progressBar = QtGui.QProgressBar(self)
		self.progressBar.setMinimumSize(QtCore.QSize(200, 0))
		self.progressBar.hide()

		self.verticalLayout.addWidget(self.output)
		bottomLayout = QtGui.QHBoxLayout()
		self.verticalLayout.addLayout(bottomLayout)

		bottomLayout.addWidget(self.progressLabel)
		bottomLayout.addWidget(self.progressBar)
		bottomLayout.addWidget(self.runButton)

		# QProcess object for external qapp
		self.process = QtCore.QProcess(self)

		# QProcess emits `readyRead` when there is data to be read
		#self.process.readyRead.connect(self.handleOutput)
		self.process.readyRead.connect(self.handleOutput)
		self.process.readyReadStandardError.connect(self.handleOutput)

		# Just to prevent accidentally running multiple times
		# Disable the button when process starts, and enable it when it finishes
		self.process.started.connect(lambda: self.runButton.setEnabled(False))
		self.process.finished.connect(lambda: self.commandDone())



	def run(self, command=None):
		command = command or self.commands.pop(0)
		self.progressBar.show()
		num = self.count-len(self.commands)
		self.progressBar.setValue(num-1)
		self.progressLabel.setText('Running %i of %i' % (num, self.count))
		if isinstance(command, basestring):
			command = [command]
		self.process.start(self.executable, command)


	def handleOutput(self):
		text = self.process.readAll()
		if not text:
			text = self.process.readAllStandardError()
		print text
		cursor = self.output.textCursor()
		cursor.movePosition(cursor.End)
		cursor.insertText(str(text))
		self.output.ensureCursorVisible()
		QtGui.QApplication.processEvents()


	def commandDone(self):
		if self.commands:
			self.run(self.commands.pop(0))
		else:
			self.progressLabel.setText('Done')
			self.progressBar.setValue(self.count)
			self.process.finished.connect(lambda: self.runButton.setEnabled(False))
			self.finished.emit()


if __name__ == '__main__':
	commands = [[__file__, x] for x in list('abcdefg')]

	qapp = QtGui.QApplication([])
	ui = ProcessWidget(None, commands)
	ui.resize(700,600)
	ui.show()
	sys.exit(qapp.exec_())