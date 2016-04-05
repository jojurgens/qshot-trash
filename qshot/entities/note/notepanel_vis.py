import qshot
from qshot.qt import Qt, QtGui
import qshot.qt.qthelpers as qth
import qshot.entities.note.notepanel_scratch as notepanel_scratch
reload(notepanel_scratch)

if 1:

	def set_replyButtons_visiblity(self, on_off=False):
		self.__debug('')
		#self.gui.button_reply_save.hide()
		#self.gui.button_reply_cancel.hide()

		#if what=='add_reply':
		#add_reply = what == 'add_reply' and state
		self.gui.frame_add_reply.setVisible(on_off)
		self.gui._replySaveCancel_buttonRow.setVisible(on_off)
		self.gui.reply_label.setVisible(on_off)
		self.gui.button_reply_save.setVisible(on_off)
		self.gui.button_reply_cancel.setVisible(on_off)

		self.gui.noteCreateButtonsWidget.hide()
		self.gui.button_reply_add.hide()
		if on_off:
			self.gui.add_reply_textedit.setFocus()

	def set_create_note_mode(self, state, hide_reply_boxes,
	                         _DEBUG_COLORS, STYLESHEET_BORDER, SHOW_RECIPIENTS):
		"""Renamed from scratch.set_create_note_mode"""
		#self.__debug('')
		panel = self.parent().parent()
		gui = self.gui

		# validate state and set combo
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
			if state=='create_note':
				# stuff ony visible while writing new note
				for k in ('_row2_typeRadioButtonRow', '_row4_noteTextWidgets',
					      '_row1b_saveCancel_createNote', '_row3_saveCancel_newNote'):
					getattr(gui, k).setVisible(True)
			else:
				# show read stuff unless creating new note
				for k in ('_row1_authorDateStatus',
					      '_row4_noteTextWidgets', '_row5_toolsEditClose',
					      '_row6_replies',):
					getattr(gui, k).setVisible(state!='create_note')

		if state != 'create_note' and hasattr(panel, 'newNoteBox'):
			panel.newNoteBox.reset()

		gui._row6_replies.setVisible(state=='read_note')
		gui._replySaveCancel_buttonRow.setVisible(state=='write_reply')

		gui._row5_toolsEditClose.setVisible('read_note' in state)
		gui._row4_noteTextWidgets.setVisible('read_note' in state)# or state=='create_note')


		#gui.button_save.setVisible(state=='create_note')
		#gui.button_cancel.setVisible(state=='create_note')

##		# reading notes
##		gui.button_tools.setVisible(state!='button_tools')
##		gui.button_screenGrab.setVisible(state!='button_screenGrab')
##		gui.button_cancel.setVisible(state=='button_close_note')




		# deprecated tsuff
		for k in ('to_label','to_combo','button_reopen_note','button_reply_add',
		          'button_add_note','button_revert'):
			gui.__dict__[k].hide()
		return

##		self.creating_note = on_off
##		self.state = ('read','create_note')[on_off]
##		self.gui.f_subject.CREATING_NOTE_HACK = on_off
##		if not self.UI4:
##			self.DADDY.openCloseButtons.setVisible(not on_off)
##
##		if on_off:
##			self.setEnabled(True)
##			self.creating_something = 'note'
##			self.show()
##			self.clear(totally=False)
####			self._note_values = {}
##			gui.f_subject.setFocus()
##			if STYLESHEET_BORDER:
##				gui.f_subject.setStyleSheet('border: 1px solid grey')
##				gui.f_content.setStyleSheet('border: 1px solid grey')
##			#gui._verticalLayout.setSpacing(6)
##			gui.f_task_id.setText(str(self.linked_entity['id']))
##			if not self.UI4:
##				self.DADDY.openCloseButtons.button_close_note.setVisible(False)
##
##			document = self.gui.f_content.document()
##			document.contentsChanged.connect(
##			    lambda: notepanel_scratch.TEXTEDIT_on_textedit_sizechange(gui.f_content))
##
##			for pix in self.picture_boxes:
##				pix.hide()
##			self.shitty_height_hack()
##			set_replyButtons_visiblity(self)
##
##			self._refresh_step_combo(self.linked_entity)
##			if self.linked_entity['entity_type']=='Task':
##				self.gui.step_combo.set_value(self.linked_entity['step'])
##				self.gui.step_combo.setDisabled(True)
##				self.gui.step_label.setDisabled(True)
##			else:
##				self.gui.step_combo.setDisabled(False)
##				self.gui.step_label.setDisabled(False)
##			self.parent().parent().parent().spacerWidgetXXXs.hide()
##
##			if self.popups['step']:
##				self.popups['step'].hide()
##				self.popups['step'].deleteLater()
##				self.popups['step'] = None
##				self.gui.step_button.setStyleSheet('')
##
##		else:
##			self.creating_something = ''
##			gui.f_subject.clearFocus()
##			gui.f_content.clearFocus()
##			if STYLESHEET_BORDER and not gui.f_subject.isReadOnly():
##				gui.f_subject.setStyleSheet('border: 1px solid transparent')
##				gui.f_content.setStyleSheet('border: 1px solid transparent')
##			if hasattr(self.DADDY, '_set_close_reopen_button_visibility'):
##				self.DADDY._set_close_reopen_button_visibility()
##			# jes fuck this
##			# just finding the parent page but going up to parent dosnt work with none default guis
##			noteSidePanel = self.parent().parent().parent()
##			if hasattr(noteSidePanel, 'GRID') and not noteSidePanel.GRID.ENTITY_LIST2:
##				# todo: reselect last selected grid row
##				noteSidePanel.spacerWidgetXXXs.show()
##
##
##		if _DEBUG_COLORS:
##			self.gui.add_reply_textedit.setStyleSheet('background-color:green')
##		self.gui._row4_noteTextWidgets.show()
##		self.gui.step_combo.setVisible(on_off)
##		self.gui.step_label.setVisible(on_off)
##		self.gui.to_combo.setVisible(on_off)
##		self.gui.to_label.setVisible(on_off)
##		self.gui.step_button.setVisible(not on_off)
##		gui._row6_replies.setVisible(not on_off)
##		gui._row2_typeRadioButtonRow.setVisible(on_off)
##		gui.button_type.setVisible(not on_off)
##
##	##	gui.button_reply_add.setVisible(not on_off)
##	##	gui.button_close.setVisible(False)
##
##		gui.to_button.setVisible(not on_off)
##		if SET_STATUS:
##			gui.button_status.setVisible(not on_off)
##
##		gui.noteSaveButtonsWidget.setVisible(on_off)
##		gui.button_save.setVisible(on_off)
##		gui.button_revert.setVisible(False)
##		gui.button_cancel.setVisible(on_off)
##
##		if hasattr(self.DADDY, '_set_show_closed_notes_visibility'):
##			self.DADDY._set_show_closed_notes_visibility(not on_off)
##			self.DADDY.setCreateNoteMode(not on_off, 'NoteEdit.set_create_note_mode')
##			self.widgets['button_tools'].setVisible(not on_off)
##		else:
##			print 'no _set_show_closed_notes_visibility'
##
##		if not SHOW_RECIPIENTS:
##			for widget in (gui.to_button, gui.to_combo, gui.to_label):
##				widget.hide()
##
##		if hide_reply_boxes:
##			for box in self.reply_boxes:
##				box.hide()

##		if self.REDESIGN:
##			self.DADDY.newNoteBox.setCreateMode(on_off)