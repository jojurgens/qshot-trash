import time
import pprint
import qshot.gui.pages.entity_page
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


class Page(qshot.gui.pages.entity_page.EntityPage):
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
            'has_notes': 'jj' in __file__,
            'thumbnailRatio': 1.77777777,
	        'config overrides hello': __file__,
        }
	}
	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical


	def __data():pass

	def _on_sidebar_filters_changed(self):
		self.__signal('')
		filters = self.sidebar.get_filters()
		self.load(filters, _caller='_on_sidebar_filters_changed')