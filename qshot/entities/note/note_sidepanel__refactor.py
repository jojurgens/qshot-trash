# -*- coding: utf-8-*-
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicon
import qshot.entities.note.__init__ as note_init
from qshot.entities.note import CSS
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note._base_classes as base
import qshot.config_tasks as config_tasks

from qshot.loggers import register_logger
_LOGNAME = note_init.get_logname(__file__)

class NewNoteBox(QtGui.QFrame):
	_defaultHeight = 40
	subjectEdited = QtCore.Signal(unicode)
	enterKeyPressed = QtCore.Signal()
	saveBitch = QtCore.Signal()

	log = register_logger(_LOGNAME+'.NewNoteBox')
	log.debug2 = log.debug if note_init.LOTSALOG else lambda x: x

	def __init__(self, parent, noteApp18,  oldTitleEdit, oldContentWidget):
		super(NewNoteBox, self).__init__(parent)
		self.log.debug('')
		self.DICT = self.__dict__
		self.notePanel = parent
		self.NoteApp = qshot.connect_to_app(self, noteApp18)
		self._disableReset = False
		self.oldTitleEdit = oldTitleEdit
		self.oldContentWidget = oldContentWidget
		self.build()

	def build(self):
		self.f_subject = NewNoteLineEdit(self)
		self.f_subject.setObjectName('f_subject')
		self.f_subject.textEdited.connect(self.startedEditing)
		self.f_subject.textEdited.connect(lambda x: self.subjectEdited.emit(x))

		self.f_content = note_widgets.AutoSizeTextEdit(self)
		self.f_content.setObjectName('f_content')

		lay = self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		if note_init.SHOW_PENCIL_ICON:
			subjectLineLayout = QtGui.QHBoxLayout()
			lay.addLayout(subjectLineLayout)
			#icon = qicon.Icon(r"C:\qvisten_pipeline\qshot-dev\qshot\entities\note\ui\icons\YPS__pencil_art_draw_graphic_tool.png")
			#icon = qicon.Icon(r"C:\qvisten_pipeline\qshot-dev\qshot\entities\note\ui\icons\pikk.png")
			icon = qicon.Icon(r"C:\qvisten_pipeline\qshot-dev\qshot\entities\note\ui\icons\pikk-bw.png")
			label = QtGui.QPushButton(self)
			label.setFlat(True)
			label.setIcon(icon.QIcon)
			label.setIconSize(QtCore.QSize(20, 20))
			label.setFixedSize(QtCore.QSize(20, 20))

			subjectLineLayout.addWidget(label)
			subjectLineLayout.addWidget(self.f_subject)
			self.f_subject.setFixedHeight(22)
		else:
			lay.addWidget(self.f_subject)
		lay.addWidget(self.f_content)

		self.f_subject.enterKeyPressed.connect(self.enterKeyPressed)
		self.f_content.enterKeyPressed.connect(self.enterKeyPressed)

		self.setContentsMargins(0,0,0,10) # ltrb
		lay.setContentsMargins(0,0,0,0)
##		#self.setSizePolicy(QtGui.QSizePolicy.Expanding,
##		                  QtGui.QSizePolicy.Minimum)
		self.setEditingDisabled('build')

##		self.f_subject.setStyleSheet(note_init.INPUT_WIDGETS_STYLE)
##		self.f_content.setStyleSheet(note_init.INPUT_WIDGETS_STYLE)

	def reset(self, enable=False, caller=None):
		self.log.debug2('caller=%s'%caller)
		if self._disableReset:
			return
		context = self.NoteApp.context
		enable = enable or (context is not None and context.entity is not None)
		self.f_subject.setText('')
		self.f_subject._currentValue = ''
		self.f_subject.setEnabled(True if enable else False)
		self.f_subject.setPlaceholderText(['','Write New Note...'][enable])
		self.f_subject.setStyleSheet('')


		self.f_content.hide()
		self.f_content.setPlainText('')
		if self._defaultHeight:
			self.setMinimumHeight(self._defaultHeight)
			self.setMaximumHeight(self._defaultHeight)

	def setEditingEnabled(self, caller):
		self.log.debug('caller=%s'%caller)
		self.reset(True)
		title = self.f_subject
		title.setEnabled(True)
		title.setPlaceholderText('Write Note...')

	def setEditingDisabled(self, caller):
		self.log.debug('caller=%s'%caller)
		self.reset(False)
		self.f_subject._startedEditing = False

	def startedEditing(self, text, doAddNoteSjhit=True, caller=''):
		self.log.debug2('caller=%s'%caller)
		if not self.f_content.isVisible():
			self._disableReset = True
			if doAddNoteSjhit and 'Note' in str(self.notePanel):
				# If this widget belongs to the NotePanel (not the MoviePanel)
				# set visibility and enabled state of various widgets, fill combos, etc
				self.notePanel.add_note()
			self._disableReset = False

			self.f_content.show()
			self.f_subject.setFocus() # is this necessary?
			self.setMinimumHeight(100)
			self.setMaximumHeight(100)

			note_edit = self.parent().parent()
