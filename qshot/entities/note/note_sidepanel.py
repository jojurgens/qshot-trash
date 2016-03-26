#!/usr/bin/python
# -*- coding: utf-8-*-
import time, sys
from datetime import datetime
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qtwidgets as qtw
import qshot.config as CONFIG
import qshot.configg.gui as qgui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
import qshot.gui.pages.entity_grid as grid
from qshot.sql.model import Note
import qshot.api.note as api_note
import qshot.entities.note.note_edit as note_edit
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.notepanel_scratch as notepanel_scratch

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOG = register_logger(get_logname(__file__)).debug

from qshot.gui.pages.page_layout import _DEBUG_COLORS, _DEBUG
#_DEBUG_COLORS = False
#_DEBUG = True
BETA3 = qshot.__version__.startswith('3')
REDESIGN = True
QGROUPS = _DEBUG
BETA3 = qshot.__version__.startswith('3')
if QGROUPS:
	_widgetOrQGroup = notepanel_scratch._widgetOrQGroup_GROUP
else:
	_widgetOrQGroup = notepanel_scratch._widgetOrQGroup_WIDGET


def qvBoxLayout(parent, objectName):
	lay = QtGui.QVBoxLayout(parent)
	lay.setObjectName(objectName)
	return lay

class NoteWidget(_widgetOrQGroup):
	__debug = register_logger(_LOGNAME+'.NoteWidget').debug
	__signal = register_logger(_LOGNAME+'.NoteWidget').warn
	__critical = register_logger(_LOGNAME+'.NoteWidget').critical

	signal_note_saved = QtCore.pyqtSignal(list, str)
	signal_note_closed = QtCore.pyqtSignal(list, str)
	signal_note_opened = QtCore.pyqtSignal(list, str)

	def __init__(self, parent, config_page, DEMO=False):
		self.__critical('')
		super(NoteWidget, self).__init__(parent, 'NoteWidget')
		self.APP = qshot._get_app_from_parent(parent)

		self.__debug('')
		self.DICT = self.__dict__
		self.widgets = {}

		self.state = ''
		self.DEMO = DEMO
		self.config_page = config_page
		self.REDESIGN = self.config_page['page_type'] != 'Note' and REDESIGN

		self.noteWidgetLayout = qvBoxLayout(self, 'noteWidgetLayout')
		if qgui.note_space:
			self.noteWidgetLayout.setContentsMargins(0,0,0,0)
		self.setLayout(self.noteWidgetLayout)

		self.note_edit_0_frame = _widgetOrQGroup(self, 'note_edit_0_frame', (0,0,0,0))
		self.editAreaLayout = qvBoxLayout(self, 'editAreaLayout')
		self.editAreaLayout.setContentsMargins(6, 6, 0, 0)# ltrb
		self.editAreaLayout.setSpacing(6)
		self.note_edit_0_frame.setLayout(self.editAreaLayout)

		self.build()

		if _DEBUG:
			self.noteWidgetLayout.insertWidget(0, QtGui.QLabel('NoteWidget:8798'))
			self.noteWidgetLayout.addWidget(QtGui.QLabel('NoteWidget:8798 end'))
			self.note_edit_0_frame.layout().insertWidget(0, QtGui.QLabel('note_edit_0_frame:7591'))

		if _DEBUG_COLORS:
			# apply various ugly colors to all widgets for debug purposes
			self.setStyleSheet('background-color:darkCyan;')
			self.note_edit_0_frame.setStyleSheet('background-color:magenta;')
			self.openCloseButtons.setStyleSheet('background-color:blue;')
			self.edit_area.gui.widget.setStyleSheet('background-color: darkBlue;')
			self.edit_area.gui.noteSaveButtonsWidget.setStyleSheet('background-color: yellow;')
			self.edit_area.gui.noteSaveButtonsWidget.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui.noteCreateButtonsWidget.setStyleSheet('background-color: yellow;')
			self.edit_area.gui.noteCreateButtonsWidget.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui.frame_replies.setStyleSheet('background-color: rgb(170, 85, 127);')
			self.edit_area.gui.frame_replies.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui.noteCreateButtonsWidget.setStyleSheet('background-color: rgb(89, 130, 96);')
			self.edit_area.gui.noteCreateButtonsWidget.setToolTip('noteCreateButtonsWidget')
			self.edit_area.gui.replySaveButtonsWidget.setStyleSheet('background-color: rgb(98, 123, 156);')
			self.edit_area.gui.replySaveButtonsWidget.setToolTip('replySaveButtonsWidget')
			self.headerWidget.setStyleSheet('background-color:yellow')
			self.headerWidget.setToolTip('self.headerWidget')
		CONFIG._set_color(self.note_edit_0_frame, 238, 88, 172)
		CONFIG._set_color(self, 38, 188, 72)

	def __LOAD(): pass

	def load(self, link_type, linked_entity):
		"""Renamed from PANEL_load_notes

		ONLY called by entity_page.LoadManager.loadNotes()
		"""
		# Check visibility state of panel. It may have been auto hidden because nothing
		# was selected in main grid. If so, we want to show it again and load notes.
		# On the other hand, it may be hidden because user has minimized dock or
		# selected another tab, in which case we won't do anything
		if not 'rv/bin' in sys.executable.replace('\\','/').lower()\
		   and (not self.isVisible() and self.state!='hidden'\
			   or self.width()==0):
			LOG('note sidepanel hidden; cancel load')
			return
		self.box.check_for_unsaved_changes()

		self.linked_entity = linked_entity
