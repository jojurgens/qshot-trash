#!/usr/bin/python
# -*- coding: utf-8-*-
import time
from datetime import datetime
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
import qshot.gui.pages.entity_grid as grid
import qshot.entities.note.note_edit as note_edit

import qshot.entities.note.note_widgets as note_widgets
import qshot.entities.note.note_widgets_scratch as widget_scratch
import qshot.entities.note.note_sidepanel_scratch as sidepanel_scratch


from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

RELOAD = CONFIG.debug['reload_notes']

class Splitarooni(QtGui.QSplitter):
	def createHandle(self):
		class SplitterHandle(QtGui.QSplitterHandle):
			def __init__(self, orientation,  parent):
				super(SplitterHandle, self).__init__(orientation, parent)
				palette = self.palette()
				palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
				self.setPalette(palette)
		return SplitterHandle(self.orientation(), self)


class NoteWidget(QtGui.QWidget):
	__debug = register_logger(_LOGNAME+'.NoteWidget').debug
	__signal = register_logger(_LOGNAME+'.NoteWidget').warn
	__critical = register_logger(_LOGNAME+'.NoteWidget').critical

	signal_note_saved = QtCore.pyqtSignal(list, str)
	signal_note_closed = QtCore.pyqtSignal(list, str)
	signal_note_opened = QtCore.pyqtSignal(list, str)

	def __init__(self, parent, config_page, DEMO=False):
		self.__critical('')
		super(NoteWidget, self).__init__(parent)

		self.__debug('')
		self.DICT = self.__dict__

		self.state = ''
		self.DEMO = DEMO
		self.config_page = config_page

		self.noteWidgetLayout = QtGui.QVBoxLayout()
		if CONFIG2.note_space:
			self.noteWidgetLayout.setContentsMargins(0,0,0,0)
		self.setLayout(self.noteWidgetLayout)

		self.note_edit_0_frame = QtGui.QWidget(self)
		self.editAreaLayout = QtGui.QVBoxLayout()
		self.editAreaLayout.setContentsMargins(6, 0, 0, 0)# ltrb
		self.note_edit_0_frame.setLayout(self.editAreaLayout)

		self._build_header()
		self.build()

		if CONFIG.COLOR_WIDGETS:
			self.setStyleSheet('background-color:darkCyan;')
			self.noteWidgetLayout.insertWidget(0, QtGui.QLabel('NoteWidget:8798'))
			self.noteWidgetLayout.addWidget(QtGui.QLabel('NoteWidget:8798 end'))
			self.note_edit_0_frame.setStyleSheet('background-color:magenta;')
			self.note_edit_0_frame.layout().insertWidget(0, QtGui.QLabel('note_edit_0_frame:7591'))
			self.openCloseButtons.setStyleSheet('background-color:blue;')

			self.edit_area.gui.noteSaveButtonsWidget.setStyleSheet('background-color: rgb(111, 79, 64);')
			self.edit_area.gui.noteSaveButtonsWidget.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui.frame_replies.setStyleSheet('background-color: rgb(170, 85, 127);')
			self.edit_area.gui.frame_replies.setToolTip('noteSaveButtonsWidget')
			self.edit_area.gui.noteCreateButtonsWidget.setStyleSheet('background-color: rgb(89, 130, 96);')
			self.edit_area.gui.noteCreateButtonsWidget.setToolTip('noteCreateButtonsWidget')
			self.edit_area.gui.replySaveButtonsWidget.setStyleSheet('background-color: rgb(98, 123, 156);')
			self.edit_area.gui.replySaveButtonsWidget.setToolTip('replySaveButtonsWidget')
		CONFIG._set_color(self.note_edit_0_frame, 238, 88, 172)
		CONFIG._set_color(self, 38, 188, 72)


	def build(self):
		self.__debug('')
		self._build_grid()

		self.show_closed_notes_checkBox = QtGui.QCheckBox('Show Closed Notes')
		self.show_closed_notes_checkBox.clicked[bool].connect(self._show_hide_closed_notes)
		self.show_closed_notes_checkBox.setFocusPolicy(Qt.NoFocus)

		self.retainSpacingLayout = QtGui.QHBoxLayout()
		self.retainSpacingLayout.addWidget(self.show_closed_notes_checkBox)
		self.retainSpacingWidget = QtGui.QLabel('')
		self.retainSpacingLayout.addWidget(self.retainSpacingWidget)
		self.editAreaLayout.addLayout(self.retainSpacingLayout)

		self.edit_area = self.box = self._build_editbox()
		self.edit_area.hide()
		self._build_open_close_buttons()

		self.editAreaLayout.addWidget(self.edit_area)

		class SpacerWidget(QtGui.QWidget):
			def __init__(self):
				super(SpacerWidget, self).__init__()
				self.setMinimumHeight(150)
				layout = QtGui.QVBoxLayout()
				self.setLayout(layout)
				if CONFIG.COLOR_WIDGETS:
					self.setStyleSheet('background-color:yellow')
					layout.addWidget(QtGui.QPushButton('SpacerWidget'))
				spacerItem = QtGui.QSpacerItem(1, 1,
				                               QtGui.QSizePolicy.Expanding,
				                               QtGui.QSizePolicy.Expanding)
				layout.addItem(spacerItem)

		self.spacerWidgetXXXs = SpacerWidget()
		self.editAreaLayout.addWidget(self.spacerWidgetXXXs)

		self.splitter = Splitarooni(self)
		self.splitter.GRID = self.GRID.CONTROLLER.gridView
		self.splitter.setOrientation(QtCore.Qt.Vertical)
		self.noteWidgetLayout.addWidget(self.splitter)

		self.splitter.addWidget(self.GRID.CONTROLLER.gridView)
		self.splitter.addWidget(self.note_edit_0_frame)
		self.splitter.setStretchFactor(1,100)

		self._add_bottom_shit()


	def _build_header(self):
		self.__debug('')
		"""This is attached to the parent window"""
		self.headerWidget = QtGui.QWidget(self)
		#self.headerWidget.setStyleSheet('background-color:pink')
		layout = QtGui.QHBoxLayout(self.headerWidget)
		self.headerWidget.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)

		self.headerWidget.titleLabel = note_widgets.EllideLabel(self)
		self.headerWidget.titleLabel.setText(' ')
		self.headerWidget.titleLabel.setFixedHeight(30)
		self.headerWidget.titleLabel.setAlignment(Qt.AlignCenter)
		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		self.headerWidget.titleLabel.setFont(font)

		self.tearoffButton = QtGui.QPushButton('')
		self.tearoffButton.setFixedSize(QtCore.QSize(20,20))
		self.tearoffButton.setFlat(True)
		self.tearoffButton.setIcon(qicons2.gui.open_in_new_window.QIcon)

		layout.addWidget(self.headerWidget.titleLabel)
		layout.addWidget(self.tearoffButton)
		self.editAreaLayout.addWidget(self.headerWidget)


	def _build_grid(self):
		self.__debug('')
