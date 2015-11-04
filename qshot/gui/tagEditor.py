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
COMPLETER_DEFAULT_MINIMUMWIDTH = 100
import qshot.gui.tagEditor_scratch as scratch

class DictionaryCompleter(qg.QCompleter, scratch.DictionaryCompleter):
	def __init__(self, data, parent, minimumWidth=None, **swallow):
		if isinstance(data, list):
			words = data
		else:
			words = data.words()
		super(DictionaryCompleter, self).__init__(words, parent)
		self.setCaseSensitivity(Qt.CaseInsensitive)
		self.popup().setMinimumWidth(minimumWidth or COMPLETER_DEFAULT_MINIMUMWIDTH)

	def complete(self, *args):
		print 'COMPLETE', args
		super(DictionaryCompleter, self).complete(*args)

##	def popup(self):
##		pip = super(DictionaryCompleter, self).popup()
##		return pip


class Editor(xmultitagedit.XMultiTagEdit, scratch.Editor):
	valueChanged = qc.pyqtSignal(object, unicode)
	__debug = register_logger(_LOGNAME+'.Editor').debug

	def __init__(self, parent):
		super(Editor, self).__init__(parent)

		self.__debug('')
		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)

##		if entity_type:
##			self.setCompleter(None, entity_type)
		self.minimumCompletionLength = 1

		from qshot.qt.QtGui import QBrush, QPalette, QColor
		palette = self.palette()
		palette.setBrush(QPalette.Highlight, QBrush(QColor(60,60,60)))
		self.setPalette(palette)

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


	def setCompleter(self, completer, data=None, minimumWidth=None):
		if not completer:
			if data:
				completer = DictionaryCompleter(data, self, minimumWidth=minimumWidth)
			else:
				raise qshot.ArgumentError('Must pass either QCompleter instance or data')
		super(Editor, self).setCompleter(completer)

	def setCompleter2(self, completer):
		if not completer:
			completer = DictionaryCompleter(self._data, self, **self._kwargs)
		super(Editor, self).setCompleter(completer)

TagEditor = Editor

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
	def __init__(self, parent=None, entity_type=None, project_id=None,
	             dataClass=None, setDefaultCompleter=True, **kwargs):
		super(Dialog, self).__init__(parent)
##		self._entity_type = entity_type
##		self._project_id = project_id
##
##		if dataClass:
##			self._data
##		else:
##			self._data = scratch.DataDildo(entity_type, project_id)

		self.resize(197, 143)
		self.setWindowTitle("Edit Tags")

		self.verticalLayout = qg.QVBoxLayout(self)
		self.horizontalLayout = qg.QHBoxLayout()

		self.f_add = qg.QRadioButton(self)
		self.f_add.setText("Add")
		self.f_add.setChecked(True)
		self.horizontalLayout.addWidget(self.f_add)

		self.f_replace = qg.QRadioButton(self)
		self.f_replace.setText("Replace")
		self.horizontalLayout.addWidget(self.f_replace)

		self.f_remove = qg.QRadioButton(self)
		self.f_remove.setText("Remove")
		self.horizontalLayout.addWidget(self.f_remove)

		self.verticalLayout.addLayout(self.horizontalLayout)

		self.tagEdit = Editor(self, entity_type, project_id,
		                      dataClass, setDefaultCompleter, **kwargs)
		self.verticalLayout.addWidget(self.tagEdit)

		self.buttonBox = qg.QDialogButtonBox(self)
		self.buttonBox.setOrientation(qc.Qt.Horizontal)
		self.buttonBox.setStandardButtons(qg.QDialogButtonBox.Cancel|qg.QDialogButtonBox.Ok)
		self.verticalLayout.addWidget(self.buttonBox)

		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)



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

editorCallback = scratch.editorCallback
# ------------------------------------------------------------------------------
# QGRID TAG CELLS

class Column(qshot.qgrid.columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = self._defaults()
		super(Column, self).__init__(*args, **kwargs)

	def _defaults(self):
		return {
		    'datatype': 'tags',
		    'code': 'tagstr',
		    'nicename': 'Tags',
		    'cellClass': Cell, # defined below
		    'cellDelegateClass': Delegate,
		    'editable': True,
		    'singleClick': False,
		    'width': 80,
		    'ASSET_COLUMN_HACK': False,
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

class EntityColumn(Column):
	def _defaults(self, *args, **kwargs):
		defaults = super(EntityColumn, self)._defaults()
		defaults.update({
		    'cellClass': EntityCell,
		    'ASSET_COLUMN_HACK': True
		})
		return defaults



class Cell(qshot.qgrid.data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = False

	def set_data(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		self.value_display = ', '.join(self.value.split('#'))

class EntityCell(qshot.qgrid.data.Cell):

	def set_data(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = [x.get('shortname') or x['code'] for x in self.value]
		self.value_display = ', '.join(names)



##class DelegateEdit(Editor):
##	def __init__(self, parent):
##		super(DelegateEdit, self).__init__(parent)
##		self._editing = False
##		self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
##		self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
##		self.minimumCompletionLength = 1



class Delegate(qshot.qgrid.delegates.BaseDelegate, scratch.Delegate):
	_cachedTags = {}
	#_completerClass = DictionaryCompleter
	_editorClass = Editor

	def __init__(self, parent, *args, **kwargs):
		super(Delegate, self).__init__(parent, *args, **kwargs)
		self.after_delegate_setvalue = kwargs.get('after_delegate_setvalue')
		self.fitteBANG = None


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
	app = qg.QApplication([])
	widget = Test(None, 'Shot', 958)
	applyScheme(widget)
	widget.show()
	def cb(*x):
		print x
	widget.valueChanged.connect(cb)
	app.exec_()