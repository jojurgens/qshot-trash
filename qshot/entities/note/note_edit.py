# -*- coding: utf-8-*-

import os
import datetime as dt
from datetime import datetime
import weakref
import warnings

import qshot
from qshot import Path
from qshot.qt import QtCore, QtGui, Qt
import qshot._shameful_hacks as shame
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.note as note_init
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.note_scratch as note_scratch
import qshot.gui.widgets as entity_widgets
import qshot.icons2 as qicons
import qshot.lib.debug
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.entities.note.notepanel_vis as vis
import qshot.entities.note.note_sidepanel__refactor as note_sidepanel__refactor
import qshot.entities.note._base_classes as _base_classes

from qshot.loggers import register_logger
import qshot.entities.note.__init__ as note_init
_LOGNAME = note_init.get_logname(__file__)


class NoteFormController(object):
	# Exposes methods to panel widget and app. This should be the only class
	# that calls form class, but lots of cleaning remains.
	_log = register_logger(_LOGNAME+'.NoteFormController')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __init__(self, parent, daddy, config_page, app):
		self._log.debug('NoteFormController')
		self._form = NoteEditArea(parent, daddy, config_page, app)
		form, gui = self._form, self._form.gui
		self.fuckDirty = False
		self.NoteApp = app

		import qshot.entities.note.note_application as note_application
		isinstance(self.NoteApp, note_application.NoteApplication)

		gui.f_subject_edit.textChanged.connect(
			lambda text: self._onEditingStuff('edit_subject'))
		gui.f_subject_edit.enterKeyPressed.connect(
			lambda: self.saveNote123(caller='enterKeyPressed'))

		gui.f_content_edit.textChanged.connect(
			lambda: self._onEditingStuff('edit_content'))
		gui.f_content_edit.enterKeyPressed.connect(
			lambda: self.saveNote123(caller='enterKeyPressed'))

		gui.add_reply_textedit.textChanged.connect(
			lambda: self._onEditingStuff('add_reply'))
		gui.add_reply_textedit.enterKeyPressed.connect(
			lambda: self.saveReply123(caller='enterKeyPressed'))
		gui.add_reply_textedit.setPlaceholderText('Add Reply')

		for widget in (gui.f_subject_edit,gui.f_content_edit,
				       gui._row4_noteContent):
			widget.pasteImage.connect(self.NoteApp.attachments.paste_image)

		gui.button_screenGrab.clicked[bool].connect(self.NoteApp.attachments.screengrab)
		gui._row4_noteContent.receivedDrop.connect(self.NoteApp.attachments.attach_image)

		form.signal_saveAnnotations.connect(self.NoteApp.attachments.save_annotated_image)
		form.signal_deleteAttachment.connect(self.NoteApp.attachments.delete_attachment)
		form.signal_revertAnnotations.connect(self.NoteApp.attachments.revert_annotations)

##		def editAttachment(what, args):
##			if what=='delete_attachment':
##				self.NoteApp.attachments.delete_attachment()
##			if what=='revert_annotations':
##				self.NoteApp.attachments.revert_annotations()
##			if what=='save_annotated_image':
##				self.NoteApp.attachments.save_annotated_image()
##		self._form.editAttachment.connect(editAttachment)


	def _onEditingStuff(self, what):
		self._nag(what)
		self._form.gui.button_save_new_note.setMinimumWidth(60)
		self._form.gui.button_cancel.setMinimumWidth(60)
		self.fuckDirty = what
		if not self.NoteApp.context or not self.NoteApp.context.current_note:
			return
			#self._form.set_create_note_mode('no_entity', 'NoteEditArea._onEditingStuff')
		note = self.NoteApp.context.current_note
		if what in ('edit_subject', 'edit_content') \
		   and self._form.gui.f_subject_edit.text().strip()==(note['subject'] or '')\
		   and self._form.gui.f_content_edit.toPlainText().strip()==(note['content'] or ''):
			self._log.debug('subject/content stripped is same, abort')
			self._form.set_create_note_mode('read_note', 'NoteEditArea._onEditingStuff')
		else:
			if what in ('edit_subject','edit_content'):
				what = 'edit_note'
			self._form.set_create_note_mode(what, 'NoteEditArea._onEditingStuff')


	def loadNoteForm2(self, context, caller='', force_refresh_gui=False):
		self._log.debug("Load Form - caller: '%s'" % caller)
		form = self._form
		if self.checkForUnsavedChanges():
			return
		if context == 'CLEAR_GRID':
			return
		form._doLoadForm(context.current_note)


	def this_fucking_save_travesty(self):
		self._log.warn("this_fucking_save_travesty")
		return self.checkForUnsavedChanges()


	def checkForUnsavedChanges(self, force_refresh_gui=False):
		self._nag('')
		form = self._form
		if force_refresh_gui:
			return
		if form.STATE not in ('edit_note', 'add_reply', 'create_note'):
			return False
		save_what = 'reply' if form.STATE=='add_reply' else 'note'
		reply = QtGui.QMessageBox.question(self._form, form.STATE,
				                           'Do you want to save your current %s?' % save_what,
				                           QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                           QtGui.QMessageBox.Yes)

		#'New note not saved' if isCreating else 'Unsaved changes FUCK YOU',
		if reply==QtGui.QMessageBox.Yes:
			if self._form.STATE=='add_reply':
				self._form.saveReply(refresh_context=False,
								     caller='checkForUnsavedChanges')
			else:
				self._form.saveNote(caller='checkForUnsavedChanges')
			return False
		else:
			vis.set_create_note_mode(self._form, 'read_note',
						             hide_reply_boxes=False)
			return False


	def _saveSomething(self):
		self._nag('')
		if self._form.STATE=='add_reply':
			self.saveReply123('hotkey')
		else:
			self.saveNote123('hotkey')

	def saveNote123(self, caller=''):
		self._nag('')
		self._form.saveNote(caller=caller)

	def saveReply123(self, caller=''):
		self._nag('')
		self._form.saveReply(caller=caller)

	def __attachments(self): pass


