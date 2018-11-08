from __future__ import print_function
import time
import pprint
import warnings
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.entity_page_gui as entity_page_gui
import qshot.gui.pages.playback as playback
from qshot.loggers import get_logname, register_logger
import qshot.entities.note.page.note_menu as note_menu
import qshot.entities.note.page.note_toolbar as note_toolbar
_LOGNAME = get_logname(__file__)
"""
2.6.3 rollbar reporting

		try:
			self.toolBar.sig_note_filters_changed.connect(self.load)
		except Exception as err:
			warnings.warn(repr(err))
			tm = time.time()
			rollbar = qshot.get_rollbar()
			rollbar.report_message('NotePage sig_note_filters_changed2', 'warning',
				                   payload_data = {'PAYLOAD': 123,'PAYLOAD2':3939},
				                   extra_data = self._debug_info(detailed=True))
			print 'RULLEBAR', round(time.time()-tm, 3)
"""
# 3.0

import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)

class NoteLoadManager(entity_page.LoadManager):
	_log = loggers.getLogger(_LOGNAME+'.NoteLoadManager')

	def gigaLoad(self, filters=None, clear=True, force=False, inject=None,
	             caller='', injectRows2018=False, **swallow):
		#self._log.info(str(len(rows))+' rows')
		import qshot.entities.note.page.note_page_scratch as scratch
		result = scratch.find_notes(filters=filters, add_project=True)
		if result:
			#self.PAGEDADDY.noteGrid.LOADER.fillGrid(result, caller='NooNONONONON.load')
			self.PAGEDADDY.pageGrid.LOADER.fillGrid(result, caller='NotePage.load')
		else:
			self.PAGEDADDY.pageGrid.clear()

		if 'qshot-dev' in __file__\
		   and (not filters
		        or (not filters['text_search'] and not filters['link_code'])):
			# Do extra query using old find notes function, to assert that results are the same
			import qshot.entities.note.page.note_page_scratch_old as scratch_old
			if not filters:
				filters = scratch.DEFAULT_FILTERS
			result_old = scratch_old.find_notes_old(None, filters, add_project=True)
			if len(result) == len(result_old):
				if not sorted([x['id'] for x in result]) == sorted([x['id'] for x in result_old]):
					qshot.RAISE_HELL('Old new note match: %i/%i' % (len(result), len(result_old)))
				#self._log.debug('Old new note match: %i/%i' % (len(result), len(result_old)))
			else:
				qshot.RAISE_HELL('Old new note query mismatch: %i/%i' % (len(result), len(result_old)))
				result_old = scratch_old.find_notes_old(None, filters, add_project=True)


class EntityPage_Gui(entity_page_gui.EntityPage_Gui):

	#@qshot.catch_errors
	def buildPageGui(self):
		super(EntityPage_Gui, self).buildPageGui()

##		try:
##			super(EntityPage_Gui, self).build()
##		except:
##			qth.showMessageBox(self.widget,
##			                   'Note Page is broken in 2.4 beta. Sorry')
##			return
##		self._notePanel = self.page.notePanel()
##		self._notePanel._set_show_closed_notes_visibility(False)

		self.pageGrid.view3().setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
		self.toolBar.sig_note_filters_changed.connect(self.page.load) # deprecate!

##		layout, TAB = self._hacky_sidebar_right_tabs(self.GUI.page_layout)
##		import qshot.entities.note.note_edit as note_edit
####		self.note_edit_widget = note_edit.NoteEditArea(self.widget,
####		                                               self.config_page, self)
##		self.GUI.page_layout.mainSplitter_contentRight.show()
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
		self._notePanel.noteGrid.gridView.hide() # need a method for this
		self._notePanel._set_show_closed_notes_visibility(False)

		def request_reload(ids, caller):
			print("NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller))
			self.reloadGridFromPage(caller, force_load=ids,
			                        emit_selection_changed=True)

		#def request_reload(ids, caller):
		#	print "NoteWidget requested reload on %s. Emitted by '%s'" % (ids, caller)
		#	self.pageGrid.load(caller=caller)
		self._notePanel.signal_note_saved.connect(request_reload)
		self._notePanel.noteGrid.HACK_SHOW_CLOSED_NOTES = True
		self._notePanel.signal_note_closed.connect(request_reload)
		self._notePanel.signal_note_opened.connect(request_reload)
		return self._notePanel

	def _set_toolbar(self):#, width=None, height=None):
		#self.__log.debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,  page=self.page,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 view_controller = self.guiGrid) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget, page=self.page,
			                      config_page = self.config_page,
			                      view_controller=self.guiGrid)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(self.guiGrid.viewManager.currentViewType,
			                                  blockSignals=True)

		#-----------------------------------------------------------------------
		# only difference w original method. Call load on page instead of reload on grid
		#-----------------------------------------------------------------------
		toolbar.signal_reload_grid.connect(self.page.reloadGridFromPage)
		toolbar.signal_open_dir.connect(lambda *x: self.page.cmd_open_dir(*x))
		toolbar.signal_create.connect(lambda *x: self.page.cmd_create(*x))
		return toolbar