##		if BETA3:
##			assert linked_entity['entity_type'] in ('Shot','Asset')

		self.box.linked_entity = linked_entity

		if not linked_entity:
			LOG('load notes %s, None'%(link_type))
			self.showhide_all()
			return
		else:
			LOG('load notes %s'% linked_entity.get('ID'))
			self.showhide_all()

		if link_type == 'Task':
			# fottland request 2014-09-18
			name = '_'.join(linked_entity['code'].split('_')[:-1])
			self.headerWidget.titleLabel.setText("Notes on %s \n'%s'" \
				        % (linked_entity['linked_entity']['entity_type'], name))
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

##		if self.DEMO:
##			return

		if link_type=='Task':
			# fottland request 2014-09-18
			# show ALL notes when selecting a task
			if BETA3:
				notes = api_note.find_notes_by_linked_entity(linked_entity['link_type'],
					                                         linked_entity['linked_entity'],
					                                         caller='NoteWidget.load_notes',
					                                         replies=True)
			else:
				notes = api_note.find_notes_by_linked_entity(linked_entity['link_type'],
					                                         linked_entity['linked_entity'], True,
					                                         'NoteWidget.load_notes')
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
##		assert len(notes_old)==len(notes)

		if notes:
			self.GRID.load_notes(notes)
			self._set_show_closed_notes_visibility(True)
		else:
			self.box.clear(self.box)
			self.GRID.load_notes(notes)
			self.box.set_create_note_mode(False) # shows Add Note button
##			set_mode(self.box, 'view', True)
			self.showhide_all()
			self.linked_entity
		self.box.gui.f_task_id.setText(str(linked_entity['id']))


	def add_note(self):
		"""Set gui mode to CreateNew (hide some and show other widgets)"""
		self.__debug('')
		if self.config_page['page_type']=='Note':
			QtGui.QMessageBox.critical(self, 'Error',
						               ('Notes cannot be added from the main Note page, because \n'
						                'they have to connected to a Shot, Asset, Task etc.\n\n'
						                'Please go to the page for the item you want to add a Note to,\n'
						                'and do it there'),
						               QtGui.QMessageBox.Ok)
			return

		if not self.linked_entity:
			typ = self.config_page['page_type'].lower()
			a_an = ('a','an')[any([typ.startswith(x) for x in ('a','e','i','o')])]
			QtGui.QMessageBox.critical(self, "Nothing selected",
						               'Please select %s %s before creating a note' % (a_an, typ),
						               QtGui.QMessageBox.Ok)
			return


		self.headerWidget.titleLabel.setText(
			"Create Note on %s \n'%s'" % (self.linked_entity['entity_type'],
				                          self.linked_entity['code']))

		view = self.GRID.view()
		view.blockSignals(True)
		view.clearSelection()
		view.blockSignals(False)

		self.edit_area.add_note()


	def closeNote(self): # 2.5/3.0 sync 2015-09-03
		#LOG('')
		note = Note.find_one(Note.id==self.box._note_values['id'])
		note.closed = True
		note.commit()
		self.reloadNotes(note.id, 'NoteWidget.closeNote')

		# emit signal_note_closed. If this is the main Note page, it will be picked
		# up by note_page.Page. _onNoteOpenCloseSave()
		self.signal_note_closed.emit([note.id], 'NoteWidget.closeNote')

