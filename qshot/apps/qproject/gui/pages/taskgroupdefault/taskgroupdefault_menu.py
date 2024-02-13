# -*- coding: utf-8-*-

import qshot
from qshot.qt import QtGui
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
		unHidden = [x for x in slected if x['version'] > 0]
		hidden = [x for x in slected if x['version'] == 0]

		if len(unHidden) != 1 or not hidden:
			self.showAppMessage(
				'warn', 'Warny Warn',
				'Make sure ONE selected row is unhidden, while ALL others are hidden'
			)
			return

		entryText = '{number} - {category_label} (id: {id})'
		message = (
			'Are you sure you want to merge\n\n%s\n\nto\n\n%s?' % (
				'\n'.join([entryText.format(**x) for x in hidden]),
				entryText.format(**unHidden[0])
			)
		)
		reply = QtGui.QMessageBox.question(
			app.window, 'Hey ho, Arnfinn!', message
		)
		if reply == QtGui.QMessageBox.Yes:
			qshot.api.taskgroup.merge_default_taskgroups(hidden, unHidden[0], True)
			self.signal_reloadData.emit()
