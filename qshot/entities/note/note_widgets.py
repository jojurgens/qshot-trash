from __future__ import print_function

from qshot.entities.note.widgets.attachments import DroppableFrame

__all__ = ['NoteSubjectLineEdit', 'AutoSizeTextEdit', 'ButtonMenu', 'ClosedNotesCheckBox', '_Splitter', '_NoteScrollArea _NoteWidget',
           '_NoteButton', '_NoteRadioButton', '_NoteComboBox', 'show_popup_message',
           '_widgetOrQGroup_GROUP', '_widgetOrQGroup_WIDGET']

import qshot
import qshot.qt

from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.config_tasks as config_tasks
import qshot.entities.note as note_init
import qshot.entities.note.page.note_delegates as note_delegates

from qshot.loggers import register_logger
_LOGNAME = note_init.get_logname(__file__)

import qshot.config as CONFIG

import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit

class _Mixin_EditWidget(object):
	# TODO: Setting border highlighting on subject and content lines is buggy -
	# we want to set border visible on either when one of them has focus. Not so
	# important, so fix later

	def setBorder(*x):
		pass

	def _getText(self):
		if hasattr(self, 'toPlainText'):
			return self.toPlainText(ignorePlaceHolderText=False)
		else:
			return self.text()

	def focusInEvent(self, event):
		currentText = self._getText()
		self.setBorder(False)
		if hasattr(self, '_placeholderText') and currentText==self._placeholderText:
			self.setStyleSheet('color:yellow')
			super(AutoSizeTextEdit2, self).setPlainText('')
		#else:
		#	self.setBorder()
		#elif hasattr(self, '_defaultText'):
		#	if currentText == text:
		#		#self.setStyle Sheet('border: 1px solid rgb(100,100,100)')
		#		self.setBorder(True)
		#	else:
		#		self.setStyleSheet('changed')
		super(AutoSizeTextEdit2, self).focusInEvent(event)

	def focusOutEvent(self, event):
		self._log.debug('')
		#text = self._getText()
		self.setBorder()
		if hasattr(self, '_placeholderText') and self._getText()=='':
			self.setStyleSheet('color:grey')
			self.setPlaceholderText(self._placeholderText)
##		elif hasattr(self, '_defaultText'):
##			if currentText == text:
##				self.setStyle Sheet('border: 1px solid transparent')
		super(AutoSizeTextEdit2, self).focusOutEvent(event)

	def keyPressEvent(self, event):
		if hasattr(self, 'toPlainText'):
			# This class can be inherited by AutoResizingTextEdit, QTextEdit and QLineEdit
			try:
				text = self.toPlainText(ignorePlaceHolderText=False)
			except AttributeError:
				text = self.toPlainText()
		else:
			text = self.text()

		if text=='Add Reply':
			self.setPlainText('')
			self.setStyleSheet('')

		if event.modifiers() & Qt.ControlModifier:
			if event.key()==Qt.Key_V:
				self._log.debug('Control+V')
				mimedata = QtGui.QApplication.clipboard().mimeData()
				if mimedata.hasImage() or mimedata.hasUrls():
					self.pasteImage.emit()
					event.ignore()
					return
			elif event.key()==Qt.Key_Backspace:
				# In Qshot, Control+backspace will set the grid to show only
				# selected rows. The behavior here should be the expected default:
				# To delete the word to the left of the cursor. But for now just
				# swallow the event
				self._log.debug('Control+Backspace')
				event.ignore()
				return
			elif event.key() in (Qt.Key_Enter, Qt.Key_Return):
				self._log.debug('Control+Enter/Return')
				event.ignore()
				self.enterKeyPressed.emit()
				return

		return super(self.__class__, self).keyPressEvent(event)

##		text = self.toPlainText()
##		placeHolderText = 'Add Reply' # temp fix, need to implement properly on AutoSizeTextEdit
##		print (text, placeHolderText, (placeHolderText in text and len(text)-len(placeHolderText)==1))
##		print( len(text), len(placeHolderText), len(text)-len(placeHolderText))
##		if (placeHolderText in text and len(text)-len(placeHolderText)==1):
##			self.setPlainText(text.replace(placeHolderText,''))
##		return eventResult


