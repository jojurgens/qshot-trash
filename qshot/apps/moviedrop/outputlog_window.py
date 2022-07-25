from __future__ import print_function
import os
import subprocess
import time

from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.window import MainWindow as FunkyWindow
import qshot.loggers as loggers
from qshot.qsix import unicode


class LogWindow(FunkyWindow):
	cancel = QtCore.pyqtSignal()
	kill = QtCore.pyqtSignal()
	_default_app_id = ('qscripts', 'LogWindow')

	def __init__(self, parent, num_shots=1, app_id=None, showProgressBar=False):
		self.num_shots = num_shots
		self._app_id = app_id or self._default_app_id
		self.showProgressBar = showProgressBar
		super(LogWindow, self).__init__(parent)
		self._buildFunkyWindow()

	def _buildFunkyWindow(self, MainWindow):
		tr = QtGui.QApplication.translate
		utf8 = QtGui.QApplication.UnicodeUTF8
		utf = unicode

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/icons/Fire-icon.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)

		self.plainTextEdit = QtGui.QPlainTextEdit(self.centralwidget)
		self.plainTextEdit.setLineWrapMode(QtGui.QPlainTextEdit.NoWrap)
		self.plainTextEdit.setReadOnly(True)

		self.verticalLayout.addWidget(self.plainTextEdit)
		self.horizontalLayout = QtGui.QHBoxLayout()

		self.progressBar = QtGui.QProgressBar(self.centralwidget)
		self.progressBar.setMinimumSize(QtCore.QSize(200, 0))
		self.progressBar.setValue(0)
		if self.num_shots==1:
			self.progressBar.setMaximum(100)
		else:
			self.progressBar.setMaximum(self.num_shots+1)


		self.horizontalLayout.addWidget(self.progressBar)
		self.label = QtGui.QLabel(self.centralwidget)

		self.horizontalLayout.addWidget(self.label)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		if not self.showProgressBar:
			# just hide existing progressbar if we're not supposed to show it
			self.progressBar.hide()
			self.label.hide()

		#self.horizontalLayout.addWidget(self.checkBox_2)
		self.checkBox = QtGui.QCheckBox(self.centralwidget)
		self.checkBox.setText('Close window when done')
		self.checkBox.setChecked(True)

		self.horizontalLayout.addWidget(self.checkBox)

		self.clearButton = QtGui.QPushButton(self.centralwidget)
		self.clearButton.setText('Clear')
		self.horizontalLayout.addWidget(self.clearButton)

		self.pushButton = QtGui.QPushButton(self.centralwidget)
		self.pushButton.setText(tr("MainWindow", "Cancel", None, utf8))
		self.horizontalLayout.addWidget(self.pushButton)
		self.pushButton.clicked[bool].connect(self.cancelCommand)

		self.verticalLayout.addLayout(self.horizontalLayout)
		self.setCentralWidget(self.centralwidget)

		self.setWindowTitle('Output Log')

		self.label.setText(tr("MainWindow", "Exporting x of x shots", None, utf8))
		#self.checkBox_2.setText(tr("MainWindow", "Open Movie when Done", None, utf8))

		self.clearButton.clicked[bool].connect(lambda x: self.setText(''))
		self.pushButton.clicked[bool].connect(self.cancelCommand)

	def closeEvent(self, event):
		self.cancel.emit()
		super(LogWindow, self).closeEvent(event)

	def setMessage(self, text):
		self.label.setText(text)

	def setProgress(self, value):
		self.progressBar.setValue(value)

	def setText(self, text):
		self.plainTextEdit.setPlainText(text)

	def addText(self, text):
		oldtext = unicode(self.plainTextEdit.toPlainText())
		self.plainTextEdit.setPlainText(oldtext + text + '\n')
		scrollBar = self.plainTextEdit.verticalScrollBar()
		#scrollBar.setValue(2666)
		#pTextEdit->insertPlainText(strText);
		textCursor = self.plainTextEdit.textCursor()
		textCursor.movePosition(QtGui.QTextCursor.End);
		self.plainTextEdit.setTextCursor(textCursor);
		QtGui.QApplication.processEvents()


	def whenDone(self):
		if self.checkBox.isChecked():
			self.hide()

	def cancelCommand(self, *x):
		self.cancel.emit()
		self.hide()

	def onError(self, message):
		QtGui.QMessageBox.critical(self.centralwidget, 'Error',
		                           message, QtGui.QMessageBox.Ok)



