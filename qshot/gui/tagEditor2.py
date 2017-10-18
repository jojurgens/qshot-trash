# Embedded file name: C:\qvisten_pipeline\qshot-dev\qshot\gui\tagEditor2.py
import qshot
from qshot.qt import Qt, QtGui as qg, QtCore as qc
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.api.cache as api_cache
import qshot.qt.projexui.xmultitagedit as xmultitagedit
from qshot.configg.gui import COLORS
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.delegates as qgrid_delegates
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.delegates as qgrid_delegates

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
COMPLETER_DEFAULT_MINIMUMWIDTH = 200


class CompleterPopup(qg.QListView):

	def showEvent(self, event):
		if self.verticalScrollBar().isVisible():
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
		else:
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
##		self.setMinimumHeight(self.sizeHint().height())
		super(CompleterPopup, self).showEvent(event)


class Completer(qg.QCompleter):

	def __init__(self, words, parent, APPX, column = ''):
		super(Completer, self).__init__(words, parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'TagCompleter')
		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(CompleterPopup(parent))


class TagCompleter(Completer):
	def __init__(self, words, parent, APP, entity_type = '', project_id = None, column = ''):
		words = APP.cache.tags.get(entity_type, project_id)
		super(TagCompleter, self).__init__(words, parent, APP)


class AssetCompleter(Completer):
	def __init__(self, words, parent, APP, entity_type = '', project_id = None, column = ''):
		words = [entity_type, 'p:%s' % project_id, 'a','ab','abc']
		super(AssetCompleter, self).__init__(words, parent, APP)


class Editor2(xmultitagedit.XMultiTagEdit):
	valueChanged = qc.pyqtSignal(object, unicode)
	__debug = register_logger(_LOGNAME + '.Editor2').debug

	def __init__(self, parent, APPX=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		super(Editor2, self).__init__(parent)
		self.DICT = self.__dict__
		self.__debug('')
		if not APPX:
			APPX = qshot.get_app_from_parent(parent)
		try:
			self.appx = qshot.core.connect_to_app2(self, APPX, 'TagEditor2')
		except:
			# Fix later: app not set on any parent when instancing Editor in ui file
			self.appx = None
			print('app not set on any parent when instancing Editor in ui file')
		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)
		self._instaLoad = False

		#self.minimumCompletionLength = 1

		from qshot.qt.QtGui import QBrush, QPalette, QColor
		palette = self.palette()
		palette.setBrush(QPalette.Highlight, QBrush(QColor(60, 60, 60)))
		self.setPalette(palette)

	def setCompleterClass(self, completerClass=None, column=None,
	                      instaLoad=False, **kwargs):
		self._completer_arguments = kwargs
		kwargs['column'] = column
		if completerClass:
			self._completerClass = completerClass
		elif column == 'tagstr':
			self._completerClass = TagCompleter
		elif column == 'assets':
			self._completerClass = AssetCompleter
		if instaLoad:
			self._instaLoad = True
			self.setCompleter()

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

	def setCompleter(self, completer=None):
		# SmAssetCompleter(words, parent, column, pconfig)
		# AssetCompleter(words, parent, APP, entity_type = '', project_id = None, column = '')
		if completer is None:
			completer = self._completerClass(None, self, self.appx, **self._completer_arguments)
		super(Editor2, self).setCompleter(completer)
		return

	def focusInEvent(self, event):
		if not self._instaLoad:
			self.setCompleter()
		super(Editor2, self).focusInEvent(event)

	"""
	def focusOutEvent(self, event):
		if not self._finishOnFocusOut:
			print 'CANCEL FOCUS OUT'
		else:
			print 'FOCUS OUT'
			super(Editor2, self).focusOutEvent(event)
	"""

TagEditor = Editor2

class Dialog(qg.QDialog):
	"""Dialog for editing tags (usually on multiple selected grid rows),
	with Add, remove and Replace radioButtons"""
	valueChanged = qc.Signal(str, list)

	def __init__(self, parent, APPX,
	             column = None,
	             entity_type = None,
	             project_id = None,
	             dataClass = None,
	             setDefaultCompleter = True, **kwargs):
		super(Dialog, self).__init__(parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'TagDialog')