##		grid_config = self.config_page['gridConfig'].copy()
##		grid_config['showGridLines'] = False
##		grid_config['fiskeFett'] = 38383
		args = dict(DADDY = self,
				    parent_widget  = self,
				    page_type      = 'Note',
				    projectname    = 'bolla',
				    name           = 'TaskNotes',
				    app_id         = self.config_page['app_id'],
				    gridConfig     = {
				        'showGridLines': False,
				        'fiskeFett': 38383,
				        'junior': True}
				    )
		self.GRID = NoteGrid(**args)
		self.GRID.HACK_SHOW_CLOSED_NOTES = False

		def on_load_callback(closed_notes_count):
			self.show_closed_notes_checkBox.setText(
				'Show %i closed note%s' % (closed_notes_count, ['','s'][closed_notes_count>1]))

			# Make sure the Show closed notes checkBox is visible.
			# It was being hidden by showhide_all() when all notes are closed
			self.show_closed_notes_checkBox.setVisible(True)
		self.GRID.HACK_ON_LOAD_CALLBACK = on_load_callback

		self.GRID.add_view()
		#self.GRID.CONTROLLER.gridView.setFixedHeight(250)
		self.GRID.CONTROLLER.gridView.setSelectionMode(
			QtGui.QAbstractItemView.SingleSelection)

		if CONFIG.EMIT_DATA:
			self.GRID.CONTROLLER.signal_selectionChanged_DATA.connect(
			    self._after_parent_grid_selection_changed_DATA)


	def _build_open_close_buttons(self):
		self.__debug('')
		class openCloseButtonsWidget(QtGui.QWidget):
			def __init__(self, parent):
				super(openCloseButtonsWidget, self).__init__(parent)
				DADDY = parent
				self = self
				self.setFixedHeight(44)
				layout = QtGui.QHBoxLayout(self)

				self.setContentsMargins(0,0,0,0)
				layout.setContentsMargins(0,0,0,0)

				spacer = QtGui.QSpacerItem(1, 1,
						                   QtGui.QSizePolicy.Expanding,
						                   QtGui.QSizePolicy.Fixed)
				layout.addItem(spacer)

				placeHolderButton = QtGui.QPushButton('')
				placeHolderButton.setFixedWidth(1)
				placeHolderButton.setFixedHeight(26)
				placeHolderButton.setFlat(True)
				placeHolderButton.setFocusPolicy(Qt.NoFocus)
				layout.addWidget(placeHolderButton)
				placeHolderButton.setStyleSheet("""
					QPushButton {
						border-radius: 6px;
					}""")

				for label, name, callback in [
					('Open Note', 'reopen_note', DADDY.open_note),
					('Close Note', 'close_note', DADDY.close_note),
					('Add Note', 'add_note', DADDY.add_note)]:
					button = QtGui.QPushButton(label)
					button.setFixedHeight(26)
					button.setFocusPolicy(Qt.NoFocus)
					button.setStyleSheet("""
					QPushButton {
						border: 1px solid rgb(54,54,54);
						border-radius: 6px;
						background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
							                              stop: 0 rgb(100,100,100), stop: 1 rgb(70,70,70));
					}

					QPushButton:pressed {
						background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
							                              stop: 0 rgb(120,120,120), stop: 1 rgb(90,90,90));
					}
					QPushButton:default {
						border-color: navy; /* make the default button prominent */
					}""")
					if callback:
						button.clicked[bool].connect(callback)
					button.hide()
					layout.addWidget(button)
					setattr(self, name, button)
					CONFIG._set_tooltip(button, '76451 openCloseButtonsWidget')

					minW, maxW = 70, 100
					button.setMinimumWidth(minW)
					button.setMaximumWidth(maxW)

				layout.insertWidget(2, DADDY.edit_area.gui.button_tools)
				DADDY.button_tools = DADDY.edit_area.gui.button_tools

				if CONFIG.NOTE_HORIZONTAL:
					DADDY.edit_area.gui.mainWidget1.layout().addWidget(self)
				else:
					DADDY.editAreaLayout.addWidget(self)
				if CONFIG.COLOR_WIDGETS:
					layout.insertWidget(0, QtGui.QLabel('layout'))
					self.setStyleSheet('background-color:green')

		w = self.openCloseButtons = openCloseButtonsWidget(self)
		self.openCloseButtons.button_reopen_note = w.reopen_note
		self.openCloseButtons.button_close_note  = w.close_note
		self.openCloseButtons.button_add_note    = w.add_note

	def _build_editbox(self):
		self.__debug('')
		noteEditArea = note_edit.NoteEditArea(self, self.config_page, self)
