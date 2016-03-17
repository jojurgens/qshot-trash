# Embedded file name: C:\qvisten_pipeline\qshot-dev\qshot\gui\tagEditor2.py
import qshot
from qshot.qt import Qt, QtGui as qg, QtCore as qc
import qshot.config as CONFIG
import qshot.api.cache as api_cache
import qshot.qt.projexui.xmultitagedit as xmultitagedit
from qshot.configg.gui import COLORS
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.delegates as qgrid_delegates
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
COMPLETER_DEFAULT_MINIMUMWIDTH = 200
import qshot.gui.tagEditor_scratch as scratch

##class DictionaryCompleter(qg.QCompleter):
##	def __init__(self, data, parent, minimumWidth=None, **swallow):
##		if isinstance(data, list):
##			words = data
##		else:
##			words = data.words()
##		super(DictionaryCompleter, self).__init__(words, parent)
##		self.setCaseSensitivity(Qt.CaseInsensitive)
##		self.popup().setMinimumWidth(minimumWidth or COMPLETER_DEFAULT_MINIMUMWIDTH)
##
##	def complete(self, *args):
##		print 'COMPLETE', args
##		super(DictionaryCompleter, self).complete(*args)
##
####	def popup(self):
####		pip = super(DictionaryCompleter, self).popup()
####		return pip



##class TagCompleter(qg.QCompleter):
##	def __init__(self, words, parent, project_id, entity_type):
##		super(TagComplete, self).__init__(words, parent)

##class TagCompleter(qg.QCompleter):
##	def __init__(self, words, parent, entity_type, project_id,
##	             minimumWidth=None, **swallow):
####		if words:
####			raise qshot.ArgumentError('words should be None')
####		self._entity_type = entity_type
####		self._project_id = project_id
####		self._cached_data = api_cache.Tags.get(entity_type, project_id)
####		if isinstance(words, qg.QWidget):
####			parent = words
####			words = None
##
####		if isinstance(words, list):
####			words = words
####		elif words:
####			words = words.words()
####		else:
####			words = self.cachedData()
####		fitta = []#api_cache.Tags.get('Shot', 958)
##		super(TagCompleter, self).__init__(['a','b','c'], parent)
##		self.setCaseSensitivity(Qt.CaseInsensitive)
##		self.popup().setMinimumWidth(minimumWidth or COMPLETER_DEFAULT_MINIMUMWIDTH)
##
##	def complete(self, *args):
##		if not self._cached_data:
##			self._cached_data = self.cachedData()
##		super(TagCompleter, self).complete(*args)
##
##	def setDataCache(self, entity_type, project_id):
##		self._entity_type = entity_type
##		self._project_id = project_id
##
##	def cachedData(self):
##		return api_cache.Tags.get(self._entity_type, self._project_id, refresh=True)


class CompleterPopup(qg.QListView):

	def showEvent(self, event):
		if self.verticalScrollBar().isVisible():
			self.setMinimumWidth(self.sizeHintForColumn(0) + 20)
		else:
			self.setMinimumWidth(self.sizeHintForColumn(0) + 5)
##		self.setMinimumHeight(self.sizeHint().height())
		super(CompleterPopup, self).showEvent(event)


class Completer(qg.QCompleter):

	def __init__(self, words, parent, APP, column = ''):
		super(Completer, self).__init__(words, parent)
		self.APP = APP
		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.setPopup(CompleterPopup(parent))


class TagCompleter(Completer):
	def __init__(self, words, parent, APP, entity_type = '', project_id = None, column = ''):
		cache = APP.cache.get('tags')
		words = cache.get(entity_type, project_id)
		super(TagCompleter, self).__init__(words, parent, APP)


class AssetCompleter(Completer):
	def __init__(self, words, parent, APP, entity_type = '', project_id = None, column = ''):
		words = [entity_type, 'p:%s' % project_id, 'a','ab','abc']
		super(AssetCompleter, self).__init__(words, parent, APP)


class Editor2(xmultitagedit.XMultiTagEdit):
	valueChanged = qc.pyqtSignal(object, unicode)
	__debug = register_logger(_LOGNAME + '.Editor2').debug

	def __init__(self, parent, APP=None):## , column=None):#, completer_class, entity_type=None, project_id=None):
		super(Editor2, self).__init__(parent)
		self.DICT = self.__dict__
		self.__debug('')
		self.APP = APP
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

	def setCompleter(self):
		# SmAssetCompleter(words, parent, column, pconfig)
		# AssetCompleter(words, parent, APP, entity_type = '', project_id = None, column = '')
		completer = self._completerClass(None, self, self.APP, **self._completer_arguments)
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
##	def setup(self, entity_type, project_id,
##	             dataClass= None, setDefaultCompleter=True, **kwargs):
##		self._defaultValue = None
####		self._entity_type = entity_type
####		self._project_id = project_id
####		self._kwargs = kwargs
##
##		if dataClass:
##			self._data = dataClass(entity_type, project_id, **kwargs)
##		else:
##			self._data = scratch.DataDildo(entity_type, project_id)
##
##		if setDefaultCompleter:
##			self.setCompleter(None)
####		if completerClass:
####			self._completer = completerClass(self._data, **kwargs)
####		else:
####			self._completer = scratch.DictionaryCompleter(self._data, **kwargs)
####		self.setCompleter(self._completer)
##
####		_common_init(self, entity_type, project_id, dataClass, completerClass, **kwargs)
##
####		self._highlightColor = qg.QColor(181, 209, 244, 30)
####		self._tagColor       = qg.QColor(181, 209, 244, 50)
####		self._borderColor    = qg.QColor(150, 178, 213)