##		self._project_id = project_id
##
##		if dataClass:
##			self._data
##		else:
##			self._data = scratch.DataDildo(entity_type, project_id)

		self.resize(197, 143)
		self.setWindowTitle('Edit Tags')
		self.verticalLayout = qg.QVBoxLayout(self)
		self.horizontalLayout = qg.QHBoxLayout()
		self.f_add = qg.QRadioButton(self)
		self.f_add.setText('Add')
		self.f_add.setChecked(True)
		self.horizontalLayout.addWidget(self.f_add)
		self.f_replace = qg.QRadioButton(self)
		self.f_replace.setText('Replace')
		self.horizontalLayout.addWidget(self.f_replace)
		self.f_remove = qg.QRadioButton(self)
		self.f_remove.setText('Remove')
		self.horizontalLayout.addWidget(self.f_remove)
		self.verticalLayout.addLayout(self.horizontalLayout)
		self.tagEdit = Editor2(self, self.appx)
		self.tagEdit.setCompleterClass(None, column,
		                               instaLoad=True,
		                               entity_type=entity_type,
		                               project_id=project_id)
		#self.tagEdit.setCompleter
##				, project_id,
##		                      dataClass, setDefaultCompleter, **kwargs)
		self.verticalLayout.addWidget(self.tagEdit)
		self.buttonBox = qg.QDialogButtonBox(self)
		self.buttonBox.setOrientation(qc.Qt.Horizontal)
		self.buttonBox.setStandardButtons(qg.QDialogButtonBox.Cancel | qg.QDialogButtonBox.Ok)
		self.verticalLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)
##		return


##		self.setCompleter()
##
##	def setCompleter(self):
##		completer = DictionaryCompleter(None, self,
##		                                self._entity_type, self._project_id)
##		self.tagEdit.setCompleter(completer)
##		#self.tagEdit.minimumCompletionLength = 1


	def accept(self, *x):
		for k in ('f_add', 'f_replace', 'f_remove'):
			if getattr(self, k).isChecked():
				operation = k[2:]

		self.valueChanged.emit(operation, self.tagEdit.tags())
		super(Dialog, self).accept(*x)


def showTagDialog(menu, entities, column, caller):
	"""Multi edit dialog, available when right clicking multiple rows in grid"""

	def editorCallback(menu, operation, tags, entities):
		#print operation, tags, len(entities)
		import qshot.api._base as api
		tags = [t.strip() for t in tags]

		entities = api.resolve_entities2(entities[0]['entity_type'], entities)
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

		#import qshot.entit ies.qgr id as qgrid
		try:
			afterDelegateSetValue(menu.parent(), taglist)
		except Exception as err:
			print repr(err)

	entities = [ x.sourcedata for x in menu.selected ]
	widget = menu.tagEditor = Dialog(menu, menu.APP, column,
	                                 entities[0]['entity_type'],
	                                 entities[0]['project_id'])
	widget.valueChanged.connect(lambda operation,
	                            tags: editorCallback(menu, operation, tags, entities))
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


# ------------------------------------------------------------------------------
# QGRID TAG CELLS

