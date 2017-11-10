#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import print_function

import time, sys, warnings
from datetime import datetime

import qshot
from qshot import sdict
from qshot.qt import QtCore, QtGui, Qt
from qshot.sql.model import Note
import qshot.api.note as api_note
import qshot.config as CONFIG
import qshot.configg.gui as qgui
import qshot.entities.note.note_edit as note_edit

from qshot.loggers import register_logger
import qshot.entities.note.__init__ as note_init
import qshot.entities.note.note_widgets as note_widgets
import qshot.gui.pages.entity_grid as grid
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.entities.note as _note
import qshot.entities.note.note_sidepanel__refactor as fuckfactor

BUTTONS_BOTTOM = ['button_screenGrab', 'button_toolsMenu']

QGROUPS = False
if QGROUPS:
	_widgetOrQGroup = note_widgets._widgetOrQGroup_GROUP
else:
	_widgetOrQGroup = note_widgets._widgetOrQGroup_WIDGET

from qshot.loggers import register_logger
_LOGNAME = note_init.get_logname(__file__)
LOG = register_logger(_LOGNAME).debug

DEBUG_COLORS = False

def qvBoxLayout(parent, objectName):
	lay = QtGui.QVBoxLayout(parent)
	lay.setObjectName(objectName)
	return lay

class NoteWidget(note_widgets._NoteWidget):
	signal_note_saved = QtCore.Signal(list, str)
	signal_note_closed = QtCore.Signal(list, str)
	signal_note_opened = QtCore.Signal(list, str)

	note_signal = QtCore.Signal(str, object)

	log = register_logger(_LOGNAME+'.NoteWidget')
	log.debug2 = log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, parent, APPX, config_page, DEMO=False):
		self.log.info('')
		super(NoteWidget, self).__init__(parent)
		self.NoteApp = qshot.connect_to_app('NoteWidget', self, APPX)

		self.name = config_page['name']+'/NoteWidget'
		self.setObjectName(self.name+'-kwu78')

		import qshot.entities.note.note_application as note_application
		isinstance(self.NoteApp, note_application.NoteApplication)

		self.DICT = self.__dict__
		self.widgets = sdict()
		self.state = ''
		#self.context.entity = None
		self.DEMO = DEMO
		self.config_page = config_page

		self.mainLayout = qvBoxLayout(self, 'mainLayout')
		#if qgui.note_space:
		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.setLayout(self.mainLayout)
		self.build()

	def __LOAD(): pass


	def loadNotePanel2(self, context):
		self.log.info('LOAD %s' % context)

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

##		# Show warning if unsaved changes, and save before this method continues.
##		self.box.checkForUnsavedChanges()

		# Now start the actual loading
		self._setHeaderTitle(context.entity_type, context.entity) # maybe after setting entity?

		#self.setEntity(context)
		# only for debug, the code gets the context from the app (that's the plan
		# at this point, anyway)
		self._CONTEXT = context
		self.box._CONTEXT = context

		# Populate the StepCombo
		# FIXME- move to Form class
		self.edit_area.fillStepCombo(context.entity)
		self.edit_area.gui.xx_label_enity.setText(context.entity_type)
		self.edit_area.gui.f_entity_id.setText('%05d' % context.id)

		if not context.entity:
			self.box.set_create_note_mode('no_entity', 'NoteWidget.load 1')
			return