##		box.DADDY = self
##		QtGui.QScrollArea(self)
##		kukfitte(box, self)
		self.editAreaLayout.addWidget(noteEditArea)
		noteEditArea.signal_request_reload.connect(self.reload)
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

		if RELOAD: reload(sidepanel_scratch)

		view = self.GRID.view()
		view.blockSignals(True)
		view.clearSelection()
		view.blockSignals(False)

		self.edit_area.add_note()


	def close_note(self):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_close_note(self)


	def open_note(self):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.PANEL_open_note(self)


	def reload(self, current_note_id=None, caller=''):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch.reload_all(self, current_note_id)


	def _add_bottom_shit(self):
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

	def _show_hide_closed_notes(self, on_off):
		if RELOAD:reload(sidepanel_scratch)
		sidepanel_scratch .PANEL_show_hide_closed_notes(self, on_off)


	def _set_show_closed_notes_visibility(self, on_off):
		if self.config_page['page_type']=='Note':
			on_off = False
		self.show_closed_notes_checkBox.setVisible(on_off)

	def _on_reply_saved(self, note_id, reply_id, caller=''):
		self.reload(note_id, caller=caller+'>_on_reply_saved')
##		self._after_parent_grid_selection_changed()

	if CONFIG.SET_FOCUS_NOTE_GRID:
		def set_focus_to_grid(self):
			print 'focus', self.GRID.CONTROLLER.VIEW
			self.GRID.CONTROLLER.VIEW.setFocus()

class NoteGrid(grid.Grid):
	__debug = register_logger(_LOGNAME+'.NoteGrid').debug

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

	app = QtGui.QApplication([])
	note_widget = NoteWidget(parent=None, config_page=config_page, DEMO=1)
	note_widget.resize(400, 800)
	note_widget.setWindowTitle('Notes')
	applyScheme(note_widget)
	note_widget.show()
	app.exec_()
