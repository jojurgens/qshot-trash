# -*- coding: utf-8-*-

"""
http://stackoverflow.com/questions/22069321/realtime-output-from-a-subprogram-to-stdout-of-a-pyqt-widget

Note: In order to show Python output while the script is running, you must add
sys.stdout.flush() after print statements.

http://www.qtcentre.org/threads/23273-pyqt-4-readyReadStandardOutput-singal-only-emits-after-subprocess-completes
"""
from __future__ import print_function

import sys, time
# Aborted attempt at getting nice line colors
"""
if sys.version_info.major == 2:
    from cgi import escape
elif sys.version_info.major == 3:
    from html import escape
"""
if __name__ == '__main__':
	if len(sys.argv) > 1:
		print(sys.argv[1])
		time.sleep(1)
		sys.exit(0)

import qshot
from qshot.qt import QtGui, QtCore, Qt
GET_STDOUT = False
from qshot.qt.darkscheme import applyScheme
import qshot.qt.style.config.color as colorconf

from qshot import loggers
_LOG = loggers.getLogger(__name__)

class ProcessWidget(QtGui.QWidget):
	finished = QtCore.Signal()
	failed = QtCore.Signal(list)

	def __init__(self, parent,
	             commands = None,
	             executable = qshot._PYTHON,
	             autoRun = False,
	             showStartButton = None,
	             showProgressBar = True,
	             showReport = False,
	             lazy=False):
		super(ProcessWidget, self).__init__(parent)
		_LOG.debug('')
		self._showReport = showReport
		self._showProgressBar = showProgressBar
		self._executable = executable
		self._running = False
		self._exitCodes = []

		if not commands:
			autoRun = False

		if not lazy:
			self.buildWidget(showStartButton)

			if commands:
				self.setCommands(commands)
			if commands and autoRun:
				self.run(self.commands.pop(0))
		##if qshot.DEV:
		##	self.setStyleSheet('border:1px solid pink')

	def setCommands(self, commands):
		# bug: Setting text when adding the commands isnt working
		_LOG.debug('')
		self._addLine(self.output, __file__.replace('.pyc','.py'), True)
		self._addLine(self.output, 'Set commands:', True)
		for c in commands:
			self._addLine(self.output, ' '.join(c), True)
		self._addLine(self.output, '<hr>', True)
		self.commands = commands
		self.count = len(self.commands)
		self.progressBar.setMaximum(self.count)

	def buildWidget(self, showStartButton=True, simplified=False):
		centralWidget = self

		self.horizontalLayout = QtGui.QHBoxLayout(centralWidget)
		self.setLayout(self.horizontalLayout)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.horizontalLayout.addLayout(self.verticalLayout)

		if not simplified:
			self.runButton = QtGui.QPushButton('Start')
			self.runButton.setStyleSheet(colorconf.BUTTON_CSS['blue'])
			self.runButton.setFixedWidth(100)
			if showStartButton:
				self.runButton.clicked.connect(self._runButtonClicked)
			else:
				self.runButton.hide()

		# output text edit
		self.output = QtGui.QTextEdit()
		self.output.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.output.setFont(QtGui.QFont('courier'))

		if self._showReport:
			self.report = QtGui.QTextEdit()
			self.report.setWordWrapMode(QtGui.QTextOption.NoWrap)
			self.report.setFont(QtGui.QFont('courier'))

		# progressBar
		self.progressLabel = QtGui.QLabel()
		self.progressBar = QtGui.QProgressBar(self)
		self.progressBar.setMinimumSize(QtCore.QSize(200, 0))
		self.progressBar.hide()

		if self._showReport:
			self.splitter = QtGui.QSplitter(self)
			self.splitter.setOrientation(Qt.Vertical)
			self.splitter.addWidget(self.output)
			self.splitter.addWidget(self.report)
			self.verticalLayout.addWidget(self.splitter)
		else:
			self.verticalLayout.addWidget(self.output)

		bottomLayout = QtGui.QHBoxLayout()
		self.verticalLayout.addLayout(bottomLayout)

		bottomLayout.addWidget(self.progressLabel)
		bottomLayout.addWidget(self.progressBar)
		if hasattr(self, 'runButton'):
			bottomLayout.addWidget(self.runButton)

		# QProcess object for external qapp
		self.process = QtCore.QProcess(self)

		# QProcess emits `readyRead` when there is data to be read
		##self.process.readyRead.connect(self.handleOutput)
		self.process.readyRead.connect(self.handleOutput)
		self.process.readyReadStandardError.connect(self.handleOutput)
		if qshot.qt._QT5:
			# https://doc.qt.io/qt-5/qprocess-obsolete.html#setReadChannelMode
			# https://doc.qt.io/qt-5/qprocess.html#setProcessChannelMode
			self.process.setProcessChannelMode(QtCore.QProcess.MergedChannels)
		else:
			self.process.setReadChannelMode(QtCore.QProcess.MergedChannels)
		# Just to prevent accidentally running multiple times
		# Disable the button when process starts, and enable it when it finishes
		self.process.started.connect(lambda: self.runButton.setEnabled(False))
		self.process.finished.connect(lambda x: self.commandDone(x))

	def _runButtonClicked(self):
		self.run(self.commands.pop(0))

	def run(self, command=None):
		command = command or self.commands.pop(0)
		print(command)
		_LOG.debug(command)
		if not self._running:
			_LOG.debug('Set self._running=True')
			self._running = True
			#self.output.setPlainText('')
			if self._showReport:
				self.report.setPlainText('')

			if self._showProgressBar:
				self.progressBar.show()

		num = self.count-len(self.commands)
		self.progressBar.setValue(num-1)
		self.progressLabel.setText('Running %i of %i jobs' % (num, self.count))
		_LOG.info('Running %i of %i jobs' % (num, self.count))
		if isinstance(command, basestring):
			command = [command]

		if num > 1:
			self._addLine(self.output, '<br><br><br><br>', True)
		self._addLine(self.output, ('</font><font color=yellow>"%s" %s </font>'
		                           % (self._executable, ' '.join(command))), True)
		self._addLine(self.output, '<font color=white><br>', True)

		# ---------------------------------------------------------------------
		# DO IT!
		# for example:
		# C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg\bin\ffmpeg.exe
		# ['-y', '-ss', '0', '-t', '10', '-i',
		#  'C:\\qvisten_pipeline\\programfiles\\video\\ffmpeg\\ffmpeg\\bin\\faen.mp3',
		#  'C:\\qvisten_pipeline\\programfiles\\video\\ffmpeg\\ffmpeg\\bin\\faen_0000.wav' ]
		_LOG.debug('Start process: %s, %s' % (self._executable, command))
		self.process.start(self._executable, command)
		# DID IT
		# ---------------------------------------------------------------------

	def handleOutput(self):
		text = self.process.readAll()
		if not text:
			text = self.process.readAllStandardError()
		self._addLine(self.output, text)

		if self._showReport and unicode(text).strip().startswith('[SCAN_VERSIONS]'):
			lines = [x for x in unicode(text).strip().split('\n')
			         if x.startswith('[SCAN_VERSIONS]')]
			for line in lines:
				self._addLine(self.report, line.strip())
