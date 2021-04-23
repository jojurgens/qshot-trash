from __future__ import print_function, absolute_import

"""
TagEditor1 is the old version that\s been used almost everywhere up til now
TagEditor3 is a newer refactor that is used by EntityForms
TagEditor4 is based on TagEditor3 and is the funky new one that merges
both of the above's fucntionality
We\re keeping all 3 for a while until we're certain the new one is stable

Please see shotform_assetboxes.py for some leftover code
"""

import qshot
from qshot import api
from qshot.qt import Qt, QtGui as QtGui, QtCore as QtCore
import qshot.constants as c
import qshot.qt.projexui.xmultitagedit as xmultitagedit
from qshot.config._stupid_gui_config import COLORS
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)
COMPLETER_DEFAULT_MINIMUMWIDTH = 200
SEPATATOR = qshot.constants.TAG_SEPARATOR


class _CompleterPopup(QtGui.QListView):
	def showEvent(self, event):
		if self.verticalScrollBar().isVisible():
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
		else:
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
		super(_CompleterPopup, self).showEvent(event)

class Completer(QtGui.QCompleter):
	def __init__(self, words, parent, APPX, column = ''):
		super(Completer, self).__init__(words, parent)
		if APPX:
			self.appx = qshot.core.connect_to_app2(self, APPX, 'TagCompleter')
		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(_CompleterPopup(parent))

class TagCompleter(Completer):
	def __init__(self, words, parent, APP, entity_type='', project_id=None, **swallow):
		words = api.TagCacheOld.get_tags(entity_type, project_id)
		super(TagCompleter, self).__init__(words, parent, APP)


class TagEditor1(xmultitagedit.XMultiTagEdit):
	valueChanged = QtCore.Signal(object, unicode)
	tagStringChanged = QtCore.Signal(unicode)
	tagListChanged = QtCore.Signal(list) # emits ulist of tags, not joined string
	__debug = getLogger(_LOGNAME + '.TagEditor1').debug

	def __init__(self, parent, APPX=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		super(TagEditor1, self).__init__(parent)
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
		"""Called by """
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


	@qshot.catch_errors
	def setCompleter(self, completer=None):
		#Hack:  We need to pass app to completer, in order to be able to get tags from App.
		if not hasattr(self, 'app18'):
			self.app18 = qshot.core.get_app_from_parent(self)
		if completer is None:
			completer = self._completerClass(words=None, parent=self,
			                                 APP=self.app18,
			                                 **self._completerArguments)
		super(TagEditor1, self).setCompleter(completer)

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
		self.tagStringChanged.emit(c.TAG_SEPARATOR.join(self.tags()))
		self.tagListChanged.emit(self.tags())

	def setupCopyPaste(self, copyButton, pasteButton):
		if copyButton:
			copyButton.clicked.connect(lambda *x: self.copy())
		if pasteButton:
			pasteButton.clicked.connect(lambda *x: self.paste())

	def focusInEvent(self, event):
		if not self._instaLoad:
			self.setCompleter()
		super(TagEditor1, self).focusInEvent(event)


# ------------------------------------------------------------------------------
# QGRID TAG CELLS

class TagColumn1(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = self._defaults()
		super(TagColumn1, self).__init__(*args, **kwargs)

	def _defaults(self):
		return {'datatype': 'tags',
				'code': 'tagstr',
				'nicename': 'Tags',
				'cellDelegateClass': _TagDelegate,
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

class AssetColumn(TagColumn1):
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
			asstype = x.get('type').lower()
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

	def serializeColumnValue(self, row):
		values = self.dataSetter(None, None, None, row)
		return ', '.join([x['code'] for x in values['value']])


class _TagDelegate(qgrid_delegates.HtmlDelegate):
	_cachedTags = {}
	_editorClass = TagEditor1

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

		self.eeditor._autoResizeToContents = True
		self.eeditor._showSelectionBorder = True
		self.eeditor.setCompleterClass(completerClass=None, column=colConfigX.code,
		                               entity_type=rowDataX['entity_type'],
		                               project_id=rowDataX.get('project_id'))
		self.eeditor.setCompleter()
		self.eeditor.setFocus()

		palette = self.eeditor.palette()
		palette.setBrush(QtGui.QPalette.Light,
		                 QtGui.QBrush(QtGui.QColor(50,50,50)))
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
	class Test(TagDialog):
		def __init__(self, *x):
			super(Test, self).__init__(*x)
			self.label = QtGui.QLabel('')
			self.verticalLayout.addWidget(self.label)

		def accept(self, *x):
			for k in ('f_add', 'f_replace', 'f_remove'):
				if getattr(self, k).isChecked():
					operation = k[2:]
			self.label.setText(operation + ': ' + ','.join(self.tagEdit.tags()))

	from qshot.qt.darkscheme import applyScheme
	qapp = QtGui.QApplication([])
	widget = Test(None, 'Shot', 958)
	applyScheme(widget)
	widget.show()

	def cb(*x):
		print(x)

	widget.tagDialogValueChanged.connect(cb)
	qapp.exec_()
