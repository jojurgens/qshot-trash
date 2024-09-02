from __future__ import print_function

import sys
import qshot
from qshot import sdict
from qshot.qt import QtGui, QtCore, Qt, QtWidgets as QtWdg # type: ignore
import qshot.qt.qtwidgets2 as qtw
import qshot.qgrid.constants as qgconst
import qshot.config.tasks as config_tasks
import qshot.gui.pages.entity_grid as grid
import qshot.entities.note.__init__ as note_init
from qshot.entities.note import Constants as c
import qshot.entities.note.note_edit as note_edit
import qshot.entities.note.widgets.new_note as new_note
import qshot.entities.note.widgets.crap as crap_widgets
import qshot.entities.note.widgets as note_widgets
import qshot.entities.note.widgets.text

BUTTONS_BOTTOM = ['button_screenGrab', 'button_toolsMenu']

from qshot import loggers
_NOTES_LOGNAME = note_init._getLogName(__file__)

DEBUG_COLORS = False

if qshot.TYPE_CHECKING:
	from qshot.gui.pages.tabs.tabpanels import NoteTab
	from qshot.entities.note.note_application import NoteGuiApp
	from qshot.gui.pages.page_config import PageConfig

def qvBoxLayout(parent, objectName):
	lay = QtGui.QVBoxLayout(parent)
	lay.setObjectName(objectName)
	return lay