##				cursor = self.report.textCursor()
##				cursor.movePosition(cursor.End)
##				cursor.insertText(line.strip().replace('[SCAN_VERSIONS]','') + '\n')
##				self.report.ensureCursorVisible()

		QtGui.QApplication.processEvents()

	def addLine(self, text, html=False):
		self._addLine(self.output, text, html)

	def _addLine(self, widget, text, html=False):
		cursor = widget.textCursor()
		cursor.movePosition(cursor.End)
		if html:
			cursor.insertHtml(text)
		else:
			cursor.insertText(str(text).replace('[SCAN_VERSIONS]',''))

		widget.ensureCursorVisible()

		# The QTextEdit's textCursor() method returns a COPY of its cursor,
		# not the real one so we have to set it with setTextCursor() method
		# https://stackoverflow.com/questions/46040253/pyqt5-scroll-to-qtextedits-cursor
		widget.setTextCursor(cursor)

	# Aborted attempt at getting nice line colors
	"""def _addLine(self, widget, text, html=False):
		print('-'*100)
		print(text)
		print('.'*100)
		cursor = widget.textCursor()
		cursor.movePosition(cursor.End)
		if html:
			cursor.insertHtml(text)
		else:
			if text.startswith('urllib3.connectionpool'):
				return # RollBar
			html = True
			prefix = text.upper().strip().split(' ')[0].strip()

			text2 = escape(text.rstrip())
			text2 = text2.replace('  ', '&nbsp;&nbsp;')
			text2 = text2.replace('\n', '<br>')
			text2 = text2.replace('\r', '<br>')
			if prefix.startswith('CRITICAL'):
				if 'CLEAR_LOG' in text:
					return
				text3 = '<font color=red weight=bold>%s</font>' % text2
			elif prefix.startswith('WARN'):
				text3 = '<font color=red>%s</font>' % text2
			elif prefix.startswith('NOTICE'):
				text3 = '<font color=yellow>%s</font>' % text2
			elif prefix.startswith('INFO'):
				text3 = '<font color=lightgreen>%s</font>' % text2
			elif prefix.startswith('DEBUG'):
				text3 = '<font color=lightgrey>%s</font>' % text2
			elif prefix.startswith('NAG'):
				text3 = '<font color=grey>%s</font>' % text2
			else:
				html = False
			if html:
				cursor.insertHtml(text3 + '<br>**')
			else:
				cursor.insertText(text)

		widget.ensureCursorVisible()

		# The QTextEdit's textCursor() method returns a COPY of its cursor,
		# not the real one so we have to set it with setTextCursor() method
		# https://stackoverflow.com/questions/46040253/pyqt5-scroll-to-qtextedits-cursor
		widget.setTextCursor(cursor)"""

	def commandDone(self, exitCode):
		_LOG.debug('Command finished')
		if exitCode:
			self._exitCodes.append(exitCode)
		if self.commands:
			_LOG.debug('Run next command')
			self.run(self.commands.pop(0))
		else:
			_LOG.debug('Wrapping up')
			self.progressLabel.setText('Done')
			self.progressBar.setValue(self.count)
			self.process.finished.connect(lambda: self.runButton.setEnabled(False))
			if self._exitCodes:
				self.failed.emit(self._exitCodes)
			else:
				self.finished.emit()
			self._running = False




