import warnings
import qshot
from qshot.qt import Qt, QtGui
import qshot.qt.qthelpers as qth

if 1:
	def setFormDisabled(self, state):
		self._nag('setFormDisabled %s' % state)
		for w in ['_row1_typeRadioButtons',
		          '_row2_saveCancel_createNote',
		          '_row3_authorDateStatus',
		          '_row3_saveCancel_newNote',
		          '_row4_noteContent',
		          '_row5_saveCancel_editNote',
		          'button_screenGrab',
		          'button_reply',
		          'widget']:
			getattr(self.gui, w).setDisabled(state)
		for w in ['button_screenGrab',
		          'button_reply',
		          'add_reply_textedit']:
			getattr(self.gui, w).setVisible(not state)

	def set_create_note_mode(self, state, hide_reply_boxes):
		self._nag("set_create_note_mode - state='%s'" % state)

		panel, gui = self.DADDY, self.gui
		isNotePage = self.config_page['page_type']=='Note'

		if state == 'saving_note':
			panel.setEnabled(False)
			self.STATE = state
			return
		else:
			panel.setEnabled(True)

		if state=='email':
			self.emailForm.showMailWidget()
			return
		elif self.emailForm.isVisible():
			self.emailForm.hide()

		# validate state and set combo
		if isinstance(state, bool):
			raise TypeError('state')

		if not isinstance(state, basestring):
			return

		if state not in ('no_notes', 'no_entity', 'create_note', 'read_note',
		                 'edit_note', 'add_reply', 'no_visible'):
			raise qshot.ArgumentError('state=%s' % state)

		self.DADDY.newNoteBox.setVisible(state!='no_entity' and not isNotePage)

		# no entity loaded, or entity has no notes
		if state in ('no_notes', 'no_entity', 'no_visible'):
			for k in ('_row3_authorDateStatus',    '_row1_typeRadioButtons',
			          '_row3_saveCancel_newNote',  '_row4_noteContent',
			          '_row5_saveCancel_editNote', '_row2_saveCancel_createNote',
			          '_row6_toolsEditClose',      '_row8_writeReply',):
				getattr(self.gui, k).setVisible(False)

		self.gui._row6b_toolsEditClose.setVisible(state in ('no_visible','no_notes')
		                                          and self.NoteApp._i_haz_paste_lol() is not None)

		# scroll bar visibility
		if state in ('no_notes', 'no_entity', 'create_note', 'no_visible'):
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		else:
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

		if self.config_page['page_type'] != 'Note':
			if state in ('no_notes', 'no_entity'):
				self.DADDY.show_closed_notes_checkBox.hideHack(True)
			else:
				self.DADDY.show_closed_notes_checkBox.hideHack(False)

		if state not in ('no_notes', 'no_entity', 'no_visible'):
			# stuff ony visible while writing new note
			for k in ('_row1_typeRadioButtons',
				      '_row2_saveCancel_createNote', '_row3_saveCancel_newNote'):
				getattr(gui, k).setVisible(state=='create_note')

			# show read stuff unless creating new note _row4_noteContent
			for k in ('_row3_authorDateStatus', '_row4_noteContent',
		              '_row4_noteContent', '_row6_toolsEditClose',
		              '_row8_writeReply',):
				getattr(gui, k).setVisible(state!='create_note')

		if state=='create_note':
			self.NoteApp.gui.hidePopupThing()
			self.DADDY.newNoteBox.startedEditing('', doAddNoteSjhit=False)
			self.DADDY.newNoteBox.f_subject.setFocus()
			self.gui.f_subject_edit.setText('', blockSignals=True)
			self.gui.f_content_edit.setText('', blockSignals=True)

		elif hasattr(self.DADDY, 'newNoteBox'):
			self.DADDY.newNoteBox.reset(caller='set_create_note_mode 1')

		if state != 'create_note' and hasattr(panel, 'newNoteBox'):
			panel.newNoteBox.reset(caller='set_create_note_mode 2')

		gui._row8_writeReply.setVisible(state in ('read_note','add_reply','edit_note'))
		gui._row8_writeReply.setEnabled(state!='edit_note')

		gui._row6_toolsEditClose.setVisible(state in ('read_note','add_reply'))
		#gui._row4_noteContent.setVisible('read_note' in state)# or state=='create_note')
		gui._row5_saveCancel_editNote.setVisible('edit_note' in state)

		reply = state=='add_reply' or gui.add_reply_textedit.isDirty()
		#gui._replySaveCancel_buttonRow.setVisible(reply)
		gui.button_reply_cancel.setVisible(reply)
		gui.button_reply_save.setVisible(reply)

		# deprecated stuff
		for k in ( 'button_reopen_note',):
			if hasattr(gui, k):
				getattr(gui,k).setVisible(False)
			else:
				print 'gone::',k

		# hide ugly debug lineEdits
		for k,v in gui.__dict__.items():
			if k.startswith('xx_') and isinstance(v, QtGui.QLineEdit):
				v.setVisible(False)

		# those goddamn css borders
		if state!='edit_note':
			for w in (gui.f_subject_edit, gui.f_content_edit):
				if not w.hasFocus():
					w.setBorder(False)

		# toggle Open/Close Note buttons
		if state in ('read_note', 'edit_note', 'add_reply'):
			if not self._note_values:
				# some kind'a bug with opening/closing notes happening here
				pass
			else:
				closed = self._note_values['closed'] is True
				self.gui.button_close_note.setVisible(not closed)
				self.gui.button_reopen_note.setVisible(closed)
				self.gui.button_reopen_note.setVisible(closed)
				self.gui.button_screenGrab.setVisible(not closed)
				self.gui.button_reply.setVisible(not closed)
				self.gui.add_reply_textedit.setVisible(not closed)
		else:
			self.gui.button_close_note.setVisible(False)
			self.gui.button_reopen_note.setVisible(False)

		# Clear reply field
		if state != 'add_reply' and self.gui.add_reply_textedit.toPlainText():
			self.gui.add_reply_textedit.setPlainText('')

		qth.setComboValue(gui.combo_state, state, True)
		if state in ('edit_note', 'add_reply', 'create_note'):
			self.gui.combo_state.setStyleSheet('color:yellow')
		else:
			self.gui.combo_state.setStyleSheet('color:grey')
		self.STATE = state
		#self.gui._row2_saveCancel_createNote.show()

