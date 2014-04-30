import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.page_mixins

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
##USERNAME = os.getenv('USERNAME', os.getenv('USER'))
##if USERNAME == 'joju':
##	USERNAME = 'jo'

class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.page_mixins.PlaybackMixin):
	page_type = 'Task'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	    'config': {
	        'auto_load': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        #'main_area_tabs': False,#'jj' in __file__,
	        'fiksbolle': 30903903993,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical


	def __init__(self, *args,**kwargs):
		super(Page, self).__init__(*args,**kwargs)

	def load(self, filters=None, clear=True, force=False, inject=None,
		     maintain_selection=True, _caller='MyTasks-page'):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		filters = filters or self.get_filters()
##		if 'jj' in __file__:
##			# debug breakpointarooni
##			ffilters = filters or self.get_filters()
##		filters = filters or self.get_filters()
##		filters = {
##		    'conditions': {
##		        'operator': 'and',
##		        'conditions': [
##		            ['usernames', 'is',USERNAME],
##		            ['status', 'is',['apr','cmpt','hld','ip','rdy','rej','rev']]
##		        ]}
##		    }
		self.GRID.load(filters,
		               clear=clear,
		               force=force,
		               inject=inject,
		               _caller=_caller)
		self.widget.setCursor(Qt.ArrowCursor)

	def _after_page_selected(self, previous_page, **kwargs):
		if hasattr(self, 'ENTITY_LIST2'):
			self.GRID.reload('_after_page_selected')
		super(Page, self)._after_page_selected(previous_page, **kwargs)

	def _on_hotkey_pressed(self, hotkey):
		if hasattr(self, 'note_widget') \
		   and hotkey in ('Ctrl+S','Ctrl+R','Ctrl+N','Ctrl+D'):
			# todo: ensure note_widget is visible whenpressing Control-N
			self.note_widget._on_hotkey_pressed(hotkey)

	def _after_grid_selection_changed(self, view, rows):
		super(Page, self)._after_grid_selection_changed(view, rows)
		if rows:
			self.__debug('emit signal_go_to_project')
			self.widget.signal_go_to_project.emit(
			    rows[0]['sourcedata']['project'], False)



class __PageXXX(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Task'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	    'config': {
            'auto_load':   True,
            'has_toolbar': True,
            'has_sidebar': True,
            'has_details': False,
            'has_subtabs': True,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
        }
	}
	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical


	def _on_sidebar_filters_changed(self):
		self.__signal('')
		filters = self.sidebar.get_filters()
		self.load(filters, _caller='_on_sidebar_filters_changed')