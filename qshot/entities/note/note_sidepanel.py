#!/usr/bin/python
# -*- coding: utf-8-*-
import time, sys
from datetime import datetime

import qshot
from qshot import sdict
from qshot.qt import QtCore, QtGui, Qt
from qshot.sql.model import Note
import qshot.api.note as api_note
import qshot.config as CONFIG
import qshot.configg.gui as qgui
import qshot.entities.note.note_edit as note_edit
import qshot.entities.note.note_widgets as note_widgets
##import qshot.entities.note.notepanel_scratch as notepanel_scratch
import qshot.gui.pages.entity_grid as grid
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import note_sidepanel__refactor as fuckfactor

BUTTONS_BOTTOM = ['button_screenGrab', 'button_tools']

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOG = register_logger(get_logname(__file__)).debug

from qshot.gui.pages.page_layout import _DEBUG_COLORS, _DEBUG
_DEBUG_COLORS = 0
_DEBUG = 0
BETA3 = qshot.__version__.startswith('3')

def qvBoxLayout(parent, objectName):
	lay = QtGui.QVBoxLayout(parent)
	lay.setObjectName(objectName)
	return lay

class NoteWidget(note_widgets._NoteWidget):
	__debug = register_logger(_LOGNAME+'.NoteWidget').debug
	__signal = register_logger(_LOGNAME+'.NoteWidget').warn
	__critical = register_logger(_LOGNAME+'.NoteWidget').critical

	signal_note_saved = QtCore.pyqtSignal(list, str)
	signal_note_closed = QtCore.pyqtSignal(list, str)
	signal_note_opened = QtCore.pyqtSignal(list, str)

	def __init__(self, parent, config_page, DEMO=False):
		self.__critical('')
		super(NoteWidget, self).__init__(parent)
		self.setObjectName('NoteWidget')
		self.APP = qshot._get_app_from_parent(parent)

		self.__debug('')
		self.DICT = self.__dict__
		self.widgets = sdict()
		self.popups = {'step': None, 'subject_length_warning': None}
		self.state = ''
		self.DEMO = DEMO
		self.config_page = config_page
		

		self.mainLayout = qvBoxLayout(self, 'mainLayout')
		if qgui.note_space:
			self.mainLayout.setContentsMargins(0,0,0,0)
		self.setLayout(self.mainLayout)
		self.build()

		if _DEBUG:
			self.mainLayout.insertWidget(0, QtGui.QLabel('NoteWidget:8798'))
			self.mainLayout.addWidget(QtGui.QLabel('NoteWidget:8798 end'))

		if _DEBUG_COLORS:
			# apply various ugly colors to all widgets for debug purposes
			self.setStyleSheet('background-color:darkCyan;')
			self.note_edit_0_frame.setStyleSheet('background-color:magenta;')
			self.edit_area.gui.widget.setStyleSheet('background-color: darkBlue;')
			self.edit_area.gui.noteSaveButtonsWidget.setStyleSheet('background-color: yellow;')
			self.edit_area.gui.noteSaveButtonsWidget.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui.noteCreateButtonsWidget.setStyleSheet('background-color: yellow;')
			self.edit_area.gui.noteCreateButtonsWidget.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui._row6_replies.setStyleSheet('background-color: rgb(170, 85, 127);')
			self.edit_area.gui._row6_replies.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui.noteCreateButtonsWidget.setStyleSheet('background-color: rgb(89, 130, 96);')
			self.edit_area.gui.noteCreateButtonsWidget.setToolTip('noteCreateButtonsWidget')
			self.edit_area.gui._replySaveCancel_buttonRow.setStyleSheet('background-color: rgb(98, 123, 156);')
			self.edit_area.gui._replySaveCancel_buttonRow.setToolTip('_replySaveCancel_buttonRow')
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
		self.__debug('LOAD %s/%s' % (link_type, linked_entity))

		if not 'rv/bin' in sys.executable.replace('\\','/').lower()\
		   and (not self.isVisible() and self.state!='hidden'\
				or self.width()==0):
			LOG('note sidepanel hidden; cancel load')
			return
		self.box.check_for_unsaved_changes()
		self._setHeaderTitle(link_type, linked_entity)

		self.linked_entity = linked_entity
		self.box.linked_entity = linked_entity
		
		if not self.linked_entity:
			self.box.set_create_note_mode('no_entity')  
			return

		notes = None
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

		if notes:
			self.GRID.load_notes(notes)
		else:
			self.box.clearNoteEdit(self.box)
			self.GRID.load_notes([])
			self.box.set_create_note_mode('no_notes')  
			#self.showhide_all('load>clear')
		self.box.gui.f_task_id.setText(str(linked_entity['id']))

	def _setHeaderTitle(self, link_type, linked_entity):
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
		
