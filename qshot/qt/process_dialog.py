# -*- coding: utf-8-*-

"""
Module for capturing the output of external processes in a PyQt GUI.

**ChatGPT o1 preview** not verified

This module provides the `ProcessWidget` class, which allows you to
execute external commands and capture their standard output and error
streams, displaying them in real-time within a PyQt application. It is
useful for integrating command-line tools into a GUI application,
monitoring their output, and handling user interaction.

**Examples of usage:**

To use the `ProcessWidget`, you can create an instance in your PyQt
application and set the commands you wish to execute. Here are some
examples of how to set up a GUI to capture output from a process.

**Example 1: Running a simple command**::

    from qshot.qt.process_dialog import ProcessWidget
    from qshot.qt import QtWidgets
    import sys

    app = QtWidgets.QApplication(sys.argv)
    widget = ProcessWidget(
        None, commands=[['echo', 'Hello, World!']],
        executable='/bin/bash', autoRun=True
    )
    widget.show()
    sys.exit(app.exec_())

**Example 2: Running multiple commands with a progress bar**::

    commands = [
        ['ping', '-c', '4', 'google.com'],
        ['ping', '-c', '4', 'yahoo.com'],
        ['ping', '-c', '4', 'bing.com'],
    ]
    widget = ProcessWidget(None, commands=commands, executable='/bin/bash', autoRun=False, showProgressBar=True)
    widget.runButton.show()
    widget.show()

**Note:** In order to show Python output while the script is running, you should add
`sys.stdout.flush()` after print statements.

References:
- http://stackoverflow.com/questions/22069321/realtime-output-from-a-subprogram-to-stdout-of-a-pyqt-widget
- http://www.qtcentre.org/threads/23273-pyqt-4-readyReadStandardOutput-singal-only-emits-after-subprocess-completes
"""
import sys, time
import re
from qshot.qsix import basestring, unicode, range2
from qshot import loggers
import qshot.core.setup_logging
import qshot.config.environment as qenv
# Aborted attempt at getting nice line colors

if sys.version_info.major == 2:
	from cgi import escape # type: ignore
elif sys.version_info.major == 3:
	from html import escape # type: ignore

if __name__ == '__main__':
	_LOG = loggers.getLogger(__name__)
	# Aborted attempt at getting nice line colors
	qshot.core.setup_logging.add_stdout_handler(_LOG)

	if len(sys.argv) > 1:
		print('Received args: %s' % sys.argv)
		_LOG.setLevel(1)
		_LOG.critical('Something really bad happened')
		time.sleep(0.1)
		_LOG.error('Shit got sick')
		time.sleep(0.1)
		_LOG.warn('WARNY WARN')
		time.sleep(0.1)
		_LOG.notice('Notice the note')
		time.sleep(0.1)
		_LOG.info('Here\'s some info fo ya')
		time.sleep(0.1)
		_LOG.debug('Debug my ass')
		time.sleep(0.1)
		_LOG.nag('Naggy Nanny')
		time.sleep(0.1)
		_LOG.nag2('Naggy Nag Nag')
		time.sleep(0.5)
		sys.exit(0)

import qshot
from qshot.qt import QtGui, QtCore, Qt
GET_STDOUT = False
from qshot.qt.darkscheme import applyScheme
import qshot.qt.style as qtstyle

try:
	from pygments import highlight # type: ignore
	from pygments.lexers import PythonTracebackLexer # type: ignore
	from pygments.formatters import HtmlFormatter # type: ignore
except:
	highlight = PythonTracebackLexer = HtmlFormatter = None

from qshot import loggers
_LOG = loggers.getLogger(__name__)

