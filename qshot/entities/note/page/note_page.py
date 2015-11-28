import time
import pprint
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.gui.pages.entity_page
import qshot.gui.pages.entity_page_gui as entity_page_gui
from qshot.loggers import get_logname, register_logger
import qshot.entities.note.page.note_menu as note_menu
_LOGNAME = get_logname(__file__)


class EntityPage_Gui(entity_page_gui.EntityPage_Gui):

	#@qshot.catch_errors
	def build(self):
		super(EntityPage_Gui, self).build()

##		try:
##			super(EntityPage_Gui, self).build()
##		except:
##			qth.showMessageBox(self.widget,
##			                   'Note Page is broken in 2.4 beta. Sorry')
##			return
##		self._notePanel = self.page.notePanel()
##		self._notePanel._set_show_closed_notes_visibility(False)

		self.GRID.view().setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
		self.toolBar.sig_note_filters_changed.connect(self.page.load) # deprecate!

##		layout, TAB = self._hacky_sidebar_right_tabs(self.GUI.page_layout)
##		import qshot.entities.note.note_edit as note_edit
####		self.note_edit_widget = note_edit.NoteEditArea(self.widget,
####		                                               self.config_page, self)
##		self.GUI.page_layout.mainSplitter_rightWidget.show()
##		TAB.addTab(self.note_edit_widget, 'filla')
##		#self.GUI.page_layout.title_label.setFixedHeight(27)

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

	def _build_note_panel(self):
		'''Extends ``EntityPage._build_note_panel``. Hides the grid that is normally shown
		in the Note sidebar and rearranges the furniture slightly. This is just a
		quick hack to get the NodeSideBar to work with the minuimum of fuzz on the
		main Note page.'''
		super(Page, self)._build_note_panel()
		self._notePanel.GRID.CONTROLLER.gridView.hide() # need a method for this
		self._notePanel._set_show_closed_notes_visibility(False)

		def request_reload(ids, caller):
			print "NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller)
			self.reloadGrid(caller, force_load=ids,
			                emit_selection_changed=True)

		#def request_reload(ids, caller):
		#	print "NoteWidget requested reload on %s. Emitted by '%s'" % (ids, caller)
		#	self.GRID.load(caller=caller)
		self._notePanel.signal_note_saved.connect(request_reload)
		self._notePanel.GRID.HACK_SHOW_CLOSED_NOTES = True
		self._notePanel.signal_note_closed.connect(request_reload)
		self._notePanel.signal_note_opened.connect(request_reload)
		return self._notePanel

	def _set_toolbar(self):#, width=None, height=None):
		#self.__debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,  page=self.page,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 view_controller = self.CONTROLLER) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget, page=self.page,
			                      config_page = self.config_page,
			                      view_controller=self.CONTROLLER)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(self.CONTROLLER.viewManager.currentViewType,
			                                  blockSignals=True)

		#-----------------------------------------------------------------------
		# only difference w original method. Call load on page instead of reload on grid
		#-----------------------------------------------------------------------
		toolbar.signal_reload_grid.connect(self.page.reloadGrid)
		toolbar.signal_open_dir.connect(lambda *x: self.page.cmd_open_dir(*x))
		toolbar.signal_create.connect(lambda *x: self.page.cmd_create(*x))
		return toolbar



class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Note'
	_guiClass = EntityPage_Gui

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

	#def reloadGrid(self, *args, **kwargs):
	#	self.loadManager.reloadGrid(*args, **kwargs)

	#def loadGrid(self, *args, **kwargs):
	#	import qshot.entities.note.page.note_page_scratch as scratch
	#	scratch.load(self, *args, **kwargs)

	def loadGrid(self, *args, **kwargs):
		self.loadManager.megaLoad(*args, **kwargs)


	def _after_grid_selection_changed(self, view, rows):
		self.__debug(str(len(rows))+' rows')
		if rows:
			self._notePanel.GRID.load_notes([rows[-1]['sourcedata']])
		else:
			self._notePanel.GRID.load_notes([])



##	def _on_grid_selection_changed(self, view, rows):
##		if len(rows) != 1:
##			self.note_edit_widget.clear()
##		#else:
##		#	self.note_edit_widget.load_note_in_form(rows[0].sourcedata)