class DemoThread(QtCore.QThread):
	progressUpdate = QtCore.pyqtSignal(int)
	progressMessage = QtCore.pyqtSignal(str)
	stdoutUpdate = QtCore.pyqtSignal(str)
	jobStart = QtCore.pyqtSignal(int)
	jobDone = QtCore.pyqtSignal(int)
	jobFailed = QtCore.pyqtSignal(int)
	jobCancelled = QtCore.pyqtSignal(int)
	licenseError = QtCore.pyqtSignal(int)
	done = QtCore.pyqtSignal()
	errorMessage = QtCore.pyqtSignal(str)
	progressbar_title = 'Doing stuff'


	__logname = 'rv2mov.stuff.DemoThread'
	__debug = loggers.getLogger(__logname).debug

	def __init__(self, parent, commands):
		super(DemoThread, self).__init__(parent)
		self.__debug('')
		self.commands = commands
		self.cancelled = False
		self.errors = []
		self.job = 0
		self.DIE = False

	def run(self):
		self.__debug('')

		for i, cmd in enumerate(self.commands):
			if self.DIE:
				self.__critical('die')
				self.quit()
				return
			self.job = i
			#if self.cancelled:
			#	return
			self.progressMessage.emit('Creating %i of %i movies' \
		                              % (i+1, len(self.commands)))
			if len(self.commands)>1:
				# emit progressBar value. If only converting one movie, this is
				# emitted by self.doshit
				self.progressUpdate.emit(i+1)
			self.stdoutUpdate.emit(cmd)
			self.jobStart.emit(i)
			#time.sleep(1)
			#bat = Path().tempfile(suffix='.bat').write(cmd)

			go_baby = self.doshit(i, cmd)

			if self.DIE:
				self.__critical('die')
				self.quit()
				return

			#if self.cancelled:
			#	self.jobCancelled.emit(i)

			print( '-'*80)
			self.stdoutUpdate.emit('-'*80)
			if go_baby:
				self.jobDone.emit(i)
		self.done.emit()
		self.exit(1)

	def doshit(self, i, cmd):
		self.__debug('')
		#movie = cmd.split('/')[-1].split('\\')[-1].replace('"','')
		#prinxt '-'*80
		#prinxt '\nExporting %s\n' % movie
		#prinxt cmd
		self.__debug(cmd)
		self.process = subprocess.Popen(cmd.strip(), shell=True,
	                                    stdout=subprocess.PIPE,
	                                    stderr=subprocess.STDOUT,
	                                    creationflags=0x08000000)
		no_response = 0
		while 1:
			if self.DIE:
				self.__critical('die')
				self.quit()
				return
##			# If job cancelled. Clean up
##			if self.cancelled:
##				#prinxt ctypes.windll.kernel32.Terminateself.process(int(self.process._handle), -1)
##				#self.process.terminate()
##				#prinxt 'Killed all running rvio self.processes'
##				return False

			stdout = self.process.stdout.readline().strip()

			errors = self.handle_errors(stdout, i, 'KAKA', cmd)
			if errors:
				return

			if stdout:
				self.stdoutUpdate.emit(stdout)
				print (stdout)
##				if len(self.commands)==1 and 'writing frame' in stdout:
##					# emit progress status here when only converting ine movie
##					try:
##						frame = int(float(stdout.partition('%')[0].partition('(')[2]))
##						self.progressUpdate.emit(frame)
##					except:
##						pass

				no_response = 0
			else:
				print ('no nada', stdout)
				if no_response==10:
					return
					tm=time.time()
					poll = self.process.poll()
					print ('poll', str(poll), time.time()-tm)
					if poll in (-1, 1):
						self.errorMessage.emit('Command failed:' % cmd) # rvio override
						self.jobFailed.emit(i)
						return False
					no_response = 0
				else:
					no_response += 1

			# done
			if '(100% done)' in stdout:
				return True

			#time.sleep(0.2)

		return True

	def handle_errors(self, stdout, i, movie, cmd):
		pass