class NoteSubjectLineEdit(QtGui.QLineEdit, _Mixin_EditWidget):
	enterKeyPressed = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_log = register_logger(_LOGNAME+'.NoteSubjectLineEdit')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	i = 0
	def __init__(self, parent):
		super(NoteSubjectLineEdit, self).__init__(parent)
		self._nag('')
		self._defaultText = ''
		self.textChanged.connect(self.onTextChanged)
		self._noteLengthWarning = None

	def setText(self, text, blockSignals=False):
		self._nag(text)
		self._defaultText = text
		if blockSignals:
			self.blockSignals(True)
		super(NoteSubjectLineEdit, self).setText(text)
		self.blockSignals(False)
		self.setStyleSheet(note_init.CSS['subjectEdit']['default'])

	def onTextChanged(self, text):
		"""Checks subject text length. Sets widget border"""
		noteWidget = self.parent().parent().parent().parent().parent().parent() # oh, you jerk

		if len(text) > note_init.SUBJECT_MAX_LENGTH:
			self._nag(text)
			self.setStyleSheet(note_init.CSS['subjectEdit']['textTooLong'])
			if self._noteLengthWarning \
			   and not qshot.qt.isdeleted(self._noteLengthWarning)\
			   and self._noteLengthWarning.isVisible():
				return
			else:
				pop = show_popup_message(noteWidget, 'subject_length_warning',
					                     ("%i: Subject line shouldn't be more than %i "
					                      "characters") % (self.i, note_init.SUBJECT_MAX_LENGTH),
					                     timeout = 2000)
				self.i += 1
				self._noteLengthWarning = pop
		else:
			self._hidePopup()
			self.setStyleSheet(note_init.CSS['subjectEdit']['textChanged'])

	def focusInEvent(self, event):
		"""Sets widget border"""
		self._nag('')
		self.setBorder(True)
		super(NoteSubjectLineEdit, self).focusInEvent(event)

	def focusOutEvent(self, event):
		"""Removes widget border if text is unchanged"""
		self._nag('')
		if not self.__dict__.get('CREATING_NOTE_HACK')\
		   and self._defaultText==self.text().strip():
			# hmm, this is kind'a crappy, you know
			self.setBorder(False)
		super(NoteSubjectLineEdit, self).focusOutEvent(event)

	def _hidePopup(self):
		self._nag('')
		if self._noteLengthWarning \
	       and not qshot.qt.isdeleted(self._noteLengthWarning):
			self._nag('')
			self._noteLengthWarning.hide()
			self._noteLengthWarning.deleteLater()



class AutoSizeTextEdit(auto_resizing_text_edit.AutoSizeTextEdit2,
                       _Mixin_EditWidget):
	resized = QtCore.pyqtSignal(int, int)
	enterKeyPressed = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_log = register_logger(_LOGNAME+'.AutoSizeTextEdit')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def __repr__(self):
		text = super(AutoSizeTextEdit, self).__repr__()
		objectName = self.objectName()
		if objectName:
			text = text.replace('object at', ' (%s)' % self.objectName())
		return text

	def __init__(self, parent):
		super(AutoSizeTextEdit, self).__init__(parent)
		self._nag('')
		self.setAcceptDrops(True)

##	def focusOutEvent(self, event):
##		self._nag('')
##		if not self.__dict__.get('CREATING_NOTE_HACK'):
##			self.setBorder(False)
##		super(AutoSizeTextEdit, self).focusOutEvent(event)

##	def setStyleSheet(self, x):
##		super(AutoSizeTextEdit, self).setStyleSheet(x)


