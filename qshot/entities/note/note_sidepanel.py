#!/usr/bin/python
# -*- coding: utf-8-*-
import time, sys, warnings
from datetime import datetime

from qshot.qt import QtCore, QtGui, Qt
import qshot
from qshot import sdict
from qshot.sql.model import Note
import qshot.api.note as api_note
import qshot.config as CONFIG
import qshot.configg.gui as qgui
import qshot.entities.note.note_edit as note_edit
import qshot.entities.note.note_widgets as note_widgets
import qshot.gui.pages.entity_grid as grid
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.entities.note as _note
import qshot.entities.note.note_sidepanel__refactor as fuckfactor

BUTTONS_BOTTOM = ['button_screenGrab', 'button_toolsMenu']

QGROUPS = False
if QGROUPS:
	_widgetOrQGroup = note_widgets._widgetOrQGroup_GROUP
else:
	_widgetOrQGroup = note_widgets._widgetOrQGroup_WIDGET

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOG = register_logger(get_logname(__file__)).debug

def qvBoxLayout(parent, objectName):
	lay = QtGui.QVBoxLayout(parent)
	lay.setObjectName(objectName)
	return lay

class NoteEngineSomething(object):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-NoteEngineSomething'

	def __init__(self, app):
		self.app = app

##	def _find_qshot2(link_type, linked_entity, caller):
##		return api_note.find_notes_by_linked_entity(link_type, linked_entity,
##		                                            caller, extract=True)
##
##	def _find_qshot3(link_type, linked_entity, caller, replies):
##		return api_note.find_notes_by(link_type, linked_entity,
##				                      caller = caller,
##				                      replies = replies)

	def find_one(self, note_id, joinedload=None):
		return Note.find_one(Note.id==note_id, joinedload=joinedload)

	def find_notes_by_linked_entity(self, link_type, linked_entity,
	                                caller='', replies=None):
		if replies is True:
			warnings.warn('find_notes_by_linked_entity not implememnted argument: replies')
		link_type = linked_entity['entity_type']
		if linked_entity['entity_type'] == 'Note':
			# hacky. Suppose we're on the note page
			notes = [linked_entity]
		else:
			#self._log.debug2('')
			#if link_type=='Task':
			# fottland request 2014-09-18
			# show ALL notes when selecting a task
			find_by_ent = api_note.find_notes_by_linked_entity
			if qshot.QSHOT_3:
				notes = find_by_ent(link_type, linked_entity, caller=caller)
			else:
				notes = find_by_ent(link_type, linked_entity, caller=caller, extract=True)

##		elif linked_entity['entity_type'] == 'Note':
##			# hacky. Suppose we're on the note page
##			notes = [linked_entity]
##
##		else:
##			if qshot.QSHOT_3:
##				notes = self._find_qshot3(link_type, linked_entity,
##				                          caller = 'NoteWidget.load_notes',
##				                          replies = replies)
##			else:
##				notes = self._find_qshot2(link_type, linked_entity,
##				                          'NoteWidget.load_notes')

		if not qshot.QSHOT_3 and notes and not isinstance(notes[0], dict):
			raise TypeError('notes should be dict')
		return notes

	def open_note(self, note):
		note_id = note['id'] # rollbar
		note = Note.find_one(Note.id==note_id)
		note.closed = False
		note.commit()
		return note.extract()

	def close_note(self, note):
		note_id = note['id'] # rollbar
		note = Note.find_one(Note.id==note_id)
		note.closed = True
		note.commit()
		return note.extract()



