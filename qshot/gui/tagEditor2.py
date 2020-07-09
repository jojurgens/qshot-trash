# Please see shotform_assetboxes.py for some leftover code
import qshot
from qshot import api
from qshot.qt import Qt, QtGui as qg, QtCore as qc
import qshot.qt.qthelpers as qth
import qshot.constants as c
import qshot.config as CONFIG
import qshot.api.cache as api_cache
import qshot.qt.projexui.xmultitagedit as xmultitagedit
from qshot.config._stupid_gui_config import COLORS

import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)
COMPLETER_DEFAULT_MINIMUMWIDTH = 200
SEPATATOR = qshot.constants.TAG_SEPARATOR


class CompleterPopup(qg.QListView):
	def showEvent(self, event):
		if self.verticalScrollBar().isVisible():
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
		else:
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
		super(CompleterPopup, self).showEvent(event)

class Completer(qg.QCompleter):
	def __init__(self, words, parent, APPX, column = ''):
		super(Completer, self).__init__(words, parent)
		if APPX:
			self.appx = qshot.core.connect_to_app2(self, APPX, 'TagCompleter')
		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(CompleterPopup(parent))

class TagCompleter(Completer):
	def __init__(self, words, parent, APP, entity_type='', project_id=None, **swallow):
		words = api.TagCache.get_tags(entity_type, project_id)
		super(TagCompleter, self).__init__(words, parent, APP)


class Editor2(xmultitagedit.XMultiTagEdit):
	valueChanged = qc.pyqtSignal(object, unicode)
	__debug = getLogger(_LOGNAME + '.Editor2').debug

	def __init__(self, parent, APPX=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		super(Editor2, self).__init__(parent)
		self.DICT = self.__dict__
		self.__debug('')
		if APPX:
			self.app18 = qshot.core.connect_to_app2(self, APPX, 'TagEditor2')
		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)
		self._instaLoad = False

		#self.minimumCompletionLength = 1

		from qshot.qt.QtGui import QBrush, QPalette, QColor
		palette = self.palette()
		palette.setBrush(QPalette.Highlight, QBrush(QColor(60, 60, 60)))
		self.setPalette(palette)

	def setCompleterClass(self, completerClass=None,
	                      instaLoad=False, **completerArguments):
		self._completerArguments = completerArguments
		if completerClass:
			self._completerClass = completerClass
		elif completerArguments['column']=='tagstr':
			# THIS SUUUUUUUUCKS
			self._completerClass = TagCompleter
		else:
			raise qshot.exc.ArgumentError('completerClass')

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
			value = value.split(c.TAG_SEPARATOR)
		self.setTags(value)

	def _emitValueChanged(self, *x):
		self.__debug('')
		self.valueChanged.emit(self, c.TAG_SEPARATOR.join(self.tags()))

	def setupCopyPaste(self, copyButton, pasteButton):
		if copyButton:
			copyButton.clicked.connect(lambda *x: self.copy())
		if pasteButton:
			pasteButton.clicked.connect(lambda *x: self.paste())

	@qshot.catch_errors
	def setCompleter(self, completer=None):
		#Hack:  We need to pass app to completer, in order to be able to get tags from App.
		if not hasattr(self, 'app18'):
			self.app18 = qshot.core.get_app_from_parent(self)
		if completer is None:
			completer = self._completerClass(words=None, parent=self,
			                                 APP=self.app18,
			                                 **self._completerArguments)
		super(Editor2, self).setCompleter(completer)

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