# 2015-09-01: This doesn't work
##		if self.box._note_values:
##			if self.config_page.get('page_type') == 'Ticket':
##				self.topLevelWidget().current_page().reload()
##			else:
##				self.signal_note_closed.emit([self.box._note_values['id']], 'PANEL_close_note')
##		else:
##			# probably last note closed
##			self.signal_note_closed.emit([], 'PANEL_close_note')
	close_note = closeNote


	def openNote(self): # 2.5/3.0 sync 2015-09-03
		LOG('')
		note = Note.find_one(Note.id==self.box._note_values['id'])
		note.closed = False
		note.commit()
		self.reloadNotes(note.id, 'NoteWidget.openNote')
		self.signal_note_opened.emit([self.box._note_values['id']],
			                         'NoteWidget.openNote')


	def reloadNotes(self, current_note_id=None, caller=''): # 2.5/3.0 sync 2015-09-03
		"""Called by

		NoteWidget.reload()
		NoteWidget.closeNote()
		NoteWidget.openNote()
		NoteWidget.toggleShowClosedNotes()
		noteEditArea.signal_request_reload signal
		"""
		# This reloads entire NoteGrid, which might be overkill - close_note(),
		# for example already does a db request for the note that is being saved.
		# but reloading everything helps us know for sure that everything is
		# correct, so leave it for now.
		if caller not in ('NoteWidget.closeNote','NoteWidget.',
			              'NoteWidget.toggleShowClosedNotes'):
			caller # debug

		LOG('')
		# This is called after saving
		if self.config_page['page_type']=='Note':
			# When in NoteWidget on Note page, reload hidden Note SidePanel grid and
			# select same same row; so that saved note is loaded in form.
			# Original comment here said reload 'after saving Reply' - no idea what
			# that means
			import qshot.sql.model as m
			current_note = Note.find_one(Note.id==current_note_id,
				                         joinedload=['replies'])
			self.GRID.load([current_note.extract()])
			# removed 2.3.9 2015-09-01:
			## self.GRID.select_rows_by_id([current_note_id])
			return

		# just fetch all notes again
		# tightly coupled hackshit
		if current_note_id == -1:
			print 'no_value break 989797' # breakpoint 2015-09-01
		if current_note_id in (-1, qshot.NO_VALUE):
			current_selection = self.GRID.view2().getSelected() # breakpoint 2015-09-01
			if current_selection:
				current_note_id = current_selection[0].sourcedata['id']
			else:
				current_note_id = None

		if self.config_page.get('page_type') == 'Ticket':
			return

		if BETA3:
			notes = api_note.find_notes_by_linked_entity(self.linked_entity['entity_type'],
			                                             self.linked_entity,
			                                             caller='PANEL_reload_all',
			                                             replies=True)
		else:
			notes = api_note.find_notes_by_linked_entity(self.linked_entity['entity_type'],
			                                             self.linked_entity)
			notes = [n.extract() for n in notes]


		self.GRID.load_notes(notes, select_row=False)#, filter_hack=True)

		# 2014-10-03 - bugfix: reload form after attaching or replying
		if self.GRID.ENTITY_LIST2:
			notes = [n for n in self.GRID.ENTITY_LIST2 if n['id']==current_note_id]
			if notes:
				self.box.load_note_in_form(notes[0])


	def clearNotes(self, caller=''):
		LOG(caller)
		self.GRID.ENTITY_LIST2 = None
		self.GRID.view2().clear()
		self.headerWidget.titleLabel.setText(' ')
		self.box.set_create_note_mode(False)
		self.box.hide()
		self.box.clear()

	def __build(): pass

	def build(self): # gui
		self.__debug('')
		self.headerWidget = NotePanelHeader(self)
		self.GRID = self._build_grid()

		if self.config_page['page_type'] != 'Note':
			splitterTopFrame = _widgetOrQGroup(self, 'splitterTopFrame', (0,0,0,0))
			splitterTopLayout = QtGui.QVBoxLayout()
			splitterTopFrame.setLayout(splitterTopLayout)
			splitterTopLayout.addWidget(self.headerWidget)
			splitterTopLayout.addWidget(self.GRID.CONTROLLER.gridView)
			#splitterTopFrame.setStyleSheet('background-color:orange')

		cb = self.show_closed_notes_checkBox = \
		    ClosedNotesCheckBox('Show Closed Notes')
		cb._alwaysHide = self.config_page['page_type'] == 'Note'
		cb.clicked[bool].connect(self.toggleShowClosedNotes)
		cb.setFocusPolicy(Qt.NoFocus)
		self.widgets['show_closed_notes_checkBox'] = cb
		cb.hide()

		if self.REDESIGN:
			checkBoxLayout = QtGui.QHBoxLayout()
			checkBoxLayout.setContentsMargins(0,5,0,0)
			checkBoxLayout.addWidget(cb)
##			copyButt = qtw.PushButton('Copy/Paste', fixedSize=(40,20))
##			closeButt = qtw.PushButton('Close', fixedSize=(40,20))
##			checkBoxLayout.addWidget(self.show_closed_notes_checkBox)
##			checkBoxLayout.addWidget(copyButt)
##			checkBoxLayout.addWidget(closeButt)
##			#checkBoxLayout.addWidget(QtGui.QCheckBox('piss'))
			splitterTopLayout.addLayout(checkBoxLayout)

			self.newNoteBox = NewNoteBox(self, None, None)
			self.editAreaLayout.addWidget(self.newNoteBox)
		else:
			w = self.retainSpacingWidget = _widgetOrQGroup(self, 'retainSpacing')
			l = self.retainSpacingLayout = QtGui.QHBoxLayout()
			w.setContentsMargins(0,0,0,0)
			l.setContentsMargins(0,0,0,0)
			w.setMinimumHeight(20)
			self.retainSpacingWidget.setLayout(self.retainSpacingLayout)
			#self.retainSpacingWidget.setStyleSheet('background-color:green')

			self.retainSpacingLayout.addWidget(self.show_closed_notes_checkBox)
			self.retainSpacingBooger = QtGui.QLabel('')
			self.editAreaLayout.addWidget(self.retainSpacingWidget)

		self.edit_area = self.box = self._build_editbox()
		self.widgets['edit_area'] = self.edit_area
		self.edit_area.hide()

		self._build_open_close_buttons()

