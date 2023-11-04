# -*- coding: utf-8-*-

import qshot
from qshot.api import taskgroup as api_taskgroup
from qshot.qt import QtGui
import qshot.gui.menus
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
		noneZero = [x for x in slected if x['version'] > 0]
		zero = [x for x in slected if x['version'] == 0]

		if len(noneZero) != 1 or not zero:
			self.showAppMessage(
				'warn', 'Warny Warn',
				'Make sure ONE selected row has version higher than 0, while ALL others have 0'
			)
			return

		entryText = '{number} - {category_label} (id: {id})'
		message = (
			'Are you sure you want to merge\n\n%s\n\nto\n\n%s?' % (
				'\n'.join([entryText.format(**x) for x in zero]),
				entryText.format(**noneZero[0])
			)
		)
		reply = QtGui.QMessageBox.question(
			app.window, 'Hey ho, Arnfinn!', message,
			#QtGui.QMessageBox.Yes | QtGui.QMessageBox.No, QtGui.QMessageBox.Yes
		)
		if reply == QtGui.QMessageBox.Yes:
			api_taskgroup.merge_default_taskgroups(zero, noneZero[0], True)
			self.signal_reloadData.emit()


