from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
from qshot import Path
QtCore, QtGui = Qc, Qu

import qshot.icons2 as qicons2
from qshot.qt.qthelpers import makeAction
import qshot.loggers
import qshot.gui.menus


# task menu, version menu, are almost the same
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		self.__debug('')
		if not self.parent_is_subtab():
			self.makeAction("Jump to ShotList",
				            self.jump_to_shotlist,
				            icon = qicons2.arrow.thin_left_12)
			self.makeAction("Load All Shot versions",
				            self.load_siblings,
				            icon = qicons2.arrow.thin_down_8)
		self.addSeparator()
		self.makeAction("Purge Files",
	                    self.purge,
	                    icon = qicons2.actions.kill)
		self.addSeparator()
##		self.makeAction('Rvio: Exr to jpg',
##		                lambda *x: self.rvio_command('exr_to_jpg'),
##		                icon = qicons2.apps.rv)
##		self.makeAction('Rvio: Jpg to mov',
##		                lambda *x: self.rvio_command('exr_to_jpg'),
##		                icon = qicons2.apps.rv)

	def jump_to_shotlist(self, *x):
		sequence_ids = [q.sourcedata['sequence_id'] for q in self.selected]
		shot_ids = [q.sourcedata['shot_id'] for q in self.selected]
		self.signal_command.emit('jump_to', {'what': 'Shot',
		                                     'shot_ids': shot_ids,
		                                     'sequences': sequence_ids})

	def purge(self, *x):
		import qshot.entities.version.page.version_actions as vact
		vact.purge(self, self.selectedEntities())

	def loadSiblings(self, *x):
		shot_ids =  [s.sourcedata['shot_id'] for s in self.selected]
		sidebar = self.parent_page().daddy.sidebar
		sidebar.custom_search_checkbox.setVisible(True)
		sidebar.custom_search.setVisible(False)
		sidebar.custom_search.setText('shot_id:%s' % ','.join(map(str,shot_ids)))
		sidebar.custom_search_checkbox.setChecked(True)
		sidebar.accordion_widget.setEnabled(False)
		sidebar._emit_filters_changed()

	def parent_page(self):
		# hacky
		return self.parent().CONTROLLER.parent()

	def parent_is_subtab(self):
		page = self.parent_page()
		return page.config_page['is_subtab']