##		if self.config_page['page_type'] != 'Note' and REDESIGN:
##			checkBoxLayout.addWidget(self.openCloseButtons.button_close_note)
##			checkBoxLayout.addWidget(self.openCloseButtons.button_reopen_note)
		self.editAreaLayout.addWidget(self.edit_area)

		self.spacerWidgetXXXs = _SpacerWidget(self, '_SpacerWidget')
		self.editAreaLayout.addWidget(self.spacerWidgetXXXs)

		if self.config_page['page_type'] == 'Note':
			self.noteWidgetLayout.addWidget(self.headerWidget)
			self.noteWidgetLayout.addWidget(self.note_edit_0_frame)
		else:
			self.splitter = _Splitter(self)
			self.splitter.GRID = self.GRID.CONTROLLER.gridView
			self.splitter.setOrientation(QtCore.Qt.Vertical)
			self.noteWidgetLayout.addWidget(self.splitter)

			self.splitter.addWidget(splitterTopFrame)
			self.splitter.addWidget(self.note_edit_0_frame)
			self.splitter.setStretchFactor(1,100)

		self._add_bottom_shit()

		if self.REDESIGN:
			self.newNoteBox.oldTitleEdit = self.edit_area.gui.f_subject
			self.newNoteBox.oldContentWidget = self.edit_area.gui.f_content
			self.widgets['button_add_note'].shown.connect(
			    lambda: self.newNoteBox.setCreateMode(True))
			self.widgets['button_add_note'].hidden.connect(
			    lambda: self.newNoteBox.setCreateMode(False))


	def _build_header(self): # gui
		self.__debug('')
		self.headerWidget = NotePanelHeader(self)
		self.editAreaLayout.addWidget(self.headerWidget)


	def _build_grid(self): # gui
		self.__debug('')
		args = dict(DADDY          = self,
		            MEGA           = self.APP,
				    parent_widget  = self,
				    page_type      = 'Note',
				    projectname    = 'bolla',
				    name           = 'TaskNotes',
				    gridConfig     = {
				        'showGridLines': False,
				        'fiskeFett': 3242342,
				        'junior': True}
				    )
		if BETA3:
			args['app_id_REFACTOR_2015'] = qshot.__id__
		else:
			args['app_id'] = qshot.__id__

		self.GRID = NoteGrid(**args)
		self.GRID.HACK_SHOW_CLOSED_NOTES = False
		self.GRID.HACK_ON_LOAD_CALLBACK = self._grid_on_load_callback_hack

		self.GRID.add_view()
		#if REDESIGN:
			self.GRID.view().header().hide()
			self.GRID.view().setStyleSheet('border: 1px solid rgb({0},{0},{0});'.format(50))
			#self.GRID.view().setFrameShape(QtGui.QFrame.Panel)
			#self.GRID.view().parent().setFrameShape(QtGui.QFrame.Panel)
		#self.GRID.CONTROLLER.gridView.setFixedHeight(250)
		self.GRID.CONTROLLER.gridView.setSelectionMode(
			QtGui.QAbstractItemView.SingleSelection)

		if CONFIG.EMIT_DATA:
			self.GRID.CONTROLLER.signal_selectionChanged_DATA.connect(
			    self._after_parent_grid_selection_changed_DATA)
		self.widgets['grid'] = self.GRID
		return self.GRID


	def _build_open_close_buttons(self): # gui
		self.openCloseButtons = OpenCloseButtons(self)
		self.openCloseButtons.build()
		self.widgets.update({
		    'button_add_note': self.openCloseButtons.button_add_note,
		    'button_close_note': self.openCloseButtons.button_close_note,
		    'button_reopen_note': self.openCloseButtons.button_reopen_note})

		if CONFIG.NOTE_HORIZONTAL:
			self.edit_area.gui.mainWidget1.layout().addWidget(self.openCloseButtons)
		else:
			self.editAreaLayout.addWidget(self.openCloseButtons)

	def _build_editbox(self): # gui
		self.__debug('')
		noteEditArea = note_edit.NoteEditArea(self, self.config_page,
		                                      self, self.widgets)
##		box.DADDY = self
##		QtGui.QScrollArea(self)
##		kukfitte(box, self)
		self.editAreaLayout.addWidget(noteEditArea)
		noteEditArea.signal_request_reload.connect(lambda *x: self.reloadNotes(*x))
		return noteEditArea

##		box.signal_note_saved.connect(lambda: self.emit_signal(self.signal_note_saved))
##		box.signal_note_closed.connect(lambda: self.emit_signal(self.signal_note_closed))
##		box.signal_note_opened.connect(lambda: self.emit_signal(self.signal_note_opened))
##		box.signal_reply_saved.connect(lambda: self.emit_signal(self._on_reply_saved))
##		return box
##
##	def emit_signal(self, signal, *args):
##		signal.emit(*args)