##	def setCompleter(self, completer, data=None, minimumWidth=None):
##		if not completer:
##			if data:
##				completer = DictionaryCompleter(data, self, minimumWidth=minimumWidth)
##			else:
##				raise qshot.ArgumentError('Must pass either QCompleter instance or data')
##		super(Editor2, self).setCompleter(completer)
##
##	def setCompleter2(self, completer):
##		if not completer:
##			completer = DictionaryCompleter(self._data, self, **self._kwargs)
##		super(Editor2, self).setCompleter(completer)

TagEditor = Editor2

##def common_init(self, entity_type, project_id,
##                dataClass, completerClass, **kwargs):
##
##	self._entity_type = entity_type
##	self._project_id = project_id
##
##	if dataClass:
##		self._data = dataClass(entity_type, project_id, **kwargs)
##	else:
##		self._data = scratch.DataDildo(entity_type, project_id)
##
##	if completerClass:
##		self._completer = completerClass(self._data, **kwargs)
##	else:
##		self._completer = scratch.DictionaryCompleter(self._data, **kwargs)

class Dialog(qg.QDialog):
	"""Dialog for editing tags (usually on multiple selected grid rows),
	with Add, remove and Replace radioButtons"""
	valueChanged = qc.Signal(str, list)

	def __init__(self, parent = None, column = None, entity_type = None, project_id = None,
	             dataClass = None, setDefaultCompleter = True, **kwargs):
		super(Dialog, self).__init__(parent)
##		self._entity_type = entity_type
##		self._project_id = project_id
##
##		if dataClass:
##			self._data
##		else:
##			self._data = scratch.DataDildo(entity_type, project_id)
		self.APP = qshot._get_app_from_parent(parent)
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
		self.tagEdit = Editor2(self, self.APP)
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
	entities = [ x.sourcedata for x in menu.selected ]
	widget = menu.tagEditor = Dialog(menu, column,
	                                 entities[0]['entity_type'],
	                                 entities[0]['project_id'])
	widget.valueChanged.connect(lambda operation, tags: editorCallback(menu, operation, tags, entities))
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


editorCallback = scratch.editorCallback
# ------------------------------------------------------------------------------
# QGRID TAG CELLS

class Column(qgrid_columns.Column):

	def __init__(self, *args, **kwargs):
		self._defaults = self._defaults()
		super(Column, self).__init__(*args, **kwargs)
		if not ('cellClass' in kwargs and self.cellClass is kwargs['cellClass']):
			raise AssertionError

	def _defaults(self):
		return {'datatype': 'tags',
				'code': 'tagstr',
				'nicename': 'Tags',
				'cellClass': Cell,
				'cellDelegateClass': Delegate,
				'editable': True,
				'singleClick': False,
				'html': True,
				'width': 80,
				'ASSET_COLUMN_HACK': False,
				'cellDelegateArgs': {'listGetter': None,
				                     'allow_custom': True,
				                     'whatsThisThing': 'Tags',
				                     'after_delegate_setvalue': AfterSave,
				                     'listWidth': 80}}

##class EntityColumn(Column):
##	def _defaults(self, *args, **kwargs):
##		defaults = super(EntityColumn, self)._defaults()
##		defaults.update({
##		    'cellClass': EntityCell,
##		    'ASSET_COLUMN_HACK': True
##		})
##		return defaults



class Cell(qgrid_data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = False

	def setCellData(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		self.value_display = ', '.join(self.value.split('#'))


class EntityCell(qgrid_data.Cell):

	def setCellData(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = [ x.get('shortname') or x['code'] for x in self.value ]
		self.value_display = ', '.join(names)


class AssetListCell(qgrid_data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = False

	def setCellData(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = []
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
		#self.value_display = '<font color=lightgrey>,</font> '.join(names)
		self.value_display = ', '.join(names)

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


##class DelegateEdit(Editor2):
##	def __init__(self, parent):
##		super(DelegateEdit, self).__init__(parent)
##		self._editing = False
##		self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
##		self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
##		self.minimumCompletionLength = 1



class Delegate(qgrid_delegates.HtmlDelegate, scratch.Delegate):
	_cachedTags = {}
	#_completerClass = DictionaryCompleter
	_editorClass = Editor2

	def __init__(self, parent, *args, **kwargs):
		super(Delegate, self).__init__(parent, *args, **kwargs)
		self.after_delegate_setvalue = kwargs.get('after_delegate_setvalue')
		self.fitteBANG = None
		return


class AfterSave(scratch.AfterSave):
	pass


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