from __future__ import print_function, absolute_import
from qshot.qsix import unicode
from qshot.qsix import basestring

"""
TagEditor1 is the old version that\s been used almost everywhere up til now

TagEditor3 is a newer refactor that is used by EntityForms
NO, IT'S FUCKING DEPRECATED

TagEditor4 is based on TagEditor3 and is the funky new one that merges
both of the above's fucntionality
We\re keeping all 3 for a while until we're certain the new one is stable

Please see shotform_assetboxes.py for some leftover code
"""

import qshot
import qshot.constants as c
from qshot.qt import Qt, QtGui, QtCore
from . import projex_multitagedit
from qshot import loggers
LOG = loggers.getLogger(__name__)


class _CompleterPopup(QtGui.QListView):

	def showEvent(self, event):
		if self.verticalScrollBar().isVisible():
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
		else:
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
		##self.setMinimumHeight(self.sizeHint().height())
		super(_CompleterPopup, self).showEvent(event)


class TagCompleter(QtGui.QCompleter):
	def __init__(self, words, parent, loader=None, loaderArgs=None):
		if words:
			self._words = words
		else:
			self._words = loader(**loaderArgs)
		super(TagCompleter, self).__init__(self._words, parent)

		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(_CompleterPopup(parent))


class TagEditor3(projex_multitagedit.XMultiTagEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)

	def __init__(self, parent, words=None, loader=None, loaderArgs=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		projex_multitagedit.XMultiTagEdit.__init__(self, parent) # super
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		##self._lazyLoad = {
		##    'words': None,
		##    'reader': None,
		##    'readerArguments': None}

		self._completerClass = TagCompleter
		self._words = words
		self._loader =  loader
		self._loaderArgs = loaderArgs
		self.tagCreated.connect(self.afterTagCreated)

		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)
		self._instaLoad = False

		#self.minimumCompletionLength = 1

		from qshot.qt.QtGui import QBrush, QPalette, QColor
		palette = self.palette()
		palette.setBrush(QPalette.Highlight, QBrush(QColor(60, 60, 60)))
		self.setPalette(palette)

	def setWords(self, words):
		self._words = words

	def setLoader(self, loader, **kwargs):
		self._loader =  loader
		self._loaderArgs = kwargs

	##def setLazyLoad(self, class_=None, words=None,
	##                reader=None, readerArguments=None):
	##	if class_:
	##		self._completerClass = class_
	##	self._words = words
	##	self._reader = reader
	##	self._readerArguments = readerArguments
	##	if words:
	##		self._lazyLoad['words'] = words
	##	if reader:
	##		self._lazyLoad['reader'] = reader
	##	if readerArguments:
	##		self._lazyLoad['readerArguments'] = readerArguments


	def setCompleter(self, completer=None, words=None):
		if not self._words:
			self._words = self._loader(**self._loaderArgs)
		if completer is None:
			completer = self._completerClass(self._words, self)
		super(TagEditor3, self).setCompleter(completer)

	def setValue(self, value, blockSignals=True):
		LOG.debug('')
		self._defaultValue = value
		self.clear()
		if not value:
			return
		if isinstance(value, basestring):
			value = value.split(c.TAG_SEPARATOR)
		self.setTags(value)

	def _emitValueChanged(self, *x):
		LOG.debug('')
		self.valueChanged.emit(self, c.TAG_SEPARATOR.join(self.tags()))

	def afterTagCreated(self, tag):
		if tag not in self._words:
			if not self._completerClass:
				warnings.warn('Cannot update completer when completerClass not defined')
			else:
				self._words.append(tag)
				self.setCompleter()

	def setupCopyPaste(self, copyButton, pasteButton):
		if copyButton:
			copyButton.clicked.connect(lambda *x: self.copy())
		if pasteButton:
			pasteButton.clicked.connect(lambda *x: self.paste())

	def focusInEvent(self, event):
		if not self._instaLoad:
			self.setCompleter()
		projex_multitagedit.XMultiTagEdit.focusInEvent(self, event) # super

	"""
	def focusOutEvent(self, event):
		if not self._finishOnFocusOut:
			print 'CANCEL FOCUS OUT'
		else:
			print 'FOCUS OUT'
			super(TagEditor3, self).focusOutEvent(event)
	"""