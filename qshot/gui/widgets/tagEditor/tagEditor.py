from __future__ import absolute_import
from qshot.qsix import unicode
from qshot.qsix import basestring

import qshot
from qshot import qgrid
import qshot.constants as c
from qshot.qt import Qt, QtGui, QtCore
from qshot.qt.style.stylesheet.tag_colors import TagColors


from qshot import loggers
LOG = loggers.getLogger(__name__)


from . import projex_multitagedit

class CompleterPopup(QtGui.QListView):
	def showEvent(self, event):
		print('CompleterPopup.showEvent 1')
		if self.verticalScrollBar().isVisible():
			print('CompleterPopup.showEvent 2')
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
			print('CompleterPopup.showEvent 3')
		else:
			print('CompleterPopup.showEvent 5')
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
			print('CompleterPopup.showEvent 6')
		##self.setMinimumHeight(self.sizeHint().height())
		super(CompleterPopup, self).showEvent(event)
		print('CompleterPopup.showEvent 7')


class TagCompleter(QtGui.QCompleter):
	def __init__(self, words, parent, loader=None, loaderArgs=None):
		loader = loader or TagLoader

		if words is not None:
			self._loader = None
			self._words = words
		else:
			self._loader = loader(**loaderArgs)
			self._words = self.fetchWords()

		super(TagCompleter, self).__init__(self._words, parent)

		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(CompleterPopup(parent))

	def fetchWords(self, refresh=False):
		return self._loader.get_tags()

	def addWord(self, word):
		if word not in self._words:
			self._words.append(word)
			self.model().setStringList(self._words)
			if self._loader:
				self._loader.clear_tags()


class TagLoader(object):
	def __init__(self, entity_type, project_id, column, refresh=False):
		self._loaderArgs = locals().copy()
		del self._loaderArgs['self']

	def get_tags(self):
		print('TagLoader.get_tags 1')
		from qshot import api
		# self.formValues[k] = GigaCache.get_columnvalues(self.entity_type, k)
		self.values = api.TagCacheNew.get_tags(**self._loaderArgs)
		print('TagLoader.get_tags 2')
		return self.values

	def clear_tags(self):
		from qshot import api
		api.TagCacheNew.clear_tags(**self._loaderArgs)



class TagEditor(projex_multitagedit.XMultiTagEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)

	def __init__(self, parent):#, words=None, loader=None, loaderArgs=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		projex_multitagedit.XMultiTagEdit.__init__(self, parent) # super
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__
			self.setStyleSheet('background-color: rgb(100, 100, 100)')
		##self._lazyLoad = {
		##    'words': None,
		##    'reader': None,
		##    'readerArguments': None}

		self._completerClass = TagCompleter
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
			if not isinstance(completer, TagCompleter):
				# Too much hassle otherwise...
				raise TypeError('Completer must be an instance of TagCompleter')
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
	##		super(TagEditor, self).focusOutEvent(event)



# ------------------------------------------------------------------------------
# QGRID TAG CELLS

