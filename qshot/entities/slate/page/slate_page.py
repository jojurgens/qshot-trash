from qshot.entities.shot.page.shot_page import *
import qshot.entities.slate.page.slate_menu as slate_menu
import qshot.loggers2 as _loggers


_LOGNAME = _loggers.getLogName(__file__)

class Page(Page):# EntityPage
	page_type = 'Slate'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': slate_menu.ViewContextMenu,
	        'GridContextMenuX_module': slate_menu
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'seqname'
	    }
	}

	__log = _loggers.getLogger(_LOGNAME+'.Page')