##			if doAddNoteSjhit:
##				note_edit.set_create_note_mode('create_note')

	def _isNotePanel(self):
		# is this the NotePanel or the InfoPanel?
		return 'Note' in str(self.notePanel)

	def cancelEdit(self, caller):
		self.log.debug('caller=%s'%caller)
		self.reset(True)
		self.f_subject._startedEditing = False

		note_edit = self.parent().parent()
		note_edit.set_create_note_mode('')

import qshot.qt.qtwidgets as qtw
from qshot.gui.widgets import EntityCombo
class NewNoteBox2(NewNoteBox):
	_buttonStyle = ("QPushButton {\n"
	                "     border: 1px solid rgb(54,54,54);\n"
	                "     border-radius: 6px;\n"
	                "     background-color: rgb(77,77,77);\n"
	                " }\n"
	                " QPushButton:hover {background-color:  rgb(99,99,99);}\n"
	                " QPushButton:pressed {background-color: rgb(121,121,121);}")
	def build(self):
		super(NewNoteBox2, self).build()

		self.buttonLayout = QtGui.QHBoxLayout()
		self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                            QtGui.QSizePolicy.Minimum))
		self.mainLayout.addLayout(self.buttonLayout)

		self.nb2_stepCombo = self.combo_step = EntityCombo(self)
		self.nb2_stepCombo.view().setMinimumWidth(100)
		self.nb2_stepCombo.hide()
		self.buttonLayout.addWidget(self.nb2_stepCombo)

		self.nb2_saveButton = qtw.PushButton(self, text='Save', flat=False,
		                                     clicked=self.save,
		                                     checkable=False, checked=False,
		                                     objectName='saveShitPhuton',
		                                     fixedSize=(60,25),
		                                     visible=False,
		                                     styleSheet=self._buttonStyle,
		                                     parentLayout=self.buttonLayout)
		self.nb2_cancelButton = qtw.PushButton(self, text='Cancel', flat=False,
		                                       clicked=self.reset,
		                                       checkable=False, checked=False,
		                                       objectName='saveShitPhuton',
		                                       visible=False,
		                                       fixedSize=(60,25),
		                                       # styleSheet=self._buttonStyle,
		                                       parentLayout=self.buttonLayout)

	def save(self):
		self.saveBitch.emit()
		self.reset()

	def startedEditing(self, *args, **kwargs):
		super(NewNoteBox2, self).startedEditing(*args, **kwargs)
		self.setFixedHeight(150)
		self.setEditingState(True)

	def reset(self, enable=False, caller=None):
		super(NewNoteBox2, self).reset(enable, caller)
		if not enable:
			self.setFixedHeight(self._defaultHeight)
		self.setEditingState(False)

	def setEditingState(self, state):
		if hasattr(self, 'nb2_saveButton'):
			self.nb2_stepCombo.setVisible(state)
			self.nb2_saveButton.setVisible(state)
			self.nb2_cancelButton.setVisible(state)


	def fillStepCombo(self, entity):
		"""
		Duplicate of NoteEditArea.fillStepCombo() - most of this should be moved to
		the app and handled by signals.

		Populate the StepCombo (the one in the CreateNote form, not EditNote) with
		the steps for current entitys. Entity steps are project dependent, so the
		combo will show different steps depending on entity type and project.
		"""
		# TODO: Move to app?
		if not entity:
			self.nb2_stepCombo.clear()
			return
		currentValue = self.nb2_stepCombo.get_value()
		projectname, entity_type = entity['projectname'], entity['entity_type']
		link_type = self.NoteApp.context.get_link_type(entity)

		steps = config_tasks.get_steps3(link_type, projectname)
		#self._log.debug('fillStepCombo: %s' % ','.join([x.code for x in steps]))

		currentValue = self.nb2_stepCombo.get_value()
		self.nb2_stepCombo.add_items(steps, 'name', True)

		if currentValue \
		   and currentValue['code'] in [st.code for st in steps]:
			self.nb2_stepCombo.set_value(currentValue['code'])