##	def _on_editArea_request_parentgrid_reload(self, note_id):
##		self.__signal('')
##		self.reload()
##		self.signal_request_parentgrid_reload.emit()


	def _add_bottom_shit(self): # gui
		self.__debug('')
		if self.REDESIGN:
			self.editAreaLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
			                                              QtGui.QSizePolicy.Expanding))
			self.bottomWidget = BottomWidget(self)
			self.editAreaLayout.addWidget(self.bottomWidget)
			self.edit_area.gui.f_task_id = self.bottomWidget.f_task_id
			self.edit_area.gui.f_note_id = self.bottomWidget.f_note_id

			self.bottomWidget.insertButton(self.widgets['button_tools'])
			self.bottomWidget.insertButton(self.widgets['button_screenGrab'])
			#self.bottomWidget.insertButton(self.widgets['button_save'])
			#self.bottomWidget.insertButton(self.widgets['button_cancel'])
			#self.bottomWidget.insertButton(self.widgets['button_revert'])
			self.bottomWidget.insertButton(self.widgets['button_reopen_note'])

			return
		horizontalLayout = QtGui.QHBoxLayout()
		self.editAreaLayout.addLayout(horizontalLayout)
		horizontalLayout.addItem(spacerItem)

		label_2 = QtGui.QLabel(self)
		label_2.setEnabled(False)
		horizontalLayout.addWidget(label_2)

		self.edit_area.gui.f_task_id = QtGui.QLabel(self)
		self.edit_area.gui.f_task_id.setEnabled(False)
		horizontalLayout.addWidget(self.edit_area.gui.f_task_id)

		label = QtGui.QLabel(self)
		label.setEnabled(False)
		horizontalLayout.addWidget(label)

		self.edit_area.gui.f_note_id = QtGui.QLabel(self)
		self.edit_area.gui.f_note_id.setEnabled(False)
		horizontalLayout.addWidget(self.edit_area.gui.f_note_id)

		label_2.setText("Task id:")
		self.edit_area.gui.f_task_id.setText("?")
		label.setText("   Note id")
		self.edit_area.gui.f_note_id.setText("?")



	def __slots(): pass

	def resizeEvent(self, event):
		self.__debug('')
		super(NoteWidget, self).resizeEvent(event)
		if self.edit_area:
			self.edit_area.gui.f_content.fitHeight()


	def _on_hotkey_pressed(self, hotkey):
		"""Renamed from PANEL_on_hotkey_pressed"""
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

##		hotkeys = [('Ctrl+S',     lambda: hotkey_pressed('s'), ''),
##	               ('Ctrl+N',     lambda: hotkey_pressed('n'), ''),
##	               ('Ctrl+R',     lambda: hotkey_pressed('n'), ''),
##	               ('Space',     lambda: hotkey_pressed('n'), '')]
##
##		# hotkey actions
##		for hotkey, callback, x in hotkeys:
##			action = QtGui.QAction(self)
##			action.setShortcut(hotkey)
##			action.triggered.connect(callback)
##			self.addAction(action)


	def _after_parent_grid_selection_changed_DATA(self, view, rows):
		self.__debug('')
		self._after_parent_grid_selection_changed(view, rows)


	def _after_parent_grid_selection_changed_VIEW(self, view, rows):
		self.__debug('')
		self._after_parent_grid_selection_changed(view, rows)


	def _after_parent_grid_selection_changed(self, view, rows):
		"""Renamed from PANEL__after_parent_grid_selection_changed"""
		saved_changes = self.box.check_for_unsaved_changes()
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


	def _grid_on_load_callback_hack(self, closed_notes_count):
		self.show_closed_notes_checkBox.setText(
	        'Show %i closed note%s' % (closed_notes_count, ['','s'][closed_notes_count>1]))

		# Make sure the Show closed notes checkBox is visible.
		# It was being hidden by showhide_all() when all notes are closed
		self.show_closed_notes_checkBox.setVisible(True)

	def __state(): pass

	def _set_close_reopen_button_visibility(self, creating=False, editing=False):
		if not self.box._note_values:
			self.openCloseButtons.button_close_note.setVisible(False)
			self.openCloseButtons.button_reopen_note.setVisible(False)
		else:
			closed = self.box._note_values['closed'] or False
			self.openCloseButtons.button_close_note.setVisible(not closed)
			self.openCloseButtons.button_reopen_note.setVisible(closed)


	def toggleShowClosedNotes(self, on_off):
		LOG('')
		self.GRID.HACK_SHOW_CLOSED_NOTES = on_off
		self.reloadNotes(caller='PANEL_show_hide_closed_notes')


	def _set_show_closed_notes_visibility(self, on_off):
		if self.config_page['page_type']=='Note':
			on_off = False
		self.show_closed_notes_checkBox.setVisible(on_off)


	def _on_reply_saved(self, note_id, reply_id, caller=''):
		self.reloadNotes(note_id, caller='signal_reply_saved')
##		self._after_parent_grid_selection_changed()

	if CONFIG.SET_FOCUS_NOTE_GRID:
		def set_focus_to_grid(self):
			print 'focus', self.GRID.CONTROLLER.VIEW
			self.GRID.CONTROLLER.VIEW.setFocus()


	def showhide_all(self, writing_note=False, writing_reply=False):
		LOG('')
##		self.headerWidget.titleLabel.hide()
##		if show and self.isHidden():
##			self.show()
##			self.state = 'shown'
##		elif not show:
##			self.hide()
##			self.state = 'hidden'
##			self.headerWidget.titleLabel.setText('')
##		return
		self._set_show_closed_notes_visibility(False)
		self.box.hide()
		self.box.gui.step_button.setStyleSheet('')
		if not self.linked_entity:
			LOG('no entity selected in main grid; hide everything')
			self.state = 'hidden'
			self.hide()
			self.headerWidget.titleLabel.setText('')
##			self.box.clear()
##			self.box.hide()
##			self.state = 'nada'
			self._set_show_closed_notes_visibility(False)
			if self.REDESIGN:
				self.newNoteBox.setCreateMode(True)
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
##			self.box.clear()
##			self.box.hide()
##			self.box.clear()
##			QtGui.QApplication.pro2cessEvents()
##			self.state = 'no_notes'
			return
		else:
			self.edit_area.gui.frame_edit_note.show()
			self._set_show_closed_notes_visibility(True)

			self.box.show()