##	if len(sys.argv) > 1:
##		print '"' + '" "'.join(sys.argv)+'"'
##		from sys import stderr, stdout
##		for i in range(5):
##			##print sys.argv[1:], i
##			for y in range(5):
##				print '   processing',y
##				stdout.flush()
##				time.sleep(0.1)
##		print '-'*80
##		##stdout.flush()
##		sys.exit(0)
##	else:
##		from qshot.qt.darkscheme import applyScheme
##		commands = []# [[__file__, x] for x in list('abcdefg')]
##		ffmpegdir = r"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg\bin"
##		##ffmpeg = unicode(r"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg\bin")
##		##	             r"\ffmpeg.exe")
##		##source = ffmpegdir + '\\faen.mp3'
##		##dest   = ffmpegdir + '\\faen_%04d.wav'
##		##command = (u' -ss %i -t %i -i "%s" "%s"')
##		ffmpegdir + "ffmpeg.exe -f lavfi -i color=color=red -t 30 test_%i.mp4"
##		offset = 0
##		for i in range(10):
##			commands.append("-f lavfi -i color=color=red -t 30 test_%i.mp4" % i)
##			##commands.append(['-y',                     # overwrite
##			##                 '-ss', '%i'%i,            # start
##			##                 '-t', '%i' % (offset+10), # end
##			##                 '-i', source,             # source file
##			##                 dest%offset])             # output file
##			##offset += 10
##			##print ffmpegdir+'\\ffmpeg.exe', ' '.join(commands[-1])
##
##		##commands = [[__file__, '-arg1', x, '-arg2', x+x] for x in list('ABCDEFG')]
##		qapp = QtGui.QApplication([])
##		ui = ProcessWidget(None, commands, ffmpegdir+'\\ffmpeg.exe')
##		applyScheme(ui)
##		ui.resize(700,600)
##		ui.show()
##		sys.exit(qapp.exec_())
##
### "C:\Program Files\7-Zip\7z.exe" a -t7z "N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model JOTEST.ma\2017-11-08_16.08.20\klara_model JOTEST.ma.7z" "N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model JOTEST.ma\2017-11-08_16.08.20\klara_model JOTEST.ma"
##

def run(parent, commands, autoRun=True, autoClose=False,
        executable=qshot._PYTHON,
        showStartButton=False, showProgressBar=False):
	dialog = QtGui.QDialog(parent)
	dialog.setWindowTitle('Run')
	dialog.resize(950,800)

	if not isinstance(commands, (list, tuple, set)):
		commands = [commands]
	widget = ProcessWidget(parent, commands, executable,
	                       autoRun = False,
	                       showStartButton = showStartButton,
	                       showProgressBar = len(commands)>1)

	lay = QtGui.QHBoxLayout(dialog)
	lay.addWidget(widget)
	dialog.setLayout(lay)

	dialog.show()
	if autoClose:
		def done():
			widget.addLine('\nDone')
			QtGui.QApplication.processEvents()
			QtCore.QTimer.singleShot(2000, lambda: dialog.close())
		widget.finished.connect(done)

	def failed(codes):
		QtGui.QMessageBox.warning(widget, 'Oops',
		                          'Finished, but errors occurred.',
		                          QtGui.QMessageBox.Ok)
	widget.failed.connect(failed)
	if autoRun:
		widget.run()
	return dialog, widget

if __name__ == '__main__':
	# Aborted attempt at getting nice line colors
	"""loggers.addStdoutHandler(_LOG)
	_LOG.setLevel(1)
	_LOG.info(__file__)
	_LOG.critical('CRITICAL')
	_LOG.error('ERROR')
	_LOG.warn('WARNY WARN')
	_LOG.notice('NOTICE')
	_LOG.info('INFO')
	_LOG.debug('DEBUG')
	_LOG.nag('NAG')
	_LOG.nag2('NAG')"""


	commands = [[__file__, 'hello %i' % i] for i in range(10)]
	qapp = QtGui.QApplication([])
	dialog, widget = run(None, commands,
	                     autoRun=True, autoClose=True)
	applyScheme(dialog)
	sys.exit(qapp.exec_())
	#if sys.argv[1]==
	#executable = sys.argv[1]
	#flags = sys.argv[2:]
    #
	#qapp = QtGui.QApplication([])
	#widget = ProcessWidget(None, [flags], executable,
	#                       autoRun = True,
	#                       showStartButton = False,
	#                       showProgressBar = False)
	#applyScheme(widget)
	#widget.resize(700,600)
	#widget.show()
	#sys.exit(qapp.exec_())