class TagDialog(qg.QDialog):
	"""Dialog for editing tags (usually on multiple selected grid rows),
	with Add, remove and Replace radioButtons"""
	tagDialogValueChanged = qc.Signal(str, list)

	def __init__(self, parent, APPX,
	             column = None,
	             entity_type = None,
	             project_id = None,
	             dataClass = None,
	             setDefaultCompleter = True, **kwargs):
		super(TagDialog, self).__init__(parent)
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
		self.verticalLayout.addLayout(self.horizontalLayout)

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

		self.f_clear = qg.QRadioButton(self)
		self.f_clear.setText('Clear')
		self.horizontalLayout.addWidget(self.f_clear)

		self.tagEdit = Editor2(self, self.appx)
		self.tagEdit.setObjectName('TagDialog/TagEditor')
		self.tagEdit.setCompleterClass(None, column=column,
		                               instaLoad=True,
		                               entity_type=entity_type,
		                               project_id=project_id)

		self.verticalLayout.addWidget(self.tagEdit)
		self.buttonBox = qg.QDialogButtonBox(self)
		self.buttonBox.setOrientation(qc.Qt.Horizontal)
		self.buttonBox.setStandardButtons(qg.QDialogButtonBox.Cancel | qg.QDialogButtonBox.Ok)
		self.verticalLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		def enableTagEdit(*x):
			self.tagEdit.setDisabled(self.f_clear.isChecked())
		for w in (self.f_clear, self.f_remove, self.f_add, self.f_replace):
			w.clicked.connect(enableTagEdit)

	def accept(self, *x):
		for k in ('f_add', 'f_replace', 'f_remove', 'f_clear'):
			if getattr(self, k).isChecked():
				operation = k[2:]
		# bug: If user clicks Ok, but the editor is active, we may not get hold of that tag
		tg = self.tagEdit
		#QtGui.QApplication.processEvents()
		self.f_remove.setFocus()
		self.tagDialogValueChanged.emit(operation, self.tagEdit.tags())
		super(TagDialog, self).accept(*x)