class NotePanelHeader(_widgetOrQGroup):
	def __init__(self, parent):
		super(NotePanelHeader, self).__init__(parent)
		self = self
		self.setTitle('headerWidget')
		#self.setStyleSheet('background-color:pink')
		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		#layout.setContentsMargins(0,0,0,0)

		self.titleLabel = note_widgets.EllideLabel(self)
		self.titleLabel.setText('')
		self.titleLabel.setFixedHeight(30)
		self.titleLabel.setAlignment(Qt.AlignCenter)

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		self.titleLabel.setFont(font)

		self.tearoffButton = QtGui.QPushButton('')
		self.tearoffButton.setFixedSize(QtCore.QSize(20,20))
		self.tearoffButton.setFlat(True)
		self.tearoffButton.setIcon(qicons2.gui.open_in_new_window.QIcon)
		self.tearoffButton.hide() # not working

		layout.addWidget(self.titleLabel)
		layout.addWidget(self.tearoffButton)


class NoteGrid(grid.Grid):
	__debug = register_logger(_LOGNAME+'.NoteGrid').debug

	def __init__(self, *args, **kwargs):
		super(NoteGrid, self).__init__(*args, **kwargs)
		kwargs['gridConfig']['focusShit'] = False # 3.0

	def load_notes(self, notes, select_row=True):
		"""Renamed from grid_load"""
		self.__debug('')
##		if filter_hack:
##			self.HACK__UNFILTERED_NOTES = notes

		closed_notes_count = 0
##		self.CONTROLLER.DATA.___HACK_SHOW_CLOSED_NOTES = self.HACK_SHOW_CLOSED_NOTES

		filtered_notes = []
		for i, note in enumerate(notes):
			# very very hacky!
			if note['closed']:
				closed_notes_count += 1
				if not self.HACK_SHOW_CLOSED_NOTES:
					continue
			filtered_notes.append(note)
##			if isinstance(notes[i]['created_at'], dt.datetime):
##				notes[i]['created_at'] = notes[i]['created_at'].strftime('%b %d')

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
				#              if not rows[0].internalPointer().getCell('closed').get('value')]
				#if activeRows:
				# this will emit the signal that will then clear the grid
				# when grouping is on. Obscure shit
				isGrouping = view.CONTROLLER.gridConfig['grouping_NEW_CONFIG'] is not None
				view.selectRows([rows[-1]],
					        blockSignals=isGrouping)
##			self._emit_layoutChanged


	def load(self, notes, select_row=True):
		raise Exception('DEPRECATEd: NoteGrid.load')


class NewNoteBox(QtGui.QFrame):
	def __init__(self, parent, oldTitleEdit, oldContentWidget):
		super(NewNoteBox, self).__init__(parent)
		self.notePanel = parent
		#self.setStyleSheet('background-color:rgb(77,77,77)')
		self.oldTitleEdit = oldTitleEdit
		self.oldContentWidget = oldContentWidget

		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		self.newNote_titleEdit = NewNoteLineEdit(self)
		self.newNote_titleEdit.startedEditing.connect(self.startedEditing)
		self.newNote_contentEdit = QtGui.QTextEdit(self)
		self.newNote_contentEdit.setMaximumHeight(88)
##		self.newNote_contentEdit.hide()

		lay.addWidget(self.newNote_titleEdit)
		lay.addWidget(self.newNote_contentEdit)

		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
##		self.setMinimumHeight(20)
##		self.setMaximumHeight(20)
		self.setSizePolicy(QtGui.QSizePolicy.Expanding,
		                   QtGui.QSizePolicy.Minimum)
		self.setEditingDisabled('__init__')

	def setCreateMode(self, onOff):
		return
		if onOff:
			self.newNote_titleEdit.setText('')
			self.newNote_titleEdit.setPlaceholderText('Write Note...')
			self.newNote_titleEdit.setEnabled(True)
		else:
			self.newNote_titleEdit.setText('')
			self.newNote_titleEdit.setPlaceholderText('Fuck You')
			self.newNote_titleEdit.setEnabled(False)

	def reset(self, enableTotle):
		title = self.newNote_titleEdit
		title.setText('')
		title._currentValue = ''
		title.setEnabled(enableTotle)
		title.setPlaceholderText(['','Write Note...'][enableTotle])

		self.newNote_contentEdit.hide()
		self.setMinimumHeight(20)
		self.setMaximumHeight(20)

	def setEditingEnabled(self, caller):
		self.reset(True)
		title = self.newNote_titleEdit
		title.setEnabled(True)
		title.setPlaceholderText('Write Note...')

	def setEditingDisabled(self, caller):
		self.reset(False)
		self.newNote_titleEdit._startedEditing = False

	def startedEditing(self):
		self.notePanel.add_note()
		self.newNote_contentEdit.show()
		self.setMinimumHeight(100)
		self.setMaximumHeight(100)

	def cancelEdit(self):
		self.reset(True)