class NoteWidget(note_widgets._NoteWidget):
	signal_note_saved = QtCore.pyqtSignal(list, str)
	signal_note_closed = QtCore.pyqtSignal(list, str)
	signal_note_opened = QtCore.pyqtSignal(list, str)

	_log = register_logger(_LOGNAME+'.NoteWidget')
	_log.debug2 = _log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, parent, config_page, MEGA, DEMO=False):
		self._log.info('')
		super(NoteWidget, self).__init__(parent)
		self.setObjectName('NoteWidget')
		assert MEGA not in (None, False, True)
		self.APP = MEGA

		self.DICT = self.__dict__
		self.widgets = sdict()
		self.state = ''
		self.linked_entity = None
		self.DEMO = DEMO
		self.config_page = config_page

		self.mainLayout = qvBoxLayout(self, 'mainLayout')
		if qgui.note_space:
			self.mainLayout.setContentsMargins(0,0,0,0)
		self.setLayout(self.mainLayout)
		self.build()

	def __LOAD(): pass

	def load(self, link_type, linked_entity):
		"""Renamed from PANEL_load_notes

		ONLY called by entity_page.LoadManager.loadNotes()
		"""
		self._log.info('LOAD %s/%s' % (link_type, linked_entity))

		# Check visibility state of panel. If it's been hidden because
		# nothing was selected in main grid, we want to show it again and
		# load notes.
		# On the other hand, it may be hidden because user has minimized panel
		# or selected another tab, in which case we won't do anything.
		if 'rv/bin' not in sys.executable.replace('\\','/').lower()\
		   and (not self.isVisible() and self.state!='hidden'\
				or self.width()==0):
			LOG('note sidepanel hidden; cancel load')
			return
		# show warning if unsaved changes, and save bfore this kethod continues.
		self.box.check_for_unsaved_changes()

		# Now start the actual loading
		self._setHeaderTitle(link_type, linked_entity) # maybe after setting entity?

		#self.setEntity(linked_entity)
		self.linked_entity = linked_entity
		self.box.linked_entity = linked_entity

		# Populate the StepCombo
		self.edit_area.fillStepCombo(linked_entity)
		self.edit_area.gui.xx_label_enity.setText(linked_entity['entity_type'])
		self.edit_area.gui.f_entity_id.setText('%05d'%linked_entity['id'])

		if not self.linked_entity:
			self.box.set_create_note_mode('no_entity', 'NoteWidget.load 1')
			return

		notes = self.APP.notes.find_notes_by_linked_entity(link_type, linked_entity)

		if notes:
			self.GRID.load_notes(notes)
		else:
			self.box.clearNoteEdit(self.box)
			self.GRID.load_notes([])
			self.box.set_create_note_mode('no_notes', 'NoteWidget.load 2')
			#self.showhide_all('load>clear')
		self.box.gui.f_task_id.setText(str(linked_entity['id']))

