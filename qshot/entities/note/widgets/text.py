__all__ = ['NoteSubjectLineEdit', 'AutoSizeTextEdit', 'NotePanelHeader', 'EllideLabel']

import qshot
from qshot import icons2 as qicons
from qshot.entities import note as note_init
from qshot import loggers
from qshot.qt import Qt, QtGui, QtCore
from qshot.qt.widgets import auto_resizing_text_edit
from qshot.qt import qthelpers as qth
from qshot import loggers
_NOTES_LOGNAME = note_init._getLogName(__file__)

class _Mixin_EditWidget(object):
	# TODO: Setting border highlighting on subject and content lines is buggy -
	# we want to set border visible on either when one of them has focus. Not so
	# important, so fix later

	def setBorder(*x):
		pass

	def _getText(self):
		self = self # type: QtGui.QLineEdit

		if hasattr(self, 'toPlainText'):
			return self.toPlainText(ignorePlaceHolderText=False)
		else:
			return self.text()

	def focusInEvent(self, event):
		self = self # type: QtGui.QLineEdit

		currentText = self._getText()
		self.setBorder(False)
		if hasattr(self, '_placeholderText') and currentText==self._placeholderText:
			self.setStyleSheet('color:yellow')
			super(AutoSizeTextEdit2, self).setPlainText('') # type: ignore
		#else:
		#	self.setBorder()
		#elif hasattr(self, '_defaultText'):
		#	if currentText == text:
		#		#self.setStyle Sheet('border: 1px solid rgb(100,100,100)')
		#		self.setBorder(True)
		#	else:
		#		self.setStyleSheet('changed')
		super(AutoSizeTextEdit2, self).focusInEvent(event) # type: ignore

	def focusOutEvent(self, event):
		self = self # type: QtGui.QLineEdit

		self._log.debug('')
		#text = self._getText()
		self.setBorder()
		if hasattr(self, '_placeholderText') and self._getText()=='':
			self.setStyleSheet('color:grey')
			self.setPlaceholderText(self._placeholderText)
##		elif hasattr(self, '_defaultText'):
##			if currentText == text:
##				self.setStyle Sheet('border: 1px solid transparent')
		super(AutoSizeTextEdit2, self).focusOutEvent(event) # type: ignore

	def keyPressEvent(self, event):
		self = self # type: QtGui.QLineEdit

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
				clipboard = QtGui.QApplication.clipboard()
				mimedata = clipboard.mimeData()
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


class NoteSubjectLineEdit(QtGui.QLineEdit, _Mixin_EditWidget):
	enterKeyPressed = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_log = loggers.getLogger(_NOTES_LOGNAME+'.NoteSubjectLineEdit')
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
		from qshot.entities.note.widgets import show_popup_message
		noteWidget = self.parent().parent().parent().parent().parent().parent().parent() # oh, you jerk
		if len(text) > note_init.SUBJECT_MAX_LENGTH:
			self._nag(text)
			self.setStyleSheet(note_init.CSS['subjectEdit']['textTooLong'])
			if self._noteLengthWarning \
			   and not qshot.qt.isdeleted(self._noteLengthWarning)\
			   and self._noteLengthWarning.isVisible():
				return
			else:
				pop = show_popup_message(
					noteWidget, 'subject_length_warning',
					("Subject line shouldn't be more than %i "
					 "characters") % (note_init.SUBJECT_MAX_LENGTH),
					timeout = 1000
				)
				self.i += 1
				self._noteLengthWarning = pop
		else:
			#self._hidePopup()
			show_popup_message(noteWidget, '', '')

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
		if self._noteLengthWarning and not qshot.qt.isdeleted(self._noteLengthWarning):
			self._nag('')
			self._noteLengthWarning.hide()
			self._noteLengthWarning.deleteLater()


class AutoSizeTextEdit(auto_resizing_text_edit.AutoSizeTextEdit2,
                       _Mixin_EditWidget):
	resized = QtCore.pyqtSignal(int, int)
	enterKeyPressed = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_log = loggers.getLogger(_NOTES_LOGNAME+'.AutoSizeTextEdit')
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


class NotePanelHeader(QtGui.QWidget):
	"""Header text - eg 'Notes on shot s001'"""

	_log = loggers.getLogger(_NOTES_LOGNAME+'.EllideLabel')
	def __init__(self, parent):
		super(NotePanelHeader, self).__init__(parent)
		self.setObjectName('NotePanelHeader')

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)

		self.titleLabel = EllideLabel(self)
		self.titleLabel.setText('')
		self.titleLabel.setFixedHeight(33)
		self.titleLabel.setAlignment(Qt.AlignCenter)

		self.setStyleSheet('font-size:14px;font-weight:bold')

		##self.tearoffButton = QtGui.QPushButton('')
		##self.tearoffButton.setFixedSize(QtCore.QSize(20,20))
		##self.tearoffButton.setFlat(True)
		##self.tearoffButton.setIcon(qicons.gui.open_in_new_window.QIcon)
		##self.tearoffButton.hide() # not working

		self.mainLayout.addWidget(self.titleLabel)
		##self.mainLayout.addWidget(self.tearoffButton)

	def setText(self, link_type, linked_entity):
		if link_type == 'Task':
			# fottland request 2014-09-18
			name = '_'.join(linked_entity['code'].split('_')[:-1])
			text = ("Notes on %s \n'%s'" % (linked_entity['entity_type'], name))

		elif link_type == 'Note' and linked_entity:
			# You stupid man - linked_entity is the actual note here
			if linked_entity['entity_type']=='Note':
				text = ("Notes on {linktype} \n'{link_code}'"
				        .format(linktype = str(linked_entity['linked_entity_type']).lower(),
				                **linked_entity))
			else:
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

	def _setupToggleOrientationButton(self, splitter):
		import qshot.qt.qtwidgets2 as qtw

		self.splitButton = qtw.PushButton('', icon=qicons.gui.split_panels.QIcon,
										  clicked=lambda: splitter.toggleOrientation(),
										  flat=True, fixedWidth=15, fixedHeight=15,
										  tip = 'Toggle panel orientation',
										  parentLayout=self.mainLayout)
		splitter.orientationChanged.connect(self._refreshSplitButton)

		if splitter.orientation()==Qt.Vertical:
			self._refreshSplitButton(Qt.Vertical)

	def _refreshSplitButton(self, orientation, resize=True):
		if orientation==Qt.Vertical:
			pixmap = qicons.gui.split_panels.QPixmap
			t = QtGui.QTransform()
			t.rotate(90)
			pixmap = pixmap.transformed(t)
			icon = QtGui.QIcon()
			icon.addPixmap(pixmap)
			self.splitButton.setIcon(icon)
		else:
			self.splitButton.setIcon(qicons.gui.split_panels.QIcon)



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
