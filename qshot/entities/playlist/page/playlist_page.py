import weakref
import qshot
import qshot.config as CONFIG
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
import qshot.entities.playlist.page.playlist_menu as playlist_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Playlist'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': playlist_menu.ViewContextMenu,
	        'GridContextMenuX_module': playlist_menu
	    },
	    'config': {
	        'viewLayout_box': True,
	        'viewLayout_card': True,
	        'has_toolbar': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        'sidebar_width': 280,
	        #'main_area_tabs': True,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)