class ProcessWidget(QtGui.QWidget):
	"""
    Widget to execute external processes and capture their output in real-time.

    The `ProcessWidget` allows you to run external commands and display their
    output within a PyQt application. It captures both standard output and
    standard error streams and displays them in a text widget. It can handle
    multiple commands in sequence and optionally display a progress bar.


    **ChatGPT o1 preview** not verified: *::

        # Create a ProcessWidget to run a list of commands
        commands = [
            ['echo', 'Hello, World!'],
            ['ls', '-l', '/tmp'],
            ['ping', '-c', '4', 'example.com'],
        ]
        process_widget = ProcessWidget(
            parent=None,
            commands=commands,
            executable='/bin/bash',
            autoRun=True,
            showStartButton=False,
            showProgressBar=True,
        )
        process_widget.show()

    **Signals:**

    - ``finished``: Emitted when all commands have finished executing.
    - ``failed``: Emitted when a command fails, with the list of exit codes.
	"""

	finished = QtCore.Signal()
	failed = QtCore.Signal(list)

	def __init__(self, parent,
	             commands = None,
	             executable = qenv.PYTHON2,
	             autoRun = False,
	             showStartButton = None,
	             showProgressBar = True,
	             showReport = False,
	             lazy=False):
		"""
		Initialize the ProcessWidget.

		* ``parent``: The parent widget.
		* ``commands`` (*list[list[str]]*, optional):
		   A list of commands to execute. Each command is a list of strings representing the command and its arguments.
		* ``executable`` (*str*, optional):
		   The path to the executable to run the commands. Default is the Python 2 executable.
		* ``autoRun`` (*bool*, optional):
		   Automatically start executing the commands upon initialization. Default is False.
		* ``showStartButton`` (*bool*, optional):
		   Display a Start button to manually start the execution.
		* ``showProgressBar`` (*bool*, optional):
		   Display a progress bar indicating the progress of command execution. Default is True.
		* ``showReport`` (*bool*, optional):
		   Display a report area for additional output. Default is False.
		* ``lazy`` (*bool*, optional):
		   Delay building the widget until needed. Default is False.
		"""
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

	def setCommands(self, commands):
		"""
		Set the list of commands to be executed.

		* ``commands`` (*list[list[str]]*): A list of commands to execute.
		"""
		_LOG.debug('')
		self.addLine(self.output, __file__.replace('.pyc','.py'), True)
		self.addLine(self.output, 'Set commands:', True)
		for c in commands:
			self.addLine(self.output, ' '.join(c), True)
		self.addLine(self.output, '<hr>')
		self.commands = commands
		self.count = len(self.commands)
		self.progressBar.setMaximum(self.count)

	def buildWidget(self, showStartButton=True, simplified=False):
		"""
		Build the user interface components of the widget,
		including text areas for output, progress bar, and control buttons.
		"""
		centralWidget = self

		self.horizontalLayout = QtGui.QHBoxLayout(centralWidget)
		self.setLayout(self.horizontalLayout)
		self.verticalLayout = QtGui.QVBoxLayout()
		self.horizontalLayout.addLayout(self.verticalLayout)

		if not simplified:
			self.runButton = QtGui.QPushButton('Start')
			self.runButton.setStyleSheet(qtstyle.STYLESHEET.BUTTON_CSS['blue'])
			self.runButton.setFixedWidth(100)
			if showStartButton:
				self.runButton.clicked.connect(self._runButtonClicked)
			else:
				self.runButton.hide()

		# output text edit
		self.output = QtGui.QTextEdit()
		self.output.setWordWrapMode(QtGui.QTextOption.NoWrap)
		self.output.setFont(QtGui.QFont('Courier'))
		self.output.setStyleSheet('font: 9pt courier')

		if self._showReport:
			self.report = QtGui.QTextEdit()
			self.report.setWordWrapMode(QtGui.QTextOption.NoWrap)
			self.report.setFont(QtGui.QFont('Courier'))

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
		"""
		Handle the run button click event. Starts the execution of the next command in the list.
		"""
		self.run(self.commands.pop(0))

	def run(self, command=None):
		"""
		Execute the given command using QProcess.

		* ``command`` (*list[str]*, optional):
		   Command and arguments to execute. If not provided, it pops the next command from the list.
		"""
		command = command or self.commands.pop(0)
		print(command)
		_LOG.debug(' '.join(command) if isinstance(command, (list, tuple)) else command)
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
			self.addLine(self.output, '<br><br><br><br>', True)
		self.addLine(self.output, ('</font><font color=pink>"%s" %s </font>'
		                           % (self._executable, ' '.join(command))), True)
		self.addLine(self.output, '<font color=white><br>', True)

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
		""" Handle output from the running process.
		Reads data from the process's standard output and error streams and appends
		it to the output widget.
		"""
		text = self.process.readAll()
		if not text:
			text = self.process.readAllStandardError()
		if qshot._PY3:
			text = text.data().decode('utf-8')
		self.addLine(self.output, text)

		if self._showReport and unicode(text).strip().startswith('[SCAN_VERSIONS]'):
			lines = [x for x in unicode(text).strip().split('\n')
			         if x.startswith('[SCAN_VERSIONS]')]
			for line in lines:
				self.addLine(self.report, line.strip())