##	def setEntity(self, linked_entity):
##		self._log.info('setEntity %s' % linked_entity)
##		self.linked_entity = linked_entity
##		self.box.linked_entity = linked_entity
##		self.edit_area.fillStepCombo(linked_entity)
##		self.edit_area.gui.xx_label_enity.setText(linked_entity['entity_type'])
##		self.edit_area.gui.f_entity_id.setText('%05d'%linked_entity['id'])

	def _setHeaderTitle(self, link_type, linked_entity):
		self._log.debug2('')
		label = self.headerWidget.titleLabel
		if link_type == 'Task':
			# fottland request 2014-09-18
			name = '_'.join(linked_entity['code'].split('_')[:-1])
			label.setText("Notes on %s \n'%s'" \
			              % (linked_entity['linked_entity']['entity_type'], name))
		elif link_type == 'Note':
			label.setText("Notes on %s \n'%s'" % (linked_entity['linked_entity_type'],
			                                      linked_entity['link_code']))
		elif not linked_entity:
			label.setText('fuck you, bitch')
		elif linked_entity['entity_type'] == 'Cut':
			label.setText("Notes on shot \n'%s'" % (linked_entity['shotname']))
		else:
			label.setText("Notes on %s \n'%s'" % (linked_entity['entity_type'],
			                                      linked_entity['code']))


	def __actions(self): pass

	def add_note(self):
		"""Set gui mode to CreateNew (hide some and show other widgets)"""
		self._log.debug('')
		if not self.isVisible() or self.width() < 40 and not self.linked_entity:
			QtGui.QMessageBox.warning(self, "This is a stupid bug",
			                          'Note panel not visible',
			                          QtGui.QMessageBox.Ok)
			return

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
		self._log.debug('')
		note = self.box._note_values
		self.APP.notes.close_note(note)
		self.reloadNotes(note['id'], 'NoteWidget.closeNote')

		# emit signal_note_closed. If this is the main Note page, it will be picked
		# up by note_page.Page. _onNoteOpenCloseSave()
		self.signal_note_closed.emit([note['id']], 'NoteWidget.closeNote')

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
		self._log.debug('')
		note = self.box._note_values
		self.APP.notes.open_note(note)
		self.reloadNotes(note['id'], 'NoteWidget.openNote')
		self.signal_note_opened.emit([note['id']], 'NoteWidget.openNote')


	def reloadNotes(self, current_note_id=None, caller=''): # 2.5/3.0 sync 2015-09-03
		"""Called by

		NoteWidget.reload()
		NoteWidget.closeNote()
		NoteWidget.openNote()
		NoteWidget.toggleShowClosedNotes()
		noteEditArea.signal_request_reload signal
		"""
		self._log.debug('')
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

		notes = self.APP.notes.find_notes_by_linked_entity(self.linked_entity['entity_type'],
		                                                   self.linked_entity,
		                                                   caller='PANEL_reload_all',
		                                                   replies=True)
		self.GRID.load_notes(notes, select_row=False)#, filter_hack=True)

		# 2014-10-03 - bugfix: reload form after attaching or replying
		if self.GRID.ENTITY_LIST2:
			notes = [n for n in self.GRID.ENTITY_LIST2 if n['id']==current_note_id]
			if notes:
				self.box.load_note_in_form(notes[0])


	def clearNotes(self, caller=''):
		self._log.debug('')
		self.GRID.ENTITY_LIST2 = None
		self.GRID.view2().clear()
		self.headerWidget.titleLabel.setText(' ')
		self.box.clearNoteEdit()

	def __build(): pass

	def build(self): # gui
		self._log.debug('')
		self.headerWidget = NotePanelHeader(self)
		self.GRID = self._build_grid()

		if self.config_page['page_type'] != 'Note':
			splitterTopFrame = note_widgets._NoteWidget(self)
			splitterTopFrame.setObjectName('splitterTopFrame')
			splitterTopLayout = qvBoxLayout(None, 'splitterTopLayout')
			splitterTopFrame.setLayout(splitterTopLayout)
			splitterTopLayout.addWidget(self.headerWidget)
			splitterTopLayout.addWidget(self.GRID.CONTROLLER.gridView)
			#splitterTopFrame.setStyleSheet('background-color:orange')

			cb = self.show_closed_notes_checkBox = \
				note_widgets.ClosedNotesCheckBox('Show Closed Notes')
			cb.setObjectName('show_closed_notes_checkBox')
			splitterTopLayout.addWidget(cb)
			cb._alwaysHide = self.config_page['page_type'] == 'Note'
			cb.clicked[bool].connect(self.toggleShowClosedNotes)
			cb.setFocusPolicy(Qt.NoFocus)
			self.widgets['show_closed_notes_checkBox'] = cb

		self.edit_area = self.box = self._build_editbox()
		self.widgets['edit_area'] = self.edit_area

		self.newNoteBox = fuckfactor.NewNoteBox(self, None, None)
		self.newNoteBox.enterKeyPressed.connect(lambda: self.box.save_note(creating_new=True))
		self.newNoteBox.subjectEdited.connect(lambda x: self.edit_area._setStepFromSubject(x))
		self.newNoteBox.setObjectName('NewNoteBox')
		self.box.gui._mainWidget.layout().insertWidget(0, self.newNoteBox)
		self.edit_area.set_create_note_mode('no_entity', 'NoteWidget.build')

		self.widgets.update({
				'button_add_note': self.box.gui.button_add_note,
				'button_close_note': self.box.gui.button_close_note,
				'button_reopen_note': self.box.gui.button_reopen_note})

		if self.config_page['page_type'] == 'Note':
			self.mainLayout.addWidget(self.headerWidget)
			self.mainLayout.addWidget(self.note_edit_0_frame)
		else:
			self.splitter = note_widgets._Splitter(self)
			self.splitter.GRID = self.GRID.CONTROLLER.gridView
			self.splitter.setOrientation(QtCore.Qt.Vertical)
			self.mainLayout.addWidget(self.splitter)

			self.splitter.addWidget(splitterTopFrame)
			self.splitter.addWidget(self.widgets['edit_area'])
			self.splitter.setStretchFactor(1,100)

		self.GRID._setupMenus(self.box)


	def __build(self): # gui
		self._log.debug('')
		self.headerWidget = NotePanelHeader(self)
		self.GRID = self._build_grid()

		if self.config_page['page_type'] != 'Note':
			splitterTopFrame = _widgetOrQGroup(self, 'splitterTopFrame', (0,0,0,0))
			splitterTopLayout = QtGui.QVBoxLayout()
			splitterTopFrame.setLayout(splitterTopLayout)
			splitterTopLayout.addWidget(self.headerWidget)
			splitterTopLayout.addWidget(self.GRID.CONTROLLER.gridView)
			#splitterTopFrame.setStyleSheet('background-color:orange')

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

		cb = self.show_closed_notes_checkBox = \
		    ClosedNotesCheckBox('Show Closed Notes')
		cb._alwaysHide = self.config_page['page_type'] == 'Note'
		cb.clicked[bool].connect(self.toggleShowClosedNotes)
		cb.setFocusPolicy(Qt.NoFocus)
		cb.hide()

		if REDESIGN:
			checkBoxLayout = QtGui.QHBoxLayout()
			checkBoxLayout.setContentsMargins(0,5,0,0)
			checkBoxLayout.addWidget(self.show_closed_notes_checkBox)
			checkBoxLayout.addWidget(QtGui.QCheckBox('piss'))
			splitterTopLayout.addLayout(checkBoxLayout)

			line = QtGui.QLineEdit(self)
			line.setPlaceholderText('Write Note...')
			self.editAreaLayout.addWidget(line)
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
		self.edit_area.hide()
		self._build_open_close_buttons()

		self.editAreaLayout.addWidget(self.edit_area)

		class SpacerWidget(_widgetOrQGroup):
			def __init__(self, parent, name):
				super(SpacerWidget, self).__init__(parent, name)
				self.setMinimumHeight(150)
				layout = QtGui.QVBoxLayout()
				self.setLayout(layout)
				#if _DEBUG_COLORS:
				self.setStyleSheet('background-color:red')
				spacerItem = QtGui.QSpacerItem(1, 1,
				                               QtGui.QSizePolicy.Expanding,
				                               QtGui.QSizePolicy.Expanding)
				layout.addItem(spacerItem)

		self.spacerWidgetXXXs = SpacerWidget(self, 'SpacerWidget')
		self.editAreaLayout.addWidget(self.spacerWidgetXXXs)

		if self.config_page['page_type'] == 'Note':
			self.noteWidgetLayout.addWidget(self.headerWidget)
			self.noteWidgetLayout.addWidget(self.note_edit_0_frame)
		else:
			class Splitarooni(QtGui.QSplitter):
				def createHandle(self):
					class SplitterHandle(QtGui.QSplitterHandle):
						def __init__(self, orientation,  parent):
							super(SplitterHandle, self).__init__(orientation, parent)
							palette = self.palette()
							palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
							self.setPalette(palette)
					return SplitterHandle(self.orientation(), self)

			self.splitter = Splitarooni(self)
			self.splitter.GRID = self.GRID.CONTROLLER.gridView
			self.splitter.setOrientation(QtCore.Qt.Vertical)
			self.noteWidgetLayout.addWidget(self.splitter)

			self.splitter.addWidget(splitterTopFrame)
			self.splitter.addWidget(self.note_edit_0_frame)
			self.splitter.setStretchFactor(1,100)

		self._add_bottom_shit()


	def _build_header(self): # gui
		self._log.debug('')
		self.headerWidget = NotePanelHeader(self)
		self.mainLayout.addWidget(self.headerWidget)


	def _build_grid(self): # gui
		self._log.debug('')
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
		if qshot.QSHOT_3:
			args['app_id_REFACTOR_2015'] = qshot.__id__
		else:
			args['app_id'] = qshot.__id__

		self.GRID = NoteGrid(**args)
		self.GRID.HACK_SHOW_CLOSED_NOTES = False
		self.GRID.HACK_ON_LOAD_CALLBACK = self._grid_on_load_callback_hack

		self.GRID.add_view()
		self.GRID.view().header().hide()
		self.GRID.view().setUniformRowHeights(False)
		#self.GRID.view().setStyleSheet('border: 1px solid rgb({0},{0},{0});'.format(50))
		self.GRID.CONTROLLER.gridView.setSelectionMode(
			QtGui.QAbstractItemView.SingleSelection)

		if CONFIG.EMIT_DATA:
			self.GRID.CONTROLLER.signal_selectionChanged_DATA.connect(
				self._after_parent_grid_selection_changed_DATA)
		self.widgets['grid'] = self.GRID
		return self.GRID


