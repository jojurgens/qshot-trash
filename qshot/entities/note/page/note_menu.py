import sys, time
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.menus
import qshot.api as api

import qshot.loggers2
_LOGNAME = qshot.loggers2.getLogName(__file__)

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers2.getLogger(__logname).debug

	#signal_note_saved  = QtCore.pyqtSignal(list, str)
	signal_note_closed = QtCore.pyqtSignal(list, str)
	signal_note_opened = QtCore.pyqtSignal(list, str)


	def add_items_first(self):
		slected = self._menuSelectedEntities()

		import qshot.gui.widgets as entity_widgets
		self.stepMenu = entity_widgets.EntityMenu(self)
		self.stepMenu.setTitle('Set Step')
		self.addMenu(self.stepMenu)
		self.stepMenu.signal_entitymenu_saved.connect(
		    lambda *x: self.signal_reloadData.emit())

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
					            self.goToShotPage,
					            icon = qicons.arrow.thin_right_12)
		self.addSeparator()

	def goToShotPage(self, *x):
		import qshot.sql.helpers as sqh

		shotnames = ['_'.join(q.sourcedata['link_code'].split('_')[:2])
		             for q in self.selected]
		query = ('SELECT id, sequence_id from Shot '
		         'WHERE code IN (%s) GROUP BY id') % str(map(str, shotnames))[1:-1]
		shots = sqh._sq_exe(query)

		shot_ids = list(set([s['id'] for s in shots]))
		seq_ids  = list(set([s['sequence_id'] for s in shots]))
		if shot_ids:
			self.signal_command.emit('setSelectedSequences',
				                     {'jumpToPage': 'Shot',
				                      'shot_ids': shot_ids,
				                      'sequences': seq_ids})

	def openCloseCommand(self, what):
		note_ids = [x['id'] for x in self._menuSelectedEntities()]
		api.set_column_value('Note', note_ids, 'closed', what=='close')
		if what=='open':
			self.signal_note_opened.emit(note_ids, 'Menu.openCloseCommand')
		else:
			self.signal_note_closed.emit(note_ids, 'Menu.openCloseCommand')

	def closeSelectedCommand(self):
		from qshot.sql.model import Note
		notes = Note.find(Note.id.in_([x.id for x in self._menuSelectedEntities()]))
		for note in notes:
			note.closed = True
		Note.commit()


import qshot.config.tasks as config_tasks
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

	steps = config_tasks.get_steps(note['linked_entity_type'], projectname)

	menu.add_items(steps, 'name', first_empty=False)
	menu.signal_entitymenu_changed.connect(
	    lambda step: set_step_multi(menu, notes, step))
	return menu

def set_step_multi(menu, notes, step):
	menu._log.debug(step)
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)