class StepStatusTypeButtons(QtGui.QWidget):
	"""Buttons with icon and menus for showing and setting note type, status, step"""
	menuValueChanged = QtCore.Signal(str, str)
	_log = register_logger(_LOGNAME+'.StepStatusTypeButtons')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def _setupButtonMenus(self, pageType, button_status, button_type, button_step):
		#def callback(what, value):
		#	parent.updateNote(key=what, value=value)
		self._nag('%s %s %s %s' % (pageType, button_status, button_type, button_step))
		self.button_status = button_status
		if not note_init.ENABLE_NOTE_STATUS:
			button_status.hide()

		self.button_type = button_type
		self.button_step = button_step

		for what in ('status', 'type', 'step'):
			button = getattr(self, 'button_'+what)

			menu = ButtonMenu(self, what, pageType)
			button.setMenu(menu)
			menu.menuValueChanged.connect(
				lambda key, value: self.menuValueChanged.emit(key, value))
			setattr(self, 'menu_'+what, menu)

	def refreshMenus(self, note):
		self._log.debug('')
		stylesheet = """QPushButton::menu-indicator {
							subcontrol-origin: padding;
							subcontrol-position: right center;
							left:21px; /* push ugly pulldown arrow out of the way */
						}"""
		icon_type, icon_status = None, None

		def setEmpty(button):
			button.setIcon(qicons.gui.transparent.getQIcon())
			button.setStyleSheet('')

		if note:
			# FIXME: Type and
			icon_type = note_delegates._ICONS['type'].get(note['type'])
			icon_status = dict((x.code, x.icon.QIcon)
		                       for x in config_tasks.get_statuses('Note', ''))
			icon_status = icon_status.get(note['status'])

		if icon_type:
			self.button_type.setIcon(icon_type.getQIcon())
		else:
			self.button_type.setIcon(QtGui.QIcon())

		if icon_status:
			self.button_status.setIcon(icon_status)
			self.button_status.setStyleSheet(stylesheet)
		else:
			setEmpty(self.button_status)

		if not note:
			# Why this here? Probably rendundant. User probably cancelled writing new note
			return

		if 'project' in note:
			projectname = note['project']['code']
		else:
			projectname = note['projectname']

		# Set step button icon and menu contents
		steps = config_tasks.get_steps3(note['linked_entity_type'], projectname)

		if not note['step']:
			setEmpty(self.button_step)
			current_step = ''
		else:
			current_step = [st for st in steps if st.code == note['step']]
			current_step = current_step[0] if current_step else ''

			if not current_step:
				setEmpty(self.button_step)
			else:
				icons = [st.icon for st in steps if st.code == current_step['code']]
				if icons:
					self.button_step.setIcon(icons[0].getQIcon())
					self.button_step.setStyleSheet(stylesheet)
				else:
					setEmpty(self.button_step)

		# Refresh step menu - we're creating a new one each time, since the note's
		# link_type/project may change. Perhaps we should store them for reuse
		self.menu_step.refreshStepMenu(steps, current_step)
		#menu = entity_widgets.EntityMenu(self.button_step)
		#menu.add_items(steps, 'name', True, current_step)
		#self.button_step.setMenu(menu)
		#note_scratch._set_step_button_icon(self, steps, current_step)

		#menu.signal_entitymenu_changed.connect(lambda step: note_scratch.set_step(self, note, step))
		#menu.signal_entitymenu_changed.connect(lambda step: note_scratch._set_step_button_icon(self, steps, step))


class ButtonMenu(QtGui.QMenu):
	_log = register_logger(_LOGNAME+'.ButtonMenu')
	menuValueChanged = QtCore.Signal(str, str) # these signals should all be named the same

	def __init__(self, parent, what, page_type):
		QtGui.QMenu.__init__(self, parent)
		self._log.nag('')
		self.what = what
		self.page_type = page_type
		self.DICT = self.__dict__

		if what == 'step':
			# Do NOT fill the menu at this point. The contents change depending on
			# entity type and project, so there is no point doing it until the user
			# selects a note
			return
		elif what=='status':
			data = config_tasks.get_statuses('Note', '')
			self.values = [(x.code, x.name, x.icon.QIcon) for x in data]
		elif what=='type':
			self.values = note_delegates._ICONS2['type']
		else:
			raise qshot.ArgumentError(what)

		if what != 'type':
			self.values.insert(0, ['', '', None])

		for code, name, icon in self.values:
			callback = lambda x, code=code: self.valueChanged(code)
			qth.makeAction(self, name, callback, icon)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-4456')

	def refreshStepMenu(self, steps, select_step):
		self._log.debug('')
		self.clear()
		##if self.page_type in ('Note', 'Task'):
		##	# Step button is disabled on Note and Task pages. They ought
		##	# to be enabled, but then we must show the correct steps for
		##	# whichever entity_type/project is selected - BUT WE ARE, YOU SHITHEAD
		##	return
		##data = config_tasks.get_steps3(self.page_type, projectname)
		self.values = [['','',None]] + [(x.code, x.name, x.icon.QIcon) for x in steps]

		for code, name, icon in self.values:
			callback = lambda x, code=code: self.valueChanged(code)
			if isinstance(select_step, basestring):
				if select_step=='':
					checkable = checked = False # checkBox with no icon looks ugly
				else:
					checkable = code != ''
					checked = select_step==code
			else:
				checkable = code != ''
				checked = code==select_step.code

			qth.makeAction(self, name, callback, icon,
			               checkable = checkable,
			               checked = checked)

	def valueChanged(self, code):
		self._log.debug(code)
		#try:
		#icons = dict((s[0], s[2]) for s in self.values)
		#self.button.setIcon(icons[code])
		self.menuValueChanged.emit(self.what, code)


