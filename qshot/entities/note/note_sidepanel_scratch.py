
#!/usr/bin/python
# -*- coding: utf-8-*-

import os
import datetime
import datetime as dt
import qshot
from qshot.qt import QtCore, QtGui,Qt
from qshot import Path
import qshot.sql.helpers as sqh
from qshot.sql.model import Note, Reply, Task, Asset, TABLES
import qshot.qt.qthelpers as qth
from qshot.entities.note.page.note_columns import _ICONS
import qshot.entities.note.note_edit_scratch as note_edit_scratch
import qshot.config as CONFIG

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
CRITICAL = _logger.critical
STYLESHEET_BORDER = 1

def find_notes_by_linked_entity(link_type, NOTE_PARENT_ENTITY, extract=False,
                                called_from='', return_query=False):
	'''Helper function to find notes by the ProjectEntities or tasks that they're linked to'''
	LOG(str(locals()))
	if link_type=='Cut': # 2.37 CutPage
		# Cut page displays Shot notes
		link_type = 'Shot'
	if link_type=='Note':
		return
	if isinstance(NOTE_PARENT_ENTITY, (int,long)):
		raise TypeError('NOTE_PARENT_ENTITY is int')

	if link_type == 'Task':
		# fottland request 2014-09-18
		link_type = NOTE_PARENT_ENTITY['linked_entity']['entity_type']
		linked_id = NOTE_PARENT_ENTITY['linked_entity']['id']
	else:
		if NOTE_PARENT_ENTITY['entity_type'] == 'Cut': # 2.37 CutPage
			# Cut page displays Shot notes
			linked_id = NOTE_PARENT_ENTITY['shot']['id']
		else:
			linked_id = NOTE_PARENT_ENTITY['id']

	table = TABLES[link_type]

##	if CONFIG.debug['joinload_entities_with_notes']:
##		query = Note.query(joinedload=('assets','shots','tasks'))\
##		                .join(table.notes)\
##		                .filter(table.id==linked_id)
##	else:
	query = Note.query()\
                    .join(table.notes)\
                    .filter(table.id==linked_id)

	result = query.all()
	if return_query:
		return query
	elif extract:
		return [x.extract() for x in query.all()]
	else:
		return query.all()

def PANEL_close_note(self):
	LOG('')
	note = Note.find_one(Note.id==self.box._note_values['id'])
	note.closed = True
	note.commit()
	reload_all(self, note.id, 'PANEL_close_note')

	# emit signal_note_closed. If this is the main Note page, it will be picked
	# up by note_page.Page. _onNoteOpenCloseSave()
	self.signal_note_closed.emit([note.id], 'PANEL_close_note')
# 2015-09-01: This doesnt work
##	if self.box._note_values:
##		if self.config_page.get('page_type') == 'Ticket':
##			self.topLevelWidget().current_page().reload()
##		else:
##			self.signal_note_closed.emit([self.box._note_values['id']], 'PANEL_close_note')
##	else:
##		# probably last note closed
##		self.signal_note_closed.emit([], 'PANEL_close_note')

def PANEL_open_note(self):
	LOG('')
	note = Note.find_one(Note.id==self.box._note_values['id'])
	note.closed = False
	note.commit()
	reload_all(self, note.id, 'PANEL_open_note')
	self.signal_note_opened.emit([self.box._note_values['id']],
	                             'PANEL_open_note')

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
##	self.spacerWidget.show()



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
	if rows:
		if isinstance(rows[0], QtCore.QModelIndex):
			row = rows[0].internalPointer()
			self.box.load_note_in_form(row.sourceData())
		else:
			self.box.load_note_in_form(rows[-1]['sourcedata'])
			self.spacerWidgetXXXs.hide()
	else:
		PANEL_clear(self) #  breakpoint
		self.spacerWidgetXXXs.setVisible(True)


def reload_all(self, current_note_id=-1, caller=''):
	"""Called by

	NoteWidget.reload()
	note_sidepanel_scratch.PANEL_close_note()
	note_sidepanel_scratch.PANEL_open_note()
	note_sidepanel_scratch.PANEL_show_hide_closed_notes()
	noteEditArea.signal_request_reload signal
	"""
	# This reloads entire NoteGrid, which might be overkill - PANEL_close_note,
	# for example already does a db request for the note that is being saved.
	# but reloading everything helps us know for sure that everything is
	# correct, so leave it for now.
	if caller not in ('PANEL_close_note','PANEL_open_note'):
		caller

	LOG('')
	# This is called after saving
	if self.config_page['page_type']=='Note':
		# reload hidden Note SidePanel grid and select same same row; just so saved
		# note is loaded in form, Does that make any sense, or is it pointless?
		# Original comment here said reload 'after saving Reply' - no idea what that means
		import qshot.sql.model as m
		current_note = Note.find_one(Note.id==current_note_id,
		                             joinedload=['replies'])
		self.GRID.load([current_note.extract()])
		# removed 2.3.9 2015-09-01:
		#self.GRID.select_rows_by_id([current_note_id])
		return

	# just fetch all notes again
	# tightly coupled hackshit
	if current_note_id == -1:
		'no_value break' # breakpoint 2015-09-01
	if current_note_id in (-1, qshot.NO_VALUE):
		current_selection = self.GRID.view2().getSelected()
		if current_selection:
			current_note_id = current_selection[0].sourcedata['id']
		else:
			current_note_id = None

##	note_ids = [n['id'] for n in self.GRID.ENTITY_LIST2]
##	linked_type, linked_id = None, None
##	if self.linked_entity['entity_type'] in ('Task','Asset');:
##	if self.config_page['page_type']=='Note':
##		self.signal _note_closed.emit()
##		return

	if self.config_page.get('page_type') == 'Ticket':
		return

	notes = find_notes_by_linked_entity(self.linked_entity['entity_type'],
                                        self.linked_entity)
