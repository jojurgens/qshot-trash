import time
import pprint
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
from qshot.loggers import get_logname, register_logger
import qshot.entities.note.page.note_menu as note_menu
_LOGNAME = get_logname(__file__)


class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Note'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': note_menu.ViewContextMenu,
	        'GridContextMenuX_module': note_menu
	    },
	    'config': {
	        'auto_load':   True,
	        'has_toolbar': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'has_notes': True,
	        'sidebar_width': 200,
	        'viewLayout_box': False,
	        'viewLayout_card': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical

	def build(self):
		super(Page, self).build()
		self.note_widget._set_show_closed_notes_visibility(False)

		self.GRID.view().setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
		self.toolBar.sig_note_filters_changed.connect(self.load) # deprecate!

##		layout, TAB = self._hacky_sidebar_right_tabs(self.page_layout)
##		import qshot.entities.note.note_edit as note_edit
####		self.note_edit_widget = note_edit.NoteEditArea(self.widget,
####		                                               self.config_page, self)
##		self.page_layout._widget_right.show()
##		TAB.addTab(self.note_edit_widget, 'filla')
##		#self.page_layout.title_label.setFixedHeight(27)

		# amazingly crappy Decreppate or change this. Same thing is done in
		# NoteWidget._add_bottom_shit
##		gui = self.note_edit_widget.gui
##		horizontalLayout = QtGui.QHBoxLayout()
##		gui.verticalLayout_3.addLayout(horizontalLayout)
##
##		gui = self.note_edit_widget.gui
##		gui.f_task_id = QtGui.QLabel()
##		gui.f_task_id.setEnabled(False)
##		horizontalLayout.addWidget(gui.f_task_id)
##
##		label = QtGui.QLabel("   Note id:")
##		label.setEnabled(False)
##		horizontalLayout.addWidget(label)
##
##		gui.f_note_id = QtGui.QLabel("Task id:")
##		gui.f_note_id.setEnabled(False)
##		horizontalLayout.addWidget(gui.f_note_id)
##
##		#label_2.setText("Task id:")
##		gui.f_task_id.setText("?")
##		#label.setText("   Note id")
##		gui.f_note_id.setText("?")


	def reload(self):
		filters = self.sidebar.get_filters('reload')
		#ids = [x['id'] for x in
		self.load(filters=filters)

	def load(self, *args, **kwargs):
		import qshot.entities.note.page.note_page_scratch as scratch
		scratch.load(self, *args, **kwargs)

	def _after_grid_selection_changed(self, view, rows):
		self.__debug(str(len(rows))+' rows')
		if rows:
			self.note_widget.GRID.load_notes([rows[-1]['sourcedata']])
		else:
			self.note_widget.GRID.load_notes([])


	def _onNoteOpenClose(self, what, ids, caller):
		self.GRID.inject_column('closed',
		                        dict((x, what=='closed') for x in ids),
		                        highlight=True)

	def _build_note_panel(self):
		'''Extends ``EntityPage._build_note_panel``. Hides the grid that is normally shown
		in the Note sidebar and rearranges the furniture slightly. This is just a
		quick hack to get the NodeSideBar to work with the minuimum of fuzz on the
		main Note page.'''
		super(Page, self)._build_note_panel()
		self.note_widget.GRID.CONTROLLER.gridView.hide() # need a method for this
		self.note_widget._set_show_closed_notes_visibility(False)

		def request_reload(ids, caller):
			print "NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller)
			self.GRID.reload(caller=caller, force_load=ids,
			                 emit_selection_changed=True)

		#def request_reload(ids, caller):
		#	print "NoteWidget requested reload on %s. Emitted by '%s'" % (ids, caller)
		#	self.GRID.load(caller=caller)
		#self.note_widget.signal_noteOpenCloseSave.connect(lambda *x: self._onNoteOpenClose(*x))
		self.note_widget.signal_note_saved.connect(lambda *x: request_reload(*x))
		self.note_widget.GRID.HACK_SHOW_CLOSED_NOTES = True
		self.note_widget.signal_note_closed.connect(lambda *x: self._onNoteOpenClose('closed', *x))
		self.note_widget.signal_note_opened.connect(lambda *x: self._onNoteOpenClose('opened', *x))
		return self.note_widget

	def _set_toolbar(self):#, width=None, height=None):
		self.__debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 view_controller = self.CONTROLLER) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget,
			                      config_page = self.config_page,
			                      view_controller=self.CONTROLLER)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.set_view_state(self.CONTROLLER.viewManager.currentViewType,
			                                    blockSignals=True)

		#-----------------------------------------------------------------------
		# only difference w original method. Call load on page instead of reload on grid
		#-----------------------------------------------------------------------
		toolbar.signal_reload_grid.connect(self.reload)
		toolbar.signal_open_dir.connect(lambda *x: self.cmd_open_dir(*x))
		toolbar.signal_create.connect(lambda *x: self.cmd_create(*x))
		return toolbar


##	def _on_grid_selection_changed(self, view, rows):
##		if len(rows) != 1:
##			self.note_edit_widget.clear()
##		#else:
##		#	self.note_edit_widget.load_note_in_form(rows[0].sourcedata)


##	def __init__(self, *args, **kwargs):
##		super(Page, self).__init__(*args, **kwargs)
##	def load(self, *args, **kwargs):
##		super(Page, self).load(*args, **kwargs)
##	def build(self, *args, **kwargs):
##		super(Page, self).build(*args, **kwargs)