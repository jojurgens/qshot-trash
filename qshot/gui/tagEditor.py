from qshot.qt import Qt, QtGui as qg, QtCore as qc
import qshot.config as CONFIG
import qshot.api.cache as api_cache
import qshot.qgrid.data
import qshot.qgrid.columns
import qshot.qgrid.delegates
import qshot.qt.projexui.xmultitagedit as xmultitagedit
#CONFIG.tag_separator = '#'):

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
LOG = register_logger(_LOGNAME).debug

class DictionaryCompleter(qg.QCompleter):
	def __init__(self, words, parent, entity_type=None, project_id=None, minimumWidth=None):
		self._entity_type = entity_type
		self._project_id = project_id
		words = words or self.cachedData()
		qg.QCompleter.__init__(self, words, parent)
		self.setCaseSensitivity(Qt.CaseInsensitive)
		if minimumWidth:
			self.popup().setMinimumWidth(minimumWidth)

	def cachedData(self):
		return api_cache.Tags.get(self._entity_type,
	                              self._project_id,
		                          refresh=True)

	def complete(self, *args):
		print 'COMPLETE', args
		super(DictionaryCompleter, self).complete(*args)

##	def popup(self):
##		pip = super(DictionaryCompleter, self).popup()
##		return pip


##	def cachedData(self, rowSourceData):
##		import qshot.api.cache as api_cache
##		if rowSourceData['entity_type']=='Asset':
##			return api_cache.Tags.get(rowSourceData['entity_type'], None)
##		else:
##			return api_cache.Tags.get(rowSourceData['entity_type'],
##			                          rowSourceData['project_id'])

class Editor(xmultitagedit.XMultiTagEdit):
	valueChanged = qc.pyqtSignal(object, unicode)
	__debug = register_logger(_LOGNAME+'.Editor').debug

	def __init__(self, parent, entity_type=''):
		super(Editor, self).__init__(parent)
		self.__debug('')
		self._defaultValue = None
		self.entity_type = entity_type

##		self._highlightColor = qg.QColor(181, 209, 244, 30)
##		self._tagColor       = qg.QColor(181, 209, 244, 50)
##		self._borderColor    = qg.QColor(150, 178, 213)

		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)

		if entity_type:
			self.setCompleter(None, entity_type)
		self.minimumCompletionLength = 1

		from qshot.qt.QtGui import QBrush, QPalette, QColor
		palette = self.palette()
		palette.setBrush(QPalette.Highlight, QBrush(QColor(60,60,60)))
		self.setPalette(palette)

	def setCompleter(self, words, entity_type='',
	                 completerclass=None, minimumWidth=None, caller=''):
		"""Called by:
		   Details._setup_completers()
		"""
		if caller!='Details._setup_completers':
			caller
		completerclass = completerclass or DictionaryCompleter
		completer = completerclass(words, self, entity_type, minimumWidth=minimumWidth)
		super(Editor, self).setCompleter(completer)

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



class Dialog(qg.QDialog):
	"""Dialog for editing tags (usually on multiple selected grid rows),
	with Add, remove and Replace radioButtons"""
	valueChanged = qc.Signal(str, list)
	def __init__(self, parent=None, entity_type=None, project_id=None):
		super(Dialog, self).__init__(parent)
		self._entity_type = entity_type
		self._project_id = project_id
		self.resize(197, 143)
		self.verticalLayout = qg.QVBoxLayout(self)

		self.horizontalLayout = qg.QHBoxLayout()

		self.f_add = qg.QRadioButton(self)
		self.horizontalLayout.addWidget(self.f_add)

		self.f_replace = qg.QRadioButton(self)
		self.horizontalLayout.addWidget(self.f_replace)

		self.f_remove = qg.QRadioButton(self)
		self.horizontalLayout.addWidget(self.f_remove)

		self.verticalLayout.addLayout(self.horizontalLayout)

		self.tagEdit = Editor(self)
		self.verticalLayout.addWidget(self.tagEdit)

		self.buttonBox = qg.QDialogButtonBox(self)
		self.buttonBox.setOrientation(qc.Qt.Horizontal)
		self.buttonBox.setStandardButtons(qg.QDialogButtonBox.Cancel|qg.QDialogButtonBox.Ok)

		self.verticalLayout.addWidget(self.buttonBox)

		qc.QObject.connect(self.buttonBox, qc.SIGNAL("accepted()"), self.accept)
		qc.QObject.connect(self.buttonBox, qc.SIGNAL("rejected()"), self.reject)
		qc.QMetaObject.connectSlotsByName(self)

		self.setWindowTitle("Edit Tags")

		self.f_add.setText("Add")
		self.f_add.setChecked(True)
		self.f_replace.setText("Replace")
		self.f_remove.setText("Remove")

		self.tagEdit.setCompleter()

##	def setCompleter(self):
##		completer = DictionaryCompleter(self.cachedData(), self)
##		self.tagEdit.setCompleter(completer)
##		#self.tagEdit.minimumCompletionLength = 1


	def accept(self, *x):
		for k in ('f_add', 'f_replace', 'f_remove'):
			if getattr(self, k).isChecked():
				operation = k[2:]
		self.valueChanged.emit(operation, self.tagEdit.tags())
		super(Dialog, self).accept(*x)