##		self.box.set_create_note_mode(False)
##		self.box.hide()
		self.box.clearNoteEdit()

	def __build(): pass

	def build(self): # gui
		self.__debug('')
		self.headerWidget = NotePanelHeader(self)
		self.GRID = self._build_grid()

		if self.config_page['page_type'] != 'Note':
			splitterTopFrame = note_widgets._NoteWidget(self)
			splitterTopFrame.setObjectName('splitterTopFrame')
			splitterTopLayout = QtGui.QVBoxLayout()
			splitterTopFrame.setLayout(splitterTopLayout)
			splitterTopLayout.addWidget(self.headerWidget)
			splitterTopLayout.addWidget(self.GRID.CONTROLLER.gridView)
			#splitterTopFrame.setStyleSheet('background-color:orange')

			cb = self.show_closed_notes_checkBox = \
				note_widgets.ClosedNotesCheckBox('Show Closed Notes')
			splitterTopLayout.addWidget(cb)
			cb._alwaysHide = self.config_page['page_type'] == 'Note'
			cb.clicked[bool].connect(self.toggleShowClosedNotes)
			cb.setFocusPolicy(Qt.NoFocus)
			self.widgets['show_closed_notes_checkBox'] = cb
		
		self.edit_area = self.box = self._build_editbox()
		self.widgets['edit_area'] = self.edit_area

		self.newNoteBox = fuckfactor.NewNoteBox(self, None, None)
		layout = self.box.gui._widget2_middle.layout()
		layout.insertWidget(0, self.newNoteBox)	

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

	def _build_header(self): # gui
		self.__debug('')
		self.headerWidget = NotePanelHeader(self)
		self.mainLayout.addWidget(self.headerWidget)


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
		self.GRID.view().header().hide()
		self.GRID.view().setStyleSheet('border: 1px solid rgb({0},{0},{0});'.format(50))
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
		

	def _build_editbox(self): # gui
		self.__debug('')
		noteEditArea = note_edit.NoteEditArea(self, self.config_page,
				                              self, self.widgets)
		noteEditArea.signal_request_reload.connect(lambda *x: self.reloadNotes(*x))
		return noteEditArea

##		box.signal_note_saved.connect(lambda: self.emit_signal(self.signal_note_saved))
##		box.signal_note_closed.connect(lambda: self.emit_signal(self.signal_note_closed))
##		box.signal_note_opened.connect(lambda: self.emit_signal(self.signal_note_opened))
##		box.signal_reply_saved.connect(lambda: self.emit_signal(self._on_reply_saved))
##		return box
##	def _on_editArea_request_parentgrid_reload(self, note_id):
##		self.reload(); self.signal_request_parentgrid_reload.emit()

	def __slots(): pass

	def resizeEvent(self, event):
		self.__debug('')
		super(NoteWidget, self).resizeEvent(event)
		if self.edit_area:
			self.edit_area.gui.f_content_edit.fitHeight()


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
		else:
			self.clearNotes('PANEL__after_parent_grid_selection_changed') #  breakpoint


	def _grid_on_load_callback_hack(self, closed_notes_count):
		self.show_closed_notes_checkBox.setText(
			'Show %i closed note%s' % (closed_notes_count, ['','s'][closed_notes_count>1]))

		# Make sure the Show closed notes checkBox is visible.
		# It was being hidden by showhide_all() when all notes are closed
		self.show_closed_notes_checkBox.setVisible(True)

	def __state(): pass

	def toggleShowClosedNotes(self, on_off):
		self.GRID.HACK_SHOW_CLOSED_NOTES = on_off
		self.reloadNotes(caller='PANEL_show_hide_closed_notes')


	def _on_reply_saved(self, note_id, reply_id, caller=''):
		self.reloadNotes(note_id, caller='signal_reply_saved')
##		self._after_parent_grid_selection_changed()

	if CONFIG.SET_FOCUS_NOTE_GRID:
		def set_focus_to_grid(self):
			print 'focus', self.GRID.CONTROLLER.VIEW
			self.GRID.CONTROLLER.VIEW.setFocus()
			
	def setCreateNoteMode(self, onOff, caller):
		if self.REDES2IGN:
			self.newNoteBox.setEditingEnabled(caller)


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
