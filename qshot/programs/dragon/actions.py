import qshot
from qshot.qt import QtGui, QtCore, Qt


class CreateXsheet(qshot.Command):
	

	def main(self, *x):
		import qshot.programs.dragon.commands as drcommands
		import qshot.programs.dragon.export_audio as export_audio
		toolbar = self.parent

		missing_audio = export_audio.get_missing_audio('hakkebakke', toolbar.SEQNAME)
		if missing_audio:
			message = 'Missing %i audio file%s' \
			    % (len(missing_audio), ['','s'][len(missing_audio)>1])

			if len(missing_audio) < 11:
				message += ':\n' + '\n'.join(missing_audio)
			self.messageBox('error', message)
			return

		callback_messages = []
		def callback(level, message, **kwargs):
			if level != 'error':
				callback_messages.append(message)

		drcommands._create_xsheets_command('hakkebakke', toolbar.SEQNAME, callback)
		#except Exception as err:
		#	drcommands.export_audio_exception_message(toolbar, err)

		if callback_messages:
			QtGui.QMessageBox.information(toolbar, 'Done', '\n'.join(callback_messages),
		                                  QtGui.QMessageBox.Ok)

class ExportAudio(qshot.Command):

	def main(self, *x):
		widget = self.parent

		if widget.__dict__.get('SEQNAME') in (None,''):
			QtGui.QMessageBox.warning(widget, 'No!', 'No sequence selected',
						              QtGui.QMessageBox.Ok)
			return
		#drcommands._export_audio_command('solan2', widget.SEQNAME, bat=True)
		widget.setCursor(Qt.BusyCursor)
		callback_messages = []

####		def callback(level, message, **kwargs):
####			if level != 'error':
####				callback_messages.append(message)
##		callback = None
##		try:
##			result = export_audio.main(widget.config_page['projectname'],
##				                       widget.SEQNAME,
##				                       callback = callback,
##				                       opendir = True)
##		except Exception as err:
##			self.show_traceback(err)
##			widget.setCursor(Qt.ArrowCursor)
##			self.raise_exception(err)
##			
####		if callback_messages:
####			QtGui.QMessageBox.information(widget, 'Done', '\n'.join(callback_messages),
####		                                  QtGui.QMessageBox.Ok)
##		self.messageBox('info', result['message'])	

		self.progress = QtGui.QProgressDialog('Exporting Audio', 'Yeah!',
		                                      0, 100, self.parent)
		self.progress.setWindowModality(QtCore.Qt.WindowModal)
		self.progress.show()
		QtGui.QApplication.processEvents()

		self.thread = ExportAudioThread(self.parent)
		self.thread.progress.connect(lambda *x: self.updateProgress(*x))
		self.thread.done.connect(lambda x: self.done(x))
		self.thread.start()
		widget.setCursor(Qt.ArrowCursor)

	def updateProgress(self, num, total, message):
		self.progress.setMaximum(total)
		self.progress.setValue(num)
		#self.progress.sette(message)

	def done(self, result):
		self.progress.hide()
		self.progress.deleteLater()
		self.thread.deleteLater()
		self.messageBox('info', result['message'])	

def progress(data, *args):
	it=iter(data)
	widget = QtGui.QProgressDialog(*args+(0,it.__length_hint__()))
	c=0
	for v in it:
		QtCore.QCoreApplication.instance().processEvents()
		if widget.wasCanceled():
			raise StopIteration
		c+=1
		widget.setValue(c)
		yield(v)

class ExportAudioThread(QtCore.QThread):
	progress = QtCore.Signal(int, int, str)
	done = QtCore.Signal(dict)

##	def __init__(self, parent):
##		super(ExportAudioThread, self).__init__(parent)
##		self._args = args

	def callback(self, num, total, message):
		self.progress.emit(num, total, message)

	def run(self):
		import qshot.programs.dragon.export_audio as export_audio
		result = export_audio.main(self.parent().config_page['projectname'],
				                   self.parent().SEQNAME,
				                   callback = self.callback,
				                   opendir = False)
		self.done.emit(result)