class NoteEditArea(_base_classes._NoteEditArea_base):
	_log = register_logger(_LOGNAME+'.NoteEditArea')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	note_signal = QtCore.Signal(str, dict)

	def __init__(self, parent, daddy, config_page, app):
		super(NoteEditArea, self).__init__(parent)
		self._log.debug('')
		self.setObjectName('NoteEditArea')

		self.NoteApp = qshot.connect_to_app(self, app)
		import qshot.entities.note.note_application as napp
		isinstance(self.NoteApp, napp.NoteApplication)

		self.config_page = config_page
		self.DICT = self.__dict__
		self.DADDY = daddy
		self.widgets = {}
		del(config_page, parent, daddy)

		self.popups = {'step': None,
				       'subject_length_warning': None}

		import note_application
		isinstance(self.NoteApp, note_application.NoteGuiApp)

		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.is_note_page = not isinstance(self.DADDY, note_sidepanel.NoteWidget)

		self.editing_something = None
		self.reply_boxes = []
		self.DICT = self.__dict__
		##self.JUST_SHUT_THE_FUCK_UP = False

		self.build()
		self._emailer = Emailer(self)
		self._connectSignals()


	def _connectSignals(self):
		gui = self.gui
		gui.button_save_edited_note.clicked.connect(
			lambda *x: self.saveNote()) # set_focus_to_grid=True))
		gui.button_save_new_note.clicked.connect(lambda *x: self.saveNote())
		gui.button_cancel_edit_note.clicked.connect(lambda *x: self.cancelWriting())
		gui.button_cancel.clicked.connect(lambda *x: self.cancelWriting())
		gui.button_reply_save.clicked[bool].connect(lambda: self.saveReply())
##		gui.button_reply_add.clicked[bool].connect(self.add_reply)
		gui.button_reply_cancel.clicked[bool].connect(self.cancel_add_reply)
##		gui.button_close_note.clicked[bool].connect(self.DADDY.closeNote)

##		for signal, command in ((gui.button_reopen_note.clicked, 'openNote'),
##		                        (gui.button_close_note.clicked, 'closeNote')):
##			signal.connect(lambda c=command: self.note_signal.emit(c, {}))

		emit = self.note_signal.emit
		gui.button_reopen_note.clicked[bool].connect(lambda: emit('openNote', {}))
		gui.button_close_note.clicked[bool].connect(lambda: emit('closeNote', {}))


	def build(self):
		self._log.debug('')
		import qshot.entities.note.ui.note4_ui as ui # avoid circular
		self.gui = gui = ui.Ui_Form()
		gui.setupUi(self)
		self.setContentsMargins(0,0,0,0)
		self.gui.combo_step.view().setMinimumWidth(100)

		self.picture_boxes = []
		gui.noteAttachmentsWidget_placeholder.hide()
		gui._replyBoxes_placeholder.hide()
		self._addVersionButton()
		self._addAssetfileButton()

		for i in range(5):
			self._addAttachmentButton(i+1)

		# Set up button menus (menu_status, menu_type,menu_step)
		buttWidget = self.gui.stepStatusTypeButtonsWidget
		buttWidget._setupButtonMenus(self.config_page['page_type'],
		                             self.gui.button_status, self.gui.button_type,
		                             self.gui.button_step)
		buttWidget.menuValueChanged.connect(
		    lambda key, value: self.updateNote(key, value, 'ButtonMenu'))
##		for what in ('status', 'type', 'step'):
##			button = getattr(gui, 'button_'+what)
##			menu = note_widgets._setupButtonMenu(self, what, button,
##			                                     self.config_page['page_type'],
##			                                     self.config_page['projectname'])
##			setattr(self.gui, 'menu_'+what, menu)

		gui.button_screenGrab.setIcon(qicons.film.camera_negative.getQIcon())
		self._addCopyPasteButton()

		def resizeThumbnailBanana():
			for box in self.picture_boxes:
				box.resizeThumbnail()

		gui._row4_noteContent.requestResize.connect(
			lambda: resizeThumbnailBanana())

		for typ in ('info','sticky','todo'):
			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(os.path.dirname(__file__)+'/ui/%s.png'%typ))
			getattr(gui, 'button_type_'+typ).setIcon(icon)

		gui.combo_state.currentIndexChanged.connect(
			lambda x: self.set_create_note_mode(state = qth.getComboValue(gui.combo_state),
				                                caller = 'gui.combo_state.currentIndexChanged'))

