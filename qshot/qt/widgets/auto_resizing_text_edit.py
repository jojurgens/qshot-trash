# -*- coding: utf-8-*-

""" A text editor that automatically adjusts its height to the height of the text
    in its document when managed by a layout.

	https://pypi.python.org/pypi/auto-resizing-text-edit/0.1.0

	Copyright © Kamil Śliwak

	Released under the `MIT License`_.
"""
from __future__ import print_function

# TODO: Various widget border functionality, to highlight selection and whether it has been edited
# TODO: Merge with ClearableLineEdit?

from qshot.qt.QtGui import QTextEdit, QSizePolicy
from qshot.qt.QtGui     import QFontMetrics
from qshot.qt.QtCore    import QSize, Signal, QEvent
from qshot import loggers

class AutoResizingTextEdit(QTextEdit):
	# FixMe: Overlap and nice stuff in both...
	#  qshot.gui.form.form_widgets.FormCompletionTextEdit()
	#  qshot.qt.widgets.auto_resizing_text_edit.AutoResizingTextEdit()
	looseFocus = Signal()
	log = loggers.getLogger(__name__+'.AutoResizingTextEdit')
	_maximumHeight = None

	def __init__(self, parent = None):
		super(AutoResizingTextEdit, self).__init__(parent)

		# This seems to have no effect. I have expected that it will cause self.hasHeightForWidth()
		# to start returning True, but it hasn't - that's why I hardcoded it to True there anyway.
		# I still set it to True in size policy just in case - for consistency.
		size_policy = self.sizePolicy()
		size_policy.setHeightForWidth(True)
		size_policy.setVerticalPolicy(QSizePolicy.Preferred)
		self.setSizePolicy(size_policy)
		self._defaultText = ''

		self.textChanged.connect(lambda: self.updateGeometry())

	def setText(self, text):
		#print('> AutoResizingTextEdit.setText(<% chars>)' % len(text))
		super(AutoResizingTextEdit, self).setText(text)
		self.updateGeometry()

	def setMinimumLines(self, num_lines):
		""" Sets minimum widget height to a value corresponding to specified number of lines
		    in the default font. """
		w, h = self.minimumSize().width(), self.lineCountToWidgetHeight(num_lines)
		#print('> AutoResizingTextEdit.setMinimumLines(%i)' % num_lines)
		self.setMinimumSize(w, h)

	def hasHeightForWidth(self):
		#print('> AutoResizingTextEdit.hasHeightForWidth() # True')
		return True

	def maximumHeight(self):
		if self._maximumHeight:
			return self._maximumHeight

	def setMaximumHeight(self, height):
		self._maximumHeight = height

	def heightForWidth(self, width, print_=False):
		margins = self.contentsMargins()

		if width >= margins.left() + margins.right():
			document_width = width - margins.left() - margins.right()
		else:
			# If specified width can't even fit the margin, there's no space left
			# for the document
			document_width = 0

		# Cloning the whole document only to check its size at different width
		# seems wasteful but apparently it's the only and preferred way to do this
		# in Qt >= 4. QTextDocument does not provide any means to get height for
		# specified width (as some QWidget subclasses do). Neither does QTextEdit.
		# In Qt3 Q3TextEdit had working implementation of heightForWidth() but it
		# was allegedly just a hack and was removed.
		#
		# The performance probably won't be a problem here because the application
		# is meant to work with a lot of small notes rather than few big ones. And
		# there's usually only one editor that needs to be dynamically resized -
		# the one having focus.
		document = self.document().clone()
		document.setTextWidth(document_width)
		if 'replyWidget' in self.objectName():
			"""
			print('heightForWidth (%s): doc w: %i, margTop %i + docHeight %i + margBot %i = %i'
				  % (self.objectName(), document_width, margins.top(), document.size().height(), margins.bottom(),
					 margins.top() + document.size().height() + margins.bottom()))

			py3:
			print(
				f'heightForWidth ({self.objectName()}):'
				f' doc w: {document_width}, margTop {margins.top()}'
				f' + docHeight {document.size().height()} + margBot {margins.bottom()}'
				f' = {margins.top() + document.size().height() + margins.bottom()}'
			)
			"""
		result = margins.top() + document.size().height() + margins.bottom()
		if self.maximumHeight() and result > self.maximumHeight() :
			result = self.maximumHeight()
		#print('> AutoResizingTextEdit.heightForWidth(%s) # %s' % (width, result))
		return int(result)

	def sizeHint(self):
		original_hint = super(AutoResizingTextEdit, self).sizeHint()
		new_hint = (original_hint.width(), self.heightForWidth(original_hint.width()))
		"""
		print(
			'sizeHint (%s): original: %i/%i - new: %i/%i' % (
				self.objectName(),
				original_hint.width(),
				original_hint.height(),
				new_hint[0],
				new_hint[1]
			)
		)
		# py3:
		if 'replyWidget' in self.objectName():
			print(
				f'sizeHint ({self.objectName()}):'
				f' original: {original_hint.width()}/{original_hint.height()}'
				f' - new: {new_hint[0]}/{new_hint[1]}'
			)
		#print('> AutoResizingTextEdit.sizeHint() # %s' % str(new_hint))
		"""
		return QSize(*new_hint)

	def lineCountToWidgetHeight(self, num_lines):
		""" Returns the number of pixels corresponding to the height of specified number of lines
		    in the default font. """

		# ASSUMPTION: The document uses only the default font

		assert num_lines >= 0

		widget_margins  = self.contentsMargins()
		document_margin = self.document().documentMargin()
		font_metrics    = QFontMetrics(self.document().defaultFont())

		# font_metrics.lineSpacing() is ignored because it seems to be already included in font_metrics.height()
		result = (
			widget_margins.top()                      +
			document_margin                           +
			max(num_lines, 1) * font_metrics.height() +
			self.document().documentMargin()          +
			widget_margins.bottom()
		)
		#print('> AutoResizingTextEdit.lineCountToWidgetHeight(%s) # %s' % (num_lines, result))
		return result

		#return QSize(original_hint.width(), minimum_height_hint)

	def focusOutEvent(self, event):
		self.looseFocus.emit()
		super(AutoResizingTextEdit, self).focusOutEvent(event)