class NoteWidget(crap_widgets._NoteWidget):
	"""

    The whole gui area NoteApp.window. When used in a panel, it has a qsplitter
    with note grid on top, edit form below. In main Note page, it's only the
    edit form. ::


        QSplitter
            top
               headerWidget : NotePanelHeader
               noteGrid.gridView : _qgrid.TreeView
            bottom
                form : NoteFormController
                (box/edit_area = form._form : NoteForm)

    Inited by `NoteGuiApp.build()`::

        NoteGuiApp.NoteWidget.NoteFormController
        self      .window     .form
	"""
	signal_note_saved = QtCore.Signal(list, str)
	signal_note_closed = QtCore.Signal(list, str)
	signal_note_opened = QtCore.Signal(list, str)

	note_signal = QtCore.Signal(str, object)

	_log = loggers.getLogger(_NOTES_LOGNAME+'.NoteWidget')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def clearNotes(self):
		self._log.warn('clearNotes not implemented')

	def __init__(self, parent, APPX, config_page, DEMO=False):
		# type: (NoteTab, NoteGuiApp, PageConfig) -> None
		self._log.info('Build NotePanel')
		super(NoteWidget, self).__init__(parent)

		self.NoteApp = qshot.connect_app2018(self, APPX, 'NoteWidget')
		qshot.qt.setStrictObjectName(self, config_page['objectName2018']+'/NoteWdg')

		self.DICT = self.__dict__
		self.widgets = sdict()
		self.state = ''
		self.DEMO = DEMO
		self.config_page = config_page

		self.mainLayout = qvBoxLayout(self, 'mainLayout')
		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.setLayout(self.mainLayout)
		self.buildPanel()

	def __LOAD(self): pass

	def loadNotePanel2(self, context):
		self._log.info('LOAD %s' % context)
		# Check visibility state of panel. If it's been hidden because
		# nothing was selected in main grid, we want to show it again.
		# On the other hand, it may be hidden because user has minimized panel
		# or selected another tab, in which case we won't do anything.
		if 'rv/bin' not in sys.executable.replace('\\','/').lower()\
		   and (not self.isVisible() and self.state!='hidden'\
				or self.width()==0):
			self._log.debug('note rightPane hidden; cancel load')
			return

		# Set header text - eg 'Notes on shot s001'
		self.headerWidget.setText(context.entity_type, context.entity) # maybe after setting entity?

		# only for debug, the code gets the context from the app (that's the plan
		# at this point, anyway)
		self._CONTEXT = context
		self.box._CONTEXT = context

		# debug widgets
		if hasattr(self.edit_area.gui, 'f_entity_id'):
			self.edit_area.gui.xx_label_enity.setText(context.entity_type)
			self.edit_area.gui.f_entity_id.setText('%05d' % context.id)

		if not context.entity:
			self.box.set_create_note_mode('no_entity', 'NoteWidget.load 1')
			return
		if hasattr(self.box.gui, 'f_task_id'):
			self.box.gui.f_task_id.setText(str(context['id']))

	@property
	def context(self):
		return self.NoteApp.context

	def notes(self):
		return self.NoteApp.context.notes(self.showClosed())

	def __actions(self): pass

	def add_note(self):
		"""Set gui mode to CreateNew (hide some and show other widgets)"""
		self._log.debug('')
		if not self.isVisible() or self.width() < 40 and not self.context.entity:
			QtGui.QMessageBox.warning(self, "This is a stupid bug",
			                          'Note panel not visible',
			                          QtGui.QMessageBox.Ok)
			return

		if self.config_page['page_type']=='Note':
			QtGui.QMessageBox.critical(self, 'Error',
			        ('Notes cannot be added from the main Note page, because \n'
			         'they have to be connected to a Shot, Asset, Task etc.\n\n'
			         'Please go to the page for the item you want to add a Note to,\n'
			         'and do it there'),
			        QtGui.QMessageBox.Ok)
			return

		if not self.context.entity:
			typ = self.config_page['page_type'].lower()
			a_an = ('a','an')[any([typ.startswith(x) for x in ('a','e','i','o')])] # a thing, an otter
			QtGui.QMessageBox.critical(self, "Nothing selected",
			            'Please select %s %s before creating a note' % (a_an, typ),
			            QtGui.QMessageBox.Ok)
			return

		self.headerWidget.titleLabel.setText(
			"Create Note on %s \n'%s'" % (self.context.entity['entity_type'],
				                          self.context.entity['code']))
		view = self.noteGrid.view3()
		view.blockSignals(True)
		view.clearSelection()
		view.blockSignals(False)

		self.edit_area.add_note()

	def reloadNotes(self, current_note_id=None, caller=''): # 2.5/3.0 sync 2015-09-03
		self._log.debug('')
		self.NoteApp.refresh_context()

	# todo: What if reloading after closing notes and closed notes aren't visible.
	# Select next in list?

	def setBusy(self, state):
		self._log.nag('')
		if state:
			self.setUpdatesEnabled(False)
			self.setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(1000, lambda: self.setBusy(False))
		else:
			self.setUpdatesEnabled(True)
			self.setCursor(Qt.ArrowCursor)

	def clearWholeShit(self, caller=''):
		# Hack: loadingGrid_blockSignals prevents NoteWidget._onGridSelectionChanged()
		#       from firing set_current_note so that we end up with multiple calls
		# FixMe: Move this dowenstairs
		self._log.debug('No notes - clear grid and form')
		self.loadingGrid_blockSignals = True
		self.noteGrid._clearGrid()
		self.box.clearNoteEdit(force_refresh_gui=True, caller='clearWholeShit')
		self.headerWidget.setText('','')
		self.box._hideAttachmentPreviews()
		del(self.loadingGrid_blockSignals)

	def clearNotes(self, caller=''):
		self._log.nag('')
		self.form.checkForUnsavedChanges()
		# Eh, something silly with the force_refresh_gui argument to clearNoteEdit
		# Not completely sure how it was meant to work, so just clear context now
		self.NoteApp.clear_context()
		self.clearWholeShit(caller)

	def __build(self): pass

	def buildPanel(self): # gui
		"""
        mainLayout # added by self.__init__
        splitter : ToggleOrientationSplitter
            QVBoxLayout
               headerWidget : NotePanelHeader
               splitterTopFrame : _NoteWidget
               splitterTopLayout : VBoxLayout
                   checkBoxesBelowGrid : HBoxLayout
                       show_closed_notes_checkBox
                       show_shotnotes_checkBox
               noteGrid.gridView : _qgrid.TreeView
            form : NoteFormController
            box/edit_area = form._form : NoteForm
		"""
		self._log.debug('')
		self.headerWidget = qshot.entities.note.widgets.text.NotePanelHeader(self)
		if DEBUG_COLORS:
			self.headerWidget.setStyleSheet('background: yellow')
			self.setStyleSheet('background: lightgreen)')
			self.setContentsMargins(20,20,20,20)

		self.noteGrid = self._build_grid()
		pageType = self.config_page['page_type']

		def buildTopArea():
			objName = self.objectName()
			with crap_widgets._NoteWidget(
				self,
				objectName = objName+'/splitterTopFrame-2393h',
				contentsMargins = (20,20,20,20) if DEBUG_COLORS else (0,0,0,0),
				styleSheet = 'pink' if DEBUG_COLORS else '',
				toolTip = 'splitterTopFrame : _NoteWidget' if DEBUG_COLORS else '',
			) as splitterTopFrame:

				with qtw.VBoxLayout(
					objectName = objName+'/splitterTopLayout',
					contentsMargins = (0,0,0,0)
				) as splitterTopLayout:

					if DEBUG_COLORS:
						splitterTopFrame.setStyleSheet('background-color: rgb(70, 95, 57)')

					splitterTopLayout.addWidget(self.headerWidget)
					splitterTopLayout.addWidget(self.noteGrid.gridView)

					with qtw.HBoxLayout(
						contentsMargins=(0,0,0,5),
						parentLayout=splitterTopLayout
					) as checkBoxesBelowGrid:

						self.show_closed_notes_checkBox = note_widgets.ClosedNotesCheckBox(
							self, text = 'Show Closed Notes',
							objectName = objName+'/show_closed_notes_checkBox-292n',
							clicked = lambda x: self.note_signal.emit(
								c.TOGGLE_SHOW_CLOSED, {'state': x}
							),
							focusPolicy = Qt.NoFocus,
							parentLayout = checkBoxesBelowGrid
						)
						self.show_closed_notes_checkBox._alwaysHide = pageType == 'Note' # redundant!

						checkBoxesBelowGrid.addItem(QtGui.QSpacerItem(
							1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum
						))

						if pageType in ('Sequence', 'Version', 'PlayItem', 'DeadJob'):
							self.show_shotnotes_checkBox = qtw.CheckBox(
								self,
								text = 'Show Shot Notes',
								toolTip = (
									'Show notes on all shots in sequence,'
								   ' together with notes on selected sequence'
								   if pageType=='Sequence'
								   else 'Show all notes on the shot this version belongs to'
								),
								objectName = objName+'/show_shotnotes_checkBox-292n',
								clicked = lambda x: self.note_signal.emit(
									c.TOGGLE_SHOW_SHOTNOTES, {'state': x}
								),
								focusPolicy = Qt.NoFocus,
								parentLayout = checkBoxesBelowGrid
							)
			return splitterTopFrame

		if pageType != 'Note': # Build the top area with note navigation grid. We skip that on ethe Note page
			splitterTopFrame = buildTopArea()

		self._build_editbox()
		self.widgets['edit_area'] = self.edit_area

		with new_note.NewNoteBox(
			parent = self,
			noteApp18 = self.NoteApp,
			oldTitleEdit = None,
			oldContentWidget = None,
		) as self.newNoteBox:
			self.newNoteBox.enterKeyPressed.connect(lambda: self.box.saveNote())
			self.newNoteBox.subjectEdited.connect(lambda x: self.edit_area._setStepFromSubject(x))
			self.newNoteBox.pasteImageOnUnsavedNote.connect(self.pasteImageOnUnsavedNote)
			self.newNoteBox.setObjectName(self.objectName()+'/NewNoteBox-2d92n')
			self.box.gui._mainWidget.layout().insertWidget(0, self.newNoteBox)
			self.edit_area.set_create_note_mode('no_entity', 'NoteWidget.build')

		if pageType == 'Note':
			self.mainLayout.addWidget(self.headerWidget)
			self.mainLayout.addWidget(self.edit_area)
			self.noteGrid.gridView.hide()
		else:
			self.splitter = crap_widgets.ToggleOrientationSplitter(
				self, self.NoteApp, self.objectName()+'/splitter', Qt.Vertical
			) ## stretchFactoqr = (1,100))
			self.mainLayout.addWidget(self.splitter)

			self.splitter.addWidget(splitterTopFrame)
			self.splitter.addWidget(self.widgets['edit_area'])
			self.splitter.orientationChanged.connect(self.orientationChanged)
			if self.splitter.orientation()==Qt.Horizontal:
				self.orientationChanged(Qt.Horizontal, resize=False)
			self.headerWidget._setupToggleOrientationButton(self.splitter)

		self.noteGrid._setupMenus(self.box, callback=self.edit_area.updateNote)

	def orientationChanged(self, orientation, resize=True):
		pass

	def pasteImageOnUnsavedNote(self):
		self.NoteApp.show_warning('Cannot paste images on a note until it has been saved')

	@property
	def grid(self):
		qshot.RAISE_HELL('NoteWidget.grid is deprecated')
		return self.noteGrid

	def showClosed(self):
		self._log.debug('')
		return self.show_closed_notes_checkBox.isChecked()

	def _build_grid(self):
		self._log.debug('')
		args = dict(DADDY          = self,
				    APPX           = self.NoteApp,
				    parent_widget  = self,
				    page_type      = 'Note',
				    projectname    = 'bolla',
				    #name           = 'TaskNotes',
		            objectName2018 = self.objectName()+'/grid-e6y',
		            logName        = 'NotePanel',
				    gridConfig     = {
				        'showGridLines': False,
				        'fiskeFett': 3242342,
				        'junior': True}
				    )
		self.noteGrid = NoteGrid(**args)

		#self.noteGrid._buildGrid()
		self.noteGrid.view3().header().hide()
		self.noteGrid.view3().setUniformRowHeights(False)
		self.noteGrid.gridView.setSelectionMode(
			QtGui.QAbstractItemView.SingleSelection)

		self.noteGrid.signal_gridSelectionChanged.connect(self.gridSelectionChangedSlot)
		self.widgets['grid'] = self.noteGrid
		return self.noteGrid

	def _build_editbox(self):
		self._log.nag('')
		self.form = note_edit.NoteFormController(
			self, self.NoteApp,  daddy=self, config_page=self.config_page
		)
		# This is just an INSANE mess, there are TOO many ways leading to Rome
		self.edit_area = self.box = self.form._form
		self.form._form.signal_request_reload.connect(lambda *x: self.reloadNotes(*x))

	def __slots(self): pass

	def _on_hotkey_pressed(self, hotkey):
		self._log.debug(hotkey)
		if hotkey=='Ctrl+S':
			self.form._saveSomething()
		if hotkey=='Ctrl+N':
			self.add_note()
		if hotkey=='Ctrl+K':
			self.close_note()
		if hotkey=='Ctrl+R':
			self.box.add_reply()
		if hotkey=='Ctrl+E':
			self.box.gui.f_subject_edit.setFocus()
		if hotkey=='Ctrl+G':
			self.set_focus_to_grid()
		if hotkey=='Ctrl+D' and qshot.DEBUGMODE:
			QtGui.QMessageBox.question(
				self,
				'Did  you mean to press Control-S',
				'Do you want to duplicate the selected note? NOT IMPLEMENTED!',
				QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				QtGui.QMessageBox.No
			)

	def gridSelectionChangedSlot(self, gridSelectionData):
		if hasattr(self, 'loadingGrid_blockSignals'):
			#qshot.RAISE_HELL('_onGridSelectionChanged - loadingGrid_blockSignals')
			return

		rows = gridSelectionData[qgconst.SL_ROWDATA]
		if not rows:
			self._log.debug('_onGridSelectionChanged - no rows, cancel')
			return

		self._log.debug('')
		self.note_signal.emit('set_current_note', rows[0])

	def _refreshClosedNotesCheckbox(self, closed_notes_count):
		self._log.nag('')
		if hasattr(self, 'show_closed_notes_checkBox'):
			# closed notes checkBox is not visible in Note page's panel
			self.show_closed_notes_checkBox.setText(
				'Show %i closed note%s' % (closed_notes_count, ['','s'][closed_notes_count>1]))

			# Make sure the Show closed notes checkBox is visible.
			# It was being hidden by showhide_all() when all notes are closed
			self.show_closed_notes_checkBox.setVisible(True)

	def __misc(self): pass

	def toggleShowClosedNotes(self, on_off):
		self._log.nag('')
		self.reloadNotes(caller='PANEL_show_hide_closed_notes')

	def set_focus_to_grid(self):
		self._log.nag('')
		self.noteGrid.VIEW.setFocus()

	def _debug_info(self, detailed=True):
		errlog = {
		    'ERRLOG:parent_page':     self.NoteApp.page(),
		    'ERRLOG:parent_project':  self.NoteApp.page().projectname,
		}
		if detailed:
			errlog.update(self.edit_area._debug_info(detailed=False))
		return errlog

	def showPopup(self, message, timeout, parent=None):
		from .widgets import show_popup_message
		show_popup_message(parent or self, '', message, timeout)

	def hidePopup(self):
		self


