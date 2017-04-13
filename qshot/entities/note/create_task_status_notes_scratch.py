from qshot.qt import QtGui,QtCore,Qt
import qshot.entities.note.ui.create_taskstatus_note_dialog_ui as ui


class CreateTaskStatusNoteDialog(QtGui.QDialog):
	create_taskstatus_note = QtCore.Signal(object, unicode, unicode, unicode, unicode)
	def __init__(self, parent, step, shot):
		super(CreateTaskStatusNoteDialog, self).__init__(parent)
		self.shot = shot
		self.step = step

		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)

		self.gui.label_entity_code.setText(shot['code'])
		self.gui.f_subject.setText('Rejected '+step)
		self.gui.f_content.setFocus()

	def accept(self):
		#if qshot.USERNAME.lower() == 'unit':
		#	user = None
		#else:
		#	try:
		#		user = qshot.LoggedInUser.user
		#	except Exception as err:
		#		print 'USERNAME ERROR:',repr(err)
		#		user = None
		#
		subject = self.gui.f_subject.text()
		content = self.gui.f_content.toPlainText()
		if not content:
			QtGui.QMessageBox.information(self, 'Empty Note',
			                              "Eh? Maybe write something first?",
			                              QtGui.QMessageBox.Ok)
			self.gui.f_content.setFocus()
			return

		notetype = ('comment' if self.gui.type_info.isChecked()\
		            else ('todo' if self.gui.type_todo.isChecked()\
		                  else 'sticky'))
		self.create_taskstatus_note.emit(self.shot, self.step, subject, content, notetype)

		#import qshot.api.note as api_note
		#api_note.create(subject = self.gui.f_subject.text(),
		#                content = self.gui.f_content.toPlainText(),
		#                author = user,
		#                type = ('comment' if self.gui.type_info.isChecked()\
		#                        else ('todo' if self.gui.type_todo.isChecked()\
		#                              else 'sticky')),
		#                step = self.task.step,
		#                shots = [self.shot],
		#                tasks = [self.task],
		#                project = self.shot['project'],
		#                commit = True)
		super(CreateTaskStatusNoteDialog, self).accept()