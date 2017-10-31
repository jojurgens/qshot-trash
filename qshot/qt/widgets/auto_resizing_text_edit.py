# -*- coding: utf-8-*-

""" A text editor that automatically adjusts its height to the height of the text
    in its document when managed by a layout.

	https://pypi.python.org/pypi/auto-resizing-text-edit/0.1.0

	Copyright © Kamil Śliwak

	Released under the `MIT License`_.
"""

from qshot.qt.QtGui import QTextEdit, QSizePolicy
from qshot.qt.QtGui     import QFontMetrics
from qshot.qt.QtCore    import QSize, Signal, QEvent
import qshot.loggers as _loggers
class AutoResizingTextEdit(QTextEdit):
	looseFocus = Signal()
	log = _loggers.register_logger(_loggers.get_logname(__file__)+'.AutoResizingTextEdit')

	def __init__(self, parent = None):
		super(AutoResizingTextEdit, self).__init__(parent)

		# This seems to have no effect. I have expected that it will cause self.hasHeightForWidth()
		# to start returning True, but it hasn't - that's why I hardcoded it to True there anyway.
		# I still set it to True in size policy just in case - for consistency.
		size_policy = self.sizePolicy()
		size_policy.setHeightForWidth(True)
		size_policy.setVerticalPolicy(QSizePolicy.Preferred)
		self.setSizePolicy(size_policy)

		self.textChanged.connect(lambda: self.updateGeometry())

	def setMinimumLines(self, num_lines):
		""" Sets minimum widget height to a value corresponding to specified number of lines
		    in the default font. """
		w, h = self.minimumSize().width(), self.lineCountToWidgetHeight(num_lines)
		##print('setMinimumSize: %i/%i' % (w,h))
		self.setMinimumSize(w, h)

	def hasHeightForWidth(self):
		return True

	def heightForWidth(self, width):
		margins = self.contentsMargins()

		if width >= margins.left() + margins.right():
			document_width = width - margins.left() - margins.right()
		else:
			# If specified width can't even fit the margin, there's no space left for the document
			document_width = 0

		# Cloning the whole document only to check its size at different width seems wasteful
		# but apparently it's the only and preferred way to do this in Qt >= 4. QTextDocument does not
		# provide any means to get height for specified width (as some QWidget subclasses do).
		# Neither does QTextEdit. In Qt3 Q3TextEdit had working implementation of heightForWidth()
		# but it was allegedly just a hack and was removed.
		#
		# The performance probably won't be a problem here because the application is meant to
		# work with a lot of small notes rather than few big ones. And there's usually only one
		# editor that needs to be dynamically resized - the one having focus.
		document = self.document().clone()
		document.setTextWidth(document_width)
		##print 'heightForWidth: %i+%i+%i = %i' % (margins.top(), document.size().height(), margins.bottom(),
		##                                         margins.top() + document.size().height() + margins.bottom())

		return margins.top() + document.size().height() + margins.bottom()

	def sizeHint(self):
		original_hint = super(AutoResizingTextEdit, self).sizeHint()
		new_hint = (original_hint.width(), self.heightForWidth(original_hint.width()))
		##print('sizeHint (%s): original: %i/%i - new: %i/%i'\
		##               % (self.objectName(), original_hint.width(), original_hint.height(),
		##                  new_hint[0], new_hint[1])), self.minimumHeight()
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
		return (
			widget_margins.top()                      +
			document_margin                           +
			max(num_lines, 1) * font_metrics.height() +
			self.document().documentMargin()          +
			widget_margins.bottom()
		)

		#return QSize(original_hint.width(), minimum_height_hint)

	def focusOutEvent(self, event):
		self.looseFocus.emit()
		super(AutoResizingTextEdit, self).focusOutEvent(event)

##	def eventFilter(self, event):
##		if event.type() == QEvent.FocusOut:
##			self.looseFocus.emit()
##		super(AutoResizingTextEdit, self).eventFilter(event)




class AutoSizeTextEdit2(AutoResizingTextEdit):
	"""Extended version with placeHolderText and hacky default height"""
	looseFocus = Signal()
	heightChanged = Signal(int)

	def __init__(self, parent):
		super(AutoSizeTextEdit2, self).__init__(parent)
		self.log.debug('')
		self.setMinimumLines(1)

	def setText(self, text, blockSignals=False):
		if blockSignals:
			self.blockSignals(True)
		super(AutoSizeTextEdit2, self).setText(text)
		self.log.debug2('')
		self.blockSignals(False)
		self.updateGeometry()

	def clear(self):
		self.setPlaceholderText(self._placeholderText, force=True)

	def isDirty(self):
		return self.toPlainText() != '' and self.toPlainText() != self._placeholderText

	def placeholderText(self):
		return self._placeholderText

	def setPlaceholderText(self, text, force=False):
		self._placeholderText = text
		if force or not self.toPlainText():
			self.setStyleSheet('color:grey')
			self.setText(text, True)
			#if not self.toPlainText() or self.toPlainText()==text:

	def focusInEvent(self, event):
		self.log.debug2("setStyleSheet('border: 1px solid grey')")
		self.setBorder(True)
		if self._placeholderText and self.toPlainText()==self._placeholderText:
			self.setStyleSheet('')
			self.setText('')
		super(AutoSizeTextEdit2, self).focusInEvent(event)

	def focusOutEvent(self, event):
		self.log.debug2('')
		if not self.__dict__.get('CREATING_NOTE_HACK'):
			self.setBorder(False)
		if self._placeholderText and not self.toPlainText():
			self.setPlaceholderText(self._placeholderText)
		super(AutoSizeTextEdit2, self).focusOutEvent(event)


if __name__=='__main__':
	class Ui_Form(object):
		def setupUi(self, Form):
			Form.resize(400, 300)
			self.verticalLayout = QtGui.QVBoxLayout(Form)

			self.plainTextEdit = AutoSizeTextEdit2(None)
			self.plainTextEdit.setMinimumLines(1)

			self.verticalLayout.addWidget(self.plainTextEdit)
			spacerItem = QtGui.QSpacerItem(20, 81, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
			self.verticalLayout.addItem(spacerItem)


	import sys
	from qshot.qt import QtCore, QtGui

	app = QtGui.QApplication([])
	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())


	app.exec_()