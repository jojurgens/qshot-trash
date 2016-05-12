
#!/usr/bin/python
# -*- coding: utf-8-*-

import os
import datetime
import datetime as dt

import qshot
from qshot.qt import QtCore, QtGui,Qt
from qshot import Path
import qshot.api.note as api_note
import qshot.sql.helpers as sqh
from qshot.sql.model import Note, Reply, Task, Asset, TABLES
import qshot.qt.qthelpers as qth
from qshot.entities.note.page.note_cell import _ICONS
import qshot.entities.note.note_edit_scratch as note_edit_scratch
import qshot.config as CONFIG

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
CRITICAL = _logger.critical
STYLESHEET_BORDER = 1
BETA3 = qshot.__version__.startswith('3')


def PANEL_on_hotkey_pressed(self, hotkey):
	if hotkey=='Ctrl+S':
		if self.box.is_writing_note():
			self.box.save_note()
		elif self.box.is_writing_reply():
			self.box.save_reply()
		else:
			print 'Nothing to save'
	if hotkey=='Ctrl+N':
		self.add_note()
	if hotkey=='Ctrl+K':
		self.close_note()
	if hotkey=='Ctrl+R':
		self.box.add_reply()
	if hotkey=='Ctrl+E':
		self.box.gui.f_subject.setFocus(True)
	if hotkey=='Ctrl+D' and CONFIG.IS_DEV:
		reply = QtGui.QMessageBox.question(self,
		                                   'Did  you mean to press Control-S',
		                                   'Do you want to duplicate the selected note? NOT IMPLEMENTED!',
		                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                   QtGui.QMessageBox.No)

##	hotkeys = [('Ctrl+S',     lambda: hotkey_pressed('s'), ''),
##               ('Ctrl+N',     lambda: hotkey_pressed('n'), ''),
##               ('Ctrl+R',     lambda: hotkey_pressed('n'), ''),
##               ('Space',     lambda: hotkey_pressed('n'), '')]
##
##	# hotkey actions
##	for hotkey, callback, x in hotkeys:
##		action = QtGui.QAction(self)
##		action.setShortcut(hotkey)
##		action.triggered.connect(callback)
##		self.addAction(action)

def PANEL__after_parent_grid_selection_changed(self, view, rows):
	saved_changes = note_edit_scratch.NOTEEDIT_check_for_unsaved_changes(self.box)
##	, highlight_errors=False, show_error_messages=True, select_note=False)
	if saved_changes:
		return
	if len(rows)==1:
		if isinstance(rows[0], QtCore.QModelIndex):
			row = rows[0].internalPointer()
			self.box.load_note_in_form(row.sourceData())
		else:
			self.box.load_note_in_form(rows[-1]['sourcedata'])
			self.spacerWidgetXXXs.hide()
	else:
		self.clearNotes('PANEL__after_parent_grid_selection_changed') #  breakpoint
		self.spacerWidgetXXXs.setVisible(True)


def PANEL_load_notes(self, link_type, linked_entity):
	# Check visibility state of panel. It may have been auto hidden because nothing
	# was selected in main grid. If so, we want to show it again and load notes.
	# On the other hand, it may be hidden because user has minimized dock or
	# selected another tab, in which case we won't do anything
	import sys
	if not 'rv/bin' in sys.executable.replace('\\','/').lower()\
	   and (not self.isVisible() and self.state!='hidden'\
	        or self.width()==0):
		LOG('note sidepanel hidden; cancel load')
		return
	self.box.check_for_unsaved_changes()

	self.linked_entity = linked_entity
##	if BETA3:
##		assert linked_entity['entity_type'] in ('Shot','Asset')

	self.box.linked_entity = linked_entity

	if not linked_entity:
		LOG('load notes %s, None'%(link_type))
		showhide_all(self)
		return
	else:
		LOG('load notes %s'% linked_entity.get('ID'))
		showhide_all(self)

	if link_type == 'Task':
		# fottland request 2014-09-18
		name = '_'.join(linked_entity['code'].split('_')[:-1])
		# customtask
		if linked_entity.get('linked_entity'):
			self.headerWidget.titleLabel.setText("Notes on %s \n'%s'" \
			                                     % (linked_entity['linked_entity']['entity_type'], name))
		else:
			self.headerWidget.titleLabel.setText("Notes on task \n'%s'" \
			                                     % (linked_entity['code']))
		# /customtask
	elif link_type == 'Note':
		self.headerWidget.titleLabel.setText(
		    "Notes on %s \n'%s'" % (linked_entity['linked_entity_type'],
		                            linked_entity['link_code']))

	elif linked_entity['entity_type'] == 'Cut':
		self.headerWidget.titleLabel.setText(
		    "Notes on shot \n'%s'" % (linked_entity['shotname']))
	else:
		self.headerWidget.titleLabel.setText(
		    "Notes on %s \n'%s'" % (linked_entity['entity_type'],
		                            linked_entity['code']))

	if self.DEMO:
		return

	if link_type=='Task':
		# fottland request 2014-09-18
		# show ALL notes when selecting a task
		if BETA3: # 2.6 fixy
			if linked_entity['link_type'] == 'stupid_tasknote_hack':
				linked_ent_hack = {'linked_entity': {'entity_type': 'Task',
				                                     'id': linked_entity['id']}}
				notes = api_note.find_notes_by_linked_entity('Task', linked_ent_hack,
				                                             True, 'NoteWidget.load_notes')

			else:
				notes = api_note.find_notes_by_linked_entity(linked_entity['link_type'],
					                                         linked_entity['linked_entity'],
					                                         caller='NoteWidget.load_notes',
					                                         replies=True)
		else: # 2.6 fixy
			# customtask
			if linked_entity['link_type'] not in ('', 'stupid_tasknote_hack'):
				notes = api_note.find_notes_by_linked_entity(linked_entity['link_type'],
				                                             linked_entity['linked_entity'], True,
				                                             'NoteWidget.load_notes')
			else:
				#[standalonetask]
				linked_ent_hack = {'linked_entity': {'entity_type': 'Task',
				                                     'id': linked_entity['id']}}
				notes = api_note.find_notes_by_linked_entity('Task', linked_ent_hack,
				                                             True, 'NoteWidget.load_notes')
			# /customtask
	elif self.linked_entity['entity_type'] == 'Note':
		# hacky. Suppose we're on the note page
		notes = [self.linked_entity]
	else:
		if BETA3:
			notes = api_note.find_notes_by_linked_entity(self.config_page['page_type'],
			                                             self.linked_entity,
			                                             caller='NoteWidget.load_notes',
			                                             replies=True)
		else:
			notes = api_note.find_notes_by_linked_entity(self.config_page['page_type'],
			                                             self.linked_entity, True,
			                                             'NoteWidget.load_notes')
