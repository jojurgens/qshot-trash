import os, sys
import datetime as dt
import warnings
import six

import qshot
from qshot import loggers
from qshot import constants as c
from qshot.qt import QtCore, QtGui
import qshot.entities.note as note_init
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.api.note as api_note
import qshot.entities.note.note_gui_visibility as vis
import qshot.entities.note._base_classes as _base_classes
import qshot.entities.note.widgets as note_widgets
import qshot.entities.note.widgets.email as email_widget
import qshot.entities.note.widgets.attachments as attachment_widgets
import qshot.entities.note.widgets.crap as crap_widgets
import qshot.entities.note.widgets.new_note as new_note

_NOTES_LOGNAME = note_init._getLogName(__file__)

if qshot.TYPE_CHECKING:
	from .note_sidepanel import NoteWidget
	from qshot.entities.note.note_application import NoteGuiApp
	from qshot.gui.pages.page_config import PageConfig
	from qshot.entities.note.ui import note5_ui

_REPLIES_HTML = True

class NoteFormController(object):
	"""
	Exposes methods to panel widget and app. This should be the only
	class that calls form class, but lots of cleaning remains. It's a bit
	confusing actually, so possibly merge NoteFormController and NoteEditArea
	back together again
	"""

	_log = loggers.getLogger(_NOTES_LOGNAME+'.NoteFormController')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __init__(self, parent, APPX, daddy, config_page):
		# type: (NoteWidget, NoteGuiApp, QtGui.Qidget, PageConfig) -> None
		"""Inited by NoteWidget._build_editbox()"""

		self._log.debug('NoteFormController')
		self._form = NoteEditArea(parent, APPX, daddy, config_page)
		gui = self._form.gui # type: note5_ui.Ui_Form
		if not qshot._DEBUG24:
			self.fuckDirty = False
		self.NoteApp = qshot.core.connect_to_app2(self, APPX, 'NoteFormController')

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

	def _onEditingStuff(self, what):
		""" Triggered by various editing signals on
		`gui.f_subject_edit`, `gui.f_content_edit`, `gui.add_reply_textedit`.
		"""
		self._nag(what)
		self._form.gui.button_save_new_note.setMinimumWidth(60)
		self._form.gui.button_cancel.setMinimumWidth(60)
		if not qshot._DEBUG24:
			self.fuckDirty = what
		if not self.NoteApp.context or not self.NoteApp.context.current_note:
			return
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
		self._log.nag("Load Form - caller: '%s'" % caller)
		form = self._form
		if self.checkForUnsavedChanges():
			return
		if context == 'CLEAR_GRID':
			return
		form._doLoadForm(context.current_note)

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

if qshot.TYPE_CHECKING:
	from qshot.entities.note.note_application import NoteApplication, NoteGuiApp


