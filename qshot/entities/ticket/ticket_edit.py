import qshot.entities.note.note_edit as note_edit
import qshot.entities.ticket.ticket_edit_scratch as scratch

RELOAD = True

class NoteEditArea(note_edit.NoteEditArea):

	def save_reply(self):
		if RELOAD:reload(scratch)
		scratch.NOTEEDIT_save_reply(self)