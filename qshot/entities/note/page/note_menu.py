import sys, time
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.menus

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug

	#signal_note_saved  = QtCore.pyqtSignal(list, str)
	signal_note_closed = QtCore.pyqtSignal(list, str)
	signal_note_opened = QtCore.pyqtSignal(list, str)


	def add_items_first(self):
		slected = self.selectedEntities()
		import qshot.entities.note.notepanel_scratch as notepanel_scratch

		import qshot.gui.widgets as entity_widgets
		self.stepMenu = entity_widgets.EntityMenu(self)
		self.stepMenu.setTitle('Set Step')
		self.addMenu(self.stepMenu)
		self.stepMenu.signal_entitymenu_saved.connect(
		    lambda *x: self.signal__reload_data.emit())

		STEP_MENU_GRID_refresh(self.stepMenu, slected)

		if any([x['closed'] in (None,False,0) for x in slected]):
			qth.makeAction(self, 'Close Selected',
			               lambda: self.openCloseCommand('close'))
		if any([x['closed'] for x in slected]):
			qth.makeAction(self, 'Reopen Selected',
			               lambda: self.openCloseCommand('open'))
		self.addSeparator()

		super(ViewContextMenu, self).add_items_first()

	def add_items(self):
		self.__debug('')
		data = self.first.sourcedata

		if data['linked_entity_type']=='Shot' \
		   and data['projectname']=='hakkebakke':
			import qshot.sm.nuke.nuke_sm_actions as nukeactions
			nukeactions.buildMenu(self, data)
			self.addSeparator()

		if not self.parent_is_subtab():
			if data['linked_entity_type'] == 'Shot':
				self.makeAction("Jump to ShotList",
					            self.jump_to_shotlist,
					            icon = qicons.arrow.thin_right_12)

		self.addSeparator()


	def jump_to_shotlist(self, *x):
		import qshot.sql.helpers as sqh
		shot_ids = [q.sourcedata['shot_id'] for q in self.selected] # BROKEN!
		query = ('SELECT sequence_id from Shot '
		         'WHERE id IN (%s) GROUP BY sequence_id') % ','.join(map(str, shot_ids))
		seq_ids = [x['sequence_id'] for x in sqh.execute(query)]

		self.signal_command.emit('jump_to', {'what': 'Shot',
		                                     'shot_ids': shot_ids,
		                                     'sequences': seq_ids})

	def load_siblings(self, *x):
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

	def openCloseCommand(self, what):
		note_ids = [x['id'] for x in self.selectedEntities()]
		import qshot.api.requests as requests
		requests.set_value('Note', note_ids, 'closed', what=='close')
		if what=='open':
			self.signal_note_opened.emit(note_ids, 'Menu.openCloseCommand')
		else:
			self.signal_note_closed.emit(note_ids, 'Menu.openCloseCommand')


	def closeSelectedCommand(self):
		from qshot.sql.model import Note
		notes = Note.find(Note.id.in_([x.id for x in self.selectedEntities()]))
		for note in notes:
			note.closed = True
		Note.commit()




def STEP_MENU_GRID_refresh(menu, notes):
	menu.clear()
	if not all([x['projectname'] == notes[0]['projectname']
	            for x in notes])\
	   or not all([x['linked_entity_type'] == notes[0]['linked_entity_type']
	               for x in notes]):
		qth.makeAction(menu, ('Can only set step when all selected notes '
		                      'belong to same project and to same entity '
		                      'type (Shot or Asset, etc)'))
		return
	note = notes[0]
	if 'project' in note:
		projectname = note['project']['code']
	else:
		projectname = note['projectname']

	steps = config_tasks.get_steps3(note['linked_entity_type'], projectname)

	menu.add_items(steps, 'name', first_empty=False)
	menu.signal_entitymenu_changed.connect(
	    lambda step: set_step_multi(menu, notes, step))
	return menu