class NewNoteLineEdit(QtGui.QLineEdit):
	startedEditing = QtCore.Signal()
	def __init__(self, parent):
		super(NewNoteLineEdit, self).__init__(parent)
		self.setPlaceholderText('Write Note...')
		self._startedEditing = False
		self._currentValue = ''
		self.textEdited.connect(self.onTextEdited)
		##self.textChanged.connect(self.onTextChanged)


	def _onStartedEditing(self, text):
		if not self._startedEditing:
			self._startedEditing = True
			self.startedEditing.emit()

	def onTextEdited(self, text):
		print 'onTextEdited', text
		self._onStartedEditing(text)
		self.parent().oldTitleEdit.setPlainText(text)
		self.setFocus()

	##def onTextChanged(self, text):
	##	print 'onTextChanged', text

class BottomWidget(QtGui.QWidget):
	def __init__(self, parent):
		super(BottomWidget, self).__init__(parent)
		self._noteWidget = parent

		from qshot.qt.widgets import separator

		vLayout = QtGui.QVBoxLayout(self)
		hLayout1 = QtGui.QHBoxLayout()
		hLayout2 = QtGui.QHBoxLayout()

		vLayout.addWidget(separator.Separator(self))
		hLayout1.addItem(QtGui.QSpacerItem(137, 1, QtGui.QSizePolicy.Expanding,
	                                       QtGui.QSizePolicy.Minimum))
		hLayout2.addItem(QtGui.QSpacerItem(137, 1, QtGui.QSizePolicy.Expanding,
	                                       QtGui.QSizePolicy.Minimum))
		vLayout.addLayout(hLayout1)
		vLayout.addLayout(hLayout2)
		self.mainLayout = hLayout1

		#hLayout1.addWidget(QtGui.QPushButton('cock'))
		#hLayout1.addWidget(QtGui.QPushButton('faen'))
		self.labels = []
		for x in ("Task id:", "   Note id"):
			self.labels.append(QtGui.QLabel(self))
			self.labels[-1].setText(x)
			self.labels.append(QtGui.QLabel(self))
			self.labels[-1].setText(x)
		for lab in self.labels:
			lab.setEnabled(False)
			hLayout2.addWidget(lab)
		self.f_task_id = self.labels[1]
		self.f_note_id = self.labels[3]

	def insertButton(self, button):
		self.mainLayout.addWidget(button)



class _TrackVisibilityButton(QtGui.QPushButton):
	shown = QtCore.Signal()
	hidden = QtCore.Signal()

	def show(self):
		self.shown.emit()
		super(_TrackVisibilityButton, self).show()
	def hide(self):
		self.hidden.emit()
		super(_TrackVisibilityButton, self).hide()
	def setVisible(self, state):
		if state:
			self.shown.emit()
		else:
			self.hidden.emit()
		super(_TrackVisibilityButton, self).setVisible(state)

class OpenCloseButtons(_widgetOrQGroup):


	def __init__(self, parent):
		super(OpenCloseButtons, self).__init__(parent)
		self.setTitle('OpenCloseButtons')

	def resizeEvent(self, event):
		super(OpenCloseButtons, self).resizeEvent(event)
		#print self.width()
		if self.width() < 260:
			self.button_reopen_note.setText('Open')
			self.button_close_note.setText('Close')
			self.button_add_note.setText('Add')
			for b in (self.button_reopen_note, self.button_close_note, self.button_add_note):
				b.setMinimumWidth(60)
				b.setMaximumWidth(60)
		else:
			self.button_reopen_note.setText('Open Note')
			self.button_close_note.setText('Close Note')
			self.button_add_note.setText('Add Note')
			for b in (self.button_reopen_note, self.button_close_note, self.button_add_note):
				b.setMinimumWidth(90)
				b.setMaximumWidth(90)


	def build(self):
		DADDY = self.parent()
		#widget = self = OpenCloseButtons(self)
		widget = self
		if _DEBUG_COLORS:
			widget.setStyleSheet('background-color:orange')
		widget.setFixedHeight(44)
		title_layout = QtGui.QHBoxLayout(widget)

		#widget.setContentsMargins(0,0,0,0)
		#title_layout.setContentsMargins(0,0,0,0)
		spacer = QtGui.QSpacerItem(1, 1,
	                               QtGui.QSizePolicy.Expanding,
	                               QtGui.QSizePolicy.Fixed)
		title_layout.addItem(spacer)

		##placeHolderButton = QtGui.QPushButton('xx')
		##placeHolderButton.setFixedWidth(1) # old:22
		##placeHolderButton.setFixedHeight(26)
		##placeHolderButton.setFlat(False)
		##placeHolderButton.setFocusPolicy(Qt.NoFocus)
		##title_layout.addWidget(placeHolderButton)
		##placeHolderButton.setStyleSheet("""
		##	QPushButton {
		##	    border-radius: 6px;
		##	}""")
		for label, name, callback in [
	        ('Open Note', 'reopen_note', DADDY.openNote),
	        ('Close Note', 'close_note', DADDY.closeNote),
	        ('Add Note', 'add_note', DADDY.add_note)]:
			button = _TrackVisibilityButton(label)
			button.setFixedHeight(26)
			#button.setMinimumWidth(1)
			#button.setMaximumWidth(1)
			button.setFocusPolicy(Qt.NoFocus)
			button.setStyleSheet(qgui.styleSheet('boringButton', radius=5))
			##                     """
			##    QPushButton {
			##	    border: 1px solid rgb(54,54,54);
			##        border-radius: 6px;
			##        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
			##                                          stop: 0 rgb(100,100,100), stop: 1 rgb(70,70,70));
			##        /*min-width: 80px;*/
			##    }
			##
			##    QPushButton:pressed {
			##        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
			##                                          stop: 0 rgb(120,120,120), stop: 1 rgb(90,90,90));
			##    }
			##    QPushButton:default {
			##        border-color: navy; /* make the default button prominent */
			##}""")
			if callback:
				button.clicked[bool].connect(callback)
			button.hide()
			title_layout.addWidget(button)
			setattr(self, 'button_'+name, button)
			setattr(widget, 'button_'+name, button)
			CONFIG._set_tooltip(button, '76451 NoteWidget._build_open_close_buttons')

		title_layout.insertWidget(1, DADDY.edit_area.gui.button_tools)
		DADDY.button_tools = DADDY.edit_area.gui.button_tools


