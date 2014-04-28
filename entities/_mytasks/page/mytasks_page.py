import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
USERNAME = os.getenv('USERNAME', os.getenv('USER'))
if USERNAME == 'joju':
	USERNAME = 'jo'

class Page(qshot.gui.pages.entity_page.EntityPage):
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
	        'has_notes': True,
	        'config overrides hello': __file__,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical

	def load(self, filters=None, clear=True, force=False, inject=None,
		     maintain_selection=True, _caller='MyTasks-page'):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))

		filters = filters or self.get_filters()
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
		if hotkey.lower()=='s':
			self.note_widget.box.save_note()
		elif hotkey.lower()=='n':
			self.note_widget.box.create()