##	def _build_open_close_buttons(self): # gui
##		self._log.debug2('')
##		self.openCloseButtons = OpenCloseButtons(self)
##		self.openCloseButtons.build()
##		self.widgets.update({
##			'button_add_note': self.openCloseButtons.button_add_note,
##			'button_close_note': self.openCloseButtons.button_close_note,
##			'button_reopen_note': self.openCloseButtons.button_reopen_note})


	def _build_editbox(self): # gui
		self._log.debug2('')
		noteEditArea = note_edit.NoteEditArea(self, self, self.config_page,
		                                      self.APP, self.widgets)
		noteEditArea.signal_request_reload.connect(lambda *x: self.reloadNotes(*x))
		return noteEditArea

	def __slots(): pass

	def _on_hotkey_pressed(self, hotkey):
		"""Renamed from PANEL_on_hotkey_pressed"""
		self._log.debug(hotkey)
		if hotkey=='Ctrl+S':
			if self.box.isEditing() or self.box.isCreating():
				self.box.save_note()
			elif self.box.is_writing_reply():
				self.box.saveReply()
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
		if hotkey=='Ctrl+G':
			self.set_focus_to_grid()
		if hotkey=='Ctrl+D' and CONFIG.IS_DEV:
			reply = QtGui.QMessageBox.question(self,
						                       'Did  you mean to press Control-S',
						                       'Do you want to duplicate the selected note? NOT IMPLEMENTED!',
						                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						                       QtGui.QMessageBox.No)


	def _after_parent_grid_selection_changed_DATA(self, view, rows):
		self._log.debug('')
		self._after_parent_grid_selection_changed(view, rows)


	def _after_parent_grid_selection_changed_VIEW(self, view, rows):
		self._log.debug('')
		self._after_parent_grid_selection_changed(view, rows)


	def _after_parent_grid_selection_changed(self, view, rows):
		"""Renamed from PANEL__after_parent_grid_selection_changed"""
		self._log.debug('')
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
		else:
			self.clearNotes('PANEL__after_parent_grid_selection_changed') #  breakpoint


	def _grid_on_load_callback_hack(self, closed_notes_count):
		self._log.debug('')
		self.show_closed_notes_checkBox.setText(
			'Show %i closed note%s' % (closed_notes_count, ['','s'][closed_notes_count>1]))

		# Make sure the Show closed notes checkBox is visible.
		# It was being hidden by showhide_all() when all notes are closed
		self.show_closed_notes_checkBox.setVisible(True)

	def __state(): pass

	def toggleShowClosedNotes(self, on_off):
		self._log.debug('')
		self.GRID.HACK_SHOW_CLOSED_NOTES = on_off
		self.reloadNotes(caller='PANEL_show_hide_closed_notes')

	def _on_reply_saved(self, note_id, reply_id, caller=''):
		self._log.debug('')
		self.reloadNotes(note_id, caller='signal_reply_saved')
