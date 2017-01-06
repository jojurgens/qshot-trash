import qshot
from qshot.qt import QtGui, QtCore, Qt


class CreateXsheet(qshot.Command):

	def main(self, *x):
		import qshot.programs.dragon.commands as drcommands
		toolbar = self.parent # ekk, should pass args
##		if self.get_missing_audio():
##			return

		callback_messages = {'info':[],'warn':[],'error':[]}
		def callback(level, message, **kwargs):
			callback_messages[level].append(message)

		drcommands.create_xsheets(toolbar.PROJECTNAME, toolbar.SEQNAME, callback)
		#except Exception as err:
		#	drcommands.export_audio_exception_message(toolbar, err)

		if callback_messages['error']:
			self.messageBox('error', '\n'.join(callback_messages['error']))

		if callback_messages['warn']:
			if all([x.startswith('Already exists') for x in callback_messages['warn']]):
				self.messageBox('warn', 'Skipped %i xsheets that already exist' \
				                % len(callback_messages['warn']))
			else:
				self.messageBox('warn', '\n'.join(callback_messages['warn']))

		if callback_messages['info']:
			self.messageBox('info',
			                'Created %i xsheets' % len(callback_messages['info']))


	def __get_missing_audio(self):
		import qshot.programs.dragon.export_audio as export_audio
		missing_audio = export_audio.get_missing_audio(self.parent.PROJECTNAME, self.parent.SEQNAME)
		if missing_audio:
			message = 'Missing %i audio file%s' \
			    % (len(missing_audio), ['','s'][len(missing_audio)>1])

			if len(missing_audio) < 11:
				message += ':\n' + '\n'.join(missing_audio)
			# TODO: Should use question, not error dialog here
			self.messageBox('error', message)
			return True
		return False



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

		self.progress = QtGui.QProgressDialog('Exporting Audio', 'Yeah!',
		                                      0, 100, self.parent)
		self.progress.setWindowModality(QtCore.Qt.WindowModal)
		self.progress.show()
		QtGui.QApplication.processEvents() # ok

		import qshot.programs.dragon.export_audio as export_audio
##		export_audio.main(projectname = widget.config_page['projectname'],
##		                  seqname = widget.SEQNAME)
		#import qshot.sql.model as m
		#m.Shot.commit()
		self.thread = CommandThread(self.parent,
		                            func = export_audio.main,
		                            projectname = widget.config_page['projectname'],
		                            seqname = widget.SEQNAME,
		                            opendir = True,
		                            create_db_record = False)

		self.thread.progress.connect(lambda *x: self.updateProgress(*x))
		self.thread.done.connect(lambda x: self.done(x))
		self.thread.start()


	def updateProgress(self, num, total, message):
		self.progress.setMaximum(total)
		self.progress.setValue(num)
		#self.progress.sette(message)

	def done(self, result):
		self.progress.hide()
		self.progress.deleteLater()
		self.thread.deleteLater()
		self.parent.setCursor(Qt.ArrowCursor)
		self.messageBox('info', result['message'])
		import qshot.sql.model as m
		m.Shot.commit()

def progress(data, *args):
	it=iter(data)
	widget = QtGui.QProgressDialog(*args+(0,it.__length_hint__()))
	c=0
	for v in it:
		QtCore.QCoreApplication.instance().processEvents() # ok
		if widget.wasCanceled():
			raise StopIteration
		c+=1
		widget.setValue(c)
		yield(v)



class CommandThread(QtCore.QThread):
	progress = QtCore.Signal(int, int, str)
	done = QtCore.Signal(dict)

	def __init__(self, parent, func, **kwargs):
		super(CommandThread, self).__init__(parent)
		self._func = func
		self._kwargs = kwargs

	def run(self):
		import qshot.programs.dragon.export_audio as export_audio
		callback = self._kwargs.pop('callback', self.callback)
		result = self._func(callback=callback, **self._kwargs)
		self.done.emit(result)

	def callback(self, num, total, message):
		self.progress.emit(num, total, message)



class ExportAudioThread(QtCore.QThread):
	progress = QtCore.Signal(int, int, str)
	done = QtCore.Signal(dict)

##	def __init__(self, parent):
##		super(ExportAudioThread, self).__init__(parent)
##		self._args = args


	def run(self):
		import qshot.programs.dragon.export_audio as export_audio
		result = export_audio.main(self.parent().config_page['projectname'],
				                   self.parent().SEQNAME,
				                   callback = self.callback,
				                   opendir = False)
		self.done.emit(result)