# state - just an experiment
"""
	def set_create_note_mode(self, state, hide_reply_boxes):
		self._nag("set_create_note_mode - state='%s'" % state)
		appstate = self.NoteApp.state
		appstate['mode'] = state

		panel, gui = self.DADDY, self.gui
		isNotePage = self.config_page['page_type']=='Note'

		if state == 'saving_note':
			panel.setEnabled(False)
			self.STATE = state
			appstate['panel_disabled'] = True
			return
		else:
			panel.setEnabled(True)
			appstate['panel_disabled'] = False

		# validate state and set combo
		if isinstance(state, bool):
			raise TypeError('state')

		if not isinstance(state, basestring):
			return

		if state not in ('no_notes', 'no_entity', 'create_note', 'read_note',
		                 'edit_note', 'add_reply', 'no_visible'):
			raise qshot.ArgumentError('state=%s' % state)

		appstate['hide']['newNoteBox'] = state!='no_entity' and not isNotePage
		self.DADDY.newNoteBox.setVisible(state!='no_entity' and not isNotePage)

		# no entity loaded, or entity has no notes
		if state in ('no_notes', 'no_entity', 'no_visible'):
			for k in ('_row3_authorDateStatus',    '_row1_typeRadioButtons',
			          '_row3_saveCancel_newNote',  '_row4_noteContent',
			          '_row5_saveCancel_editNote', '_row2_saveCancel_createNote',
			          '_row6_toolsEditClose',      '_row8_writeReply',):
				appstate['hide'][k] = True
				getattr(self.gui, k).setVisible(False)

		# scroll bar visibility
		if state in ('no_notes', 'no_entity', 'create_note', 'no_visible'):
			appstate['hide']['scrollArea_verticalScrollBar'] = Qt.ScrollBarAlwaysOff
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		else:
			appstate['hide']['scrollArea_verticalScrollBar'] = Qt.ScrollBarAlwaysOn
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

		if self.config_page['page_type'] != 'Note':
			if state in ('no_notes', 'no_entity'):
				appstate['hide']['closed_notes_checkBox'] = True
				self.DADDY.show_closed_notes_checkBox.hideHack(True)
			else:
				appstate['hide']['closed_notes_checkBox'] = False
				self.DADDY.show_closed_notes_checkBox.hideHack(False)

		if state not in ('no_notes', 'no_entity', 'no_visible'):
			# stuff ony visible while writing new note
			for k in ('_row1_typeRadioButtons',
				      '_row2_saveCancel_createNote', '_row3_saveCancel_newNote'):
				appstate['hide'][k] = state=='create_note'
				getattr(gui, k).setVisible(state=='create_note')

			# show read stuff unless creating new note _row4_noteContent
			for k in ('_row3_authorDateStatus', '_row4_noteContent',
		              '_row4_noteContent', '_row6_toolsEditClose',
		              '_row8_writeReply',):
				appstate['hide'][k] = state!='create_note'
				getattr(gui, k).setVisible(state!='create_note')
"""