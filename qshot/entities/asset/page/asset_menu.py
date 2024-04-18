from qshot import loggers
from qshot.qt import qthelpers as qth
from qshot import icons2 as qicons
from qshot.gui import menus
from qshot.actions import playback
from qshot.filesys import launch_files


class ViewContextMenu(menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')

	def add_items(self):
		self._log.debug('')
		self.addSeparator()
		qth.makeAction(
			self, 'Open Asset Folder',
			lambda x: self.signal_command.emit('open_dir_2018', {}),
			icon = qicons.actions.nounproject_folder_open
		)
		if self.first.sourcedata['project']['code']=='fullgass':
			qth.makeAction(
				self, 'Create Files && Folders',
				lambda x: self.signal_command.emit('show_qsd_create_dialog', {}),
				icon = qicons.filetypes.folder
			)

		self.addSeparator()

		if self.first.sourcedata['project']['code']=='fullgass':
			qth.makeAction(
				self, "Open SmartAss",
				lambda: launch_files.asset_usd(
					'', self.selectedEntities()[0], smartass=True, parent=self
					),
				icon = qicons.logos.usd
			)
		else:
			for step in ('model', 'look', 'rig'):
				qth.makeAction(
					self, "Open %s Usd" % step.capitalize(),
					lambda x, st=step: launch_files.asset_usd(
						st, self.selectedEntities()[0], parent=self
						),
					icon = qicons.logos.usd
				)
		self.addSeparator()

		qth.makeAction(
			self, 'Play All Shots with Asset',
			lambda *x: playback.play_asset_shots(self.parentPage, self.selectedEntities()[0]),
			icon = qicons.film.play_smallArrow_darktheme
		)
		self.addSeparator()