class NoteGrid(grid.PageGrid):
	_log = loggers.getLogger(_NOTES_LOGNAME+'.NoteGrid')

	def __init__(self, *args, **kwargs):
		super(NoteGrid, self).__init__(*args, **kwargs)
		kwargs['gridConfig']['focusShit'] = False # 3.0

		# doesn't work:
		v = self.view3()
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

	def loadNotesGrid2(self, notes, current_note):
		# Called from App.load_gui() ONLY
		self._log.info('Load %i notes in grid (current note: %i' % (len(notes), current_note['id']))
		assert notes
		self.LOADER.fillGrid(notes, caller='NoteGrid.loadNotesGrid2')

		if current_note:
			self._slectRowsById(ids=[current_note['id']], emitSelectionChanged=False)
		else:
			self.selectLastRow(current_note['id'])

	def selectLastRow(self, current_note_id):
		# Select LAST row if it is the current note.
		# Somehow can't get QGrid's select row command to scroll correctly down
		self._log.debug('')
		view = self.view3()
		indexes = view.getIndexes('NoteGrid.selectLastRow')
		if not indexes:
			return None

		isGrouping = self.gridConfig.get('grouping_NEW_CONFIG') is not None
		if len(indexes) > 1:
			lastItem = indexes[-1].internalPointer()
			if lastItem.itemRowSourceData['id']==current_note_id:
				view.selectRows([indexes[-1]], blockSignals=isGrouping,
				                caller='NoteGrid.selectLastRow')
				scroll = view.verticalScrollBar()
				view.verticalScrollBar().setValue(scroll.maximum())
				scroll.height()

	def _mousePressed(self, event):
		"""Show the status and type menus if clicking in the icon area of the row"""
		self._log.nag('Grid mousePressed - show menu')
		v = self.view3()
		selectedIndexes = self.selectedIndexes()
		if not selectedIndexes:
			return
		x,y = event.x(), event.y()
		clickRect = (0,5,20,18)
		localPos = v.mapFromGlobal(event.pos())
		pos = v.viewport().mapToGlobal(event.pos())
		visualRect = self.view3().visualRect(selectedIndexes[0])

		is_in_upper_part_of_row = (visualRect.y() <= event.pos().y() <= visualRect.y() + 20)
		if is_in_upper_part_of_row:
			clickRight = 47 if v.verticalScrollBar().isVisible() else 27
			if v.width()-x < clickRight:
				# clicking right side of cell - show type menu
				self.menu_type.exec_(pos)
			elif note_init.ENABLE_NOTE_STATUS and v.width()-x < clickRight + 20:
				# clicking right side of cell - show type menu
				self.menu_status.exec_(pos)
			elif x <= 20:
				data = v._underCursor['rowData']
				steps = config_tasks.get_steps(data['linked_entity_type'],
				                                data['projectname'])
				self.menu_step.refreshStepMenu(steps, data['step'])
				self.menu_step.exec_(pos)
