#!/usr/bin/python
# -*- coding: utf-8-*-

import os
import datetime
import datetime as dt
from qshot.qt import QtCore, QtGui,Qt
from qshot import Path
import qshot.sql.helpers as sqh
from qshot.sql.model import Note, Reply, Task, Asset, TABLES
import qshot.qt.qthelpers as qth
from qshot.entities.note.page.note_columns import _ICONS

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
CRITICAL = _logger.critical
STYLESHEET_BORDER = 1

def find_notes_by_linked_entity(entity_type, linked_id, extract=False):
	LOG('')
	if entity_type=='Note':
		return
	table = TABLES[entity_type]

	joinedquery = Note.query().join(table.notes)\
	    .filter(table.id==linked_id)
	#sqh.print_query(joinedquery)

	result = joinedquery.all()
	if extract:
		result = [x.extract() for x in result]
	return result

def PANEL_close_note(self):
	LOG('')
	note = Note.find_one(Note.id==self.box._note_values['id'])
	note.closed = True
	note.commit()
	reload_all(self, note.id)

def PANEL_open_note(self):
	LOG('')
	note = Note.find_one(Note.id==self.box._note_values['id'])
	note.closed = False
	note.commit()
	reload_all(self, note.id)

def PANEL_show_hide_closed_notes(self, on_off):
	LOG('')
	self.GRID.HACK_SHOW_CLOSED_NOTES = on_off
	reload_all(self)


def PANEL_clear(self, clear_grid=True):
	LOG('')
	self.GRID.ENTITY_LIST2 = None
	self.GRID.view2().clear()
	self.title_label.setText(' ')
	self.box.set_create_note_mode(False)
	self.box.hide()
	self.box.clear()
	self.spacerWidget.show()
	#self.box.hide()
	#self.spacerWidget.show()
	#self._note_values = {}





def reload_all(self, current_note_id=-1):
	LOG('')
	# just fetch all notes again
	# tightly copupled hackshit
	if current_note_id==-1:
		current_selection = self.GRID.view2().getSelected()
		if current_selection:
			current_note_id = current_selection[0].sourcedata['id']
		else:
			current_note_id = None

	#note_ids = [n['id'] for n in self.GRID.ENTITY_LIST2]
	#linked_type, linked_id = None, None
	#if self.linked_entity['entity_type'] in ('Task','Asset');:
	notes = find_notes_by_linked_entity(self.linked_entity['entity_type'],
	                                    self.linked_entity['id'])
	#Note.find(Note.task_id2==self.linked_entity['id'])
	#else:
	#	raise ValueError('unsupported entity type: '+self.linked_entity['entity_type'])
	notes = [n.extract() for n in notes]

	self.GRID.load(notes)#, filter_hack=True)
	self.GRID.select_rows_by_id([current_note_id])


def PANEL_set_button_visibility(self, what, creating=False, editing=False):
	LOG('')
	if not what or what=='close/reopen':
		if not self.box._note_values:
			self.button_close_note.setVisible(False)
			self.button_reopen_note.setVisible(False)
		else:
			closed = self.box._note_values['closed'] or False
			self.button_close_note.setVisible(not closed)
			self.button_reopen_note.setVisible(closed)
##			    self.box._note_values['status'] not in ('closed','read'))
##			self.button_reopen_note.setVisible(
##			    self.box._note_values['status']     in ('closed','read'))





def PANEL_load_notes(self, link_type, linked_entity):
	LOG('')
	self.show() # where is it hidden?
	self.linked_entity = linked_entity
	self.box.linked_entity = linked_entity
	if not linked_entity:
		FuckThisShit(self)
		return
		#self.box.clear()
		#return

	self.title_label.setText(
	    "Notes on %s \n'%s'" % (linked_entity['entity_type'],
	                            linked_entity['code']))

	#self.box.set_create_note_mode(False)

	#notes_old = Note.find(Note.task_id2==linked_entity['id'])

##	joinedquery = Note.query().join(Task.notes)\
##	    .filter(Task.id==self.linked_entity['id'])
##	import qshot.sql.helpers as sqh
##	sqh.print_query(joinedquery)

	notes = find_notes_by_linked_entity(self.config_page['page_type'],
	                                    self.linked_entity['id'], True)
	#assert len(notes_old)==len(notes)

	if notes:
		self.GRID.load(notes)
	else:
		self.box.clear(self.box)
		self.GRID.load(notes)
		self.box.set_create_note_mode(False) # shows Add Note button
		#NOTEEDIT_set_mode(self.box, 'view', True)
		FuckThisShit(self)
		self.linked_entity
	self.box.gui.f_task_id.setText(str(linked_entity['id']))



def FuckThisShit(self, writing_note=False, writing_reply=False):
	LOG('')
	#self.title_label.hide()
	self.hide()
	self.show_closed_notes_checkBox.hide()
	self.box.hide()
	self.box.gui.step_button.setStyleSheet('')
	if not self.linked_entity:
		LOG('no entity selected in main grid; hide everything')
		self.hide()
		self.title_label.setText('')
		#self.box.clear()
		#self.box.hide()
		self.state = 'nada'
		self.show_closed_notes_checkBox.hide()
		return
	else:
		self.show()
		self.title_label.show()

	if not self.box._note_values:
		#self.box.clear()
		#self.box.hide()
		#self.box.clear()
		QtGui.QApplication.processEvents()
		self.state = 'no_notes'
		return
	else:
		self.gui.frame_edit_note.show()
		self.show_closed_notes_checkBox.show()
		self.box.show()



def grid_load(self, notes, filter_hack=True):
	LOG('')
##	if filter_hack:
##		self.HACK__UNFILTERED_NOTES = notes

	closed_notes_count = 0
	#self.CONTROLLER.DATA.___HACK_SHOW_CLOSED_NOTES = self.HACK_SHOW_CLOSED_NOTES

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
	self._on_data_loaded(filtered_notes)

	view = self.view2()
	rows = view.getRows(indexes=True)
	if rows:
		view.selectRows([rows[0]])
		self._emit_layoutChanged