class NoteEditArea(_base_classes._NoteEditArea_base):
	note_signal = QtCore.Signal(str, dict)

	_log = loggers.getLogger(_NOTES_LOGNAME+'.NoteEditArea')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __init__(self, parent, APPX, daddy, config_page):
		super(NoteEditArea, self).__init__(parent)
		self._log.debug('')
		self.setObjectName('NoteEditArea')

		self.NoteApp = qshot.core.connect_to_app2(
			self, APPX, 'NoteEditArea'
		) # type: NoteGuiApp

		self.config_page = config_page
		self.DICT = self.__dict__
		self.DADDY = daddy
		self.widgets = {}
		del(config_page, parent, daddy)

		self.popups = {
			'step': None,
			'subject_length_warning': None
		}

		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.is_note_page = not isinstance(self.DADDY, note_sidepanel.NoteWidget)

		self.editing_something = None
		self.reply_boxes = [] # type list[new_note.ReplyWidget]
		self.DICT = self.__dict__

		self.buildPanel()
		self._connectSignals()

	def buildPanel(self):
		self._log.debug('')
		import qshot.entities.note.ui.note5_ui as ui # avoid circular
		self.gui = gui = ui.Ui_Form()
		gui.setupUi(self)

		# Remove some debug colors used in ui file
		for w in (
			gui.noteAttachmentsWidget_placeholder,
			getattr(gui, '_replyBoxes_placeholder', None),
			gui.attachedFilesWidget
		):
			if w:
				w.setStyleSheet('')

		# Remove some debug colors used in ui file
		for w in (
			gui._label_step,
			gui.combo_step,
			gui.noteAttachmentsWidget_placeholder,
			getattr(gui, '_replyBoxes_placeholder', None),
		):
			if w:
				w.hide()

		self.setContentsMargins(0,0,0,0)
		self.gui.combo_step.view().setMinimumWidth(100)
		# Hide this for now. Have a fix for it in another branch...

		self.picture_boxes = []
		self._addVersionButton()
		self._addAssetfileButton()

		for i in range(5):
			self._addAttachmentButton(i+1)

		# Set up button menus (menu_status, menu_type, menu_step)
		buttWidget = self.gui.stepStatusTypeButtonsWidget
		buttWidget._setupButtonMenus(self.config_page['page_type'],
		                             self.gui.button_status, self.gui.button_type,
		                             self.gui.button_step)
		buttWidget.menuValueChanged.connect(
		    lambda key, value: self.updateNote(key, value, 'ButtonMenu'))

		self._nag('')
		for toolButt, junior in ((self.gui.button_toolsMenu, False), (self.gui.button_toolsMenu2,True)):
			menu = note_widgets.CopyPasteMenu(self, self.NoteApp, junior)
			toolButt.setMenu(menu)
			toolButt.setFlat(True)
			toolButt.setIcon(qicons.actions.hammer_wrench.getQIcon())

		gui._row4_noteContent.requestResize.connect(
			lambda: [box.resizeThumbnail() for box in self.picture_boxes])

		for typ in ('info','sticky','todo'):
			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(os.path.dirname(__file__)+'/ui/%s.png'%typ))
			getattr(gui, 'button_type_'+typ).setIcon(icon)
		gui.button_screenGrab.setIcon(qicons.film.camera_negative.getQIcon())

		if hasattr(gui, 'combo_state'):
			gui.combo_state.currentIndexChanged.connect(
				lambda x: self.set_create_note_mode(
					state=qth.getComboValue(gui.combo_state),
					caller='gui.combo_state.currentIndexChanged',
				)
			) # type: ignore

		# make dicts of all widgets in gui
		# We dont need this, but good for debugging (maybe)
		for name, widget in gui.__dict__.items():
			if type(widget) not in (crap_widgets._NoteWidget, QtGui.QWidget, QtGui.QFrame)\
			   and not name.startswith('xx_')\
			   and not isinstance(widget, (QtGui.QScrollArea,
						                   QtGui.QHBoxLayout, QtGui.QVBoxLayout,
										   crap_widgets._NoteScrollArea,
										   attachment_widgets.DroppableFrame,)):
				self.widgets[name] = widget

		# set stylesheet on edit widgets (subject QLineEdit, content AutoSizeEdit)
		gui._row4_noteContent.setStyleSheet(note_init.CSS['textEditFrame'])
		gui.css_inheritance_driving_me_crazy.setStyleSheet(note_init.CSS['textWidgets'])
		gui.f_content_edit.setStyleSheet(note_init.CSS['textWidgets'])
		gui.add_reply_textedit.setStyleSheet(note_init.CSS['textWidgets'])
		if hasattr(gui, 'scrollArea'):
			gui.scrollArea.hide() # debug box

		# ---------------------------------------------------------------------

		# Email Widget
		self.emailForm = email_widget.EmailForm(self, self.NoteApp)
		lay = self.gui._scrollAreaWidgetContents.layout()
		lay.insertWidget(7, self.emailForm)
		self.emailForm.hide()

		self.gui.button_show_mail.setIcon(qicons.actions.mail.QIcon)
		self.gui.button_show_mail.clicked.connect(
		    lambda: self.set_create_note_mode('email'))
		self.gui.attachedFilesWidget.openAttachedFile.connect(
			self.NoteApp.open_attached_file)

	def _connectSignals(self):
		gui = self.gui
		gui.button_save_edited_note.clicked.connect(
			lambda *x: self.saveNote()) # set_focus_to_grid=True))
		gui.button_save_new_note.clicked.connect(lambda *x: self.saveNote())
		gui.button_cancel_edit_note.clicked.connect(lambda *x: self.cancelWriting())
		gui.button_cancel.clicked.connect(lambda *x: self.cancelWriting())
		gui.button_reply_save.clicked[bool].connect(lambda: self.saveReply())
		gui.button_reply_cancel.clicked[bool].connect(self.cancel_add_reply)

		emit = self.note_signal.emit
		gui.button_reopen_note.clicked[bool].connect(lambda: emit('openNote', {}))
		gui.button_close_note.clicked[bool].connect(lambda: emit('closeNote', {}))

	def set_create_note_mode(self, state, caller='', hide_reply_boxes=False):
		if isinstance(caller, bool):
			raise TypeError('caller')
		if state!='add_reply':
			self._log.debug("set_create_note_mode - state='%s', caller='%s'" % (state, caller))

		if not state:
			if self._note_values:
				state = 'read_note'
			elif self.NoteApp.context.entity:
				state = 'no_notes'
			else:
				state = 'no_entity'

		if state == 'read_note' and self._note_values:
			hide_attached_files = self._note_values.get('attached_files') in (None, [])
		else:
			hide_attached_files = True

		vis.set_create_note_mode(self, state, hide_reply_boxes, hide_attached_files)

	def _addVersionButton(self):
		self._nag('')
		butt = attachment_widgets.LinkedVersionButton(self, self.NoteApp)
		butt.linkButtonSignal.connect(lambda *x: self.note_signal.emit(*x))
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
		butt = qshot.entities.note.widgets.attachments.LinkedAssetfileButton(self, self.NoteApp)
		butt.clicked.connect(self.NoteApp.play)
		self.gui._row4_noteContent_vLayout.addWidget(butt)
		self._assetfileButton = butt
		self._assetfileButton.hide()

	def _addAttachmentButton(self, index):
		self._nag('')
		butt = attachment_widgets.ThumbnailButton(self)
		self.gui.noteAttachmentsWidget.layout().addWidget(butt)
		self.picture_boxes.append(butt)

		butt.thumbnailButtonSignal.connect(self.note_signal)
		butt.hide()
		butt.setToolTip('pictureBox_%i'%index)
		butt.setObjectName('pictureBox_%i'%index)

	if qshot._NAVIGATION_HELPER:
		def __gui_state(self): pass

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

			self.gui._label_step.setStyleSheet('color:yellow')
			stepCombo.setStyleSheet('color:yellow')
			QtCore.QTimer.singleShot(1000, lambda: self.gui._label_step.setStyleSheet(''))
			QtCore.QTimer.singleShot(1000, lambda: stepCombo.setStyleSheet(''))

	if qshot._NAVIGATION_HELPER:
		def __load(self): pass

	def _doLoadForm(self, note):