##		notes = context.notes
##		if notes:
##			if context.current_note:
##				self.GRID.load_notes(notes)
##			else:
##			#self.showhide_all('load>clear')
		self.box.gui.f_task_id.setText(str(context['id']))

	@property
	def context(self):
		return self.NoteApp.context

	def notes(self):
		return self.NoteApp.context.notes(self.showClosed())


	def _setHeaderTitle(self, link_type, linked_entity):
		self.log.debug2('')
		label = self.headerWidget.titleLabel
		if link_type == 'Task':
			# fottland request 2014-09-18
			name = '_'.join(linked_entity['code'].split('_')[:-1])
			label.setText("Notes on %s \n'%s'" \
			              % (linked_entity['link_type'], name))
		elif link_type == 'Note' and linked_entity:
			label.setText("Notes on %s \n'%s'" % (linked_entity['linked_entity_type'],
		                                          linked_entity['link_code']))
		elif not link_type and not linked_entity:
			label.setText('')
		elif not linked_entity:
			label.setText('no linked_entity')
		elif linked_entity['entity_type'] == 'Cut':
			label.setText("Notes on shot \n'%s'" % (linked_entity['shotname']))
		else:
			label.setText("Notes on %s \n'%s'" % (linked_entity['entity_type'],
			                                      linked_entity['code']))



	def __actions(self): pass

	def add_note(self):
		"""Set gui mode to CreateNew (hide some and show other widgets)"""
		self.log.debug('')
		if not self.isVisible() or self.width() < 40 and not self.context.entity:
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

		if not self.context.entity:
			typ = self.config_page['page_type'].lower()
			a_an = ('a','an')[any([typ.startswith(x) for x in ('a','e','i','o')])]
			QtGui.QMessageBox.critical(self, "Nothing selected",
						               'Please select %s %s before creating a note' % (a_an, typ),
						               QtGui.QMessageBox.Ok)
			return

		self.headerWidget.titleLabel.setText(
			"Create Note on %s \n'%s'" % (self.context.entity['entity_type'],
				                          self.context.entity['code']))

		view = self.GRID.view()
		view.blockSignals(True)
		view.clearSelection()
		view.blockSignals(False)

		self.edit_area.add_note()


##	def closeNote(self, notedata): # 2.5/3.0 sync 2015-09-03
##		self.log.debug('')
##		self.NoteApp.close_note()
####		self.reloadNotes(note['id'], 'NoteWidget.closeNote')
##
##		# emit signal_note_closed. If this is the main Note page, it will be
##		# picked up by note_page.Page. _onNoteOpenCloseSave()
##		##self.signal_note_closed.emit([note['id']], 'NoteWidget.closeNote')
##
### 2015-09-01: This doesn't work
####		if self.box._note_values:
####			if self.config_page.get('page_type') == 'Ticket':
####				self.topLevelWidget().current_page().reload()
####			else:
####				self.signal_note_closed.emit([self.box._note_values['id']], 'PANEL_close_note')
####		else:
####			# probably last note closed
####			self.signal_note_closed.emit([], 'PANEL_close_note')
##	close_note = closeNote
##
##
##	def openNote(self): # 2.5/3.0 sync 2015-09-03
##		self.log.debug('')
##		note = self.NoteApp.open_note()
##		#self.reloadNotes(note['id'], 'NoteWidget.openNote')
##		#self.signal_note_opened.emit([note['id']], 'NoteWidget.openNote')


	def reloadNotes(self, current_note_id=None, caller=''): # 2.5/3.0 sync 2015-09-03
		self.NoteApp.refresh_context()