class Page(entity_page.EntityPage, playback.PlaybackMixin):
	page_type = 'Note'
	_loadManagerClass = NoteLoadManager
	_refactor_page_constructor = True

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': note_menu.ViewContextMenu,
	        'GridContextMenuX_module': note_menu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 200,
	        'viewLayout_box': False,
	        'viewLayout_card': False
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777
	    }
	}
	_log = loggers.getLogger(_LOGNAME+'.Page')

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def buildPageGui(self, subtabNameHack=False):
		super(Page, self).buildPageGui(subtabNameHack=subtabNameHack)
		self.toolBar.sig_note_filters_changed.connect(self.load)
		"""
					warnings.warn(repr(err))
			tm = time.time()
			rollbar = qshot.get_rollbar()
			rollbar.report_message('warning: self.toolBar.sig_note_filters_changed.connect failed',
			                       'warning',
				                   payload_data = {'PAYLOAD': 123,'PAYLOAD2':3939},
				                   extra_data = self._debug_info(detailed=True))
			print('RULLEBAR', round(time.time()-tm, 3))
		"""

	def reload(self):
		filters = self.sidebar.get_filters('reload')
		#ids = [x['id'] for x in
		self.load(filters=filters)

##		tm = time.time()
### try something stupid
####		from werkzeug.test import create_environ
####		environ = create_environ('/foo', 'http://localhost:8080/')
####		from werkzeug.wrappers import Request
####		request = Request(environ)
####		data = unicode(re)
####		request.from_values(
####		    query_string='foo=bar&blah=blafasel',
####		    content_length=len(data),
####		    input_stream=StringIO(data),
####		    content_type='application/x-www-form-urlencoded',
####		    method='GET')
##		rollbar = qshot.get_rollbar()
##		rollbar.report_message('asdasdasdas23er2er', 'info',
##		                       extra_data = {'extra_data':23838},
##	                           payload_data = {'page': self._debug_info(detailed=True),
##		                                       'toolbar': str(self.toolBar)})
##		print('RULLEBAR', round(time.time()-tm, 3))

##	def reloadGridFromPage(self, *args, **kwargs):
##		self.load(*args, **kwargs)

	def _after_grid_selection_changed(self, view, rows):
		self._log.debug('')(str(len(rows))+' rows')
		if rows:
			self.note_widget.noteGrid.load_notes([rows[-1]['sourcedata']])
		else:
			self.note_widget.noteGrid.load_notes([])

	def _on_show_contextmenu(self, menu):
		super(Page, self)._on_show_contextmenu(menu)
		menu.signal_note_closed.connect(
		    lambda *x: self._onNoteOpenClose('closed', *x))
		menu.signal_note_opened.connect(
		    lambda *x: self._onNoteOpenClose('opened', *x))

	def _onNoteOpenClose(self, what, ids, caller):
		self.pageGrid.gridUpdater.injectColumn2017('closed',
												   dict((x, what=='closed') for x in ids),
		                                           'NotePage._onNoteOpenClose',
												   highlight=True)

	def _build_note_panel(self):
		'''Extends ``EntityPage._build_note_panel``. Hides the grid that is
		normally shown in the Note sidebar and rearranges the furniture slightly.
		This is just a quick hack to get the NodeSideBar to work with a minimum
		of fuzz on the main Note page.'''
		super(Page, self)._build_note_panel()
		self.note_widget.noteGrid.gridView.hide() # need a method for this

		def request_reload(ids, caller):
			print("NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller))
			self.pageGrid.reload(caller=caller, force_load=ids,
								 emit_selection_changed=True)

		#def request_reload(ids, caller):
		#	print("NoteWidget requested reload on %s. Emitted by '%s'" % (ids, caller))
		#	self.pageGrid.load(caller=caller)
		#self.note_widget.signal_noteOpenCloseSave.connect(lambda *x: self._onNoteOpenClose(*x))
		self.note_widget.signal_note_saved.connect(lambda *x: request_reload(*x))
		self.note_widget.noteGrid.HACK_SHOW_CLOSED_NOTES = True
		self.note_widget.signal_note_closed.connect(
		    lambda *x: self._onNoteOpenClose('closed', *x))
		self.note_widget.signal_note_opened.connect(
		    lambda *x: self._onNoteOpenClose('opened', *x))
		return self.note_widget

	def _set_toolbar(self):#, width=None, height=None):
		self._log.debug('')
		toolbar = note_toolbar.ToolBar(self.widget, self.appx,
		                               page_type = self.page_type,
		                               project = {'code': self.projectname},
		                               config_global = self.config_global,
		                               config_page = self.config_page,
		                               view_controller = self.pageGrid)

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.set_view_state(self.pageGrid.viewManager.currentViewType,
			                                    blockSignals=True)

		#-----------------------------------------------------------------------
		# only difference w original method. Call load on page instead of reload on grid
		#-----------------------------------------------------------------------
		toolbar.signal_reload_grid.connect(self.reload)
		toolbar.signal_open_dir.connect(lambda *x: self.cmd_open_dir(*x))
		toolbar.signal_create.connect(lambda *x: self.cmd_create(*x))
		return toolbar
