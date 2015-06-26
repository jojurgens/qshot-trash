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

		self.tagCreated.connect(self._emitValueChanged)
		self.tagRemoved.connect(self._emitValueChanged)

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

"""
It's basically standard NukeX combined with Hiero - so you get editorial functionality and all sorts of conform tools on top of the usual comp stuff. Think of it as AfterEffects for grownups. We use it at Qvisten for building the final offline before delivery to grade. You can use it for grading with Nuke's colour tools as well of course - so unless you need realtime online balooba, for a smaller project you can do everything from ingest to final delivery inside one softwae
"""

class MultiTagEditor(qg.QDialog):
	valueChanged = qc.Signal(str, list)
	def __init__(self, parent=None, entity_type=None, project_id=None):
		super(MultiTagEditor, self).__init__(parent)
		self._entity_type = entity_type
		self.project_id = project_id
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
	operation


if __name__=='__main__':
	app = qg.QApplication([])
	widget = MultiTagEditor(None, 'Asset')
	widget.show()
	def cb(*x):
		print x
	widget.valueChanged.connect(cb)
	app.exec_()