##		"""Called by
##
##		NoteWidget.reload()
##		##NoteWidget.closeNote()
##		##NoteWidget.openNote()
##		NoteWidget.toggleShowClosedNotes()
##		noteEditArea.signal_request_reload signal
##		"""
##		# Eh sometimes passing current_note_id and sometimes not. Partly using it
##		# for reselecting not, and partly for something else. Gotta claen
##
##		# This reloads entire NoteGrid, which might be overkill - closeNote(),
##		# for example already does a db request for the note that is being saved.
##		# but reloading everything helps us know for sure that everything is
##		# correct, so leave it for now.
##		self.log.info('reloadNotes %s'%current_note_id)
##
####		# This is called after saving
####		if self.config_page['page_type']=='Note':
####			# When in NoteWidget on Note page, reload hidden Note SidePanel grid and
####			# select same same row; so that saved note is loaded in form.
####			# Original comment here said reload 'after saving Reply' - no idea what
####			# that means
####			import qshot.sql.model as m
####			current_note = Note.find_one(Note.id==current_note_id,
####						                 joinedload=['replies'])
####			#self.GRID.load([current_note.extract()])
####			self.GRID.load_notes(notes, selectRows=current_note_id)
####			# removed 2.3.9 2015-09-01:
####			## self.GRID.select_rows_by_id([current_note_id])
####			return
##
##		# just fetch all notes again
##		# tightly coupled hackshit
##		if current_note_id == -1:
##			print 'no_value break 989797' # breakpoint 2015-09-01
##		if current_note_id in (-1, qshot.NO_VALUE):
##			current_selection = self.GRID.view2().getSelected() # breakpoint 2015-09-01
##			if current_selection:
##				current_note_id = current_selection[0].sourcedata['id']
##			else:
##				current_note_id = None
##
##		if self.config_page.get('page_type') == 'Ticket':
##			return
##
##		self.NoteApp.refresh_context()
##		self.setBusy(False)
##
##		# todo: What if reloading after closing notes and closed notes aren't
##		# visible. Select next in list?

	def setBusy(self, state):
		if state:
			self.setUpdatesEnabled(False)
			self.setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(1000, lambda: self.setBusy(False))
		else:
			self.setUpdatesEnabled(True)
			self.setCursor(Qt.ArrowCursor)


	def clearNotes(self, caller=''):
		self.log.debug('')
		self.GRID.ENTITY_LIST2 = None
		self.GRID.view2().clear()
##		self.setNoNote()
##
##	def setNoNote(self):
		self.headerWidget.titleLabel.setText(' ')
		self.box.clearNoteEdit()

	def __build(): pass

	def build(self): # gui
		self.log.debug('')
		self.headerWidget = NotePanelHeader(self)
		if DEBUG_COLORS:
			self.headerWidget.setStyleSheet('background:pink')
			self.setStyleSheet('background:grey')
			self.headerWidget.setStyleSheet('background:yellow')

		self.GRID = self._build_grid()

		if self.config_page['page_type'] != 'Note':
			splitterTopFrame = note_widgets._NoteWidget(self)
			splitterTopFrame.setObjectName(self.name+'/splitterTopFrame-2393h')
			splitterTopLayout = qvBoxLayout(None, 'splitterTopLayout')
			splitterTopFrame.setLayout(splitterTopLayout)
			splitterTopLayout.addWidget(self.headerWidget)
			splitterTopLayout.addWidget(self.GRID.CONTROLLER.gridView)
			splitterTopFrame.setContentsMargins(0,0,0,0)
			splitterTopLayout.setContentsMargins(0,0,0,0)
			if DEBUG_COLORS:
				splitterTopFrame.setStyleSheet('background-color:orange')

			cb = note_widgets.ClosedNotesCheckBox('Show Closed Notes')
			self.show_closed_notes_checkBox = cb
			cb.setObjectName(self.name+'/show_closed_notes_checkBox-292n')
			cb._alwaysHide = self.config_page['page_type'] == 'Note'
			cb.clicked[bool].connect(lambda *x: self.note_signal.emit('toggle_show_closed',{}))
			cb.setFocusPolicy(Qt.NoFocus)
			splitterTopLayout.addWidget(cb)

##		self.edit_area = self.box = self._build_editbox()
		self._build_editbox()

		self.widgets['edit_area'] = self.edit_area

		self.newNoteBox = fuckfactor.NewNoteBox(self, None, None)
		self.newNoteBox.enterKeyPressed.connect(lambda: self.box.save_note(creating_new2=True))
		self.newNoteBox.subjectEdited.connect(lambda x: self.edit_area._setStepFromSubject(x))
		self.newNoteBox.setObjectName(self.name+'/NewNoteBox-2d92n')
		self.box.gui._mainWidget.layout().insertWidget(0, self.newNoteBox)
		self.edit_area.set_create_note_mode('no_entity', 'NoteWidget.build')

