from qshot.entities.note.note_edit_scratch import *


def NOTEEDIT_save_reply(self, creating_new=False, close=-1, delete=-1):
	LOG('')
	self.NOTEEDIT_set_mode('view', False)
	current_node_id = self._note_values['id']
	reply_text = self.gui.add_reply_textedit.toPlainText()
	if not reply_text:
		raise Exception('fisk i farta')

	reply_id = DATA_save_reply(self._note_values['id'], reply_text)
	self.signal_reply_saved.emit(self._note_values['id'], reply_id, 'NOTEEDIT_save_reply')

	scroll = self.verticalScrollBar()
	QtGui.QApplication.processEvents()
	scroll.setSliderPosition(scroll.maximum())