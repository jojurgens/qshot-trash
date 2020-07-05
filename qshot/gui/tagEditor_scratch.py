from qshot.qt import Qt, QtGui as qg, QtCore as qc
import qshot.config as CONFIG
import qshot.api.cache as api_cache
import qshot.qt.projexui.xmultitagedit as xmultitagedit

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)
LOG = getLogger(_LOGNAME).debug
COMPLETER_DEFAULT_MINIMUMWIDTH = 100
SEPATATOR = qshot.constants.TAG_SEPARATOR


class DataDildo(object):
	def __init__(self, entity_type, project_id):
		pass

	def words(self):
		import qshot.qt.widgets.checkBoxCombo as cb
		return cb.ANIMALS

class DictionaryCompleter(object):

	def cachedData(self):
		return api_cache.TagCache.get_tags(self._entity_type, self._project_id, refresh=True)


class Editor(object):
	__debug = getLogger(_LOGNAME+'.Editor').debug

##	def setCompleter(self, data, minimumWidth=None, caller=''):
##		"""Called by:
##		   Details._setup_completers()
##		"""
##		if caller!='Details._setup_completers':
##			caller
##		completerclass = completerclass or DictionaryCompleter
##		completer = completerclass(words, self.parent(), entity_type,
##		                           minimumWidth=minimumWidth)
##		super(Editor, self).setCompleter(completer)

	def setValue(self, value, blockSignals=True):
		self.__debug('')
		self._defaultValue = value
		self.clear()
		if not value:
			return
		if isinstance(value, basestring):
			value = value.split(qshot.constants.TAG_SEPARATOR)
		self.setTags(value)

	def _emitValueChanged(self, *x):
		self.__debug('')
		self.valueChanged.emit(self, qshot.constants.TAG_SEPARATOR.join(self.tags()))

	def setupCopyPaste(self, copyButton, pasteButton):
		if copyButton:
			copyButton.clicked.connect(lambda *x: self.copy())
		if pasteButton:
			pasteButton.clicked.connect(lambda *x: self.paste())

	"""
	def focusOutEvent(self, event):
		if not self._finishOnFocusOut:
			print 'CANCEL FOCUS OUT'
		else:
			print 'FOCUS OUT'
			super(Editor, self).focusOutEvent(event)
	"""
TagEditor = Editor

def editorCallback(menu, operation, tags, entities):
	print operation, tags, len(entities)
	import qshot.api._base as api
	tags = [t.strip() for t in tags]

	entities = api.resolve(entities[0]['entity_type'], entities)
	taglist = []
	for e in entities:
		tagstr = e.tagstr or ''
		if operation == 'replace':
			e.tagstr = SEPATATOR.join([t.strip() for t in tags if t])
		else:
			taglist = [t.strip() for t in tagstr.split(SEPATATOR) if t]
			for t in tags:
				if operation == 'add' and t not in taglist:
					taglist.append(t)
				elif operation == 'remove' and t in taglist:
					taglist.pop(taglist.index(t))
			e.tagstr = SEPATATOR.join(taglist)

	entities[0].commit()
	for e in entities:
		# hacky ha ha
		menu.signal_command.emit('save_multiple_sep2014',
		                         {'entities':[(e['entity_type'], e['id'])],
		                          'key':'tagstr',
		                          'value': e['tagstr'],
		                          'hello': 'tagEditorScratch/editorCallback'})

	#import qshot.entit ies.qgr id as qgrid
	try:
		afterDelegateSetValue(menu.parent(), taglist)
	except Exception as err:
		print repr(err)

# ------------------------------------------------------------------------------

class Delegate(object):


	def createEditor(self, parent, option, index):
		self.model = self.parent().model()
		self.index = index
		item = index.internalPointer()

		self.eeditor = self._editorClass(parent)
		self.eeditor.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.eeditor.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

#		#get, cell_coordinates relative to viewport, move widget
		r = option.rect#.getCoords()
		#self.eeditor.setGeometry(self.rect())
		self.eeditor.resize(r.width(),r.height())
		self.eeditor.move(r.x(),r.y())

		# tags completer
##		import qshot.api.cache as api_cache
##		self._cache = api_cache.Tags()
##		tags = self._cache.get_tags(item._sourceData_['entity_type'],
##		                            item._sourceData_['project_id'])

		self.eeditor.setCompleter(None,
		                          item.itemRowSourceData['entity_type'],
		                          item.itemRowSourceData['project_id'])

##		editItem = self.eeditor.createItem()
##		if editItem:
##			self.eeditor.setCurrentItem(editItem)
##			self.eeditor.editItem(editItem)

		self.eeditor.show()
		return self.eeditor


	def setEditorData(self, editor, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		value = cellDataX['edit']

		if value:
##			print 'setEditorData', value
##			if self.fitteBANG and self.fitteBANG == value:
##				self.fitteBANG
##			self.fitteBANG = value
			self.eeditor.clear()
			if isinstance(value, list):
				#if value and isinstance(value[0], dict):
				self.eeditor.setTags([x['code'] for x in value])
			elif isinstance(value, basestring):
				self.eeditor.setTags(value.split(SEPATATOR))

		# Hack: Always create an item so we dont type into the first tag,
		# and typing works right away
		self.editItem = self.eeditor.createItem()
		self.eeditor.setCurrentItem(self.editItem)
		self.eeditor.editItem(self.editItem)
		#self.eeditor.setFocus(True)

	def setModelData(self, editor, model, index):
		tags = self.eeditor.tags()
		tagstr = SEPATATOR.join(tags)
		model.setData(index, tagstr, Qt.EditRole)
		if self.after_delegate_setvalue is not None:
			self.after_delegate_setvalue(self.parent(), tags)


class AfterSave(object):
	def __init__(self, view, tags):
		self.view = view
		self.tags = tags
		self.refreshFilterBox()
		self.refreshCache()

	def refreshFilterBox(self):
		boxes = self.view.topLevelWidget().currentPage().sidebar.boxes
		if 'tags' not in boxes:
			return
		box = boxes['tags']
		currentTags = box.listWidget.values
		currentTagsLen = len(currentTags)
		#if any([t not in currentTags for t in tags]):
		for t in self.tags:
			currentTags.append(t)
		currentTags = sorted(set(currentTags))
		if len(currentTags) != currentTagsLen:
			# this won't remove tags
			self.view.topLevelWidget().currentPage().sidebar.boxes['tags'].load(currentTags)

	def refreshCache(self):
		api_cache.TagCache.clear_cache()

##def refresh_tags():
##	global SHOT_TAGS
##	tm = time.time()
##	_tags_query = db.execute(("SELECT tagstr FROM Shot "
##	                           "WHERE projectname!='solan2' AND retired=0 "
##	                           "GROUP BY tagstr"))
##	tags = []
##	for t in _tags_query:
##		if t['tagstr']:
##			tags.extend(t['tagstr'].split(' '))
##	SHOT_TAGS = sorted(set(tags))
##	print 'tag query', round(time.time()-tm, 3)


if __name__=='__main__':
	qapp = qg.QApplication([])
	widget = Dialog(None, 'Asset')
	widget.show()
	def cb(*x):
		print x
	widget.valueChanged.connect(cb)
	qapp.exec_()