##		try:
##			fuckThis = self.parent().parent().parent().parent().parent().parent().parent()
##			fuckThis.setUpdatesEnabled(False)
##			fuckThis.resize(fuckThis.width()+1, fuckThis.height())
##		except:
##			pass
		if note:
			self._log.debug2(u"_doLoadForm note: '%i/%s'" % (note['id'], note['code']))
		else:
			self._log.debug2(u"_doLoadForm note: None")
			self.clearNoteEdit(force_refresh_gui=False, caller='_doLoadForm')
			return

		# Disable note form if current note belongs to an inactive project,
		# or of it is closed. Not sure if this works
		if (note_init.DISABLE_FORM_ON_CLOSED_NOTES
	       and 'project' in note
	       and note['project']['status'].lower() not in ('active', 'test')):
			self._log.debug('   Note belongs to inactive project; disable form')
			vis.setFormDisabled(self, True)
		elif (note_init.DISABLE_FORM_ON_INACTIVE_PROJECTS
		      and (not note or note['closed'])):
			self._log.debug('   Note is closed; disable form')
			vis.setFormDisabled(self, True)
		else:
			vis.setFormDisabled(self, False)

		# ----------------------------------------------------------------------

		# Appearently note has replies, but they have not been loaded, so do it now.
		# Doing this inside gui is silly, perhaps
		if note.get('reply_count') and 'replies' not in note:
			self._log.debug('Note has %i replies; fetch from db' % note['reply_count'])
			##note = self.NoteApp.find_one(note['id'], joinedload=['replies'])
			from qshot.sql.model import Note
			note = Note.find_one(Note.id==note['id'], joinedload=['replies'])
			note = note.extract()

		# ----------------------------------------------------------------------

		# Set values on debug widgets
		if hasattr(self.gui, 'f_task_id'):
			self.gui.f_note_id.setText(str(note['id'])) # type: ignore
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
				if k=='closed_by':
					if note['closed_by']:
						# text normally like this: 'Jo, 2024-06-25 19:15:12'
						who = note['closed_by'].split(',')[0]
						when = dt.datetime.strptime(note['closed_by'].split(', ')[1], '%Y-%m-%d %H:%M:%S')
						# Show time if closed within last week, year if not closed THIS year
						if when > dt.datetime.now() - dt.timedelta(days=7):
							# closed by X - Monday, April 12 - 18:22
							text = 'Closed by %s\n%s' % (
								who, when.strftime('%A, %B %d - %H:%M')
							)
						elif when.year != dt.datetime.now().year:
							text = 'Closed by %s\n%s' % (who, when.strftime('%B %d, %Y'))
						else:
							text = 'Closed by %s\n%s' % (who, when.strftime('%A, %b %d'))
					else:
						text = ''
					qth.setValue(field, text)
				else:
					qth.setValue(field, v, blockSignals=True)

		# Set icons on step/type/status buttons
		self.gui.stepStatusTypeButtonsWidget.refreshMenus(note)

		# Load replies and show/hide widgets
		self._debug_info()
		self.load_replies(note.get('replies',[]))

		# Load and show/hide widgets for attachments and linked versions and gallery items
		self._loadAttachmentPreviews(note)
		self._loadVersionGalleryLinkButtons(note)

		# Load attached files, if any
		self.gui.attachedFilesWidget.setStuff(note)

