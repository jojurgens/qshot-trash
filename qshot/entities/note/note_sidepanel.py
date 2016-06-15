#!/usr/bin/python
# -*- coding: utf-8-*-
import time
from datetime import datetime
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.configg.gui as qgui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
import qshot.gui.pages.entity_grid as grid
import qshot.entities.note.note_edit as note_edit
from qshot.sql.model import Note
import qshot.api.note as api_note
import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.note_widgets_scratch as widget_scratch
import qshot.entities.note.note_sidepanel_scratch as sidepanel_scratch
BETA3 = qshot.__version__.startswith('3')

from qshot.gui.pages.page_layout import _DEBUG_COLORS, _DEBUG
_DEBUG_COLORS = False
BETA3 = qshot.__version__.startswith('3')
REDESIGN = False

from qshot.gui.pages.page_layout import _DEBUG_COLORS, _DEBUG
_DEBUG_COLORS = False
BETA3 = qshot.__version__.startswith('3')
REDESIGN = False

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOG = register_logger(get_logname(__file__)).debug
RELOAD = CONFIG.debug['reload_notes']
QGROUPS = False

if QGROUPS:
	_widgetOrQGroup = note_widgets._widgetOrQGroup_GROUP
else:
	_widgetOrQGroup = note_widgets._widgetOrQGroup_WIDGET


class Splitarooni(QtGui.QSplitter):
	def createHandle(self):
		class SplitterHandle(QtGui.QSplitterHandle):
			def __init__(self, orientation,  parent):
				super(SplitterHandle, self).__init__(orientation, parent)
				palette = self.palette()
				palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
				self.setPalette(palette)
		return SplitterHandle(self.orientation(), self)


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

		self.state = ''
		self.DEMO = DEMO
		self.config_page = config_page

		self.noteWidgetLayout = qvBoxLayout(self, 'noteWidgetLayout')
		if qgui.note_space:
			self.noteWidgetLayout.setContentsMargins(0,0,0,0)
		self.setLayout(self.noteWidgetLayout)

		self.note_edit_0_frame = _widgetOrQGroup(self, 'note_edit_0_frame', (0,0,0,0))
		self.editAreaLayout = qvBoxLayout(self.note_edit_0_frame, 'editAreaLayout')
		self.editAreaLayout.setContentsMargins(6, 6, 0, 0)# ltrb
		self.editAreaLayout.setSpacing(0)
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


	def add_note(self):
		self.__debug('')
		if self.config_page['page_type']=='Note':
			QtGui.QMessageBox.critical(self, 'Error',
						               ('Notes cannot be added from the main Note page, because \n'
						                'they have to connected to a Shot, Asset, Task etc.\n\n'
						                'Please go to the page for the item you want to add a Note to,\n'
						                'and do it there'),
						               QtGui.QMessageBox.Ok)
			return

		if not self.linked_entity: # fail if no note loaded yet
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
		note_id = self.box._note_values['id'] # rollbar readable
		note = Note.find_one(Note.id==note_id)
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
		self.signal_note_opened.emit([note.id], 'NoteWidget.openNote')


	def reloadNotes(self, current_note_id=None, caller=''): # 2.5/3.0 sync 2015-09-03
		"""Called by

		NoteWidget.reload()
		NoteWidget.closeNote()
		NoteWidget.openNote()
		NoteWidget.toggleShowClosedNotes()
		noteEditArea.signal_request_reload signal
		"""
		# This reloads entire NoteGrid, which might be overkill - PANEL_close_note,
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


		self.GRID.load(notes, select_row=False)#, filter_hack=True)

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
				    app_id_REFACTOR_2015 = qshot.__id__,
				    gridConfig     = {
				        'showGridLines': False,
				        'called_from': 'NoteWidget._build_grid',
				        'junior': True}
				    )
		self.GRID = NoteGrid(**args)
		self.GRID.HACK_SHOW_CLOSED_NOTES = False
		self.GRID.HACK_ON_LOAD_CALLBACK = self._grid_on_load_callback_hack

		self.GRID.add_view()
		if CONFIG.NOTE_REDESIGN:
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
		return self.GRID


	def _build_open_close_buttons(self): # gui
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
				widget.setStyleSheet('background-color:orange')
				widget.setFixedHeight(44)
				title_layout = QtGui.QHBoxLayout(widget)

				#widget.setContentsMargins(0,0,0,0)
				#title_layout.setContentsMargins(0,0,0,0)
				spacer = QtGui.QSpacerItem(1, 1,
					                       QtGui.QSizePolicy.Expanding,
					                       QtGui.QSizePolicy.Fixed)
				title_layout.addItem(spacer)