##		self._nag('')
##		#try:
##		note_widget = self.parent().parent().parent()
##		note_widget.gui.note_picture.resizeThumbnail()
##		#except Exception as err:
##		#	print('DroppableFrame.resizeEvent() > Resizing thumbnail failed', repr(err))


class NotePanelHeader(QtGui.QWidget):
	"""Header text - eg 'Notes on shot s001'"""
	_log = register_logger(_LOGNAME+'.EllideLabel')
	def __init__(self, parent):
		super(NotePanelHeader, self).__init__(parent)
		self.setObjectName('NotePanelHeader')

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)

		self.titleLabel = EllideLabel(self)
		self.titleLabel.setText('')
		self.titleLabel.setFixedHeight(33)
		self.titleLabel.setAlignment(Qt.AlignCenter)

		self.setStyleSheet('font-size:14px;font-weight:bold')

		self.tearoffButton = QtGui.QPushButton('')
		self.tearoffButton.setFixedSize(QtCore.QSize(20,20))
		self.tearoffButton.setFlat(True)
		self.tearoffButton.setIcon(qicons.gui.open_in_new_window.QIcon)
		self.tearoffButton.hide() # not working

		layout.addWidget(self.titleLabel)
		layout.addWidget(self.tearoffButton)

	def setText(self, link_type, linked_entity):
		if link_type == 'Task':
			# fottland request 2014-09-18
			name = '_'.join(linked_entity['code'].split('_')[:-1])
			text = ("Notes on %s \n'%s'" % (linked_entity['entity_type'], name))

		elif link_type == 'Note' and linked_entity:
			text = "Notes on {entity_type} \n'{code}'".format(**linked_entity)
		elif not linked_entity:
			text = ''

		elif linked_entity['entity_type'] == 'Cut':
			text = ("Notes on shot \n'%s'" % (linked_entity['shotname']))

		elif linked_entity['entity_type'] == 'Assetfile':
			text = ("Notes on Gallery item \n'%s'" % (linked_entity['name']))

		else:
			text = "Notes on {entity_type} \n'{code}'".format(**linked_entity)
		self.titleLabel.setText(text)
		self._log.nag(text)



class EllideLabel(QtGui.QLabel):
	"""http://stackoverflow.com/a/11764662/378409"""

	def __init__(self, parent=None):
		super(EllideLabel, self).__init__(parent)
		self._text = []

	def setText(self, text):
		self._text = text.split('\n')
		self.repaint()

	def paintEvent( self, event ):
		painter = QtGui.QPainter(self)
		metrics = QtGui.QFontMetrics(self.font())
		lines = []
		for line in self._text:
			lines.append(metrics.elidedText(line, Qt.ElideLeft, self.width()))
		painter.drawText(self.rect(), self.alignment(), '\n'.join(lines))


class CreateNoteDialog(QtGui.QDialog):
	_log = register_logger(_LOGNAME+'.CreateNoteDialog')

	def __init__(self, parent, shot, task):
		super(CreateNoteDialog, self).__init__(parent)
		self._log.nag('')
		import qshot.entities.note.ui.create_note_dialog_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.shot = shot
		self.task = task

	def accept(self):
		self._log.debug('')
		if qshot.USERNAME.lower() == 'unit':
			user = None
		else:
			try:
				user = qshot.LoggedInUser.user
			except Exception as err:
				print('USERNAME ERROR:',repr(err))
				user = None
		import qshot.api.note as api_note
		subject, content = self.gui.f_subject.text(), self.gui.f_content.toPlainText()
		if subject or content:
			api_note.create(subject, content, author = user,
		                type = ('comment' if self.gui.button_type_info.isChecked()\
		                        else ('todo' if self.gui.button_type_todo.isChecked()\
		                              else 'sticky')),
				            step = 'shoot',
				            shots = [self.shot],
				            tasks = [self.task],
				            project = self.shot['project'],
				            commit = True)
		super(CreateNoteDialog, self).accept()