# Debug button that removes the App demo toc, for use in Rv
##		fuckyouButt = QtGui.QPushButton('x')
##		fuckyouButt.setFixedSize(16,16)
##		gui._scrollAreaWidgetContents3.layout().insertWidget(2, fuckyouButt)
##
##		# Debug: Remove stuff from gui, for use in Rv
##		def fuckyou():
##			self.DADDY.headerWidget.hide()
##			self.parent().parent().parent().tocWidget.hide()
##			fuckyouButt.hide()
##		fuckyouButt.clicked.connect(fuckyou)

		# make dicts of all widgets in gui
		# We dont need this, but good for debugging (maybe)
		for name,widget in gui.__dict__.items():
			if type(widget) not in (note_widgets._NoteWidget, QtGui.QWidget, QtGui.QFrame)\
			   and not name.startswith('xx_')\
			   and not isinstance(widget, (QtGui.QScrollArea,
						                   QtGui.QHBoxLayout, QtGui.QVBoxLayout,
						                   note_widgets._NoteScrollArea,
						                   note_widgets.DroppableFrame,
						                   )):
				self.widgets[name] = widget

		# set colors
##		gui._row4_noteContent.setStyleSheet(note_init.CSS['_row4_noteContent'])
##		gui._frame_add_reply.setStyleSheet(note_init.CSS['_row4_noteContent'])


		if 'NoteDemoWindow' in str(self.parent().parent()):
			_debugWidget(self, self.NoteApp)


	def __copypaste(): pass

	def _addCopyPasteButton(self):
		self._nag('')

		class CopyPasteMenu(QtGui.QMenu):
			def __init__(self, parent):
				super(CopyPasteMenu, self).__init__(parent)
				qth.makeAction(self, 'Copy Note',
							   lambda: parent.note_signal.emit('copy_note', {}))
				qth.makeAction(self, 'Paste as New Note',
							   lambda: parent.note_signal.emit('paste_note', {}))
				self.addSeparator()
				qth.makeAction(self, 'Paste Image',
							   lambda: parent.note_signal.emit('paste_image_with_warning', {}))
				self.addSeparator()
				qth.makeAction(self, 'Refresh App',
							   lambda: parent.note_signal.emit('restart_app', {}))

		menu = CopyPasteMenu(self)
		self.gui.button_toolsMenu.setMenu(menu)
		self.gui.button_toolsMenu.setFlat(True)
		self.gui.button_toolsMenu.setIcon(qicons.actions.hammer_wrench.getQIcon())


	def set_create_note_mode(self, state, caller='', hide_reply_boxes=False):
		if isinstance(caller, bool):
			raise TypeError('caller')
		self._log.debug("set_create_note_mode - state='%s', caller='%s'" % (state, caller))
		reload(vis)
		if not state:
			if self._note_values:
				state = 'read_note'
			elif self.NoteApp.context.entity:
				state = 'no_notes'
			else:
				state = 'no_entity'
		vis.set_create_note_mode(self, state, hide_reply_boxes)


	def fillStepCombo(self, entity):
		"""
		Populate the StepCombo (the one in the CreateNote form, not EditNote) with
		the steps for current entitys. Entity steps are project dependent, so the
		combo will show different steps depending on entity type and project.
		"""
		# TODO: Move to app?
		if not entity:
			self.gui.combo_step.clear()
			return
		if self.config_page['page_type'] == 'Ticket':
			return

		cntx = self.NoteApp.context
		state = self.NoteApp.state

		projectname, entity_type = entity['projectname'], entity['entity_type']

		link_type = get_link_type(entity)
		self.NoteApp.state['link_type'] = link_type


		steps = config_tasks.get_steps3(link_type, projectname)
		#self._log.important('fillStepCombo: %s/%s steps' % (projectname, link_type))
		self._log.debug('fillStepCombo: %s' % ','.join([x.code for x in steps]))
		self.NoteApp.state['steps'] = steps

		current_combo_value = self.gui.combo_step.get_value()
		self.gui.combo_step.add_items(steps, 'name', True)

		# Set the combo to step value. This is also done by self.add_note, since
		# fillStepCombo isn't called when selecting a version/assetfile from subtab
		if current_combo_value \
		   and current_combo_value['code'] in [st.code for st in steps]:
			self.gui.combo_step.set_value(current_combo_value['code'])


	signal_saveAnnotations = QtCore.Signal(object, list)
	signal_deleteAttachment = QtCore.pyqtSignal(list)
	signal_revertAnnotations = QtCore.pyqtSignal(list)

	def _addVersionButton(self):
		self._nag('')
		if hasattr(self, '_versionButton'):
			# eh.... why are we deleting the old one instead of reusing it?
			self._versionButton.hide()
			self._versionButton.deleteLater()
		butt = note_widgets.LinkedVersionButton(self)
		butt.clicked.connect(self.NoteApp.play)
		self.gui._row4_noteContent_vLayout.addWidget(butt)
		self._versionButton = butt
		self._versionButton.hide()

	def _addAssetfileButton(self):
		self._nag('')
		if hasattr(self, '_assetfileButton'):
			# eh.... why are we deleting the old one instead of reusing it?
			self._assetfileButton.hide()
			self._assetfileButton.deleteLater()
		butt = note_widgets.LinkedAssetfileButton(self)
		butt.clicked.connect(self.NoteApp.play)
		self.gui._row4_noteContent_vLayout.addWidget(butt)
		self._assetfileButton = butt
		self._assetfileButton.hide()

	def _addAttachmentButton(self, index):
		self._nag('')
		butt = note_widgets.ThumbnailButton(self)
		self.gui.noteAttachmentsWidget.layout().addWidget(butt)
		self.picture_boxes.append(butt)
