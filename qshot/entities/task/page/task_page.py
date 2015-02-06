import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.task.page.task_menu as task_menu

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
##USERNAME = os.getenv('USERNAME', os.getenv('USER'))
##if USERNAME == 'joju':
##	USERNAME = 'jo'

class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Task'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': task_menu.ViewContextMenu,
	        'GridContextMenuX_module': task_menu
	    },
	    'config': {
	        'auto_load': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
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


##	def load(self, filters=None, clear=True, force=False, inject=None,
##		     maintain_selection=True, _caller='MyTasks-page', **kwargs):
##		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
##		filters = filters or self.get_filters('load')
##
##		self.GRID.load(filters,
##		               clear=clear,
##		               force=force,
##		               inject=inject,
##		               _caller=_caller,
##		               **kwargs)
##		self.widget.setCursor(Qt.ArrowCursor)


	def _after_page_selected(self, previous_page, **kwargs):
		if hasattr(self, 'ENTITY_LIST2'):
			# always reload when going to Task page
			self.GRID.reload('_after_page_selected')
		super(Page, self)._after_page_selected(previous_page, **kwargs)


	def _after_grid_selection_changed(self, view, rows):
		super(Page, self)._after_grid_selection_changed(view, rows)
		if rows:
			self.__debug('emit signal_go_to_project')
			self.widget.signal_go_to_project.emit(
			    rows[0]['sourcedata']['project'], False)
		shots_selected = any([row.sourcedata['link_type']=='Shot' for row in rows])
		self.toolBar.playback_menu_button.setEnabled(shots_selected)
		self.toolBar.play_selected_button.setEnabled(shots_selected)