from __future__ import print_function
import warnings
import qshot
from qshot.qt import Qt, QtGui
import qshot.qt.qthelpers as qth
from qshot.qsix import basestring

##class states:
##	SAVING_NOTE = 'saving_note'
##	EMAIL = 'email'
##	NO_NOTES = 'no_notes'
##	NO_ENTITY = 'no_entity'
##	NO_VISIBLE = 'no_visible'
##	CREATE_NOTE = 'create_note'
##	READ_NOTE = 'read_note'
##	EDIT_NOTE = 'edit_note'
##	ADD_REPLY = 'add_reply'

class GuiState(object):
	def __init__(self, state):
		self.current_state = state
		self.show_email_form = state=='email'
		self.show_new_note_box = None
		self.no_notes    = state == 'no_notes'
		self.no_entity   = state == 'no_entity'
		self.no_visible  = state == 'no_visible'
		self.create_note = state == 'create_note'
		self.read_note   = state == 'read_note'
		self.edit_note   = state == 'edit_note'
		self.add_reply   = state == 'add_reply'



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

	def set_create_note_mode(self, state,
							 hide_reply_boxes,
							 hide_attached_files=1):
		"""
		Controls visibility of note gui widgets depending on what state the
		panel is in - showing notes, empty, editing notes etc
		"""
		if isinstance(state, bool):
			raise TypeError('state')

		if not isinstance(state, basestring):
			qshot.RAISE_HELL('state no str')
			return

		guiStateObjectTest = GuiState(state)

		self._nag("set_create_note_mode - state='%s'" % state)

		panel, gui = self.DADDY, self.gui
		isNotePage = self.config_page['page_type']=='Note'

		if state == 'saving_note':
			guiStateObjectTest.enableMainPanel = False
			panel.setEnabled(False)
			self.STATE = state
			return
		else:
			guiStateObjectTest.enableMainPanel = True
			panel.setEnabled(True)

		if state=='email':
			guiStateObjectTest.show_email_form = True
			self.emailForm.showMailWidget()
			return
		else:
			assert guiStateObjectTest.show_email_form is not True
			if self.emailForm.isVisible():
				guiStateObjectTest.show_email_form = False
				self.emailForm.hide()

		if state not in ('no_notes', 'no_entity', 'create_note', 'read_note',
		                 'edit_note', 'add_reply', 'no_visible'):
			raise qshot.exc.ArgumentError('state=%s' % state)

		guiStateObjectTest.showNewNoteBox = state!='no_entity' and not isNotePage
		self.DADDY.newNoteBox.setVisible(state!='no_entity' and not isNotePage)

		# no entity loaded, or entity has no notes
		if state in ('no_notes', 'no_entity', 'no_visible'):
			for k in ('_row3_authorDateStatus',    '_row1_typeRadioButtons',
			          '_row3_saveCancel_newNote',  '_row4_noteContent',
			          '_row5_saveCancel_editNote', '_row2_saveCancel_createNote',
			          '_row6_toolsEditClose',      '_row8_writeReply',):
				getattr(self.gui, k).setVisible(False)

		guiStateObjectTest.showToolsEditClose = (
			state in ('no_visible','no_notes')
			and self.NoteApp._i_haz_paste_lol() is not None
		)
		self.gui._row6b_toolsEditClose.setVisible(guiStateObjectTest.showToolsEditClose)

		# scroll bar visibility
		if state in ('no_notes', 'no_entity', 'create_note', 'no_visible'):
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		else:
			self.gui._scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

		if self.config_page['page_type'] != 'Note':
			if state in ('no_notes', 'no_entity'):
				self.DADDY.show_closed_notes_checkBox.hideHack(True)
			else:
				if any([n['closed'] for n in self.NoteApp.context.notes]):
					self.DADDY.show_closed_notes_checkBox.hideHack(False)
				else:
					self.DADDY.show_closed_notes_checkBox.hideHack(True)

		if state not in ('no_notes', 'no_entity', 'no_visible'):
			# stuff ony visible while writing new note
			for k in ('_row1_typeRadioButtons',
				      '_row2_saveCancel_createNote',
					  '_row3_saveCancel_newNote'):
				getattr(gui, k).setVisible(state=='create_note')

			# show read stuff unless creating new note _row4_noteContent
			for k in ('_row3_authorDateStatus', '_row4_noteContent',
		              '_row4_noteContent', '_row6_toolsEditClose',
		              '_row8_writeReply',):
				getattr(gui, k).setVisible(state!='create_note')

		if state=='create_note':
			self.NoteApp.gui.hidePopup()
			self.DADDY.newNoteBox.startedEditing('', doAddNoteSjhit=False)
			self.DADDY.newNoteBox.f_subject.setFocus()
			self.gui.f_subject_edit.setText('', blockSignals=True)
			self.gui.f_content_edit.setText('', blockSignals=True)
			self.gui.combo_step.setVisible(True)
		else:
			self.gui.combo_step.setVisible(False)
			if hasattr(panel, 'newNoteBox'):
				panel.newNoteBox.reset(caller='set_create_note_mode 2')
			elif hasattr(self.DADDY, 'newNoteBox'):
				self.DADDY.newNoteBox.reset(caller='set_create_note_mode 1')

		gui._row8_writeReply.setVisible(state in ('read_note','add_reply','edit_note'))
		gui._row8_writeReply.setEnabled(state!='edit_note')

		gui._row6_toolsEditClose.setVisible(state in ('read_note','add_reply'))
		gui._row5_saveCancel_editNote.setVisible('edit_note' in state)

		reply = state=='add_reply' or gui.add_reply_textedit.isDirty()
		gui.button_reply_cancel.setVisible(reply)
		gui.button_reply_save.setVisible(reply)

		# deprecated stuff
		for k in ( 'button_reopen_note',):
			if hasattr(gui, k):
				getattr(gui,k).setVisible(False)
			else:
				print('gone::',k)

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
				closed = self._note_values['closed'] in (True, 1)
				self.gui.button_close_note.setVisible(not closed)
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

		qth.setComboValue(gui.combo_state, state, blockSignals=True, addMissing=True)
		if state in ('edit_note', 'add_reply', 'create_note'):
			self.gui.combo_state.setStyleSheet('color:yellow')
		else:
			self.gui.combo_state.setStyleSheet('color:grey')


		self.gui.attachedFilesWidget.setVisible(not hide_attached_files)

		self.STATE = state #read_note
		#if self.STATE != guiStateObjectTest:
		#	qshot.RAISE_HELL('state')