##	def eventFilter(self, event):
##		if event.type() == QEvent.FocusOut:
##			self.looseFocus.emit()
##		super(AutoResizingTextEdit, self).eventFilter(event)




class AutoSizeTextEdit2(AutoResizingTextEdit):
	"""Extended version with placeHolderText."""
	looseFocus = Signal()
	heightChanged = Signal(int)

	def __init__(self, parent):
		super(AutoSizeTextEdit2, self).__init__(parent)
		self.setTabChangesFocus(True) # just too annoying otherwise
		self._placeholderText = ''

	def setText(self, text, blockSignals=False):
		self._defaultText = text
		if blockSignals:
			self.blockSignals(True)
		if not text:
			if self._placeholderText:
				self.setStyleSheet('color:grey')
			text = self._placeholderText
		super(AutoSizeTextEdit2, self).setPlainText(text)
		self.updateGeometry()
		self.blockSignals(False)

	def clear(self):
		self.setPlaceholderText(self._placeholderText, force=True)

	def isDirty(self):
		return self.toPlainText() != ''

	def placeholderText(self):
		return self._placeholderText

	def setPlaceholderText(self, text, force=False):
		self._placeholderText = text
		if force or (not self.toPlainText() and self._placeholderText):
			self.setStyleSheet('color:grey')
			super(AutoSizeTextEdit2, self).setPlainText(text)
			#if not self.toPlainText() or self.toPlainText()==text:

	def toPlainText(self, ignorePlaceHolderText=True):
		text = super(AutoSizeTextEdit2, self).toPlainText()
		if text==self._placeholderText and ignorePlaceHolderText:
			return ''
		return text

	def focusInEvent(self, event):
		if self.toPlainText(ignorePlaceHolderText=False)==self._placeholderText:
			self.setStyleSheet('')
			super(AutoSizeTextEdit2, self).setPlainText('')
		super(AutoSizeTextEdit2, self).focusInEvent(event)

	def focusOutEvent(self, event):
		self.log.debug('')
		if self._placeholderText and not self.toPlainText(ignorePlaceHolderText=False):
			self.setStyleSheet('color:magenta')
			self.setPlaceholderText(self._placeholderText)
		super(AutoSizeTextEdit2, self).focusOutEvent(event)


if __name__=='__main__':
	class Ui_Form(object):
		def setupUi(self, Form):
			Form.resize(400, 300)
			self.verticalLayout = QtGui.QVBoxLayout(Form)

			self.text2 = AutoSizeTextEdit2(None)
			self.text2.setMinimumLines(1)
			self.text2.setText('a\nb\nc\nd')
			self.text2.setPlaceholderText('placeholder text!')
			self.text2.setFocus()

			self.text1 = AutoSizeTextEdit2(None)
			self.text1.setMinimumLines(1)
			self.text1.setPlaceholderText('Type something here...')

			self.verticalLayout.addWidget(self.text2)
			self.verticalLayout.addWidget(self.text1)
			spacerItem = QtGui.QSpacerItem(20, 81, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
			self.verticalLayout.addItem(spacerItem)


	import sys
	from qshot.qt import QtCore, QtGui

	qapp = QtGui.QApplication([])
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(qapp.exec_())


	qapp.exec_()