##		self._after_parent_grid_selection_changed()

	#if _note.SET_FOCUS_NOTE_GRID:
	def set_focus_to_grid(self):
		self._log.debug('')
		self.GRID.CONTROLLER.VIEW.setFocus()

##	def setCreateNoteMode(self, onOff, caller):
##		if self.REDES2IGN:
##			self._log.debug('')
##			self.newNoteBox.setEditingEnabled(caller)

	def _debug_info(self, detailed=True):
		errlog = {
		    'ERRLOG:parent_page':     self.APP.page(),
		    'ERRLOG:parent_project':  self.APP.page().projectname,
		}
		if detailed:
			errlog.update(self.edit_area._debug_info(detailed=False))
		return errlog



class NotePanelHeader(note_widgets._NoteWidget):
	def __init__(self, parent):
		super(NotePanelHeader, self).__init__(parent)
		self.setObjectName('headerWidget')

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


import qshot.config as qshotConfig
class NoteGrid(grid.Grid):
	_log = register_logger(_LOGNAME+'.NoteGrid')
	_log.debug2 = _log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, *args, **kwargs):
		super(NoteGrid, self).__init__(*args, **kwargs)
		kwargs['gridConfig']['focusShit'] = False # 3.0

	def add_view(self):
		super(NoteGrid, self).add_view()
		# doesnt work:
		v = self.view2()
		v.verticalScrollBar().setSingleStep(1);
		v.setVerticalScrollMode(
		    QtGui.QAbstractItemView.ScrollPerPixel)
		#v.mousePressed.connect(self.onShitClicked)

	def _setupMenus(self, box):
		#self.menu_status = note_widgets.ButtonMenu(box, 'status', None, 'Task', 'knutsen')
		self.menuParent = box
		self.menu_type   = note_widgets.ButtonMenu(box, 'type',   None, 'Task', 'knutsen')
		self.menu_step   = None
		#self.menu_to     = note_widgets.ButtonMenu(box, 'to',     None, 'Task', 'knutsen')

	def load_notes(self, notes, select_row=True):
		"""Renamed from grid_load"""
		self._log.debug('')

		closed_notes_count = 0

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

		#view = self.view2()
		#rows = view.getRows(indexes=True)
		if select_row:
			self.select_default_row()

	def select_default_row(self):
		self._log.debug('')
		view = self.view2()
		rows = view.getRows(indexes=True)
		if not rows:
			return None
		#activeRows = [row for row in rows \
		#              if not rows[0].internalPointer().getCell('closed').get('value')]
		#if activeRows:
		# this will emit the signal that will then clear the grid
		# when grouping is on. Obscure shit
		isGrouping = view.CONTROLLER.gridConfig['grouping_NEW_CONFIG'] is not None
		view.selectRows([rows[-1]], blockSignals=isGrouping)
		return rows[-1]

	def onShitClicked(self, event):
		reload(_note)
		_note.onShitClicked(self, event)