##		for thing in (self.__dict__, self.box, self.box.gui, self.widgets):
##			thing.update({
##			    'newNote_subject': self.newNoteBox.f_subject,
##				'newNote_content': self.newNoteBox.f_content})

		if self.config_page['page_type'] == 'Note':
			self.mainLayout.addWidget(self.headerWidget)
			self.mainLayout.addWidget(self.edit_area)
		else:
			self.splitter = note_widgets._Splitter(self)
			self.splitter.GRID = self.GRID.CONTROLLER.gridView
			self.splitter.setOrientation(QtCore.Qt.Vertical)
			self.mainLayout.addWidget(self.splitter)

			self.splitter.addWidget(splitterTopFrame)
			self.splitter.addWidget(self.widgets['edit_area'])
			self.splitter.setStretchFactor(1,100)

		self.GRID._setupMenus(self.box, callback=self.edit_area.updateNote)
		#self.GRID.stepStatusTypeChanged.connect(
		#    lambda k,v: self.edit_area.updateNote(k,v, 'gridMenu'))

	def showClosed(self):
		return self.show_closed_notes_checkBox.isChecked()

	def _build_header(self): # gui
		self.log.debug('')
		self.headerWidget = NotePanelHeader(self)
		self.mainLayout.addWidget(self.headerWidget)


	def _build_grid(self): # gui
		self.log.debug('')
		args = dict(DADDY          = self,
				    APPX           = self.NoteApp,
				    parent_widget  = self,
				    page_type      = 'Note',
				    projectname    = 'bolla',
				    name           = 'TaskNotes',
				    gridConfig     = {
				        'showGridLines': False,
				        'fiskeFett': 3242342,
				        'junior': True}
				    )
		self.GRID = NoteGrid(**args)
##		self.GRID.HACK_SHOW_CLOSED_NOTES = False
##		self.GRID.HACK_ON_LOAD_CALLBACK = self._refreshClosedNotesCheckbox

		#self.GRID._buildGrid()
		self.GRID.view().header().hide()
		self.GRID.view().setUniformRowHeights(False)
		#self.GRID.view().setStyle-Sheet('border: 1px solid rgb({0},{0},{0});'.format(50))
		self.GRID.CONTROLLER.gridView.setSelectionMode(
			QtGui.QAbstractItemView.SingleSelection)

		self.GRID.signal_gridSelectionChanged.connect(self.gridSelectionChangedSlot)
		self.widgets['grid'] = self.GRID
		return self.GRID


	def _build_editbox(self): # gui
		self.log.debug2('')
		self.form = note_edit.NoteFormController(self, self.NoteApp,
				                                 daddy=self, config_page=self.config_page)
		self.edit_area = self.box = self.form._form

		#noteEditArea = note_edit.NoteEditArea(self, self, self.config_page,
		#                                      self.NoteApp, self.widgets)
		self.form._form.signal_request_reload.connect(lambda *x: self.reloadNotes(*x))
		#return noteEditArea

	def __slots(): pass

	def _on_hotkey_pressed(self, hotkey):
		self.log.debug(hotkey)
		if hotkey=='Ctrl+S':
			self.form._saveSomething()
		if hotkey=='Ctrl+N':
			self.add_note()
		if hotkey=='Ctrl+K':
			self.close_note()
		if hotkey=='Ctrl+R':
			self.box.add_reply()
		if hotkey=='Ctrl+E':
			self.box.gui.f_subject_edit.setFocus(True)
		if hotkey=='Ctrl+G':
			self.set_focus_to_grid()
		if hotkey=='Ctrl+D' and CONFIG.IS_DEV:
			reply = QtGui.QMessageBox.question(self,
						                       'Did  you mean to press Control-S',
						                       'Do you want to duplicate the selected note? NOT IMPLEMENTED!',
						                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						                       QtGui.QMessageBox.No)


	def gridSelectionChangedSlot(self, view, rows):
		if hasattr(self, 'loadingGrid_blockSignals'):
			self.log.warn('loadingGrid_blockSignals')
			return

		if not rows:
			return
		if len(rows)==1:
			if isinstance(rows[0], QtCore.QModelIndex):
				note = rows[0].internalPointer()