class TagColumn(qgrid.columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = self._defaults()
		super(TagColumn, self).__init__(*args, **kwargs)
		self.tagColors = TagColors()

	def _defaults(self):
		return {
			'datatype': 'tags',
			'code': 'tagstr',
			'nicename': 'Tags',
			'cellDelegateClass': TagDelegate4,
			'editable': True,
			'singleClick': False,
			'html': True,
			'wordwrap': True,
			'width': 80,
			'ASSET_COLUMN_HACK': False,
			'cellDelegateArgs': {
				'listGetter': None,
				'allow_custom': True,
				'whatsThisThing': 'Tags',
				'listWidth': 80
			}
		}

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

			tag_codes = sorted(set(tag_codes), key=lambda x: x.lower())
			tag_str = ', '.join(tag_codes)
			entry = {
				'value': tags,
				'display': self.tagColors.format_html(tag_codes),
				'edit': tag_codes,
				'group': tag_str,
				'sort': tag_str,
			    'hello': '23u7ertsuyw'
			}
		return entry

	def serializeColumnValue(self, row):
		values = self.dataSetter(None, None, None, row)
		return values['display']


class TagDelegate4(qgrid.delegates.HtmlDelegate):
	_cachedTags = {}
	_editorClass = TagEditor

	def createEditor(self, parent, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if not colConfigX.editable:
			return

		# Removed failed attempt at parenting the editor to the view instead of
		# the editor widget, so that it can be bigger than the cell.
		# Last version in Git 6ff0e882ef210e82cfa4c593227ef7ca51188233

		# init the editor - usually TagEditor, unless overridden in the editor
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




import qshot.qt.style as qtstyle

if qshot._NAVIGATION_HELPER:
	# Fixme: Verfy similar code for setting asset name colors:
	from qshot.gui.columns.entity_columns import AssetCodeColumn
	from qshot.gui.widgets.tagEditor.TagEditor import AssetColumn

class AssetColumn(TagColumn):
	_emptyPlaceholder = {
			'value': '',
			'display': '',
			'edit': '',
			'group': 'none',
			'sort': 'zzzzz',
			'pixmap': None,
	        'hello': '30iedo93ui',
		    'cellValuePlaceholder': True}
	def _defaults(self):
		x = super(AssetColumn, self)._defaults()
		x['code'] = qshot.RELX+'assets'
		x['nicename'] = 'Assets'
		return x

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		colors = qtstyle.colors.asset_cell
		tags = rowDataX.get(self.code) # type: dict
		if not tags:
			return self._emptyPlaceholder
		if isinstance(tags, basestring):
			raise TypeError('this has been refactored, dude')

		display = []
		for x in tags:
			text = x.get('shortname') or x['code']
			asstype = x.get('type').lower()
			if asstype in ('char', 'animal'):
				text = '<font color=%s>%s</font>' % (colors.char, text)
			elif asstype.startswith('prop'):
				text = '<font color=%s>%s</font>' % (colors.prop2, text)
			elif asstype == 'set':
				text = '<font color=%s>%s</font>' % (colors.set2, text)
			elif asstype == 'vfx':
				text = '<font color=%s>%s</font>' % (colors.vfx, text)
			elif asstype in ('setdress', 'setprop'):
				text = '<font color=%s>%s</font>' % (colors.setdress, text)
			elif asstype.startswith('vehicle'):
				text = '<font color=%s>%s</font>' % (colors.vehicle, text)
			else:
				text = '<font color=%s>%s</font>' % (colors.default, text)
			display.append(text)
		entry = {
	        'value':   tags,
	        'display': ' '.join(display),
	        'edit':    tags,
	        'group':   ' '.join(display),
	        'sort':    ', '.join(display).lower(),
		    'hello':   '233r43262t663udsgf'
	    }
		return entry

	def serializeColumnValue(self, row):
		values = self.dataSetter(None, None, None, row)
		return ', '.join([x['code'] for x in values['value']])


def application_refreshTagWidgets(APP, colname, rowdata, values):
	"""Called by main App. Refreshes tag cache and updates all relevant widgets."""
	# old stop motion poop only?
	# ONLY USED BY qshot.entities.shot.form.shotform_save.save()

	# https://github.com/qvistenanimation/qshot/issues/37
	etype = rowdata['entity_type']
	pid = rowdata['id'] if etype=='Project' else rowdata['project_id']
	if etype=='Shot':
		# Refresh the tag cache if any new values inserted
		from qshot.api import TagCacheOld
		TagCacheOld.insert_tags(etype, pid, values)
		# 2020-07-05 @tags-refactor/cleanup
		##tags = cache.get(etype, pid)

		##if 'tagCombo' in APP.registry.things:
		##	widgets = APP.registry.things['tagCombo'].get((etype, pid))
		##	for combo in widgets:
		##		try:
		##			combo.setComboData(tags)
		##		except:
		##			qshot.RAISE_HELL('TAG ERROR: combo.setComboData()')
		##else:
		##	tagCache = APP.registry.things['tags']
		##	tagCache.clear()

	elif etype=='Asset':
		listWidgets = APP.registry.pagewidgets['tagListWidget'][(etype, pid)]
		from qshot.api import requests as api_requests
		tags = api_requests._asset_sidebar__get_stuff('tags', rowdata['projectname'])
		listWidgets[0].load(tags)
	elif etype=='Version':
		# @dkdl391 - Refresh Version tag box after edit - too broken at the moment
		pass
		##listWidgets = APP.THINGS['tagListWidget'][(etype, pid)]
		##from qshot.api import requests
		##tags = requests.getTags('Version', rowdata['project_id'])
		##if len(tags) != len(listWidgets[0].values):
		##	listWidgets[0].load(tags)

	elif etype=='Assetfile':
		# @dkdl392 - Refresh combo after edit
		from qshot.lib.qdebug.testdata import ASSET_CATEGORIES
		listWidgets = ASSET_CATEGORIES['tagListWidget'][(etype, pid)]
		tags = listWidgets[0].loadTags()
		if len(listWidgets) > 1:
			for w in listWidgets[1:]:
				w.loadTags(tags)
