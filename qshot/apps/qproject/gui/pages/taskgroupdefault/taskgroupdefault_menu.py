# -*- coding: utf-8-*-

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.menus
from qshot.api import taskgroup as api_taskgroup
import qshot.icons2 as qicons


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	def add_items(self):
		self.makeAction(
			'Merge', self.merge,
			qicons.qshot.shot_merge,
			enabled=len(self.selectedEntities()) > 1,
		)

	def merge(self, what):
		app = qshot.get_app(self)
		slected = self.selectedEntities()

		dialog = MergeDialog(app.window, slected)
		dialog.doIt.connect(lambda mergeTo: self.goBabyGo(mergeTo))
		dialog.exec_()

	def goBabyGo(self, mergeTo):
		mergeFrom = [x for x in self.selectedEntities() if x['id'] != mergeTo['id']]


		entryText = '{number} - {category_label} (id: {id})'
		message = (
			'Are you sure you want to merge\n\n{mergeFrom}\n\nto\n\n%{mergeTo}?'
			.format(
				mergeFrom = '\n'.join([entryText.format(**x) for x in mergeFrom]),
				mergeTo = entryText.format(**mergeTo)
			)
		)
		reply = QtGui.QMessageBox.question(
			qshot.get_app(self).window, 'Hey ho, Arnfinn!', message
		)
		if reply == QtGui.QMessageBox.Yes:
			qshot.api.taskgroup.merge_default_taskgroups(mergeFrom, mergeTo, True)
			self.signal_reloadData.emit()



# Show a dialog with a QLabel and a QCombo for selecting which taskgroup to merge to
# If the user selects a taskgroup, merge the selected taskgroups to the selected taskgroup

class MergeDialog(QtGui.QDialog):
	doIt = QtCore.Signal(dict)
	def __init__(self, parent, taskgroups):
		super(MergeDialog, self).__init__(parent)
		self.setWindowTitle('Hey ho, Arnfinn!')
		self.setWindowIcon(qicons.qshot.shot_merge.QIcon)
		self.layout = QtGui.QVBoxLayout()
		self.setLayout(self.layout)
		self.label = QtGui.QLabel('Select taskgroup to merge to:')
		self.layout.addWidget(self.label)
		self.combo = QtGui.QComboBox()
		self.layout.addWidget(self.combo)
		self.buttonBox = QtGui.QDialogButtonBox(
			QtGui.QDialogButtonBox.Ok | QtGui.QDialogButtonBox.Cancel
		)
		self.layout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		self.combo.addItem('')
		for x in taskgroups:
			item = QtGui.QStandardItem('{number}: {label}'.format(**x))
			item.setData(x, Qt.UserRole)
			self.combo.model().appendRow(item)

	def accept(self):
		if self.combo.currentIndex() != 0:
			self.doIt.emit(self.combo.currentData())
			super(MergeDialog, self).accept()