##				self.box.load_note_in_form(row.sourceData())
			else:
##				self.box.load_note_in_form(rows[-1]['sourcedata'])
				note = rows[0].sourcedata
		else:
			# This isn't supposed to happen when selecting in the NotePanel, but
			# multiselection is allowed on the the Note page. Display the last
			# selected note, since usually the user will be dragging downwards
			note = rows[-1].sourcedata
##		else:
##			self.clearNotes('PANEL__after_paren t_grid_selection_changed') #  breakpoint
		self.note_signal.emit('set_current_note', note)


	def _refreshClosedNotesCheckbox(self, closed_notes_count):
		self.log.debug2('')
		if hasattr(self, 'show_closed_notes_checkBox'):
			# closed notes checkBox is not visible in Note page's panel
			self.show_closed_notes_checkBox.setText(
				'Show %i closed note%s' % (closed_notes_count, ['','s'][closed_notes_count>1]))

			# Make sure the Show closed notes checkBox is visible.
			# It was being hidden by showhide_all() when all notes are closed
			self.show_closed_notes_checkBox.setVisible(True)

	def __state(): pass

	def toggleShowClosedNotes(self, on_off):
		self.log.debug('')
##		self.GRID.HACK_SHOW_CLOSED_NOTES = on_off
		self.reloadNotes(caller='PANEL_show_hide_closed_notes')