##		butt.signal_delete_attachment.connect(lambda: self.editAttachment.emit('delete_attachment'))
##		butt.signal_revert_annotations.connect(lambda: self.editAttachment.emit('revert_annotations'))
##		butt.signal_save_annotated_image.connect(lambda: self.editAttachment.emit('save_annotated_image'))
		butt.signal_saveAnnotations.connect(self.signal_saveAnnotations)
		butt.signal_deleteAttachment.connect(self.signal_deleteAttachment)
		butt.signal_revertAnnotations.connect(self.signal_revertAnnotations)
		butt.hide()
		butt.setToolTip('pictureBox_%i'%index)
		butt.setObjectName('pictureBox_%i'%index)


	def __gui_state(): pass

	def cancelWriting(self):
		self._log.debug('Cancel writing note')
		self.set_create_note_mode('read_note', 'NoteEditArea.cancelWriting')
		self.note_signal.emit('refresh_context',{})


	def _setStepFromSubject(self, text):
		self._nag('')
		stepCombo = self.gui.combo_step
		firstword, step = self.NoteApp._get_step_from_text(text, stepCombo.data)

		if step and stepCombo.currentText().lower() != step['code']:
			stepCombo.set_value(step['code'], blockSignals=True)
			originalPalette = stepCombo.palette()

# bug #993823: can't position stepCombo popup correctly
##			#self.pipup = note_widgets.show_popup_message2(
##			   self, 'step', 'Auto-set step', timeout=750, move_to2=stepCombo)
			self.gui._label_step.setStyleSheet('color:yellow')
			stepCombo.setStyleSheet('color:yellow')
			QtCore.QTimer.singleShot(1000, lambda: self.gui._label_step.setStyleSheet(''))
			QtCore.QTimer.singleShot(1000, lambda: stepCombo.setStyleSheet(''))


	def __load(): pass

	def _doLoadForm(self, note):
		self._log.info(u"_doLoadForm: '%s'" % note['code'])
		# hide email button
		self.gui._row7_sendMail.hide()

		# Disable note form if current note belongs to an inactive project,
		# or of it is closed. Not sure if this works
		if note_init.DISABLE_INACTIVE_PROJECTS \
	       and 'project' in note \
	       and note['project']['status'].lower() not in ('active', 'test'):
			self._log.debug('   Note belongs to inactive project; disable form')
			vis.setFormDisabled(self, True)
		elif not note or note['closed']:
			self._log.debug('   Note is closed; disable form')
			vis.setFormDisabled(self, True)
		else:
			if not self.isEnabled():
				self._log.debug('   Note is open; enable form')
			vis.setFormDisabled(self, False)

		# ----------------------------------------------------------------------

		# Appearently note has replies, but they have not been loaded, so do it now.
		# Doing this inside gui is silly, perhaps
		if note.get('reply_count') and 'replies' not in note:
			self._log.debug('Note has %i replies; fetch from db' % len(note['reply_count']))
##			reply_count = note['reply_count']
			note = self.NoteApp.find_one(note['id'], joinedload=['replies'])
			note = note.extract()
##			note['reply_count'] = reply_count

		# ----------------------------------------------------------------------

