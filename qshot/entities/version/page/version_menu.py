import os, sys
from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons2
import qshot.loggers2
import qshot.gui.menus
import qshot.entities.version.page.version_actions as vact


# task menu, version menu, are almost the same
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers2.getLogger(__logname).debug

	def add_items(self):
		self.__debug('')
		entity = self.selected[0].sourcedata
		selEntities = self.selectedEntities
		if not self.parent_is_subtab():
			self.makeAction("Jump to ShotList",
				            lambda *x: self.goToShotPage(),
				            icon = qicons2.arrow.thin_left_12,
			                actionName = 'version_goToShotPage')

			self.makeAction("Load All Shot versions",
				            lambda *x: vact.load_related_versions(self.parentPage,
			                                                      selEntities()),
				            icon = qicons2.arrow.thin_down_8,
			                actionName = 'version_load_all_shotversions')
		self.addSeparator()
		self.makeAction("Open Version Folder",
	                    lambda x: self.signal_command.emit('open_dir_signalBanana',{}),
	                    icon = qicons2.actions.nounproject_folder_open)

		if (entity['projectname'] in ('sabeltann', 'knutsen2')
		    and entity['step'] in ('render', 'preview')):
			self.makeAction("Open Ass Folder",
				            lambda *x: vact.open_assdir_hack(self, selEntities()),
				            icon = qicons2.actions.nounproject_folder_open)
		self.addSeparator()

		self.makeAction('Compare Selected',
				        lambda *x: vact.rv_compare(self, 'wipe_selected'),
				        icon = qicons2.apps.rv,
		                enabled = len(self.selected)==2,
		                actionName = 'version_wipe_selected')
		self.addSeparator()

		##self.makeAction("Move Frames",
	    ##                lambda *x: vact.purge(self, 'move', selEntities()),
	    ##                icon = qicons2.actions.move_files,
		##		        actionName = 'version_move_files')
		self.makeAction("Purge Frames",
	                    lambda *x: vact.purge(self, 'purge', selEntities()),
	                    icon = qicons2.actions.kill,
		                actionName = 'version_purge_files')
		self.makeAction("Purge Ass",
	                    lambda *x: vact.purge(self, 'purge_ass', selEntities()),
	                    icon = qicons2.actions.kill,
		                actionName = 'version_purge_ass')
		self.addSeparator()

		self.makeAction("Duplicate Version",
	                    lambda *x: self.duplicateVersion(),
	                    icon = qicons2.shotgun.Version,
				        actionName = 'version_duplicate')

		self.makeAction("Submit Knerten Denoise",
	                    lambda *x: vact.submit_denoise(selEntities()))

	def jump_to_shotlist(self, *x):
		sequence_ids = [q.sourcedata['sequence_id'] for q in self.selected]
		shot_ids     = [q.sourcedata['shot_id']     for q in self.selected]
		shotnames    = [q.sourcedata['shotname']    for q in self.selected]
		self.signal_command.emit('jump_to2', {'what': 'Shot',
		                                     'shot_ids': shot_ids,
		                                     'shotnames': shotnames,
		                                     'sequences': sequence_ids})

		self.signal_command.emit('setSelectedSequences',
		                         {'jumpToPage': 'Shot',
		                          'shot_ids': shot_ids,
		                          'sequences': seq_ids})

	def duplicateVersion(self):
		self.dupeDialog = vact.DuplicateVersionDialog(self)
		self.dupeDialog.show()