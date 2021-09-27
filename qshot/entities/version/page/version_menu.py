import os, sys
from qshot import constants as c
from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons
from qshot import loggers
import qshot.gui.menus
import qshot.entities.version.page.version_actions as vact
import qshot.filesys.open_dir_2021 as opdir



# task menu, version menu, are almost the same
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items(self):
		self._log.debug('')
		selEntities = self.selectedEntities
		if not self.parent_is_subtab():
			self.makeAction(
				"Jump to ShotList",
				lambda *x: self.goToShotPage(),
				icon = qicons.arrow.thin_left_12,
				actionName = 'version_goToShotPage'
			)

			self.makeAction(
				"Load All Shot versions",
				lambda *x: vact.load_related_versions(
					self.parentPage, self.selectedEntities()
					),
				icon = qicons.arrow.thin_down_8,
				actionName = 'version_load_all_shotversions'
			)
		self.addSeparator()

		# Open imgseq/mov folders commands
		opdir.makeVersionFolderActions(self, self.selectedEntities())

		# Open imgseq/mov folders commands
		opdir.makeVersionFolderActions(self, self.selectedEntities())

		self.makeAction(
			'Compare Selected',
			lambda *x: vact.rv_compare(self, 'wipe_selected'),
			icon = qicons.apps.rv,
			enabled = len(self.selected)==2,
			actionName = 'version_wipe_selected'
		)
		self.addSeparator()
		self.addMenu(
			self._addPurgeActions()
		)
		self.addSeparator()

		self.makeAction(
			"Duplicate Version",
			lambda *x: self.duplicateVersion(),
			icon = qicons.shotgun.Version,
			actionName = 'version_duplicate'
		)

		if self.first.kolumnConfig.code in ('path_base', 'path_root'):
			self.makeAction('Search/replace paths', self.searchReplacePaths)

	def _addPurgeActions(self):
		slected = self.selectedEntities()
		purgeMenu = QtGui.QMenu('Purge/Restore', self)

		self.makeAction(
			"Submit Purge Job",
			lambda *x: vact.purge(self, 'purge', slected, deadline=True),
			icon = qicons.apps.deadline,
			parent = purgeMenu
		)

		self.makeAction(
			"Submit Restore Job",
			lambda *x: vact.purge(self, 'restore', slected, deadline=True),
			icon = qicons.apps.deadline,
			parent = purgeMenu,
			enabled = not any([v['step']=='animcache' for v in slected])
		)
		purgeMenu.addSeparator()

		self.makeAction(
			"Purge Frames",
			lambda *x: vact.purge(self, 'purge', slected),
			icon = qicons.actions.kill,
			parent = purgeMenu
		)

		self.makeAction(
			"Restore Purged Frames",
			lambda *x: vact.purge(self, 'restore', slected),
			icon = qicons.actions.kill,
			parent = purgeMenu,
			enabled = not any([v['step']=='animcache' for v in slected])
		)
		return purgeMenu

	def goToShotPage(self, *x):
		seq_ids  = [q.sourcedata['sequence_id'] for q in self.selected]
		shot_ids = [q.sourcedata['shot_id']     for q in self.selected]

		self.signal_command.emit(
			'setSelectedSequences', {
				'jumpToPage': 'Shot',
				'shot_ids': shot_ids,
				'sequences': seq_ids
			})

	def duplicateVersion(self):
		self.dupeDialog = vact.DuplicateVersionDialog(self)
		self.dupeDialog.show()