##	def _on_reply_saved(self, note_id, reply_id, caller=''):
##		self.log.debug('')
##		self.reloadNotes(note_id, caller='signal_reply_saved')

	def set_focus_to_grid(self):
		self.log.debug('')
		self.GRID.CONTROLLER.VIEW.setFocus()

	def _debug_info(self, detailed=True):
		errlog = {
		    'ERRLOG:parent_page':     self.NoteApp.page(),
		    'ERRLOG:parent_project':  self.NoteApp.page().projectname,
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
		layout.setContentsMargins(0,0,0,0)

		self.titleLabel = note_widgets.EllideLabel(self)
		self.titleLabel.setText('')
		self.titleLabel.setFixedHeight(30)
		self.titleLabel.setAlignment(Qt.AlignCenter)

		self.setStyleSheet('font-size:14px;font-weight:bold')

		self.tearoffButton = QtGui.QPushButton('')
		self.tearoffButton.setFixedSize(QtCore.QSize(20,20))
		self.tearoffButton.setFlat(True)
		self.tearoffButton.setIcon(qicons.gui.open_in_new_window.QIcon)
		self.tearoffButton.hide() # not working

		layout.addWidget(self.titleLabel)
		layout.addWidget(self.tearoffButton)


import qshot.config as qshotConfig
class NoteGrid(grid.PageGrid):
	log = register_logger(_LOGNAME+'.NoteGrid')
	log.debug2 = log.debug if _note.LOTSALOG else lambda x: x

	def __init__(self, *args, **kwargs):
		super(NoteGrid, self).__init__(*args, **kwargs)
		kwargs['gridConfig']['focusShit'] = False # 3.0

		# doesnt work:
		v = self.view2()
		v.verticalScrollBar().setSingleStep(1);
		v.setVerticalScrollMode(
		    QtGui.QAbstractItemView.ScrollPerPixel)
		v.mousePressed.connect(self._mousePressed)

	def _getColumns(self):
		"""Hack: Note panel and page have different columns visible"""
		colConfig = super(NoteGrid, self)._getColumns()
		colConfig.columns_by_name['project_entity']['hidden'] = True
		return colConfig

	def _setupMenus(self, box, callback):
		# Nice rightclick menus for changing status type step from the grid
		self.menu_type = note_widgets.ButtonMenu(box, 'type',  'Task')
		self.menu_type.menuValueChanged.connect(callback)

		self.menu_step = note_widgets.ButtonMenu(box, 'step',  'Task')
		self.menu_step.menuValueChanged.connect(callback)

		self.menu_status = note_widgets.ButtonMenu(box, 'status',  'Task')
		self.menu_status.menuValueChanged.connect(callback)

	def loadNotesGrid2(self, notes, current_note):#, selectDefaultRow=False, selectRows=None):#, blockSignals=False
		"""Called from App.set_context() ONLY"""
		self.log.debug('')
		assert notes
##		if not context:
##			#self.CONTROLLER.clear()
##			#return
##			raise qshot.ArgumentError('context is None')
##
##		notes = context.notes if showClosedNotes else context._open_notes
##		closed_notes_count = 0
##		filtered_notes = []
##		for i, note in enumerate(context.notes):
##			# very very hacky!
##			# cant remember what it's for - 2016-08-19
##			if note['closed']:
##				closed_notes_count += 1
##				if not self.HACK_SHOW_CLOSED_NOTES:
##					continue
##			filtered_notes.append(note)

##		self.HACK_ON_LOAD_CALLBACK(len(context._closed_notes))##closed_notes_count) # show closed notes checkbox

		self.ENTITY_LIST2 = notes
		self.LOADER.fillGrid(notes, caller='NONONONONONO.grid_load')

		if current_note:
			self.select_rows_by_id(ids=[current_note['id']],
			                       emit_selection_changed=False,
			                       highlight=False)
			self.selectLastRow(current_note['id'])


	def selectLastRow(self, current_note_id):
		# Select LAST row if it is the current note.
		# Somehow can't get QGrid's select row command to scroll correctly down
		self.log.debug('')
		view = self.view2()
		rows = view.getRows(indexes=True)
		if not rows:
			return None
##		#activeRows = [row for row in rows \
##		#              if not rows[0].internalPointer().getCell('closed').get('value')]
##		#if activeRows:
##		# this will emit the signal that will then clear the grid
##		# when grouping is on. Obscure shit
		isGrouping = view.CONTROLLER.gridConfig.get('grouping_NEW_CONFIG') is not None
		if len(rows) > 1:
			lastItem = rows[-1].internalPointer()
			if lastItem._sourceData_['id']==current_note_id:
				view.selectRows([rows[-1]], blockSignals=isGrouping,
				                caller='NoteGrid.selectLastRow')
				scroll = view.verticalScrollBar()
				view.verticalScrollBar().setValue(scroll.maximum())
				scroll.height()
		return rows[-1]


	def _mousePressed(self, event):
		"""Show the status and type menus if clicking in the icon area of the row"""
		v = self.view2()
		selectedIndexes = self.CONTROLLER.selectedIndexes()
		if not selectedIndexes:
			return
		x,y = event.x(), event.y()
		clickRect = (0,5,20,18)
		localPos = v.mapFromGlobal(event.pos())
		pos = v.viewport().mapToGlobal(event.pos())
		visualRect = self.view2().visualRect(selectedIndexes[0])

		is_in_upper_part_of_row = (event.pos().y() >= visualRect.y()
			                       and event.pos().y() <= visualRect.y() + 20)
		if is_in_upper_part_of_row:
			clickRight = 47 if v.verticalScrollBar().isVisible() else 27
			if v.width()-x < clickRight:
				# clicking right side of cell - show type menu
				self.menu_type.exec_(pos)
			elif v.width()-x < clickRight + 20:
				# clicking right side of cell - show type menu
				self.menu_status.exec_(pos)
			elif x <= 20:
				data = v._underCursor['data']._rowSourceData

				#import qshot.qt
				#import qshot.entities.note.note_widgets as note_widgets
				#if self.menu_step and not qshot.qt.isdeleted(self.menu_step):
				#	self.menu_step.deleteLater()
				#self.menu_step = note_widgets.ButtonMenu(self.menuParent, what='step', button=None,
				#	                                     page_type=data['linked_entity_type'],
				#	                                     projectname=data['projectname'])
				from qshot import config_tasks
				steps = config_tasks.get_steps3(data['linked_entity_type'],
				                                data['projectname'])
				self.menu_step.refreshStepMenu(steps, data['step'])
				self.menu_step.exec_(pos)