##		if self.creating_something=='note':
##			self.set_create_note_mode('create_note', 'load_note_in_form 1')
##			self.gui.f_note_id.setText('fuck no')
##		else:
		# Set values on debug widgets
		self.gui.f_note_id.setText(str(note['id'])) # QtGui.QApplication.processEvents()
		self.set_create_note_mode('read_note', caller='NoteEditArea.load_note_in_form 1') # uh

		# ----------------------------------------------------------------------

		# Set text in subject/content widgets
		for k, v in note.items():
			if k=='created_at' and isinstance(v, dt.datetime):
				v = v.strftime('%a, %b %d')

			field = getattr(self.gui, 'f_'+k, None)
			if k =='subject':
				field = self.gui.f_subject_edit
			if k =='content':
				field = self.gui.f_content_edit
			if field:
				qth.setValue(field, v, blockSignals=True)

		# ----------------------------------------------------------------------
		# Set step/type/status button icons are defined in different ways
		self._refreshStatusTypeStepButtons(note)

		# ----------------------------------------------------------------------
		# Show/hide widgets for replies and attached images
		self.load_replies(note.get('replies',[]))
		self._load_images(note)

		# show hide buttons for linked entities (Version, Assetfile)
		if note.get('versions'):
			if len(note['versions'])>1:
				warnings.warn('Note is connected to more than 1 version')
				self._log.warn('Note is connected to more than 1 version')
			self._versionButton.load(note['versions'][0])
		else:
			self._versionButton.clear()

		if note.get('assetfiles'):
			if len(note['assetfiles'])>1:
				warnings.warn('Note is connected to more than 1 assetfiles')
				self._log.warn('Note is connected to more than 1 assetfiles')
			self._assetfileButton.load(note['assetfiles'][0])
		else:
			self._assetfileButton.clear()

	@property
	def _note_values(self):
		if self.NoteApp.context:
			return self.NoteApp.context.current_note


	def load_replies(self, replies):
		self._log.debug('')

		# -------------------------------------------------------------
		def _add_replybox(self):
			self._log.debug('')
			replybox = note_sidepanel__refactor.ReplyWidget(self)

		# Add reply boxes as needed, depending on the number of replies to
		# currently loaded note. From this point on, those boxes will be reused,
		# and we'll ionly add more boxes when we get a not ethat has ane ven larger
		# number of replies.
		if len(replies)>len(self.reply_boxes):
			for i in range(len(replies)-len(self.reply_boxes)):
				#_add_replybox(self)
				box = note_sidepanel__refactor.ReplyWidget(self)
				#box.gui.f_content.setStyleSheet('background-color: pink;')
				lay = self.gui._row8_replyBoxes.layout()
				lay.addWidget(box)
				self.reply_boxes.append(box)

		# first hide and clear reply boxes
		for box in self.reply_boxes:
			box.hide()
			box.gui.f_content.setText('')

		# then show those that we need and fill
		for i, reply in enumerate(replies):
			self.reply_boxes[i].show()
			gui = self.reply_boxes[i].gui
			gui.f_author.setText(reply['author']+'   ')
			gui.f_created_at.setText(reply['created_at'].strftime('%b %d'))
			gui.f_note_id.setText(str(reply['note_id']))
			gui.f_id.setText(str(reply['id']))
			gui.f_content.setText(reply['content'])


	def clearNoteEdit(self, force_refresh_gui=False):
		self._log.info('Clear NoteEdit')
		# Call loadNote-Form which will check for unsaved changes first. It will no
		# do more, since we're not passing any context
		if not force_refresh_gui:
			if not self.NoteApp.context:
				pass
			else:
				# this will fail:
				self.loadNoteForm('CLEAR_GRID')

		context = self.NoteApp.context
		if context and context._open_notes:
			raise Exception('context has notes')

		for k, v in self.gui.__dict__.items():
			if k.startswith('f_'):
				qth.setValue(v, None, blockSignals=True)

		if context and context.entity:
			qth.setValue(self.gui.f_task_id, context.id, blockSignals=True)
			if context._notes:
				# no notes shown in gui, but does in fact have closed notes
				self.set_create_note_mode('no_visible', 'NoteEditArea.clearNoteEdit 1')
			else:
				self.set_create_note_mode('no_notes', 'NoteEditArea.clearNoteEdit 1')
		else:
			qth.setValue(self.gui.f_task_id, '', blockSignals=True)
			self.set_create_note_mode('no_entity', 'NoteEditArea.clearNoteEdit 1')
		self.load_replies([])


	def _refreshStatusTypeStepButtons(self, note):
		self._nag('')
		self.gui.stepStatusTypeButtonsWidget.refreshMenus(note)

	def __create(): pass

	def add_note(self):
		self._log.info('')
		cntx = self.NoteApp.context
		state = self.NoteApp.state
		#parent_page = self.NoteApp._parent_app.page()

		self.set_create_note_mode('create_note', 'NoteEditArea.add_note')

		# Select the appropiate step in step combo
		if cntx.entity_type in ('Version', 'Assetfile', 'Task'):
			combo_steps = [x['code'].lower() for x in self.gui.combo_step.data]
			if cntx.entity_type=='Assetfile': # Assetfile.type/step
				step = cntx.entity['type'].lower()
			elif cntx.entity_type in ('Task', 'Version'):
				step = cntx.entity['step'].lower()
			else:
				step = ''

			if step:
				if step=='rendertest':
					# qvisten hack
					step = 'render'
				if step not in combo_steps:
					step = ''
			self.gui.combo_step.set_value(step)

			state['combo_steps-get'] = combo_steps
			state['combo_current_step'] = step


	def add_reply(self):
		self._log.info('')
		self.gui.add_reply_textedit.setFocus(True)
		scroll = self.gui._scrollArea.verticalScrollBar()
		scroll.setSliderPosition(scroll.maximum())

	def __save(): pass

	def updateNote(self, key, value, caller=''):
		self._log.info('update'+'Note called by %s' % caller)
		assert self.STATE != 'create_note'
		data = {'id': self._note_values['id'],
		        key: value}
		self.set_create_note_mode('read_note')
		note = self.NoteApp.SAVE(**data)
		##except Exception as err:
		##	self.NoteApp.show_error(err)
		##	self.NoteApp.raise_exception(err)

	def saveNote(self,
		          ##creating_new2 = 'WHAT THE FUCK',
		          ##type = qshot.NULL,
		          ##status = qshot.NULL,
		          ##step = qshot.NULL,
		          ##set_focus_to_grid = None,
		          ##set_focus_to_new_note = True,
		          caller = ''):
		self._log.info('save'+'Note called by %s' % caller)
		##self.JUST_SHUT_THE_FUCK_UP = True
