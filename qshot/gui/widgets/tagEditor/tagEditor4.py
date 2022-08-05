from __future__ import print_function, absolute_import
from qshot.qsix import unicode
from qshot.qsix import basestring

"""
TagEditor1 is the old version that\s been used almost everywhere up til now

TagEditor3 is a newer refactor that is used by EntityForms
NO, IT'S FUCKING DEPRECATED

TagEditor4 is based on TagEditor4 and is the funky new one that merges
both of the above's fucntionality
We\re keeping all 3 for a while until we're certain the new one is stable

Please see shotform_assetboxes.py for some leftover code
"""
import qshot
from qshot import qgrid
import qshot.constants as c
from qshot.qt import Qt, QtGui, QtCore
from . import projex_multitagedit

from qshot import loggers
LOG = loggers.getLogger(__name__)


class CompleterPopup4(QtGui.QListView):
	def showEvent(self, event):
		print('CompleterPopup4.showEvent 1')
		if self.verticalScrollBar().isVisible():
			print('CompleterPopup4.showEvent 2')
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
			print('CompleterPopup4.showEvent 3')
		else:
			print('CompleterPopup4.showEvent 5')
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
			print('CompleterPopup4.showEvent 6')
		##self.setMinimumHeight(self.sizeHint().height())
		super(CompleterPopup4, self).showEvent(event)
		print('CompleterPopup4.showEvent 7')


class TagCompleter4(QtGui.QCompleter):
	def __init__(self, words, parent, loader=None, loaderArgs=None):
		loader = loader or TagLoader4

		if words is not None:
			self._loader = None
			self._words = words
		else:
			self._loader = loader(**loaderArgs)
			self._words = self.fetchWords()

		super(TagCompleter4, self).__init__(self._words, parent)

		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(CompleterPopup4(parent))

	def fetchWords(self, refresh=False):
		return self._loader.get_tags()

	def addWord(self, word):
		if word not in self._words:
			self._words.append(word)
			self.model().setStringList(self._words)
			if self._loader:
				self._loader.clear_tags()


class TagLoader4(object):
	def __init__(self, entity_type, project_id, column, refresh=False):
		self._loaderArgs = locals().copy()
		del self._loaderArgs['self']

	def get_tags(self):
		print('TagLoader4.get_tags 1')
		from qshot import api
		# self.formValues[k] = GigaCache.get_columnvalues(self.entity_type, k)
		self.values = api.TagCacheNew.get_tags(**self._loaderArgs)
		print('TagLoader4.get_tags 2')
		return self.values

	def clear_tags(self):
		from qshot import api
		api.TagCacheNew.clear_tags(**self._loaderArgs)



class TagEditor4(projex_multitagedit.XMultiTagEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)

	def __init__(self, parent):#, words=None, loader=None, loaderArgs=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		projex_multitagedit.XMultiTagEdit.__init__(self, parent) # super
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__
			self.setStyleSheet('background-color: rgb(100, 100, 100')

		##self._lazyLoad = {
		##    'words': None,
		##    'reader': None,
		##    'readerArguments': None}

		self._completerClass = TagCompleter4
		#self._words = words
		#self._loader =  loader
		#self._loaderArgs = loaderArgs
		self.tagCreated.connect(self.afterTagCreated)

		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)
		##self.minimumCompletionLength = 1

		from qshot.qt.QtGui import QBrush, QPalette, QColor
		palette = self.palette()
		palette.setBrush(QPalette.Highlight, QBrush(QColor(60, 60, 60)))
		self.setPalette(palette)

	#def setWords(self, words):
	#	self._words = words

	##def setLoader(self, loader, **kwargs):
	##	self._loader =  loader
	##	self._loaderArgs = kwargs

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

	def setCompleter(self, completer=None, words=None, loader=None, loaderArgs=None):
		#if words:
		#	self._words = self._loader(words)
		#if completer is None:
		if isinstance(completer, QtGui.QCompleter):
			if not isinstance(completer, TagCompleter4):
				# Too much hassle otherwise...
				raise TypeError('Completer must be an instance of TagCompleter4')
			# use already initialized completer
			pass
		else:
			completerClass = completer or self._completerClass
			if words is not None:
				completer = completerClass(words, self, loader)
			else:
				completer = completerClass(None, self, loader, loaderArgs)
		#	#(self._words, self)
		projex_multitagedit.XMultiTagEdit.setCompleter(self, completer) # super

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
		if tag not in self._completer._words:
			self._completer.addWord(tag)
		##if tag not in self._words:
		#if not self._completerClass:
		#	qshot.RAISE_HELL('Cannot update completer when completerClass not defined')
		#else:
		#	LOG.debug('Add new tag to completer')
		#	self._words.append(tag)
		#	self.setCompleter()

	def setupCopyPaste(self, copyButton, pasteButton):
		if copyButton:
			copyButton.clicked.connect(lambda *x: self.copy())
		if pasteButton:
			pasteButton.clicked.connect(lambda *x: self.paste())

	def focusInEvent(self, event):
		if not self.completer():
			self.setCompleter()
		projex_multitagedit.XMultiTagEdit.focusInEvent(self, event) # super

	##def focusOutEvent(self, event):
	##	if not self._finishOnFocusOut:
	##		print 'CANCEL FOCUS OUT'
	##	else:
	##		print 'FOCUS OUT'
	##		super(TagEditor4, self).focusOutEvent(event)