from qshot.qt.darkscheme import applyScheme
from qshot.application import QshotApp

class NoteDemoDialog(QtGui.QDialog):
	def __init__(self, parent=None):
		super(NoteDemoDialog, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.gui = NoteDemo(self)
		lay.addWidget(self.gui)
		#self.setWidget(self.gui)


class NoteDemo(QtGui.QWidget):
	config_page = {'app_id': ('qScripts', 'qShot_2.3'),
                   'gridConfig': {'enableDragXXX': True,
                                  'initialView': '',
                                  'thumbnailRatio': 1.7777777699999999},
                   'name': 'Shot',
                   'page_type': 'Shot',
                   'projectname': 'knutsen'
                   }
	def __init__(self, parent):
		super(NoteDemo, self).__init__(parent)
		self.APP = QshotApp(widget=self)
		self.addToc()
		self.addNoteWidget()

		lay = QtGui.QHBoxLayout(self)
		lay.addWidget(self.tocWidget)
		lay.addWidget(self.noteWidget)
		self.APP.restoreSettings()
		self.setWindowTitle('Note Browser')
		self.setWindowIcon(qicons2.qshot.note_blue2_cc.QIcon)

		for hotkey, callback in [
	        ('Ctrl+S',      'Save Note'),
	        ('Ctrl+N',      'Create Note'),
	        ('Ctrl+K',      'Close Note'),
	        ('Ctrl+R',      'Reply'),
	        ('Ctrl+G',      'Focus Grid'),
	        ('Ctrl+E',      'Focus Subject Line')]:
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(lambda x, k=hotkey:
		                             self.noteWidget._on_hotkey_pressed(k))
			self.addAction(action)

	def addToc(self):
		import qshot.qt.projexui.xtreewidget as xtreewidget
		self.tocWidget = widget = xtreewidget.assetList(self, 'knutsen', cached=True)
		widget.setMinimumWidth(150)
		widget.setMaximumWidth(200)
		widget.itemClicked.connect(self.onTocClicked)

	def addNoteWidget(self):
		widget = self.noteWidget = NoteWidget(self,
	                                          MEGA = self.APP,
	                                          config_page = self.config_page,
	                                          DEMO = False)

	def onTocClicked(self, item, colnum):
		print item.text(colnum)
		entity = item.data(0, 0)
		self.noteWidget.load(entity['entity_type'], entity)

	#def closeEvent(self, event):
	#	self



if __name__=='__main__':
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	demoWidget = NoteDemo(None)
	demoWidget.resize(600,900)
	qth.addWidgetToolTips(demoWidget)
	applyScheme(demoWidget)
	demoWidget.show()
	qapp.exec_()