##		data = {'type': type,
##				'step': step}

		gui = self.gui

		creating_new_note = self.STATE=='create_note'
		if not creating_new_note:
			#raise qshot.DebugError('saveNote, not update')
			### Update existing note
			### Todo: There's no real reason to go through form.saveNote when
			### updating it - we only need to collect values fron the gui when
			### creating a new one

			# This is NOT called when step/status/type - we call updateNote directly then
			#changing method may be called when user changes the type, status or
			## step menus, or when editing the subject and/or content
			##if type is not qshot.NULL:
			##	data['type'] = type
			##elif status is not qshot.NULL:
			##	data['status'] = status
			##elif step is not qshot.NULL:
			##	data['step'] = step
			##else:
			data = {'id': self._note_values['id'],
			        'subject': gui.f_subject_edit.text(),
			        'content': gui.f_content_edit.toPlainText()}

			self._log.debug('Call NoteApp.save - editing existing note')

			self.set_create_note_mode('read_note')
			try:
				note = self.NoteApp.SAVE(**data)
			except Exception as err:
				self.NoteApp.show_error(err)
				self.NoteApp.raise_exception(err)
		else:
			data = {'author':    qshot.LoggedInUser.name.capitalize(),
			        'link_type': self.NoteApp.context.entity_type,
			        'link_ids':  self.NoteApp.context['id'],
			        'subject':   self.DADDY.newNoteBox.f_subject.text(),
			        'content':   self.DADDY.newNoteBox.f_content.toPlainText(),
			        'step':      gui.combo_step.get_value()}

			if not data['subject'] and not data['content']:
				QtGui.QMessageBox.warning(self, "Nothing to save",
								          "Please enter some text", QtGui.QMessageBox.Ok)
				return

			# Get status, type, step from gui combo/radioButtons
			# These widgets are only visible when creating new notes
			if gui.button_type_sticky.isChecked():
				data['type'] = 'sticky'
			elif gui.button_type_info.isChecked():
				data['type'] = 'comment'
			else:
				data['type'] = 'todo'

			# Get available steps for current note. This changes depending on what
			# the linked entity is. (Should move this to app)
			all_steps_hack = gui.combo_step.data

			self._log.debug('Call NoteApp.save - creating new note')
			self.set_create_note_mode('saving_note')
			try:
				note = self.NoteApp.create(auto_create_tasks=True,
				                           all_steps_hack=all_steps_hack, **data)
			except Exception as err:
				# Restore state to create_note, so that gui isnt left disabled
				self.set_create_note_mode('create_note')
				self.NoteApp.show_error(err)
				self.NoteApp.raise_exception(err)

# Dec 2, 2015
##		# Usually we always load the saved note, but if user is leaving...
##		if inject:
##			note_data = note.extract()
##			self.DADDY.GRID.inject2([
##			    (note.id, 'subject', note.subject),
##			    (note.id, 'content', note.content),
##			    (note.id, 'step', note.step),
##			    (note.id, 'created_at', note.created_at),
##			    (note.id, 'author', note.author)])
##			return

		self.set_create_note_mode(False, 'NoteEditArea.save_note', hide_reply_boxes=True)

		if creating_new_note:
			self.DADDY.newNoteBox.f_subject.setFocus()
			self._after_save_new_note(note)
		else:
			self.DADDY.set_focus_to_grid()

		##self.JUST_SHUT_THE_FUCK_UP = False


	def _after_save_new_note(self, note):
		"""
		Add the note that was created to those displayed
		TODO: Should use standardized inject method"""
		self._log.debug('')
		current_notes = self.DADDY.GRID.ENTITY_LIST2

		for i, note_data in enumerate(current_notes):
			if note_data['id'] == note.id:
				current_notes[i] = note.extract()
				self.NoteApp.context.set_current_note(current_notes[i])
				break
		else:
			raise Exception('skjskdjskjd')

# Dec 2, 2015
##		if self.is_note_page or self.config_page['page_type']=='Note':
##		 reload notes in main grid
##		self.DADDY.GRID.reload()
##		self.signal_note_saved.emit([note.id], '_reload_grid_after_save')
##	else:
##			 reload notes sin Note Panel's grid
##			if self.config_page['page_type']=='Note':
##				self.signal_request_parentgrid_reload.emit(note.id)
##			else:
		self.DADDY.newNoteBox.reset()
		#self.DADDY.GRID.load_notes(current_notes, selectRows=[note.id])