class TagColumn(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = self._defaults()
		super(TagColumn, self).__init__(*args, **kwargs)
##		if not ('cellClass' in kwargs and self.cellClass is kwargs['cellClass']):
##			raise AssertionError

	def _defaults(self):
		return {'datatype': 'tags',
				'code': 'tagstr',
				'nicename': 'Tags',
				'cellClass': TagCell,
				'cellDelegateClass': TagDelegate,
				'editable': True,
				'singleClick': False,
				'html': False,
				'wordwrap': True,
				'width': 80,
				'ASSET_COLUMN_HACK': False,
				'cellDelegateArgs': {'listGetter': None,
				                     'allow_custom': True,
				                     'whatsThisThing': 'Tags',
				                     'listWidth': 80}}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		tags = rowDataX[self.code]
		if not tags:
			return self._emptyPlaceholder
		else:
			if isinstance(tags, basestring):
				tag_codes = tags.split(CONFIG.tag_separator)
			else:
				if isinstance(tags[0], dict):
					tag_codes = [x['code'] for x in tags]
				else:
					tag_codes = tags
			#tag_codes = map(unicode, tag_codes)
			tag_codes = sorted(tag_codes, key=lambda x: x.lower())
			tag_display = ', '.join(tag_codes)
			entry = {
				'value':   tags,
				'display': tag_display,
				'edit':    tag_codes,
				'group':   tag_display,
				'sort':    tag_display,
			    'hello':   'qr2r234rrft3rt'
			}
		return entry


	def _onDelegateSetModelData(self, view, editor, index, values):
		# good god, this is ugly, but just want to get this to work.
		# This needs to be refactored to using signals as soon as possible
		view.APP_HACK.execute_command('tags_updated',
		                              {'colname': self.code,
		                               'rowdata': index.internalPointer()._sourceData_,
		                               'values': values})
##		                              {'view': view,
##		                               'column': self,
##		                               'index': index,
##		                               'editor': editor,
##		                               'values': values})




class TagCell(qgrid_data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = False

	def setCellData(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		self.value_display = ', '.join(self.value.split('#'))
		# fixme: tagEditor expects projectname and project_id to always be present
		if self.sourceData[0]['projectname']=='solan3' \
		   and self._columnConfig.code in ('tagstr','vfx_tags'):
			if self._columnConfig.code == 'vfx_tags':
				self.value = self._rowSourceData.get('tagstr','')
				tags = [x for x in self.value.split('#') if x.lower().startswith('vfx')]
			else:
				tags = [x for x in self.value.split('#') if not x.lower().startswith('vfx')]
			self.value_display = ', '.join(tags)
		else:
			self.value_display = ', '.join(self.value.split('#'))
		self.value_sort = self.value_display
		return self.value_display


class EntityCell(qgrid_data.Cell):

	def setCellData(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = [ x.get('shortname') or x['code'] for x in self.value ]
		self.value_display = ', '.join(names)

class AssetColumn(TagColumn):
	_emptyPlaceholder = {
			'value': '',
			'display': '',
			'edit': '',
			'group': 'none',
			'sort': 'zzzzz',
			'pixmap': None,
	        'missingAssets': True,
	        'hello': '30iedo93ui',
		    'cellValuePlaceholder': True}
	def _defaults(self):
		x = super(AssetColumn, self)._defaults()
		x.update({'code': '_assets',
		          'nicename': 'Assets',
		          'html': True})
		return x

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		tags = rowDataX.get(self.code)
		if not tags:
			return self._emptyPlaceholder
		if isinstance(tags, basestring):
			raise TypeError('this has been refactored, dude')

		display = []
		for x in tags:
			text = x.get('shortname') or x['code']
			asstype = x['type'].lower()
			if asstype == 'char':
				text = '<font color=%s>%s</font>' % (COLORS.asset.char, text)
##			elif 'morten' in asstype:
##				text = '<font color=%s>%s</font>' % (COLORS.asset.prop_morten, text)
##			elif 'bakery' in asstype:
##				text = '<font color=%s>%s</font>' % (COLORS.asset.prop_bakery, text)
			elif asstype.startswith('prop'):
				text = '<font color=%s>%s</font>' % (COLORS.asset.prop2, text)
			elif asstype == 'set':
				text = '<font color=%s>%s</font>' % (COLORS.asset.set2, text)
			else:
				text = '<font color=lightgrey>%s</font>' % text
			display.append(text)
		entry = {
	        'value':   tags,
	        'display': ', '.join(display),
	        'edit':    tags,
	        'group':   ', '.join(display),
	        'sort':    ', '.join(display),
		    'hello':   '233r43262t663udsgf'
	    }
		return entry


class __AssetListCell(qgrid_data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = False

	def setCellData(self):
		if not self.value or self.value=='deferred_assets':
			self.value = self._rowSourceData.get('_assets', 'deferred_assets')
		if self.value=='deferred_assets':
##			print 'ASS', 'deferred_assets'
			self.value_display = 'fuck'
			return 'deferred_assets'
		names = []
		if self.value!='MISSING DATA PLACEHOLDER':
			for x in self.value:
				text = x.get('shortname') or x['code']
				asstype = x['type'].lower()
				if asstype == 'char':
					text = '<font color=%s>%s</font>' % (COLORS.asset.char, text)
	##			elif 'morten' in asstype:
	##				text = '<font color=%s>%s</font>' % (COLORS.asset.prop_morten, text)
	##			elif 'bakery' in asstype:
	##				text = '<font color=%s>%s</font>' % (COLORS.asset.prop_bakery, text)
				elif asstype.startswith('prop'):
					text = '<font color=%s>%s</font>' % (COLORS.asset.prop2, text)
				elif asstype == 'set':
					text = '<font color=%s>%s</font>' % (COLORS.asset.set2, text)
				else:
					text = '<font color=lightgrey>%s</font>' % text
				names.append(text)
	##		self.value_display = '<font color=lightgrey>,</font> '.join(names)
			self.value_display = ', '.join(names)
	##		print 'ASS', [x['code'] for x in self.value]

	def get_tooltip(self):
		assets = sorted(self.value, key=lambda x: (x['type'], x['code'].lower()))
		text = ['<table>']
		text = []
		for ass in assets:
			typ = '<td nowrap style="color:rgb(77,77,77)">{type}</td>'
			code = '<td nowrap><b>{code}</b></td></tr>'
			#text.append(('<tr>' + code + typ + '</tr>').format(**ass))
			text.append('<b>{code}</b> <font color=grey>({type})</font>'.format(**ass))

		#text.append('</table>')
		return '<br>'.join(text)



class TagDelegate(qgrid_delegates.HtmlDelegate):
	_cachedTags = {}
##	_parsedTags = {}
##	_completerClass = DictionaryCompleter
	_editorClass = Editor2


##	def __init__(self, parent, *args, **kwargs):
##		super(TagDelegate, self).__init__(parent, *args, **kwargs)
####		self.after_delegate_setvalue = kwargs.get('after_delegate_setvalue')
####
######		self.fitteBANG = None
######		return


	def createEditor(self, parent, option, index):
		import qshot.scratch
		return qshot.scratch.tageditorCraete(self, index, parent, option)


	def setEditorData(self, editor, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		value = cellDataX['edit']

		if value:
##			print 'setEditorData', value
##			if self.fitteBANG and self.fitteBANG == value:
##				self.fitteBANG
##			self.fitteBANG = value
			self.eeditor.clear()
			if isinstance(value, (list,tuple)):
				if isinstance(value[0], dict):
					self.eeditor.setTags([x['code'] for x in value])
				else:
					self.eeditor.setTags(value)
			else:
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
##		self.columnSingle._onDelegateSetModelData(self.parent(), editor, index, tags)
##		super(TagDelegate, self).setModelData(editor, model, index)



def application_refreshTagWidgets(APP, colname, rowdata, values): # 2.6.5 tags
	"""Called by main App. Refreshes tag cache and updates all relevant widgets."""
	etype = rowdata['entity_type']
	pid = rowdata['project_id']
	if etype=='Shot':
		# Refresh the tag cache if any new values inserted
		cache = APP.cache.update_and_get_and_stuff('tags', {'entity_type': etype,
		                                                       'project_id': pid,
		                                                       'values': values})
		tags = cache.get(etype, pid)

		combos = APP.registry.things['tagCombo'][(etype, pid)]
		for combo in APP.registry.things['tagCombo'][(etype, pid)]:
			try:
				combo.setComboData(tags)
			except:
				print 'TAG ERROR: combo.setComboData()'
	elif etype=='Asset':
		listWidgets = APP.registry.pagewidgets['tagListWidget'][(etype, pid)]
		import qshot.api.requests as api_requests
		tags = api_requests._asset_sidebar__get_stuff('tags', rowdata['projectname'])
		listWidgets[0].load(tags)



if __name__=='__main__':
	class Test(Dialog):
		def __init__(self, *x):
			super(Test, self).__init__(*x)
			self.label = qg.QLabel('')
			self.verticalLayout.addWidget(self.label)

		def accept(self, *x):
			for k in ('f_add', 'f_replace', 'f_remove'):
				if getattr(self, k).isChecked():
					operation = k[2:]
			self.label.setText(operation + ': ' + ','.join(self.tagEdit.tags()))

	from qshot.qt.darkscheme import applyScheme
	qapp = qg.QApplication([])
	widget = Test(None, 'Shot', 958)
	applyScheme(widget)
	widget.show()

	def cb(*x):
		print x


	widget.valueChanged.connect(cb)
	qapp.exec_()