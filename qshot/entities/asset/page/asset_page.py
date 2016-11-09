from qshot.qt import QtGui, QtCore, Qt
from qshot.gui.pages.entity_page import EntityPage
import qshot.gui.menus
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(EntityPage):
	page_type = 'Asset'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_details': False,
	        'has_sidebar': True,
	        'sidebar_width': 280,
	        'has_subtabs': True,
	        'gridConfig': {
	            'defaultGrouping': 'type'
	        }
	        #'main_area_tabs': 'current' not in __file__,
	        #'gridConfig': {
	        #    'enableDrag': True,
	        #   'enableDrop': True
	        #}
	    }
	}
	__log = register_logger(_LOGNAME)