class ClosedNotesCheckBox(QtGui.QCheckBox):
	def show(self):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).show()

	def setVisible(self, state):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).setVisible(state)

	def hideHack(self, state):
		if state:
			self.setStyleSheet('QCheckBox::indicator{image: url(:/x.png);}')
			self.setText('')
			self.setFixedWidth(0)
		else:
			self.setStyleSheet('')
			self.setFixedWidth(120)

	def setText(self, text):
		if text.startswith('Show 0'):
			self.hideHack(True)
		else:
			self.hideHack(False)
			super(ClosedNotesCheckBox, self).setText(text)


class CopyPasteMenu(QtGui.QMenu):
	def __init__(self, parent, app, junior=False):
		super(CopyPasteMenu, self).__init__(parent)
		self.NoteApp = qshot.connect_app2018(self, app)
		if junior:
			qth.makeAction(self, 'Paste as New Note',
				           lambda: parent.note_signal.emit('paste_note', {}),
				           icon = ima.icon2('fa.paste'))
		else:
			qth.makeAction(self, 'Copy Note',
				           lambda: parent.note_signal.emit('copy_note', {}),
				           icon = ima.icon2('fa.copy'))
			qth.makeAction(self, 'Paste as New Note',
				           lambda: parent.note_signal.emit('paste_note', {}),
			               enabled = self.NoteApp._i_haz_paste_lol(),
				           icon = ima.icon2('fa.paste'))
			self.addSeparator()
			qth.makeAction(self, 'Paste Image',
				           lambda: parent.note_signal.emit('paste_image_with_warning', {}),
				           icon = ima.icon2('fa.image'))
			self.addSeparator()
			qth.makeAction(self, 'Refresh App',
				           lambda: parent.note_signal.emit('restart_app', {}),
				           icon = ima.icon2('fa.repeat'))

##		frames = ('1 frame' if self._version['length'] ==1 \
##		          else '%i frames' % self._version['length'])
##		painter.drawText(x, y+36, w, ht,
##				         Qt.AlignLeft | Qt.AlignTop,
##				         frames)


from qshot.gui.widgets import EntityCombo
class NoteStepCombo(EntityCombo):
	def populate(self, context):
		"""
		Populate the StepCombo (the one in the CreateNote form, not EditNote) with
		the steps for current entity. Entity steps are project dependent, so the
		combo will show different steps depending on entity type and project.
		"""
		ctx = context
		if not ctx.entity:
			self.clear()
			self._log.nag("No entity - clear steps")
			return
		link_type = ctx.get_link_type()

		steps = config_tasks.get_steps3(ctx.get_link_type(), ctx.projectname)
		stepcodes = [x['code'] for x in steps]
		#self._log.important('fillStepCombo: %s' % ','.join([x.code for x in steps]))

		self.add_items(steps, display_key='name', first_empty=True)

		if ctx.entity_type in ('Assetfile', 'Version', 'Task'):
			step = ctx.entity['step']
			if not step and ctx.entity_type=='Assetfile':
				# Backw compatibility - not all Assetfiles have step set,
				# but they may have a type matching available steps
				if ctx.entity['type'].lower() in stepcodes:
					self._log.nag("Set Assetfile step from type: '%s'/%s" % (step, stepcodes))
					step = ctx.entity['type'].lower()
			if step:
				self.set_value(step)
		else:
			# FixMe: Set step to previous value
			step = ''
		self._log.debug("Populate steps: '%s'/%s" % (step, stepcodes))

# ******************************************************************************

def __QtWidgets(): pass

class _Splitter(QtGui.QSplitter):
	def createHandle(self):
		class SplitterHandle(QtGui.QSplitterHandle):
			def __init__(self, orientation,  parent):
				super(SplitterHandle, self).__init__(orientation, parent)
				palette = self.palette()
				palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
				self.setPalette(palette)
		return SplitterHandle(self.orientation(), self)