##		if not self.JUST_SHUT_THE_FUCK_UP:
##			self.DADDY.GRID.select_rows_by_id([note.id])

		if not note.step:
			self._highlightStepNotSet(note)
		else:
			# hide step warning if it happens to be showing
			if self.popups['step']\
			   and self.popups['step'].text()=='Warning: Pipeline step (task) not set':
				self.popups['step'].hide()
				self.popups['step'].deleteLater()
				self.popups['step'] = None

		# no need, this is done when self.DADDY.GRID.load_notes selects
		# a note and signal is emitted:
		##self.load_note_in_form(note.extract())

	def _highlightStepNotSet(self, note):
		self._log.debug('')
		note_widgets.show_popup_message(self, 'step',
				                        'Pipeline step not set')
		def highlightStepButton():
			menu = self.gui.button_step
			menu.setFlat(True)
			menu.setStyleSheet('')
			menu.parent().setStyleSheet('')


# can't get highlight to show on stepButton. Very annoying
##			menu.setIcon(qicons.balls.red.QIcon)
##			menu.parent().setStyle-Sheet('background-color:darkMagenta;')
			menu.setFlat(False)
			menu.setStyleSheet(('background-color: rgb(1,222,0);'
						        'border: 1px solid red;'))
			QtCore.QTimer.singleShot(1000, highlightStepButton)

			# highlight new rows
			rows = self.DADDY.GRID.view().getRows()
			for row in self.DADDY.GRID.view().getRows():
				if row.internalPointer().getCell('id').get('value')==note.id:
					self.DADDY.GRID.data().highlightRows([row])


	def saveReply(self, refresh_context=True, caller=''):
		# When switching note or entity selection, this is called from checkForUnsavedChanges
		current_node_id = self._note_values['id']
		self._log.info("Save reply on note '%s' - caller: '%s'" \
				      % (self.NoteApp.context._note_text(), caller))
		caller += ' > form.saveReply'

		reply_text = self.gui.add_reply_textedit.toPlainText()
		if not reply_text:
			return

		def replySavedCallback(reply):
			self._log.debug('replySavedCallback')
			self.gui.add_reply_textedit.setText('')
			self.DADDY.set_focus_to_grid()
			self.set_create_note_mode('read_note')

			# Scroll to bottom to ensure that new reply box is visible. This is
			# annoying when widget already IS visible, so should improve this
			scroll = self.gui._scrollArea.verticalScrollBar()
			scroll.setSliderPosition(scroll.maximum())

		self.set_create_note_mode('read_note')
		self.NoteApp.save_reply(current_node_id,
				                reply_text,
				                refresh_context = refresh_context,
				                callback = replySavedCallback if refresh_context else None,
				                caller = caller)


	def cancel_add_reply(self):
		self._log.debug('Cancel adding reply')
		self.gui.add_reply_textedit.setText('')
		self.set_create_note_mode(False, 'cancel_add_reply')
		self.DADDY.GRID.view2().setFocus()

	def __attachments(): pass

	def _load_images(self, note):
		self._nag('')
		for box in self.picture_boxes:
			box.hide()

		if note and note['attachment']:
			if isinstance(note['attachment'], basestring):
				try:
					note['attachment'] = eval(note['attachment'])
				except:
					# only happened during debug
					pass
			for i, attached in enumerate(note['attachment']):
				if i == len(self.picture_boxes):
					# we've run out of boxes; add another one
					self._addAttachmentButton(i)
				button = self.picture_boxes[i]
				button.setThumbnail(attached, note['attachment'])
##				#print i, Path(attached[-1]['thumbnail_path']).exists(), str(button).split(' ')[-1][:-1], attached[-1]['thumbnail_path']
##				pixmap = QtGui.QPixmap(attached[-1]['thumbnail_path'])
##				button.THUMBNAIL = attached
##				button.THUMBNAILSSSS = note['attachment']
##				button.PIXMAP = pixmap
##				button.resizeThumbnail()
##				button.setIcon(QtGui.QIcon(pixmap))
				button.show()
				self.gui.noteAttachmentsWidget.show()
##				self.gui.noteAttachmentsWidget.setStyle-Sheet('background-color:green')
##			self._log.debug('Showed %i attachments' % len(note['attachment']))
		else:
			self.gui.noteAttachmentsWidget.hide()

	def __misc(): pass

	def is_writing_reply(self):
		self._nag('')
		return self.gui.add_reply_textedit.isVisible()


	def __shit():pass

	def _debug_info(self, detailed=True):
		#note = self._note_values.copy()
		#del(note['project'], note['thumbnail'])
		errlog = {'ERRLOG:current_note':    self._note_values['ID'],
				  #'ERRLOG:current_note_id': self._note_values['id'],
				  'ERRLOG:noteBox_subject': self.gui.f_subject.toPlainText(),
				  'ERRLOG:noteBox_content': self.gui.f_content.toPlainText()}
		if detailed:
			errlog.update(self.DADDY._debug_info(detailed=False))
		return errlog

def get_link_type(entity):
	entity_type = entity['entity_type']
	if entity_type in ('Cut', 'Version'):
		step_type = 'Shot'
	elif entity_type == 'Note':
		step_type = entity['linked_entity_type']
	elif entity_type in ('Task', 'Assetfile'):
		step_type = entity['link_type']
	else:
		step_type = entity['entity_type']
	return step_type



