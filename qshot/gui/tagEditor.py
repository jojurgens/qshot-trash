"""
This uses projexui.xmultitagedit, and is used by TagDelegate
"""
from qshot.qt import Qt, QtGui as qg, QtCore as qc

import qshot.icons2 as qicons
import qshot.gui.pages.details_widgets as details_widgets
import qshot.api.cache as api_cache
TAG_SEPARATOR = '#'

class DictionaryCompleter(qg.QCompleter):
	def __init__(self, words, parent):
		qg.QCompleter.__init__(self, words, parent)
		self.setCaseSensitivity(Qt.CaseInsensitive)

import qshot.qt.projexui.xmultitagedit as _tagedit
class TagEdit(_tagedit.XMultiTagEdit):
	valueChanged = qc.pyqtSignal(object, unicode)

	def __init__(self, parent=None):
		super(TagEdit, self).__init__(parent)
		self._defaultValue = None

		self._highlightColor = qg.QColor(181, 209, 244, 30)
		self._tagColor       = qg.QColor(181, 209, 244, 50)
		self._borderColor    = qg.QColor(150, 178, 213)

		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)

		from qshot.qt.QtGui import QBrush, QPalette, QColor
		palette = self.palette()
		palette.setBrush(QPalette.Highlight, QBrush(QColor(60,60,60)))
		self.setPalette(palette)

	def setValue(self, value, blockSignals=True):
		self._defaultValue = value
		self.clear()
		if not value:
			return
		if isinstance(value, basestring):
			value = value.split(TAG_SEPARATOR)
		self.setTags(value)

	def _emitValueChanged(self, *x):
		self.valueChanged.emit(self, TAG_SEPARATOR.join(self.tags()))



class MultiTagEditor(qg.QDialog):
	valueChanged = qc.Signal(str, list)
	def __init__(self, parent=None, entity_type=None, project_id=None):
		super(MultiTagEditor, self).__init__(parent)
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

		self.tagEdit = TagEdit(self)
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

		self.setCompleter()

	def setCompleter(self):
		completer = DictionaryCompleter(self.cachedTags(), self)
		self.tagEdit.setCompleter(completer)
		#self.tagEdit.minimumCompletionLength = 1

	def cachedTags(self):
		if self._entity_type=='Asset':
			return api_cache.Tags.get('Asset', None, refresh=True)
		else:
			return api_cache.Tags.get(self._entity_type,
			                          self._project_id, refresh=True)

	def accept(self, *x):
		for k in ('f_add', 'f_replace', 'f_remove'):
			if getattr(self, k).isChecked():
				operation = k[2:]
		self.valueChanged.emit(operation, self.tagEdit.tags())
		super(MultiTagEditor, self).accept(*x)

def dotagEditDoodleDoddle(menu):
	entities = [x.sourcedata for x in menu.selected]
	widget = menu.tagEditor = MultiTagEditor(menu, entities[0]['entity_type'],
	                                         entities[0]['project_id'])

	widget.valueChanged.connect(
	    lambda operation, tags:  tagEditorCallback(menu, operation, tags, entities))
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

def tagEditorCallback(menu, operation, tags, entities):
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

	import qshot.entities.qgrid as qgrid
	qgrid.afterDelegateChangeTags(menu.parent(), taglist)



if __name__=='__main__':
	app = qg.QApplication([])
	widget = MultiTagEditor(None, 'Asset')
	widget.show()
	def cb(*x):
		print x
	widget.valueChanged.connect(cb)
	app.exec_()