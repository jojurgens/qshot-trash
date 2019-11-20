import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.asset.page.asset_menu as asset_menu

from qshot.loggers2 import getLogName, getLogger
_LOGNAME = getLogName(__file__)

class Page(entity_page.EntityPage):
	page_type = 'Asset'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': asset_menu.ViewContextMenu,
	        'GridContextMenuX_module': asset_menu
	    },
	    'pageConfig2017': {
	        'show_all_when_no_filters': True # FixMe 2019-11-06: auto_load and show_all_when_no_filters arguments are confusing. Which does what?
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1,
	        'defaultGrouping': 'category',
	        'gridConfig (page) hello': 87871,
	        'acceptDropXXX': True
	    }
	}
	_log = getLogger(_LOGNAME)


if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.asset(
	    conditions = {
	        'conditions': {
	            'conditions': [['type', 'is', [u'Prop']]],
	            'operator': 'all'
	        }
	    },
	    has_sidebar=False,
	    has_notes=False,
	    has_movie=False,
	    auto_load=False,
	    has_subtabs=False
	)