# ------------------------------------------------------------------------------
# QGRID TAG CELLS

class TagColumn4(qgrid.columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = self._defaults()
		super(TagColumn4, self).__init__(*args, **kwargs)

	def _defaults(self):
		return {'datatype': 'tags',
				'code': 'tagstr',
				'nicename': 'Tags',
				'cellDelegateClass': TagDelegate4,
				'editable': True,
				'singleClick': False,
				'html': False,
				'wordwrap': True,
				'width': 80,
				'ASSET_COLUMN_HACK': False,
				'cellDelegateArgs': {
		            'listGetter': None,
		            'allow_custom': True,
		            'whatsThisThing': 'Tags',
		            'listWidth': 80
		        }}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		tags = rowDataX.get(self.code)
		if not tags:
			return self._emptyPlaceholder
		else:
			if isinstance(tags, basestring):
				tag_codes = tags.split(c.TAG_SEPARATOR)
			else:
				if isinstance(tags[0], dict):
					tag_codes = [x['code'] for x in tags]
				else:
					tag_codes = tags

			tag_codes = sorted(tag_codes, key=lambda x: x.lower())
			tag_display = ', '.join(tag_codes)
			entry = {
				'value':   tags,
				'display': tag_display,
				'edit':    tag_codes,
				'group':   tag_display,
				'sort':    tag_display,
			    'hello':   '23u7ertsuyw'
			}
		return entry

	# 2020-07-05 @tags-refactor/cleanup
	##def _onDelegateSetModelData(self, view, editor, index, values):
	##	# good god, this is ugly, but just want to get this to work.
	##	# This needs to be refactored to using signals as soon as possible
	##	view.APP_HACK.execute_command('tags_updated',
	##	                              {'colname': self.code,
	##	                               'rowdata': index.internalPointer().itemRowSourceData,
	##	                               'values': values})

	def serializeColumnValue(self, row):
		values = self.dataSetter(None, None, None, row)
		return values['display']


class TagDelegate4(qgrid.delegates.HtmlDelegate):
	_cachedTags = {}
	_editorClass = TagEditor4

	def createEditor(self, parent, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if not colConfigX.editable:
			return

		# Removed failed attempt at parenting the editor to the view instead of
		# the editor widget, so that it can be bigger than the cell.
		# Last version in Git 6ff0e882ef210e82cfa4c593227ef7ca51188233

		# init the editor - usually TagEditor4, unless overridden in the editor
		editor = self._editorClass(parent)
		self.eeditor = editor

		editor.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		editor.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		editor._autoResizeToContents = True
		editor._showSelectionBorder = True
		#editor.setCompleterClass(completerClass=None, column=colConfigX.code,
		#                               entity_type=rowDataX['entity_type'],
		#                               project_id=rowDataX.get('project_id'))


		# Arguments that are passed to the QCompleter and used by the loader
		loaderArgs = {
			'column': colConfigX.code,
			'entity_type': rowDataX['entity_type'],
			'project_id': rowDataX.get('project_id')}
		editor.setCompleter(loaderArgs=loaderArgs)


		palette = self.eeditor.palette()
		palette.setBrush(QtGui.QPalette.Light,
		                 QtGui.QBrush(QtGui.QColor(50,50,50)))
		editor.setPalette(palette)

		editor.setFocus()
		editor.show()

		self.parent().isEditing = True # must be included in all createEditor methods
		return self.eeditor

	def setEditorData(self, editor, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		value = cellDataX['edit']

		if value:
			self.eeditor.clear()
			if isinstance(value, (list,tuple)):
				if isinstance(value[0], dict):
					self.eeditor.setTags([x['code'] for x in value])
				else:
					self.eeditor.setTags(value)
			else:
				self.eeditor.setTags(value.split(SEPATATOR))

		# Always create an item so we dont type into the first tag, and typing works right away
		self.editItem = self.eeditor.createItem()
		self.eeditor.setCurrentItem(self.editItem)
		self.eeditor.editItem(self.editItem)

	def setModelData(self, editor, model, index):
		tags = self.eeditor.tags()
		tagstr = u'#'.join(tags)
		model.setData(index, tagstr, Qt.EditRole)