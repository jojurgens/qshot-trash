import qshot
from qshot.qt import Qt, QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.api.cache as api_cache
import qshot.gui.widgets.tagEditor.projex_multitagedit as projex
from qshot.configg.gui import COLORS
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.delegates as qgrid_delegates
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
COMPLETER_DEFAULT_MINIMUMWIDTH = 200


class CompleterPopup(QtGui.QListView):

	def showEvent(self, event):
		if self.verticalScrollBar().isVisible():
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
		else:
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
##		self.setMinimumHeight(self.sizeHint().height())
		super(CompleterPopup, self).showEvent(event)


class TagCompleter(QtGui.QCompleter):
	def __init__(self, words, parent, loader=None, loaderArgs=None):
		if words:
			self._words = words
		else:
			self._words = loader(**loaderArgs)
		super(TagCompleter, self).__init__(self._words, parent)

		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(CompleterPopup(parent))


class TagEditor3(projex.XMultiTagEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	__debug = register_logger(_LOGNAME + '.TagEditor3').debug

	def __init__(self, parent, words=None, loader=None, loaderArgs=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		super(TagEditor3, self).__init__(parent)
		self.DICT = self.__dict__
		self.__debug('')
		self._lazyLoad = {
		    'words': None,
		    'reader': None,
		    'readerArguments': None
		}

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

##	def setLazyLoad(self, class_=None, words=None,
##	                reader=None, readerArguments=None):
##		if class_:
##			self._completerClass = class_
##		self._words = words
##		self._reader = reader
##		self._readerArguments = readerArguments
####		if words:
####			self._lazyLoad['words'] = words
####		if reader:
####			self._lazyLoad['reader'] = reader
####		if readerArguments:
####			self._lazyLoad['readerArguments'] = readerArguments


	def setCompleter(self, completer=None, words=None):
		if not self._words:
			self._words = self._loader(**self._loaderArgs)
		if completer is None:
			completer = self._completerClass(self._words, self)
		super(TagEditor3, self).setCompleter(completer)


	def setValue(self, value, blockSignals=True):
		self.__debug('')
		self._defaultValue = value
		self.clear()
		if not value:
			return
		if isinstance(value, basestring):
			value = value.split(CONFIG.tag_separator)
		self.setTags(value)


	def _emitValueChanged(self, *x):
		self.__debug('')
		self.valueChanged.emit(self, CONFIG.tag_separator.join(self.tags()))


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
		super(TagEditor3, self).focusInEvent(event)

	"""
	def focusOutEvent(self, event):
		if not self._finishOnFocusOut:
			print 'CANCEL FOCUS OUT'
		else:
			print 'FOCUS OUT'
			super(TagEditor3, self).focusOutEvent(event)
	"""


if __name__=='__main__':
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])
	widget = TagEditor3(None)
	def loader(what):
		return projex.TAGS if what=='animals' else projex.ASSETS

	widget.setTags(['kangaroo','kid','kitten','koala'])
	widget.setLoader(loader, what='animals')
	widget.setCompleter(QtGui.QCompleter(projex.TAGS, widget))
	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.setStyleSheet('color:white') # eh
	widget.show()
	qapp.exec_()