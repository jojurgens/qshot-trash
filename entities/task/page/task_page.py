import time
import pprint
import qshot.gui.pages.entity_page
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Task'
	#_auto_load = True
	_thumbnail_ratio = 1
	_classes = qshot.gui.pages.entity_page.EntityPage._classes.copy()
	_classes.update({
	    'ViewContextMenu': qshot.gui.menus.ViewContextMenu,
	    'ViewContextMenu_module': qshot.gui.menus
	})
	_config_page_specific = {
	    'auto_load':   True,	    
	    'has_toolbar': True,
	    'has_sidebar': True,
	    'has_details': False,
	    'has_subtabs': True,
	    'has_notes': 'jj' in __file__,
	    'thumbnailRatio': 1.77777777
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical


	def __data():pass

	def _on_sidebar_filters_changed(self):
		self.__signal('')
		filters = self.sidebar.get_filters()
		self.load(filters, _caller='_on_sidebar_filters_changed')