class Emailer(object):
	def __init__(self, parent):
		self.parent = parent
		self.gui = parent.gui
		self.gui.button_show_mail.setIcon(qicons.actions.mail.QIcon)
		self.mailWidget = self.gui._row7_sendMail

		self.mailWidget.hide()
		self.gui.spinnerWidget.hide()

		self.gui.button_show_mail.clicked.connect(self.showMailWidget)
		self.gui.button_send_mail.clicked.connect(self.sendMail)

	def showMailWidget(self):
		self.mailWidget.show()
		self.mailWidget.setEnabled(True)

		from qshot.api._base import resolve_one_entity

		note = resolve_one_entity('Note', self.parent._note_values)
		recipients = {}
		for t in note.tasks:
			recipients.update(dict((usr.id,usr) for usr in t.users))
		recipients = sorted(recipients.values(), key=lambda x: x.shortname)
		names = [usr.shortname for usr in recipients if usr.email]
		# Add current user to list of recipients
		if qshot.LoggedInUser.user.shortname not in names:
			names.append(qshot.LoggedInUser.user.shortname)
		self.gui.email_recipients.setValue(names)
		#mail.send_note_mail(self._note_values)

	def sendMail(self):
		"""
		Send a mail to given recipients containing the current note's contents, and
		(otionally) and extra `comment`.

		A similar method exists on the Note App, but this adds additional gui
		feedback, and uses QThread to avoid gui hangs, and success and error
		callbacks."""
		try:
			recipients = self.gui.email_recipients.getValue(error_level='crritical')
		except Exception as err:
			QtGui.QMessageBox.warning(self.parent,
				                       'Error', err.message,
			                           QtGui.QMessageBox.Ok)
			return

		if not recipients: # merge to notes
			QtGui.QMessageBox.critical(self.parent,
				                       'Error', 'Please add recipients',
				                       QtGui.QMessageBox.Ok)
			return

		self._sendingMail(True)
		import qshot.api.mail as mail
		thread = mail.send_note_mail(self.current_note,
		                             recipients,
		                             comment = self.gui.email_comment.text(),
		                             qt_widget = self.parent,
		                             callback = self._onMailSent,
		                             error_callback = self._onMailSendError)
		self.parent.NoteApp._threads.append(weakref.proxy(thread))

		comment = self.gui.email_comment.text()

	@property
	def current_note(self):
		assert self.parent._note_values['id'] == self.parent.NoteApp.context.current_note['id']
		return self.parent.NoteApp.context.current_note

	def _sendingMail(self, state):
		self._restoreTimer = QtCore.QTimer.singleShot(5000, lambda: self._sendingMail(False))
		for widget in ('label_email_to', 'email_recipients', 'email_comment',
				       'button_send_mail'):
			getattr(self.gui, widget).setDisabled(state)
		if state:
			self.gui.spinnerWidget.show()
			self.gui.spinnerWidget.startAnimation()
		else:
			self.gui.spinnerWidget.hide()
			self.gui.spinnerWidget.stopAnimation()

	def _onMailSent(self):
		self.mailWidget.hide()
		self.gui.email_comment.setText('')
		self._sendingMail(False)

	def _onMailSendError(self, error): # merge to notes
		self._sendingMail(False)
		QtGui.QMessageBox.critical(self.parent, 'Error', repr(error),
		                           QtGui.QMessageBox.Ok)



def _debugWidget(parent, app):
	dbw = parent.debugWidget = QtGui.QWidget(parent)
	parent.gui._scrollAreaWidgetContents.layout().insertWidget(0, dbw)
	lay = QtGui.QHBoxLayout(dbw)
	dbw.setContentsMargins(0,0,0,0)
	lay.setContentsMargins(0,0,0,0)
	dbw.setFixedHeight(20)

	dbw.button_reload = parent.NoteApp.build_reload_button()
	lay.addWidget(dbw.button_reload)
	# parent.parent().parent() <qshot.gui.pages._stuff.EntityPage_mainWidget object at 0x0D1D87B0>
	dbw.button_wing = parent.NoteApp.build_wing_button()
	lay.addWidget(dbw.button_wing)

	#logqtw.FlatHoverButt2(parent, '',
	#                      clicked=lambda: app.execute_command('show_logwindow'),
	#                      icon=qshot.ROOT_EXTERNAL+ '/logview/atagar.com__section_devLog.png')
	dbw.button_logWindow = \
		qtw.PushButton(parent, flat=True, fixedSize=(22, 22),
		               icon = qicons.Icon(qshot.ROOT_EXTERNAL+ '/logview/atagar.com__section_devLog.png').getQIcon(),
		               clicked = lambda: parent.note_signal.emit('show_logwindow', {}),
		               APP = app,
		               parentLayout=lay)

	dbw.button_restart = \
		qtw.PushButton(parent, flat=True, fixedSize=(30, 16),
		               icon = qicons.actions.undo_grey_16.getQIcon(),
		               clicked = lambda: parent.note_signal.emit('restart_app', {}),
		               APP = app)
	lay.addWidget(dbw.button_restart)

	lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                          QtGui.QSizePolicy.Minimum))

	lay.addWidget(parent.gui.combo_state)