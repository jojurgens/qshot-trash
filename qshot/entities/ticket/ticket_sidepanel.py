import qshot.entities.note.note_sidepanel as note_sidepanel
import qshot.entities.ticket.ticket_edit as ticket_edit
import qshot.entities.ticket.ticket_sidepanel_scratch as sidepanel_scratch

RELOAD = True

class NoteWidget(note_sidepanel.NoteWidget):

	def _build_editbox(self):
		self.__debug('')
		box = ticket_edit.NoteEditArea(self, self.config_page, self)
		#box.DADDY = self
		#QtGui.QScrollArea(self)
		#kukfitte(box, self)
		self.main_layout.addWidget(box)
		box.signal_request_reload.connect(self.reload)

		box.signal_note_saved.connect(self.signal_note_saved)
		box.signal_note_closed.connect(self.signal_note_closed)
		box.signal_note_opened.connect(self.signal_note_opened)
		box.signal_reply_saved.connect(self._on_reply_saved)

		return box

	def reload(self, current_note_id=None, caller_=''):
		raise Exception('reload')
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.reload_all(self, current_note_id)