class ClosedNotesCheckBox(QtGui.QCheckBox):
	def show(self):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).show()
	def setVisible(self, state):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).setVisible(state)




class _Splitter(QtGui.QSplitter):
	def createHandle(self):
		class SplitterHandle(QtGui.QSplitterHandle):
			def __init__(self, orientation,  parent):
				super(SplitterHandle, self).__init__(orientation, parent)
				palette = self.palette()
				palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
				self.setPalette(palette)
		return SplitterHandle(self.orientation(), self)


class _SpacerWidget(notepanel_scratch._widgetOrQGroup_GROUP):
	def __init__(self, parent, name):
		super(_SpacerWidget, self).__init__(parent, name)
		self.setMinimumHeight(150)
		layout = QtGui.QVBoxLayout()
		self.setLayout(layout)
		if _DEBUG_COLORS:
			self.setStyleSheet('background-color:red')
		spacerItem = QtGui.QSpacerItem(1, 1,
	                                   QtGui.QSizePolicy.Expanding,
	                                   QtGui.QSizePolicy.Expanding)
		layout.addItem(spacerItem)


if __name__=='__main__':
	import datetime
	config_page = {'app_id': ('qScripts', 'qShot_2.3'),
		           'gridConfig': {'enableDragXXX': True,
		                          'initialView': '',
		                          'thumbnailRatio': 1.7777777699999999},
	               'name': 'Shot',
	               'page_type': 'Shot',
	               'projectname': 'knutsen',
##	               'viewLayout_box': 1,
##	               'viewLayout_card': 1
	               }
	PROJECT = {
		'entity_type': 'Project',
		'code': 'big_buck_bunny',
		'name': 'Big Buck Bunny',
	    'status':'active',
		'id': 98}
	SHOT = {
		'code':'08_a-team_003',
		'entity_type': 'Shot',
		'id': 1759,
		'project': PROJECT}
	NOTES = [{
		'attachment': None,
		'author': u'Ove',
		'closed': False,
		'code': u'Make it snappier and add some sauce',
		'content': u'Saepe eveniet ut et voluptates repudiandae sint et molestiae',
		'created_at': datetime.datetime(2013, 4, 19, 17, 4, 42),
		'entity_type': 'Note',
		'projectname': 'Bobby Boob',
		'id': 1,
		'link_code': u'08_a-team_003',
		'linked_entity_type': u'Shot',
		'project': PROJECT,
		'shots': [SHOT],
		'status': None,
		'step': u'anim',
		'subject': u'Flicker in render',
		'type': u'sticky',
		'replies': [{
		    'author': u'Jo',
		    'code': u'2014-01-04 16:59:48.008000',
		    'content': u'reply 1',
		    'created_at': datetime.datetime(2014, 1, 4, 16, 59, 48),
		    'entity_type': 'Reply',
		    'id': 1,
		    'note_id': 1,
		    'status': None}],
		},{
		    'attachment': None,
		    'author': u'Jo',
		    'closed': False,
		    'code': u'whatever',
		    'content': u'hei sveis :)\nveldig fint shot. har sett på preview filen som lå i mappen. hvis dette er siste versjon -> har du mulighet til å fikse følgende?\n# 0000\ndeformeringen av munnen er litt voldsom\n\n#0008\nunderleppen ser litt voldsom ut\n\n#0067\nmouthshapen er veldig stor\n\ndet er bare å komme og snakke med meg hvis noe er uklart.',
		    'created_at': datetime.datetime(2013, 10, 4, 13, 40, 11),
		    'entity_type': 'Note',
	        'projectname': 'Bobby Boob',
		    'id': 2,
		    'link_code': u'08_a-team_003',
		    'linked_entity_type': u'Shot',
		    'project': PROJECT,
		    'shots': [SHOT],
		    'status': u'unread',
		    'step': u'anim',
		    'subject': u'Lipsync',
		    'type': u'todo',
		    'replies': []
		}]
	SHOT['notes'] = NOTES
	SHOT['notes'] = NOTES

	from qshot.qt.launch import launch
	from qshot.qt.darkscheme import applyScheme

	app = QtGui.QApplication([])
	note_widget = NoteWidget(parent=None, config_page=config_page, DEMO=False)
	note_widget.resize(400, 800)
	note_widget.setWindowTitle('Notes')
	applyScheme(note_widget)
	note_widget.show()
	app.exec_()