class _NoteScrollArea(QtGui.QScrollArea):
	def show(self):
		super(_NoteScrollArea, self).show()
	def hide(self):
		super(_NoteScrollArea, self).hide()
	def setVisible(self, state):
		super(_NoteScrollArea, self).setVisible(state)

##	def resizeEvent(self, event):
##		gui = self.parent().parent().gui
##		gui.f_created_at.setVisible(self.width()>225)
##		gui.f_author.setToolTip('%s/%s' % (self.width(), gui.f_author.width()))
##		return super(_NoteScrollArea, self).resizeEvent(event)


class _NoteWidget(QtGui.QWidget):
	def show(self):
		super(_NoteWidget, self).show()
	def hide(self):
		super(_NoteWidget, self).hide()
	def setVisible(self, state):
		super(_NoteWidget, self).setVisible(state)

	def setObjectName(self, name):
		super(_NoteWidget, self).setObjectName(name)
		if isinstance(self, QtGui.QGroupBox):
			self.setTitle(name)

	def setMinimumSize(self, size):
		if isinstance(self, QtGui.QGroupBox):
			size = QtCore.QSize(size.width(), size.height()+50)
		super(_NoteWidget, self).setMinimumSize(size)


class _NoteButton(QtGui.QPushButton):
	def show(self):
		super(_NoteButton, self).show()
	def hide(self):
		super(_NoteButton, self).hide()
	def setVisible(self, state):
		super(_NoteButton, self).setVisible(state)


class _NoteRadioButton(QtGui.QRadioButton):
	def show(self):
		super(_NoteRadioButton, self).show()
	def hide(self):
		super(_NoteRadioButton, self).hide()
	def setVisible(self, state):
		super(_NoteRadioButton, self).setVisible(state)


class _NoteComboBox(QtGui.QComboBox):
	def show(self):
		super(_NoteComboBox, self).show()
	def hide(self):
		super(_NoteComboBox, self).hide()
	def setVisible(self, state):
		super(_NoteComboBox, self).setVisible(state)


class _NoteLabel(QtGui.QLabel):
	def show(self):
		super(_NoteLabel, self).show()
	def hide(self):
		super(_NoteLabel, self).hide()
	def setVisible(self, state):
		super(_NoteLabel, self).setVisible(state)


def show_popup_message(parent, what, lines, timeout=4000):
	popupParent = parent
	popup = parent.NoteApp.gui.showPopupThing('Step not set', parent=popupParent,
	                                      point=False, closable=True)

	subjectLine = parent.DADDY.newNoteBox.f_subject
	posSubjectLineGlobal = subjectLine.mapToGlobal(subjectLine.pos())
	#print('subjectLine global',posSubjectLineGlobal)

	posSubjectLineLocal = popupParent.mapFromGlobal(posSubjectLineGlobal)
	#print('subjectLine mapped to popupParent',posSubjectLineLocal)

	pos_x = posSubjectLineLocal.x() + subjectLine.width() -10 - popup.width()
	#print('pos_x', pos_x)
	pos = QtCore.QPoint(pos_x, posSubjectLineLocal.y()+15)
	#print('pos', pos)

	popup.updatePosition(point=pos)
	return popup


class _widgetOrQGroup_GROUP(QtGui.QGroupBox):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_GROUP, self).__init__(parent)
		if name:
			self.setTitle(name)
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)

class _widgetOrQGroup_WIDGET(QtGui.QWidget):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_WIDGET, self).__init__(parent)
		if name:
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)

	def setTitle(self, x):
		pass


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = create_note_dialog()
	widget.show()
	qapp.exec_()

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = QtGui.QWidget()
	lay = QtGui.QVBoxLayout(widget)
	text = AutoSizeTextEdit(None)

	butt = QtGui.QPushButton('ButtonMenu')
	menu = ButtonMenu(None, 'status', butt, 'Shot', 'knutsen')
	butt.setMenu(menu)

	frame = DroppableFrame(None)

	lay.addWidget(text)
	lay.addWidget(butt)
	lay.addWidget(frame)

	widget.show()
	qapp.exec_()
