from __future__ import print_function

import os, time
import subprocess
from qshot.qt import QtCore, QtGui
from qshot import loggers
LOG_ALL = False
STDOUT = False


class RvioThread(QtCore.QThread):
	"""A Qt thread that runs Rvio commands."""

	# Signals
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


	__logname = 'apps.export_movie.rvio_qthread.RvioThread'
	__debug = loggers.getLogger(__logname).debug
	__critical = loggers.getLogger(__logname+'.signals').critical

	def __init__(self, parent, commands):
		super(RvioThread, self).__init__(parent)
		self.__debug('')
		self.commands = commands
		self.cancelled = False
		self.errors = []
		self.job = 0
		self.DIE = False

	def run(self):
		"""Run the thread."""
		self.__critical('running thread')
		for i, cmd in enumerate(self.commands):
			if self.DIE:
				self.__critical('die')
				self.quit()
				return
			self.job = i
			#if self.cancelled:
			#	return
			self.progressMessage.emit(
				'Creating %i of %i movies' % (i + 1, len(self.commands))
			)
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

			print('-'*80)
			self.stdoutUpdate.emit('-'*80)
			if go_baby:
				self.jobDone.emit(i)
		self.done.emit()
		self.exit(1)

	def doshit(self, i, cmd):
		"""
		Execute a shell command with subprocess.Popen and monitor its output.

		Parameters:
		i (int): the index of the current command being executed.
		cmd (str): the command to execute.

		Returns:
		True if the command completed successfully, False otherwise.
		"""
		self.__debug('')
		lines = []
		movie = cmd.split('/')[-1].split('\\')[-1].replace('"','')
		print('-'*80)
		print('\nExporting %s\n' % movie)
		print(cmd)
		self.__debug(cmd)
		self.process = subprocess.Popen(
			cmd.strip(),
			shell=False,
			stdout=subprocess.PIPE,
			stderr=subprocess.STDOUT,
			creationflags=0x08000000,
		)
		no_response = 0
		fuck_this = 0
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
			lines.append(stdout)

			errors = self.handle_errors(stdout, i, movie, cmd)
			if errors:
				return

			# Print stdout and emit signal
			message = (
				"Converting %s failed for some reason.\n\n"
				"This could be because Quicktime isn't working properly\n"
				"on your machine. Submitting the job to Qube may work better."
				) % movie

			if stdout:
				print(stdout)
				self.stdoutUpdate.emit(stdout)
				if len(self.commands)==1 and 'writing frame' in stdout:
					# emit progress status here when only converting ine movie
					try:
						frame = int(float(stdout.partition('%')[0].partition('(')[2]))
						self.progressUpdate.emit(frame)
					except:
						pass

				no_response = 0
			else:
				fuck_this += 1
				if no_response==10:
					tm=time.time()
					poll = self.process.poll()
					print('poll', str(poll), time.time()-tm)
					if poll in (-1, 1):
						errormessages = [e for e in lines if e.startswith('ERROR: ')]
						if errormessages:
							errormessages = '\n'.join(errormessages)
							self.errorMessage.emit(
								message + '\n\nRvio error message:\n' + errormessages
							)
						self.jobFailed.emit(i)
						return False
					no_response = 0
				else:
					no_response += 1


				if fuck_this==10000:
					#self.cancel()

					try:
						self.process.terminate()
						# only show error message if process is killed properly
						# if this fails, it probably means rvio has crashed and
						# the os has told us already
						self.errorMessage.emit(message)

					except Exception as err:
						print(err.__class__.__name__, err)

					self.jobFailed.emit(i)

					return False

			# done
			if '(100% done)' in stdout:
				return True

			#time.sleep(0.2)

		return True

	def handle_errors(self, stdout, i, movie, cmd):
		if LOG_ALL:
			self.__debug('')
		# If license error
		if "Out of memory" in stdout:
			self.stdoutUpdate.emit(stdout)
			self.errorMessage.emit('%s: Out of memory' % movie)
			return True

		if "can't get rvio or rv license" in stdout:
			self.stdoutUpdate.emit(stdout)
			return self.license_error_wait(i, cmd)

		elif 'Cannot access file' in stdout:
			self.jobFailed.emit(i)
			self.stdoutUpdate.emit(stdout)
			self.errorMessage.emit(
				'Could not access %s - it may be in use in another application' % movie
			)
			return True

		elif 'CreateMovieStorage failed' in stdout:
			self.jobFailed.emit(i)
			movie = stdout.split('Make sure ')[-1].split(" isn't write")[0]
			self.errorMessage.emit(
				'Could not access %s - it may be in use in another application' % movie
			)
			return True

		elif 'MovieAudiofile: input does not have audio' in stdout and cmd.replace(
			'"', ''
			).strip().endswith('.wav'):
			self.jobFailed.emit(i)
			self.errorMessage.emit(
				('Could not export audio. Source footage has no sound')
			)
			return True

		return False

	def license_error_wait(self, i, bat):
		if LOG_ALL:
			self.__debug('')
		# kill all running rvios, then try again
		self.licenseError.emit(i)
		os.system("taskkill /im rvio.exe /f")

		# wait 30 seconds
		y = 1
		wait = 30
		while y<=wait:
			#if self.cancelled:
			#	return False
			if self.DIE:
				self.__critical('die')
				self.quit()
				return
			if y in (30, 21, 11, 6):
				self.stdoutUpdate.emit(
					'No license available. Retry in %i seconds' % (wait + 1 - y)
				)
			time.sleep(1)
			y +=1

		# try again
		self.doshit(i, bat)
		return True

##	def wait(self, message):
##		#CreateMovieStorage failed (-47) -- Make sure \\qfile02\pelle2\edit\sequences\q018.0\q018.0_block.mov isn't write-protected.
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
		try:
			self.process.terminate()
		except Exception as err:
			print(err.__class__.__name__, err)

		self.__critical('set die=True')
		self.DIE = True

		self.__debug('emit jobCancelled')
		self.jobCancelled.emit(self.job)


	#def really_really_kill(self):

	#except:
	#	# hm, somethin

##
##	def _kill(self):
##		self.process.terminate()
##		self.terminate()
##		#prinxt 'murder death kill'


