import qshot
from qshot.qt import Qt, QtGui
import qshot.qt.qthelpers as qth
import qshot.entities.note.notepanel_scratch as notepanel_scratch
reload(notepanel_scratch)

if 1:
	def set_create_note_mode(self, state, hide_reply_boxes,
	                         _DEBUG_COLORS, STYLESHEET_BORDER, SHOW_RECIPIENTS):
		"""Renamed from scratch.set_create_note_mode"""
		#self.__debug('')
		panel = self.parent().parent()
		gui = self.gui

		# validate state and set combo
		if isinstance(state, bool):
			raise TypeError('state')
		if not isinstance(state, basestring):
			return
		if state not in ('no_notes', 'no_entity', 'create_note', 'read_note',
		                 'edit_note', 'add_reply'):
			raise qshot.ArgumentError('state=%s' % state)
		qth.setComboValue(gui.state_combo, state, True)

		if hasattr(panel, 'newNoteBox'):
			panel.newNoteBox.setVisible(state!='no_entity')

		# no entity loadeed, or entity has no notes
		if state in ('no_notes', 'no_entity'): #  '_row4_noteTextWidgets',
			for k in ('_row1_authorDateStatus', '_row2_typeRadioButtonRow',
			          '_row3_saveCancel_newNote', '_row4_noteTextWidgets',
			          '_row4b_saveCancel_editNote', '_row1b_saveCancel_createNote',
			          '_row5_toolsEditClose','_row6_replies',):
				getattr(self.gui, k).hide()

		# scroll bar visibility
		if state in ('no_notes', 'no_entity', 'create_note'):
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		else:
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

		if state not in ('no_notes', 'no_entity'):
			#if state=='create_note':
			# stuff ony visible while writing new note
			for k in ('_row2_typeRadioButtonRow',
				      '_row1b_saveCancel_createNote', '_row3_saveCancel_newNote'):
				getattr(gui, k).setVisible(state=='create_note')

			# show read stuff unless creating new note _row4_noteTextWidgets
			for k in ('_row1_authorDateStatus', '_row4_noteTextWidgets',
		              '_row4_noteTextWidgets', '_row5_toolsEditClose',
		              '_row6_replies',):
				getattr(gui, k).setVisible(state!='create_note')

		if state=='create_note':
			self.DADDY.newNoteBox.startedEditing('', doAddNoteSjhit=False)
			self.DADDY.newNoteBox.f_subject.setFocus()
		elif hasattr(self.DADDY, 'newNoteBox'):
			self.DADDY.newNoteBox.reset()

		if state != 'create_note' and hasattr(panel, 'newNoteBox'):
			panel.newNoteBox.reset()

		gui._row6_replies.setVisible(state in ('read_note','add_reply'))
		gui._row5_toolsEditClose.setVisible(state in ('read_note','add_reply'))
		#gui._row4_noteTextWidgets.setVisible('read_note' in state)# or state=='create_note')
		gui._row4b_saveCancel_editNote.setVisible('edit_note' in state)
		gui._replySaveCancel_buttonRow.setVisible(state=='add_reply')

		# deprecated stuff
		for k in ('to_label','to_combo','button_reopen_note','button_reply_add',
		          'button_add_note','button_revert'):
			gui.__dict__[k].hide()
		# hide debug lineEits
		for k,v in gui.__dict__.items():
			if k.startswith('xx_') and isinstance(v, QtGui.QLineEdit):
				v.hide()