##	Note.find(Note.task_id2==self.linked_entity['id'])
##	else:
##		raise ValueError('unsupported entity type: '+self.linked_entity['entity_type'])
	notes = [n.extract() for n in notes]

	self.GRID.load(notes, select_row=False)#, filter_hack=True)

	# 2014-10-03 - bugfix: reload form after attaching or replying
	if self.GRID.ENTITY_LIST2:
		notes = [n for n in self.GRID.ENTITY_LIST2 if n['id']==current_note_id]
		if notes:
			self.box.load_note_in_form(notes[0])


"""
bug report reload is broken
	#note_ids = [n['id'] for n in self.GRID.ENTITY_LIST2]
	#linked_type, linked_id = None, None
	#if self.linked_entity['entity_type'] in ('Task','Asset');:
##	if self.config_page['page_type']=='Note':
##		self.signal _note_closed.emit()
##		return

	#try:
	if self.GRID.CONTROLLER.sourceData()[0]['type'] != 'bug':
		notes = find_notes_by_linked_entity(self.linked_entity['entity_type'],
	                                self.linked_entity['id'])
	else:
		#notes = self.GRID.CONTROLLER.sourceData()
		#self.GRID.reload(force_load=[n['id'] for n in notes])
		self.GRID.reload()
		self.GRID.select_rows_by_id([current_note_id])
		return
##	except:
##		notes = find_notes_by_linked_entity(self.linked_entity['entity_type'],
##		                                    self.linked_entity['id'])
"""
##def PANEL_set_button_visibility(self, what, creating=False, editing=False):
##	LOG('')
##	if not what or what=='close/reopen':
##		if not self.box._note_values:
##			self.button_close_note.setVisible(False)
##			self.button_reopen_note.setVisible(False)
##		else:
##			closed = self.box._note_values['closed'] or False
##			self.button_close_note.setVisible(not closed)
##			self.button_reopen_note.setVisible(closed)
####			    self.box._note_values['status'] not in ('closed','read'))
####			self.button_reopen_note.setVisible(
####			    self.box._note_values['status']     in ('closed','read'))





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
	self.box.linked_entity = linked_entity

	if not linked_entity:
		LOG('load notes %s, None'%(link_type))
		showhide_all(self)
		return
	else:
		LOG('load notes %s'% linked_entity.get('ID'))
		showhide_all(self)

##		self.box.clear()
##		return

	if link_type == 'Task':
		# fottland request 2014-09-18
		name = '_'.join(linked_entity['code'].split('_')[:-1])
		self.title_label.setText("Notes on %s \n'%s'" \
		            % (linked_entity['linked_entity']['entity_type'], name))
	elif link_type == 'Note':
		self.title_label.setText(
		    "Notes on %s \n'%s'" % (linked_entity['linked_entity_type'],
		                            linked_entity['link_code']))

	elif linked_entity['entity_type'] == 'Cut': # 2.37 CutPage
		self.title_label.setText(
		    "Notes on shot \n'%s'" % (linked_entity['shotname']))
	else:
		self.title_label.setText(
		    "Notes on %s \n'%s'" % (linked_entity['entity_type'],
		                            linked_entity['code']))
	if self.DEMO:
		return

##	self.box.set_create_note_mode(False)
##
##	notes_old = Note.find(Note.task_id2==linked_entity['id'])

##	joinedquery = Note.query().join(Task.notes)\
##	    .filter(Task.id==self.linked_entity['id'])
##	import qshot.sql.helpers as sqh
##	sqh.print_query(joinedquery)

	if link_type=='Task':
		# fottland request 2014-09-18
		# show ALL notes when selecting a task
		notes = find_notes_by_linked_entity(linked_entity['link_type'],
		                                    linked_entity['linked_entity'], True,
		                                    'NoteWidget.load_notes')
	elif self.linked_entity['entity_type'] == 'Note':
			# hacky. Suppose we're on the note page
			notes = [self.linked_entity]
	else:
		notes = find_notes_by_linked_entity(self.config_page['page_type'],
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
##	self.title_label.hide()
##	if show and self.isHidden():
##		self.show()
##		self.state = 'shown'
##	elif not show:
##		self.hide()
##		self.state = 'hidden'
##		self.title_label.setText('')
##	return
	self._set_show_closed_notes_visibility(False)
	self.box.hide()
	self.box.gui.step_button.setStyleSheet('')
	if not self.linked_entity:
		LOG('no entity selected in main grid; hide everything')
		self.state = 'hidden'
		self.hide()
		self.title_label.setText('')
##		self.box.clear()
##		self.box.hide()
##		self.state = 'nada'
		self._set_show_closed_notes_visibility(False)
		return
	else:
		self.show()
		self.state = 'shown'
		self.title_label.show()
		self.button_add_note.show()
		self.button_tools.show()
		self.spacerWidgetXXXs.show()

	if not self.box._note_values:
		self.GRID.ENTITY_LIST2
##		self.box.clear()
##		self.box.hide()
##		self.box.clear()
##		QtGui.QApplication.processEvents()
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
	self._on_data_loaded(filtered_notes, caller='NONONONONONO.grid_load')

	view = self.view2()
	rows = view.getRows(indexes=True)
	if rows:
		if select_row:
			#activeRows = [row for row in rows \
			#              if not rows[0].internalPointer().getCell('closed').get('value')]
			#if activeRows:
			# this will emit the signal that will then clear the grid
			# when grouping is on. Obscure shit
			isGrouping = view.CONTROLLER.gridConfig['grouping_NEW_CONFIG'] is not None
			view.selectRows([rows[-1]],
		                blockSignals=isGrouping)
##		self._emit_layoutChanged