def showDialog(menu):
	entities = [x.sourcedata for x in menu.selected]
	widget = menu.tagEditor = Dialog(menu, entities[0]['entity_type'],
	                                         entities[0]['project_id'])

	widget.valueChanged.connect(
	    lambda operation, tags:  editorCallback(menu, operation, tags, entities))
	widget.show()
	#menu.tagEditor.tagEdit.setFocus()

	editItem = widget.tagEdit.createItem()
	if editItem:
		widget.tagEdit.setCurrentItem(editItem)
		widget.tagEdit.editItem(editItem)

##	from qshot.qt.QtGui import QBrush, QPalette, QColor
##	palette = widget.tagEdit.palette()
##	palette.setBrush(QPalette.Highlight, QBrush(QColor(60,60,60)))
##	widget.tagEdit.setPalette(palette)

def editorCallback(menu, operation, tags, entities):
	print operation, tags, len(entities)
	import qshot.api._base as api
	tags = [t.strip() for t in tags]

	entities = api.resolve(entities[0]['entity_type'], entities)
	taglist = []
	for e in entities:
		tagstr = e.tagstr or ''
		if operation == 'replace':
			e.tagstr = u'#'.join([t.strip() for t in tags if t])
		else:
			taglist = [t.strip() for t in tagstr.split('#') if t]
			for t in tags:
				if operation == 'add' and t not in taglist:
					taglist.append(t)
				elif operation == 'remove' and t in taglist:
					taglist.pop(taglist.index(t))
			e.tagstr = u'#'.join(taglist)

	entities[0].commit()
	for e in entities:
		# hacky ha ha
		menu.signal_command.emit('save_multiple_sep2014',
		                         {'entities':[(e['entity_type'], e['id'])],
		                          'key':'tagstr',
		                          'value': e['tagstr']})

	#import qshot.entities.qgrid as qgrid
	afterDelegateSetValue(menu.parent(), taglist)


# ------------------------------------------------------------------------------
# QGRID TAG CELLS

class Column(qshot.qgrid.columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = {
		    'datatype': 'tags',
		    'code': 'tagstr',
		    'nicename': 'Tags',
		    'cellClass': Cell, # defined below
		    'cellDelegateClass': Delegate,
		    'editable': True,
		    'singleClick': False, # aaaahhhrrrgggghhh
		    #'cellContextMenu': 123, # defined below,
		    #'showMenuOnDoubleClick': None,
		    'width': 80,
		    'cellDelegateArgs': {
		                'listGetter': None,
		                'allow_custom': True,
		                'whatsThisThing': 'Tags',
		                'after_delegate_setvalue': AfterSave,
		                'listWidth': 80
		            }
		    #'copyable': False,
		    #'progressBar': None
		}
		super(Column, self).__init__(*args, **kwargs)


class Cell(qshot.qgrid.data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = False

	def set_data(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		self.value_display = ', '.join(self.value.split('#'))



##class DelegateEdit(Editor):
##	def __init__(self, parent):
##		super(DelegateEdit, self).__init__(parent)
##		self._editing = False
##		self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
##		self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
##		self.minimumCompletionLength = 1



class Delegate(qshot.qgrid.delegates.BaseDelegate):
	_cachedTags = {}
	#_completerClass = DictionaryCompleter
	_editorClass = Editor

	def __init__(self, parent, *args, **kwargs):
		super(Delegate, self).__init__(parent, *args, **kwargs)
		self.after_delegate_setvalue = kwargs.get('after_delegate_setvalue')
		self.fitteBANG = None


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

##		# tags completer
##		import qshot.api.cache as api_cache
##		tags = self.cachedData(item._sourceData_)

##		editItem = self.eeditor.createItem()
##		if editItem:
##			self.eeditor.setCurrentItem(editItem)
##			self.eeditor.editItem(editItem)

		self.eeditor.show()
		return self.eeditor


	def setEditorData(self, editor, index):
		item = index.internalPointer()

		value = index.model().data(index, Qt.EditRole)
		if value:
##			print 'setEditorData', value
##			if self.fitteBANG and self.fitteBANG == value:
##				self.fitteBANG
##			self.fitteBANG = value
			self.eeditor.clear()
			self.eeditor.setTags(value.split('#'))
			# Always create an item so we dont type into the first tag, and typing works right away
		self.editItem = self.eeditor.createItem()
		self.eeditor.setCurrentItem(self.editItem)
		self.eeditor.editItem(self.editItem)
		#self.eeditor.setFocus(True)

	def setModelData(self, editor, model, index):
		tags = self.eeditor.tags()
		tagstr = u'#'.join(tags)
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
		boxes = self.view.topLevelWidget().current_page().sidebar.boxes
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
			self.view.topLevelWidget().current_page().sidebar.boxes['tags'].load(currentTags)

	def refreshCache(self):
		api_cache.Tags.clear()

##def refresh_tags():
##	import qshot.sql.helpers as sqh
##	global SHOT_TAGS
##	tm = time.time()
##	_tags_query = sqh.execute(("SELECT tagstr FROM Shot "
##	                           "WHERE projectname!='solan2' AND retired=0 "
##	                           "GROUP BY tagstr"))
##	tags = []
##	for t in _tags_query:
##		if t['tagstr']:
##			tags.extend(t['tagstr'].split(' '))
##	SHOT_TAGS = sorted(set(tags))
##	print 'tag query', round(time.time()-tm, 3)


if __name__=='__main__':
	app = qg.QApplication([])
	widget = Dialog(None, 'Asset')
	widget.show()
	def cb(*x):
		print x
	widget.valueChanged.connect(cb)
	app.exec_()