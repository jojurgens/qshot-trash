from qshot import loggers
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.gui.menus
import qshot.actions.playback


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')

	def add_items(self):
		self._log.debug('')
		qth.makeAction(self, 'Open Asset Folder', self._openDirCommand,
		               icon = qicons.actions.nounproject_folder_open)

		qth.makeAction(self, 'Play All Shots',
					   lambda *x: qshot.actions.playback.play_asset_shots(self.parentPage, self.selectedEntities()[0]),
		               icon = qicons.film.play_smallArrow_darktheme)

	def _openDirCommand(self): # @open_dir_2018
		# When emitting `signal_command`, it will be picked up by
		# Page._command_delegator and passed on to App.
		# ...but we bypass that and call App directly - for now, anyway
		# No... we ought to pass along page, which gets a bit tricky pretty fast with subtabs and all
		self.signal_command.emit('open_dir_2018', {})