##				placeHolderButton = QtGui.QPushButton('xx')
##				placeHolderButton.setFixedWidth(1) # old:22
##				placeHolderButton.setFixedHeight(26)
##				placeHolderButton.setFlat(False)
##				placeHolderButton.setFocusPolicy(Qt.NoFocus)
##				title_layout.addWidget(placeHolderButton)
##				placeHolderButton.setStyleSheet("""
##					QPushButton {
##					    border-radius: 6px;
##					}""")
				for label, name, callback in [
					('Open Note', 'reopen_note', DADDY.openNote),
					('Close Note', 'close_note', DADDY.closeNote),
					('Add Note', 'add_note', DADDY.add_note)]:
					button = QtGui.QPushButton(label)
					button.setFixedHeight(26)
					#button.setMinimumWidth(1)
					#button.setMaximumWidth(1)
					button.setFocusPolicy(Qt.NoFocus)
					button.setStyleSheet(qgui.styleSheet('boringButton', radius=5))
##					                     """
##					    QPushButton {
##						    border: 1px solid rgb(54,54,54);
##					        border-radius: 6px;
##					        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
##					                                          stop: 0 rgb(100,100,100), stop: 1 rgb(70,70,70));
##					        /*min-width: 80px;*/
##					    }
##
##					    QPushButton:pressed {
##					        background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
##					                                          stop: 0 rgb(120,120,120), stop: 1 rgb(90,90,90));
##					    }
##					    QPushButton:default {
##					        border-color: navy; /* make the default button prominent */
##					}""")
					if callback:
						button.clicked[bool].connect(callback)
					button.hide()
					title_layout.addWidget(button)
					setattr(self, 'button_'+name, button)
					setattr(widget, 'button_'+name, button)
					CONFIG._set_tooltip(button, '76451 NoteWidget._build_open_close_buttons')

				title_layout.insertWidget(1, DADDY.edit_area.gui.button_tools)
				DADDY.button_tools = DADDY.edit_area.gui.button_tools

		self.openCloseButtons = OpenCloseButtons(self)
		self.openCloseButtons.build()

		if CONFIG.NOTE_HORIZONTAL:
			self.edit_area.gui.mainWidget1.layout().addWidget(self.openCloseButtons)
		else:
			self.editAreaLayout.addWidget(self.openCloseButtons)

	def _build_editbox(self): # gui
		self.__debug('')
		noteEditArea = note_edit.NoteEditArea(self, self.config_page, self)
##		box.DADDY = self
##		QtGui.QScrollArea(self)
##		kukfitte(box, self)
		self.editAreaLayout.addWidget(noteEditArea)
		noteEditArea.signal_request_reload.connect(self.reloadNotes)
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
		horizontalLayout = QtGui.QHBoxLayout()
		self.editAreaLayout.addLayout(horizontalLayout)

		spacerItem = QtGui.QSpacerItem(137, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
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


	def resizeEvent(self, event):
		self.__debug('')
		super(NoteWidget, self).resizeEvent(event)
		if self.edit_area:
			self.edit_area.gui.f_content.fitHeight()


	def _on_hotkey_pressed(self, hotkey):
		if RELOAD: reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_on_hotkey_pressed(self, hotkey)


	def _after_parent_grid_selection_changed_DATA(self, view, rows):
		self.__debug('')
		if RELOAD: reload(sidepanel_scratch)
		sidepanel_scratch.PANEL__after_parent_grid_selection_changed(self, view, rows)


	def _after_parent_grid_selection_changed_VIEW(self, view, rows):
		self.__debug('')
		if RELOAD: reload(sidepanel_scratch)
		sidepanel_scratch.PANEL__after_parent_grid_selection_changed(self, view, rows)


	def _grid_on_load_callback_hack(self, closed_notes_count):
		self.show_closed_notes_checkBox.setText(
	        'Show %i closed note%s' % (closed_notes_count, ['','s'][closed_notes_count>1]))

		# Make sure the Show closed notes checkBox is visible.
		# It was being hidden by showhide_all() when all notes are closed
		self.show_closed_notes_checkBox.setVisible(True)

	def _set_close_reopen_button_visibility(self, creating=False, editing=False):
##		re load(sidepanel_scratch)
##		sidepanel_scratch.PANEL__set_close_reopen_button_visibility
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

	def _debug_info(self, detailed=True):
		errlog = {
		    'ERRLOG:parent_page':     self.APP.page(),
		    'ERRLOG:parent_project':  self.APP.page().projectname,
		}
		if detailed:
			errlog.update(self.edit_area._debug_info(detailed=False))
		return errlog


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
		self.__debug('')
		sidepanel_scratch.grid_load(self, notes, select_row=select_row)

	def load(self, notes, select_row=True):
		print 'DEPRECATEd: NoteGrid.load'
		sidepanel_scratch.grid_load(self, notes, select_row=select_row)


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

	qapp = QtGui.QApplication([])
	note_widget = NoteWidget(parent=None, config_page=config_page, DEMO=False)
	note_widget.resize(400, 800)
	note_widget.setWindowTitle('Notes')
	applyScheme(note_widget)
	note_widget.show()
	qapp.exec_()
