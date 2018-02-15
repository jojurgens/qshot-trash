from __future__ import print_function
import time
import pprint
import warnings
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
from qshot.loggers import get_logname, register_logger
import qshot.entities.note.page.note_menu as note_menu
import qshot.entities.note.page.note_toolbar as note_toolbar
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

	def build(self, subtabNameHack=False):
		super(Page, self).build(subtabNameHack=subtabNameHack)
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

	def reloadGrid(self, *args, **kwargs):
		self.load(*args, **kwargs)

	def load(self, *args, **kwargs):

		import qshot.entities.note.page.note_page_scratch as scratch
		result = scratch.find_notes(filters=kwargs.get('filters'), add_project=True)
		if result:
			self.GRID._afterLoad(result, caller='NotePage.load')
		else:
			self.GRID.CONTROLLER.clear()

		if 'qshot-dev' in __file__\
		   and ('filters' not in kwargs
		        or (not kwargs['filters']['text_search'] and not kwargs['filters']['link_code'])):
			# Do extra query using old find notes function, to assert that results are the same
			import qshot.entities.note.page.note_page_scratch_old as scratch_old
			result_old = scratch_old.find_notes_old(None, add_project=True, *args, **kwargs)
			if len(result) == len(result_old):
				assert sorted([x['id'] for x in result]) == sorted([x['id'] for x in result_old])
			else:
				print('Old new note query mismatch: %i/%i' % (len(result), len(result_old)))

	def _after_grid_selection_changed(self, view, rows):
		self.__debug(str(len(rows))+' rows')
		if rows:
			self.note_widget.GRID.load_notes([rows[-1]['sourcedata']])
		else:
			self.note_widget.GRID.load_notes([])


	def _on_show_contextmenu(self, menu):
		super(Page, self)._on_show_contextmenu(menu)
		menu.signal_note_closed.connect(
		    lambda *x: self._onNoteOpenClose('closed', *x))
		menu.signal_note_opened.connect(
		    lambda *x: self._onNoteOpenClose('opened', *x))


	def _onNoteOpenClose(self, what, ids, caller):
		self.GRID.inject_column('closed',
		                        dict((x, what=='closed') for x in ids),
		                        highlight=True)


	def _build_note_panel(self):
		'''Extends ``EntityPage._build_note_panel``. Hides the grid that is
		normally shown in the Note sidebar and rearranges the furniture slightly.
		This is just a quick hack to get the NodeSideBar to work with a minimum
		of fuzz on the main Note page.'''
		super(Page, self)._build_note_panel()
		self.note_widget.GRID.CONTROLLER.gridView.hide() # need a method for this

		def request_reload(ids, caller):
			print("NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller))
			self.GRID.reload(caller=caller, force_load=ids,
			                 emit_selection_changed=True)

		#def request_reload(ids, caller):
		#	print("NoteWidget requested reload on %s. Emitted by '%s'" % (ids, caller))
		#	self.GRID.load(caller=caller)
		#self.note_widget.signal_noteOpenCloseSave.connect(lambda *x: self._onNoteOpenClose(*x))
		self.note_widget.signal_note_saved.connect(lambda *x: request_reload(*x))
		self.note_widget.GRID.HACK_SHOW_CLOSED_NOTES = True
		self.note_widget.signal_note_closed.connect(
		    lambda *x: self._onNoteOpenClose('closed', *x))
		self.note_widget.signal_note_opened.connect(
		    lambda *x: self._onNoteOpenClose('opened', *x))
		return self.note_widget

	def _set_toolbar(self):#, width=None, height=None):
		self.__debug('')
		toolbar = note_toolbar.ToolBar(self.widget,
		                               MEGA = self.APP,
		                               page_type = self.page_type,
		                               project = {'code': self.projectname},
		                               config_global = self.config_global,
		                               config_page = self.config_page,
		                               view_controller = self.CONTROLLER)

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