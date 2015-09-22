import qshot
from qshot.qt import QtGui, QtCore, Qt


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
##			self._exception_message(err)
##			widget.setCursor(Qt.ArrowCursor)
##			self.raise_exception(err)
##			
####		if callback_messages:
####			QtGui.QMessageBox.information(widget, 'Done', '\n'.join(callback_messages),
####		                                  QtGui.QMessageBox.Ok)
##		self.messageBox('info', result['message'])	

		self.progress = QtGui.QProgressDialog('Exporting Audio', 'Yeah!', 0, 100, self.parent)
		def updateProgress(num, total, message):
			self.progress.setMaximum(total)
			self.progress.setValue(num)
			#self.progress.sette(message)
		self.progress.show()
		self.thread = ExportAudioThread(self.parent)
		self.thread.progress.connect(updateProgress)
		self.thread.start()
		widget.setCursor(Qt.ArrowCursor)


	def _exception_message(self, x):
		from qshot.qt import QtGui
		if isinstance(x, (OSError, WindowsError)):
			message = unicode(x)
		else:
			message = repr(x)

		from qshot.lib.error_handling import stacktrace
		stack = stacktrace(x)

		import qshot.programs.dragon.create_take_gui as crui
		crui.AngryBobby(self.parent, 'Fail fail fail',
				        message, more_text='\n'.join(stack))
		self.raise_exception(x)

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
				                   opendir = True)