##	assert len(notes_old)==len(notes)

	if notes:
		self.GRID.load_notes(notes)
		self._set_show_closed_notes_visibility(True)
	else:
		self.box.clear(self.box)
		self.GRID.load_notes(notes)
		self.box.set_create_note_mode(False) # shows Add Note button
##		NOTEEDIT_set_mode(self.box, 'view', True)
		showhide_all(self)
		self.linked_entity
	self.box.gui.f_task_id.setText(str(linked_entity['id']))



def showhide_all(self, writing_note=False, writing_reply=False):
	LOG('')
##	self.headerWidget.titleLabel.hide()
##	if show and self.isHidden():
##		self.show()
##		self.state = 'shown'
##	elif not show:
##		self.hide()
##		self.state = 'hidden'
##		self.headerWidget.titleLabel.setText('')
##	return
	self._set_show_closed_notes_visibility(False)
	self.box.hide()
	self.box.gui.step_button.setStyleSheet('')
	if not self.linked_entity:
		LOG('no entity selected in main grid; hide everything')
		self.state = 'hidden'
		self.hide()
		self.headerWidget.titleLabel.setText('')
##		self.box.clear()
##		self.box.hide()
##		self.state = 'nada'
		self._set_show_closed_notes_visibility(False)
		return
	else:
		self.show()
		self.state = 'shown'
		self.headerWidget.titleLabel.show()
		self.openCloseButtons.button_add_note.show()
		self.button_tools.show()
		self.spacerWidgetXXXs.show()

	if not self.box._note_values:
		self.GRID.ENTITY_LIST2
##		self.box.clear()
##		self.box.hide()
##		self.box.clear()
##		QtGui.QApplication.pro2cessEvents()
##		self.state = 'no_notes'
		return
	else:
		self.edit_area.gui.frame_edit_note.show()
		self._set_show_closed_notes_visibility(True)

		self.box.show()


def grid_load(self, notes, filter_hack=True, select_row=True):
	LOG('')
##	if filter_hack:
##		self.HACK__UNFILTERED_NOTES = notes

	closed_notes_count = 0
##	self.CONTROLLER.DATA.___HACK_SHOW_CLOSED_NOTES = self.HACK_SHOW_CLOSED_NOTES

	filtered_notes = []
	for i, note in enumerate(notes):
		# very very hacky!
		if note['closed']:
			closed_notes_count += 1
			if not self.HACK_SHOW_CLOSED_NOTES:
				continue
		filtered_notes.append(note)
##		if isinstance(notes[i]['created_at'], dt.datetime):
##			notes[i]['created_at'] = notes[i]['created_at'].strftime('%b %d')


	self.HACK_ON_LOAD_CALLBACK(closed_notes_count)
	self.ENTITY_LIST2 = filtered_notes
	if filtered_notes:
		self._afterLoad(filtered_notes, caller='NONONONONONO.grid_load')
	else:
		self.CONTROLLER.clear()
		return

	view = self.view2()
	rows = view.getRows(indexes=True)
	if rows:
		if select_row:
			#activeRows = [row for row in rows \
			#              if not rows[0].internalPointer().itemGetCell('closed').get('value')]
			#if activeRows:
			# this will emit the signal that will then clear the grid
			# when grouping is on. Obscure shit
			if qshot.QGRID2:
				isGrouping = view.CONTROLLER.gridConfig['grouping2'] is not None
				view.selectRows([rows[-1]], blockSignals=isGrouping)
			else:
				isGrouping = view.CONTROLLER.gridConfig['grouping_NEW_CONFIG'] is not None
				view.selectRows([rows[-1]],
			                blockSignals=isGrouping)
##		self._emit_layoutChanged