class NewNoteLineEdit(QtGui.QLineEdit):
	startedEditing = QtCore.Signal()
	enterKeyPressed = QtCore.Signal()

	log = register_logger(_LOGNAME+'.NewNoteLineEdit')
	log.debug2 = log.debug if note_init.LOTSALOG else lambda x: x

	def __init__(self, parent):
		super(NewNoteLineEdit, self).__init__(parent)
		self.log.debug('')
		self.textChanged.connect(self.onTextEdited)

	def onTextEdited(self, text):
		self.log.debug2(text)
		self._onStartedEditing(text)
		self._check_subject_text(text)
		self.setFocus()

	def _onStartedEditing(self, text):
		self.log.debug2(text)
		if not self._startedEditing:
			self._startedEditing = True
			self.startedEditing.emit()

	def _check_subject_text(self, text):
		"""Clean up contents of subject line. Applies color warning when text is too long."""
		text = self.text() # stupid: make it QLineEdit
		if '\n' in text or '\t' in text or text.startswith(' '):
			self.log.debug(text)
			text = text.replace('\n', ' ').replace('\t', ' ').replace('  ', ' ')

			textCursor = self.textCursor()
			textCursor_position = textCursor.position()

			if text.startswith(' '):
				if textCursor_position==1:
					textCursor_position = 0
				text = text[1:]

			self.gui.f_subject.setText(text)

			textCursor.setPosition(textCursor_position)#, QtGui.QTextCursor.KeepAnchor)
			self.gui.f_subject.setTextCursor(textCursor)
			return

	def _checkTextLength(self, text):
		noteWidget = self.parent().parent().parent().parent().parent()
		if len(text) > self.subject_max_length:
			self.log.debug(text)
			self.setStyleSheet('color: red}')
			if noteWidget.edit_area.popups['subject_length_warning'] \
			   and  noteWidget.edit_area.popups['subject_length_warning'].isVisible():
				return
			note_widgets.show_popup_message(
		        noteWidget, 'subject_length_warning',
		        "Subject line shouldn't be more than %i characters" % self.subject_max_length,
		        timeout = 2000,
		        move_to = self)
		else:
			self.setStyleSheet(CSS)
			if noteWidget.edit_area.popups['subject_length_warning']:
				noteWidget.edit_area.popups['subject_length_warning'].hide()

	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == QtCore.QEvent.KeyPress \
		   and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self.enterKeyPressed.emit()
		super(NewNoteLineEdit, self).keyPressEvent(event)

	def editingFinished(self, *x):
		super(NewNoteLineEdit, self).editingFinished(*x)

	def returnPressed(self, *x):
		super(NewNoteLineEdit, self).returnPressed(*x)

import qshot.entities.note.ui.reply_ui as reply_ui
class ReplyWidget(QtGui.QWidget):
	log = register_logger(_LOGNAME+'.ReplyWidget')

	def __init__(self, parent):
		super(ReplyWidget, self).__init__(parent)
		self.log.debug('')
		replybox = self
		replybox.gui = reply_ui.Ui_Form()
		replybox.gui.setupUi(self)

##		Form = self
##		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Minimum)
##		sizePolicy.setHorizontalStretch(0)
##		sizePolicy.setVerticalStretch(0)
##		sizePolicy.setHeightForWidth(Form.sizePolicy().hasHeightForWidth())
##		Form.setSizePolicy(sizePolicy)

		#self._verticalLayout = QtGui.QVBoxLayout(Form)
		#self._verticalLayout.setSpacing(0)
		#self._verticalLayout.setSizeConstraint(QtGui.QLayout.SetMinimumSize)
		#self._verticalLayout.setMargin(0)


		replybox.gui.label.hide()
		replybox.gui.label_2.hide()
		replybox.gui.f_note_id.hide()
		replybox.gui.f_id.hide()

##class StandaloneNewNoteBox(NewNoteBox):
##	"""New Note box refactor that allows showing the box in other guis -
##	wiythout depending on ``NoteApp``"""
##	@property
##	def shouldEnable(self):
##		return True

if __name__=='__main__':
	def subjectEdited(*x):
		print 'subjectEdited', x
	def subjectEdited(*x):
		print 'subjectEdited', x
	app = QtGui.QApplication([])
	widget = StandaloneNewNoteBox(None, None, None)
	widget.show()
	app.exec_()