##		fuckThis.setUpdatesEnabled(True)
##		QtGui.QApplication.instance().setUpdatesEnabled(True)

	def _loadVersionGalleryLinkButtons(self, note):
		self._versionButton.clear()
		self._assetfileButton.clear()

		# show hide buttons for linked entities (Version, Assetfile)
		if self.NoteApp.context.entity_type in ('Version', 'PlayItem'):
			# No point showing the button on versions, since that version is what is selected?
			## self._versionButton.loadAttachment(self.NoteApp.context.entity)
			#self._assetfileButton.hide()
			return

		elif self.NoteApp.context.entity_type in ('Shot', 'PlayItem'):
			if 'versions' not in note:
				try:
					raise qshot.exc.HandledError('that pesky note/versions bug just happened')
				except:
					qshot.RAISE_HELL('that pesky/note versions bug just happened')
					qshot.report_exception(level='warn')
			else:
				if len(note['versions'])>1:
					warnings.warn('Note is connected to more than 1 version')
					self._log.warn('Note is connected to more than 1 version')
				elif note['versions']:
					self._versionButton.loadAttachment(note['versions'][0])

		elif self.NoteApp.context.entity_type == 'Assetfile':
			self._assetfileButton.loadAttachment(self.NoteApp.context.entity)

		elif note.get('assetfiles'):
			# Versions are added as Gallery links, so make sure we dont make
			# both buttons visible.
			# Fixme: Showing gallery images, Rv/Vlc playback
			if len(note['assetfiles'])>1:
				warnings.warn('Note is connected to more than 1 assetfiles')
				self._log.warn('Note is connected to more than 1 assetfiles')
			self._assetfileButton.loadAttachment(note['assetfiles'][0], note['attachment'])

	@property
	def _note_values(self):
		if self.NoteApp.context:
			return self.NoteApp.context.current_note

	def load_replies(self, replies):
		self.gui.emptyReplyPlaceholder.setVisible(not replies)
		if _REPLIES_HTML:
			from qshot.lib.timedate import time_ago
			self.gui._row8_replyBoxes.hide()
			if replies:
				self._log.debug('Load %i replies' % len(replies))

				html = ''
				for rep in replies:
					datestr = rep['created_at'].strftime('%b %d').replace(' 0', ' ')
					if rep['created_at'].year != dt.datetime.now().year:
						datestr += ', %s' % rep['created_at'].year
					html += """
					<b>{author}</b> - {datestr}<br>
					<table><tr>
					    <td><img src=":/icons/transparent.png" width=16></td><td>{content}</td>
					</tr> </table>
					<br>
					<hr style="background-color: pink">
 					""".format(
						   datestr=datestr, **rep
					   )
				self.gui.repliesTextBrowser.setHtml(html)
				self.gui.repliesTextBrowser.show()
			else:
				self.gui.repliesTextBrowser.setHtml('')
				self.gui.repliesTextBrowser.hide()
		else:
			self.gui.repliesTextBrowser.hide()

			# -------------------------------------------------------------
			# Add reply boxes as needed, depending on the number of replies to
			# currently loaded note. From this point on, those boxes will be reused,
			# and we'll ionly add more boxes when we get a not ethat has ane ven larger
			# number of replies.
			if len(replies) > len(self.reply_boxes):
				for i in range(len(replies)-len(self.reply_boxes)):
					box = new_note.ReplyWidget(self, 'replyWidget%i' % i)
					lay = self.gui._row8_replyBoxes.layout()
					lay.addWidget(box)
					self.reply_boxes.append(box)

			# first hide and clear reply boxes
			for box in self.reply_boxes:
				box.hide()
				box.gui.f_content.setText('')

			# then show those that we need and fill
			self.setUpdatesEnabled(False)
			for i, reply in enumerate(replies):
				self.reply_boxes[i].loadReply(reply)

		self.setUpdatesEnabled(True)

	def resizeEvent(self, e):
		for box in self.reply_boxes:
			if box.isVisible():
				#box.adjustSizes(processEvents=False)
				pass

	def clearNoteEdit(self, force_refresh_gui=False, caller=''):
		self._log.debug('Clear NoteEdit')
		# Call loadNote-Form which will check for unsaved changes first. It will no
		# do more, since we're not passing any context
		if not force_refresh_gui:
			self.NoteApp.clear_context()

		context = self.NoteApp.context
		if context and context._open_notes:
			raise Exception('context has notes')

		for k, v in self.gui.__dict__.items():
			if k.startswith('f_'):
				qth.setValue(v, None, blockSignals=True)

		if context and context.entity:
			if hasattr(self.gui, 'f_task_id'):
				qth.setValue(self.gui.f_task_id, context.id, blockSignals=True)
			if context._notes:
				# no notes shown in gui, but does in fact have closed notes
				self.set_create_note_mode('no_visible', 'NoteEditArea.clearNoteEdit 1')
			else:
				self.set_create_note_mode('no_notes', 'NoteEditArea.clearNoteEdit 1')
		else:
			if hasattr(self.gui, 'f_task_id'):
				qth.setValue(self.gui.f_task_id, '', blockSignals=True)
			self.set_create_note_mode('no_entity', 'NoteEditArea.clearNoteEdit 1')
		self.load_replies([])
		self.emailForm.clear()

	if qshot._NAVIGATION_HELPER:
		def __create(self): pass

	def add_note(self):
		"""Call ``set_create_note_mode()`` in order to set visibility and enabled
		state of various widgets, fill the combos, and a bunch more."""
		self._log.info('')
		self.set_create_note_mode('create_note', 'NoteEditArea.add_note')

	def add_reply(self):
		self._log.info('')
		self.gui.add_reply_textedit.setFocus()
		scroll = self.gui._scrollArea.verticalScrollBar()
		scroll.setSliderPosition(scroll.maximum())

	if qshot._NAVIGATION_HELPER:
		def __save(self): pass

	def updateNote(self, key, value, caller=''):
		self._log.info('update'+'Note called by %s' % caller)
		assert self.STATE != 'create_note'
		data = {'id': self._note_values['id'],
		        key: value}
		self.set_create_note_mode('read_note')
		self.NoteApp.SAVE(**data)

	def saveNote(self, caller = ''):
		self._log.info('saveNote (called by %s)' % caller)

		gui = self.gui
		creating_new_note = self.STATE=='create_note'
		if not creating_new_note:
			self._log.debug('Editing existing note')
			if not self._note_values:
				raise Exception('No note loaded')

			# This is NOT called when step/status/type is changed - we call
			# `updateNote` directly then

		gui = self.gui
		creating_new_note = self.STATE=='create_note'
		if not creating_new_note:
			data = {
				'id': self._note_values['id'],
				'subject': gui.f_subject_edit.text(),
				'content': gui.f_content_edit.toPlainText()}

			self.set_create_note_mode('read_note')
			try:
				note = self.NoteApp.SAVE(**data)
			except Exception as err:
				self.NoteApp.show_error(err)
				six.reraise(*sys.exc_info())
		else:

			data = {
				'author':    qshot.LoggedInUser.name.capitalize(),
				'subject':   self.DADDY.newNoteBox.f_subject.text(),
				'content':   self.DADDY.newNoteBox.f_content.toPlainText()
			}
			if self.NoteApp.context.entity_type=='PlayItem':
				data.update({
			        'link_type': 'Version',
			        'link_ids':  self.NoteApp.context.entity['version_id'],
					'step':      self.NoteApp.context.entity.version['step']
				})
			else:
				data.update({
			        'link_type': self.NoteApp.context.entity_type,
			        'link_ids':  self.NoteApp.context['id'],
					'step':      str(gui.combo_step.get_value() or '')
				})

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

			# 2.7 check this mess
			self._log.debug('Call NoteApp.save - creating new note')
			self.set_create_note_mode('saving_note')

			try:
				note = self.NoteApp._createNote(
					auto_create_tasks = True,
					all_steps_hack = all_steps_hack,
					**data
				)
			except Exception as err:
				# Restore state to create_note, so that gui isnt left disabled
				self.set_create_note_mode('create_note')
				self.NoteApp.show_error(err)
				six.reraise(*sys.exc_info())

		self.set_create_note_mode(False, 'NoteEditArea.saveNote', hide_reply_boxes=True)

		if creating_new_note:
			self.DADDY.newNoteBox.f_subject.setFocus()
			self._after_save_new_note(note)
		else:
			self.DADDY.set_focus_to_grid()

	def _after_save_new_note(self, note):
		"""
		Add the note that was created to those displayed
		TODO: Should use standardized inject method"""
		self._log.debug('')
		current_notes = self.DADDY.noteGrid.ENTITY_LIST2
		# bug 2018-05-12 - save was returning context, not new note
		some_obscure_bug = True
		for i, note_data in enumerate(current_notes):
			if note_data['id'] == note.id:
				current_notes[i] = note.extract()
				self.NoteApp.context.set_current_note(current_notes[i])
				some_obscure_bug = False
				break

		self.DADDY.newNoteBox.reset()

		if not note.step:
			self._highlightStepNotSet(note)
		else:
			# hide step warning if it happens to be showing
			if self.popups['step']\
			   and self.popups['step'].text()=='Warning: Pipeline step (task) not set':
				self.popups['step'].hide()
				self.popups['step'].deleteLater()
				self.popups['step'] = None

		if some_obscure_bug:
			if qshot.LoggedInUser.user.shortname.lower() in ('bjarfe', 'jo.jurgens'):
				self.NoteApp.show_warning(
				    'Some obscure bug happened. Please tell Jo EXACTLY what you were doing', 'Stupid debug')
			raise Exception("note_data['id'] == note.id")

		if some_obscure_bug:
			if qshot.LoggedInUser.user.shortname.lower() in ('bjarfe', 'jo.jurgens'):
				# Goddamn #3446
				self.NoteApp.show_warning(
				    'Some obscure bug happened. Please tell Jo EXACTLY what you were doing', 'Stupid debug')
			raise Exception("note_data['id'] == note.id")

	def _highlightStepNotSet(self, note):
		self._log.debug('')
		note_widgets.show_popup_message(self, 'step',
				                        'Pipeline step not set')
		def highlightStepButton():
			menu = self.gui.button_step
			menu.setFlat(True)
			menu.setStyleSheet('')
			menu.parent().setStyleSheet('')
			menu.setFlat(False)
			menu.setStyleSheet(('background-color: rgb(1,222,0);'
						        'border: 1px solid red;'))
			QtCore.QTimer.singleShot(1000, highlightStepButton)

			# highlight new rows
			rows = self.DADDY.noteGrid.VIEW.getRows() # deprecated!
			for row in rows:
				if row.internalPointer().getCell('id').get('value')==note.id:
					self.DADDY.noteGrid.DATA.highlightRows([row])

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
		self.DADDY.noteGrid.view3().setFocus()

	if qshot._NAVIGATION_HELPER:
		def __attachments(self): pass

	def _loadAttachmentPreviews(self, note):
		self._nag('')
		self._hideAttachmentPreviews()

		if note and note['attachment']:
			note['attachment'] = \
				api_note.extract_attachments(note['attachment']) # type: list[list[api_note.Attachment]]

			for i, attached in enumerate(note['attachment']):
				if i == len(self.picture_boxes):
					# we've run out of boxes; add another one
					self._log.debug('Add another Attachment box')
					self._addAttachmentButton(i)
				button = self.picture_boxes[i]
				button.setThumbnail(attached, note['attachment'])
				button.show()
				self.gui.noteAttachmentsWidget.show()
			self._log.debug('Showed %i attachments' % len(note['attachment']))

	def _hideAttachmentPreviews(self):
		for box in self.picture_boxes:
			box.hide()
		self.gui.noteAttachmentsWidget.hide()

	if qshot._NAVIGATION_HELPER:
		def __misc(self): pass

	def is_writing_reply(self):
		self._nag('')
		return self.gui.add_reply_textedit.isVisible()


	def _debug_info(self, detailed=True):
		errlog = {
			'ERRLOG:widget_top_parent': self.DADDY,
		    'ERRLOG:current_note': qshot._entity_hash(self._note_values) if self._note_values else None,
		    'ERRLOG:noteBox_subject': self.gui.f_subject_edit.text(),
		    'ERRLOG:noteBox_content': self.gui.f_content_edit.toPlainText()
		}
		if hasattr(self, '_CONTEXT'):
			errlog.update({
				'ERRLOG:context': self._CONTEXT._ID,
				'ERRLOG:context.entity': qshot._entity_hash(self._CONTEXT.entity)
				})
		#if detailed:
		#	errlog.update(self.DADDY._debug_info(detailed=False))
		#	except Exception
		return errlog


def _debugWidget(parent, APPX):
	from qshot.lib.qdebug import widgets as qdebug_widgets
	dbw = parent.debugWidget = QtGui.QWidget(parent)
	parent.gui._scrollAreaWidgetContents.layout().insertWidget(0, dbw)
	lay = QtGui.QHBoxLayout(dbw)
	dbw.setContentsMargins(0,0,0,0)
	lay.setContentsMargins(0,0,0,0)
	dbw.setFixedHeight(20)

	dbw.appx = qshot.core.connect_to_app2(dbw, APPX, '_debugWidget')

	dbw.button_reload = qdebug_widgets.makeReloadButton(parent, lay)
	dbw.button_wing = qdebug_widgets.makeWingButton(parent, lay)
	dbw.button_logWindow = qdebug_widgets.makeLogWindowButton(parent, lay)

	dbw.button_restart = \
		qtw.PushButton(parent, flat=True, fixedSize=(30, 16),
		               icon = qicons.actions.undo_grey_16.getQIcon(),
		               clicked = lambda: parent.note_signal.emit('restart_app', {}))
	lay.addWidget(dbw.button_restart)

	lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                          QtGui.QSizePolicy.Minimum))

	lay.addWidget(parent.gui.combo_state)