##		if LOG_ALL: self.__debug('')
##		# If license error
##		if "can't get rvio or rv license" in stdout:
##			self.stdoutUpdate.emit(stdout)
##			return self.license_error_wait(i, cmd)
##
##		elif 'Cannot access file' in stdout:
##			self.jobFailed.emit(i)
##			self.stdoutUpdate.emit(stdout)
##			self.errorMessage.emit('Could not access %s - it may be in use in another application' % movie)
##			return True
##
##		elif 'CreateMovieStorage failed' in stdout:
##			self.jobFailed.emit(i)
##			movie = stdout.split('Make sure ')[-1].split(" isn't write")[0]
##			self.errorMessage.emit('Could not access %s - it may be in use in another application' % movie)
##			return True
##
##		elif 'MovieAudiofile: input does not have audio' in stdout \
##	       and cmd.replace('"','').strip().endswith('.wav'):
##			self.jobFailed.emit(i)
##			self.errorMessage.emit(('Could not export audio. Source footage has no sound'))
##			return True
##
##		return False
##
##	def license_error_wait(self, i, bat):
##		if LOG_ALL: self.__debug('')
##		# kill all running rvios, then try again
##		self.licenseError.emit(i)
##		os.system("taskkill /im rvio.exe /f")
##
##		# wait 30 seconds
##		y = 1
##		wait = 30
##		while y<=wait:
##			#if self.cancelled:
##			#	return False
##			if self.DIE:
##				self.__critical('die')
##				self.quit()
##				return
##			if y in (30,21,11,6):
##				self.stdoutUpdate.emit('No license available. Retry in %i seconds' % (wait+1-y))
##			time.sleep(1)
##			y +=1
##
##		# try again
##		self.doshit(i, bat)
##		return True

##	def wait(self, message):
##		#CreateMovieStorage failed (-47) -- Make sure \\qfile01\feature\pelle2\edit\sequences\q018.0\q018.0_block.mov isn't write-protected.
##		# wait 30 seconds
##		y = 1
##		wait = 30
##		while y<=wait:
##			#if self.cancelled:
##			#	return False
##			if y in (30,21,11,6):
##				self.stdoutUpdate.emit(message'No license available. Retry in %i seconds' % (wait+1-y))
##			time.sleep(1)
##			y +=1
##
##		# try again
##		self.doshit(i, bat)



	def cancel(self):
		self.__debug('')
		#self.process.terminate()

		self.__critical('terminate subprocess')
		self.process.terminate()

		self.__critical('set die=True')
		self.DIE = True

		self.__debug('emit jobCancelled')
		self.jobCancelled.emit(self.job)


def demo():
	from qshot import loggers
	#os.chdir('c:/')
	# commands = [r'C:\python27\python.exe C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\scan_scene.py']

	commands = [
	    r'C:\python27\python.exe c:\qvisten_pipeline\qshot-dev-worktrash\work\slowgun.py A',
	    r'C:\python27\python.exe c:\qvisten_pipeline\qshot-dev-worktrash\work\slowgun.py B',
	    r'C:\python27\python.exe c:\qvisten_pipeline\qshot-dev-worktrash\work\slowgun.py C',
	    r'C:\python27\python.exe c:\qvisten_pipeline\qshot-dev-worktrash\work\slowgun.py D']

	#commands = [('dir "c:/%s"'%d) for d in os.listdir('c:/') if os.path.isdir('c:/'+d)]

##	from qshot import Path
##	bat = Path().tempfile(suffix='.bat').write('\n'.join(commands))


	qapp = QtGui.QApplication([])

	viggo = QtGui.QWidget()

	logwindow = LogWindow(parent=viggo, num_shots=len(commands))
	thread = DemoThread(logwindow.centralwidget, commands)
	logwindow.show()

	thread.stdoutUpdate.connect(logwindow.addText)
	thread.progressUpdate.connect(logwindow.setProgress)
	thread.progressMessage.connect(logwindow.setMessage)

	QtGui.QApplication.processEvents()
	thread.run()

	qapp.exec_()

if __name__=='__main__':
	demo()