##				cursor = self.report.textCursor()
##				cursor.movePosition(cursor.End)
##				cursor.insertText(line.strip().replace('[SCAN_VERSIONS]','') + '\n')
##				self.report.ensureCursorVisible()

		QtGui.QApplication.processEvents()

	def addLine(self, widget, text, html=None, dick_tracy=False):
		"""
		Add a line of text to the given widget.

		Processes the text for special formatting and handles tracebacks
		and log messages with coloring.
		"""
		text = str(text).replace('\r\n', '\n').replace('\r', '\n')
		try:
			print(text)
		except UnicodeDecodeError:
			try:
				print(text.decode('utf-8', errors='ignore'))
			except:
				print('Unicode Error')
		if (
			text not in ('Set commands:', '<hr>', '<font color=white><br>')
			and 'process_dialog.py' not in text
			and not text.startswith('</font><font color=yellow>"C:\Python FUCK YOU')
		    ):
			qshot._BREAKPOINT
		else:
			qshot._BREAKPOINT

		if 'Reading database settings from' in text:
			qshot._BREAKPOINT

		tb_string = 'Traceback (most recent call last):\n'
		if text.startswith(tb_string):
			try:
				text2 = highlight(
			        text, PythonTracebackLexer(),
			        HtmlFormatter(style='monokai', noclasses=True, tagsfile=None)
			    )
			except:
				text2 = '<font color=pink>%s</font><br>' % text.replace('\n', '<br>')
			cursor = widget.textCursor()
			#cursor.movePosition(cursor.End)
			cursor.insertHtml(text2)
			self._doAddLine(widget, '', False)
			self._doAddLine(widget, (
			    u'<font color=orange><h3>'
			    u'☠ ☠ ☠ Miserable failure - aborting...☠ ☠ ☠</h3></font>'
			    ), True)
			return
		elif tb_string in text:
			splot = text.split(tb_string)
			self._doAddLine(widget, splot[0], html)
			self.addLine(widget, tb_string + splot[1])
			return
		else:
			splat = text.split('\n')
			if len(splat) > 1:
				for line in splat:
					if line:
						self._doAddLine(widget, line, html)
				return
			else:
				self._doAddLine(widget, text, html)

	def _doAddLine(self, widget, text, html):
		"""
		Insert text into the widget.

		Formats the text and inserts it into the text widget,
		handling HTML formatting and coloring for log messages.
		"""
		##print('-'*100)
		###text = text.strip()
		###if text.endswith('\r\r'):
		###	text = text[:-1]#text = text.strip()
		##print(text)
		##print('.'*100)
		cursor = widget.textCursor()
		cursor.movePosition(cursor.End)

		if html:
			cursor.insertHtml(text)
		else:
			if text.startswith('urllib3.connectionpool'):
				return # RollBar
			html = True
			log_names = r'\b(CRITICAL|ERROR|WARNING|NOTICE|INFO|DEBUG|NAG|NAG2)\b'
			loggy = re.findall(log_names, text)
			if loggy:
				prefix = loggy[0]
			else:
				prefix = ''

			text2 = escape(text.rstrip())
			text2 = text2.replace('  ', '&nbsp;&nbsp;')
			text2 = text2.replace('\n', '<br>')
			if 'CLEAR_LOG' in text:
					return

			color_map = {
			    'CRITICAL': 'red',
			    'ERROR':    'fuchsia',
			    'WARNING':  'orange',
			    'NOTICE':   'yellow',
			    'INFO':     'lightgreen',
			    'DEBUG':    'lightgrey',
			    'NAG':      'grey'
			}
			textColor = color_map.get(prefix, 'lightgrey')
			text3 = text4 = text.replace(prefix+': ', '<font color=grey>%s: </font>' % prefix)
			if '//' in text:
				splat = text3.split(' // ')
				text4 = '%s <font color=grey> - %s</font>' % (splat[0], ' // '.join(splat[1:]))


			text3 = '<font color=%s>%s</font>' % (textColor, text4)

			cursor.insertHtml(text3 + '<br>')

		widget.ensureCursorVisible()

		# The QTextEdit's textCursor() method returns a COPY of its cursor,
		# not the real one so we have to set it with setTextCursor() method
		# https://stackoverflow.com/questions/46040253/pyqt5-scroll-to-qtextedits-cursor
		widget.setTextCursor(cursor)

	def commandDone(self, exitCode):
		"""
		Handle the completion of a command execution.

		* ``exitCode`` (*int*): The exit code of the finished process.
		"""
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
        executable=qenv.PYTHON2, unbuffered=False,
        showStartButton=False, showProgressBar=False):
	"""
	Set up and run the ProcessWidget in a dialog.

    **Example:**

    ::

        dialog, widget = run(
            None,
            commands=[['ping', 'google.com']],
            executable='/bin/bash',
            autoRun=True,
            autoClose=False
        )

    Returns the dialog and the ProcessWidget instance.
	"""
	dialog = QtGui.QDialog(parent)
	dialog.setWindowTitle('Run')
	dialog.resize(950,800)

	if not isinstance(commands, (list, tuple, set)):
		commands = [commands]

	if unbuffered:
		for cmd in commands:
			cmd.insert(0, '-u')

	widget = ProcessWidget(
		parent, commands, executable,
		autoRun = False,
		showStartButton = showStartButton,
		showProgressBar = len(commands)>1
	)

	lay = QtGui.QHBoxLayout(dialog)
	lay.addWidget(widget)
	dialog.setLayout(lay)

	if autoClose:
		def done():
			widget.addLine('\nDone')
			QtGui.QApplication.processEvents()
			QtCore.QTimer.singleShot(2000, lambda: dialog.close())
		widget.finished.connect(done)

	def failed(codes):
		QtGui.QMessageBox.warning(
			widget, 'Oops', 'Finished, but errors occurred.'
		)
	widget.failed.connect(failed)

	dialog.show()

	if autoRun:
		widget.run()
	return dialog, widget

if __name__ == '__main__':
	qapp = QtGui.QApplication([])
	commands = [[__file__, 'hello %i' % i] for i in range2(10)]
	commands = [
	    ['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'toggle', '255750'],
	    #['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'restore', '-deadline', '255989'],
	    #['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'restore', '-deadline', '255989'],
	    #['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'restore', '-deadline', '255989'],
	    #['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'restore', '-deadline', '255989'],
	    #['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'restore', '-deadline', '255989'],
	    #['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'restore', '-deadline', '255989'],
	    #['S:\\pipeline\\qscripts\\qpurge\\qpurge-master\\qpurge', 'restore', '-deadline', '255989'],
	]
	dialog, widget = run(
	    None, commands, executable=r'C:\Python37\python.exe', autoRun=True, autoClose=False, unbuffered=True
	)
	applyScheme(dialog)
	sys.exit(qapp.exec_())