def showTagDialog(menu, entities, column, caller):
	"""Multi edit dialog, available when right clicking multiple rows in grid"""

	def editorCallback(menu, operation, tags, entities):
		#print operation, tags, len(entities)
		import qshot.api._base as api
		tags = [t.strip() for t in tags]

		# 2020-07 - Do NOT set values here! that will be handled when save_multiple_sep2014 is emitted
		# Should use api entity resolve here
		###records = api.resolve_entities2(entities[0]['entity_type'], entities)
		###entitydict = dict((e['id'], e) for e in entities)
		###taglist = []
		###for rec in records:
		###	tagstr = rec.tagstr or ''
		###	if operation == 'replace':
		###		rec.tagstr = SEPATATOR.join([t.strip() for t in tags if t])
		###	else:
		###		taglist = [t.strip() for t in tagstr.split(SEPATATOR) if t]
		###		for t in tags:
		###			if operation == 'add' and t not in taglist:
		###				taglist.append(t)
		###			elif operation == 'remove' and t in taglist:
		###				taglist.pop(taglist.index(t))
		###		rec.tagstr = SEPATATOR.join(taglist)
		###	entitydict[rec.id]['tagstr'] = rec.tagstr
        ###
		###records[0].commit()

		for e in entities:
			# hacky ha ha
			if operation=='clear':
				tagstr = ''
			elif operation == 'replace':
				tagstr = SEPATATOR.join([t.strip() for t in tags if t])
			else:
				taglist = [t.strip() for t in e['tagstr'].split(SEPATATOR) if t]
				for t in tags:
					if operation == 'add' and t not in taglist:
						taglist.append(t)
					elif operation == 'remove' and t in taglist:
						taglist.pop(taglist.index(t))
				tagstr = SEPATATOR.join(taglist)

			if tagstr != e['tagstr']:
				menu.signal_command.emit('save_multiple_sep2014',
					                     {'entities':[(e['entity_type'], e['id'])],
					                      'key':'tagstr',
					                      'value': tagstr,
					                      'hello': 'tagDialog/editorCallback-2e13'})

		try:
			afterDelegateSetValue(menu.parent(), taglist)
			afterDelegateSetValue
		except Exception as err:
			print repr(err)

	entities = [ x.sourcedata for x in menu.selected ]
	app = getattr(menu, 'APP', getattr(menu, 'APP_HACK'))
	project_id = None if entities[0]['entity_type']=='Computer' else entities[0]['project_id']
	widget = menu.tagEditor = TagDialog(menu, app, column,
										entities[0]['entity_type'],
										project_id)
	widget.tagDialogValueChanged.connect(lambda operation,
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
				'cellDelegateClass': TagDelegate,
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
		x.update({'code': qshot.RELX+'assets',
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
			elif asstype.startswith('prop'):
				text = '<font color=%s>%s</font>' % (COLORS.asset.prop2, text)
			elif asstype == 'set':
				text = '<font color=%s>%s</font>' % (COLORS.asset.set2, text)
			elif asstype == 'vfx':
				text = '<font color=%s>%s</font>' % (COLORS.asset.vfx, text)
			elif asstype in ('setdress', 'setprop'):
				text = '<font color=%s>%s</font>' % (COLORS.asset.setdress, text)
			elif asstype.startswith('vehicle'):
				text = '<font color=%s>%s</font>' % (COLORS.asset.vehicle, text)
			else:
				text = '<font color=lightgrey>%s</font>' % text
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

	def __TOOOOOOOOLTIP(self):
		assets = sorted(self.value, key=lambda x: (x['type'], x['code'].lower()))
		text = [u'<table>']
		text = []
		for ass in assets:
			# todo: none-ascii html chars
			typ = u'<td nowrap style="color:rgb(77,77,77)">{type}</td>'
			code = u'<td nowrap><b>{code}</b></td></tr>'
			#text.append(('<tr>' + code + typ + '</tr>').format(**ass))
			text.append(u'<b>{code}</b> <font color=grey>({type})</font>'.format(**ass))

		#text.append('</table>')
		return u'<br>'.join(text)

	def serializeColumnValue(self, row):
		values = self.dataSetter(None, None, None, row)
		return ', '.join([x['code'] for x in values['value']])



class TagDelegate(qgrid_delegates.HtmlDelegate):
	_cachedTags = {}
	_editorClass = Editor2

	def createEditor(self, parent, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if not colConfigX.editable:
			return

		# Removed failed attempt at parenting the editor to the view instead of
		# the editor widget, so that it can be bigger than the cell.
		# Last version in Git 6ff0e882ef210e82cfa4c593227ef7ca51188233

		self.eeditor = self._editorClass(parent)
		self.eeditor.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.eeditor.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

		self.eeditor._uglyTabHack = False
		self.eeditor._autoResizeToContents = True
		self.eeditor._showSelectionBorder = True
		self.eeditor.setCompleterClass(completerClass=None, column='tagstr',
		                               entity_type=rowDataX['entity_type'],
		                               project_id=rowDataX.get('project_id'))
		self.eeditor.setCompleter()
		self.eeditor.setFocus()

		palette = self.eeditor.palette()
		palette.setBrush(qg.QPalette.Light,
		                 qg.QBrush(qg.QColor(50,50,50)))
		self.eeditor.setPalette(palette)
		self.eeditor.show()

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


def application_refreshTagWidgets(APP, colname, rowdata, values):
	"""Called by main App. Refreshes tag cache and updates all relevant widgets."""
	# https://github.com/qvistenanimation/qshot/issues/37
	etype = rowdata['entity_type']
	pid = rowdata['project_id']
	if etype=='Shot':
		# Refresh the tag cache if any new values inserted
		from qshot.api import TagCache
		TagCache.insert_tags(etype, pid, values)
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
		import qshot.api.requests as api_requests
		tags = api_requests._asset_sidebar__get_stuff('tags', rowdata['projectname'])
		listWidgets[0].load(tags)
	elif etype=='Version':
		# @dkdl391 - Refresh Version tag box after edit - too broken at the moment
		pass
		##listWidgets = APP.THINGS['tagListWidget'][(etype, pid)]
		##import qshot.api.requests as requests
		##tags = requests.getTags('Version', rowdata['project_id'])
		##if len(tags) != len(listWidgets[0].values):
		##	listWidgets[0].load(tags)

	elif etype=='Assetfile':
		# @dkdl392 - Refresh combo after edit
		listWidgets = APP.THINGS['tagListWidget'][(etype, pid)]
		tags = listWidgets[0].loadTags()
		if len(listWidgets) > 1:
			for w in listWidgets[1:]:
				w.loadTags(tags)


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