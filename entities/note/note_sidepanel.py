from datetime import datetime
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.gui.pages.entity_grid as grid
import qshot.entities.note.note_sidepanel_scratch as sidepanel_scratch
import qshot.entities.note.note_edit as note_edit

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

RELOAD = False#'jj' in __file__


class NoteWidget(QtGui.QWidget):
	__debug = register_logger(_LOGNAME+'.NoteWidget').debug
	__critical = register_logger(_LOGNAME+'.NoteWidget').critical

	def __init__(self, parent, config_page):
		super(NoteWidget, self).__init__(parent)
		self.__debug('')
		self.DICT = self.__dict__

		self.config_page = config_page

		self.main_layout = QtGui.QVBoxLayout()
		self.setLayout(self.main_layout)
		self.main_layout.setContentsMargins(6, 0, 0, 0)# ltrb

		self._build_header()

		#if page_module
		self._build_grid()
		self.main_layout.addWidget(self.GRID.CONTROLLER.gridView)

		self.show_closed_notes_checkBox = QtGui.QCheckBox('Show Closed Notes')
		self.show_closed_notes_checkBox.clicked.connect(self._show_hide_closed_notes)
		self.main_layout.addWidget(self.show_closed_notes_checkBox)

		self._build_open_close_buttons()

		self.edit_area = self.box = self._build_editbox()
		self.edit_area.hide()


		self.main_layout.addWidget(self.edit_area)

		self.spacerWidget = QtGui.QWidget()
		layout = QtGui.QVBoxLayout()
		self.spacerWidget.setLayout(layout)
		self.spacerItem = QtGui.QSpacerItem(1, 1,
		                               QtGui.QSizePolicy.Expanding,
		                               QtGui.QSizePolicy.Expanding)
		layout.addItem(self.spacerItem)
		self.main_layout.addWidget(self.spacerWidget)
		self._add_bottom_shit()



##		reload(sidepanel_scratch)
##		sidepanel_scratch.PANEL_setup_hotkeys(self)


	def _build_header(self):
		self.title_label = QtGui.QLabel(self)
		self.title_label.setText(' ')
		self.title_label.setFixedHeight(30)
		self.title_label.setAlignment(Qt.AlignCenter)
		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		self.title_label.setFont(font)
		self.main_layout.addWidget(self.title_label)


	def _build_grid(self):
		grid_config = self.config_page['config_global'].gridDefaults.copy()
		grid_config.update({
	        'showGridLines': False,
	        'hoverCells': False,
	        'alternatingRowColors': True,
	        'fiskeFett': 38383
	    })
		self.GRID = NoteGrid(DADDY = self,
	                         page_type      = 'Note',
	                         projectname    = 'bolla',
	                         name           = 'TaskNotes',
	                         app_id         = self.config_page['app_id'],
	                         parent_widget  = self,
	                         globalGridConfig = grid_config,
	                         initialView    = self.config_page['initialView'],
	                         junior         = True)
		self.GRID.HACK_SHOW_CLOSED_NOTES = False

		def on_load_callback(closed_notes_count):
			self.show_closed_notes_checkBox.setText(
		        'Show %i closed notes' % closed_notes_count)
		self.GRID.HACK_ON_LOAD_CALLBACK = on_load_callback

		self.GRID.add_view()
		self.GRID.CONTROLLER.gridView.setFixedHeight(250)
		self.GRID.CONTROLLER.gridView.setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
		self.GRID.CONTROLLER.signal_selectionChanged.connect(
	    self._on_grid_selection_changed)


	def _build_open_close_buttons(self):
		title_layout = QtGui.QHBoxLayout(self)
		spacer = QtGui.QSpacerItem(1, 1,
			                           QtGui.QSizePolicy.Expanding,
			                           QtGui.QSizePolicy.Fixed)
		title_layout.addItem(spacer)

		for label, name, callback in [
	            ('Reopen Note', 'reopen_note', self.open_note),
	            ('Close Note', 'close_note', self.close_note),
	            ('Add Note', 'add_note', self.add_note)]:
			button = QtGui.QPushButton(label)
			button.setFixedHeight(26)
			button.setStyleSheet("""QPushButton {\n     border: 1px solid rgb(54,54,54);\n     border-radius: 6px;\n     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n                                       stop: 0 rgb(100,100,100), stop: 1 rgb(70,70,70));\n     min-width: 80px;\n }\n\n QPushButton:pressed {\n     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n                                       stop: 0 rgb(120,120,120), stop: 1 rgb(90,90,90));\n }\n/*\n QPushButton:flat {\n     border: none;  no border for a flat push button \n }\n*/\n QPushButton:default {\n     border-color: navy; /* make the default button prominent */\n }""")
			if callback:
				button.clicked.connect(callback)
			button.hide()
			title_layout.addWidget(button)
			setattr(self, 'button_'+name, button)
		self.main_layout.addLayout(title_layout)


	def _build_editbox(self):
		self.__debug('')
		box = note_edit.NoteEditArea(self, self.config_page, self)
		#box.DADDY = self
		#QtGui.QScrollArea(self)
		#kukfitte(box, self)
		self.main_layout.addWidget(box)
		box.signal_request_reload.connect(self.reload)
		return box


	def resizeEvent(self, event):
		self.__debug('')
		super(NoteWidget, self).resizeEvent(event)
		self.edit_area.gui.f_content.fitHeight()

	def _on_hotkey_pressed(self, hotkey):
		if RELOAD: reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_on_hotkey_pressed(self, hotkey)

	def _on_grid_selection_changed(self, view, rows):
		self.__debug('')
		if RELOAD: reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_on_grid_selection_changed(self, view, rows)


	def add_note(self):
		self.__debug('')
		#sidepanel_scratch.add_note(self)
		if not self.linked_entity:
			typ = self.config_page['page_type'].lower()
			a_an = ('a','an')[any([typ.startswith(x) for x in ('a','e','i','o')])]
			QtGui.QMessageBox.critical(self, "Nothing selected",
			        'Please select %s %s before creating a note' % (a_an, typ),
			        QtGui.QMessageBox.Ok)
			return

		self.title_label.setText(
	    "Create Note on %s \n'%s'" % (self.linked_entity['entity_type'],
	                                  self.linked_entity['code']))

		if RELOAD: reload(sidepanel_scratch)

		view = self.GRID.view()
		view.blockSignals(True)
		view.clearSelection()
		view.blockSignals(False)
		QtGui.QApplication.processEvents()

		self.edit_area.add_note()

	def close_note(self):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_close_note(self)


	def open_note(self):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_open_note(self)


	def reload(self, current_note_id=None):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.reload_all(self, current_note_id)


	def _add_bottom_shit(self):
		self.__debug('')
		horizontalLayout = QtGui.QHBoxLayout(self)
		self.main_layout.addLayout(horizontalLayout)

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


	def _set_button_visibility(self, what, creating=False, editing=False):
		reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_set_button_visibility(self, 'close/reopen')


	def _show_hide_closed_notes(self, on_off):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_show_hide_closed_notes(self, on_off)




class NoteGrid(grid.Grid):
	__debug = register_logger(_LOGNAME+'.NoteGrid').debug
	def load(self, notes, select_row=True):
		self.__debug('')
		sidepanel_scratch.grid_load(self, notes, select_row=select_row)
