import weakref
import qshot
import qshot.config as CONFIG
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback
import qshot.entities.playlist.page.playlist_menu as playlist_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(entity_page.EntityPage, entity_page.PlaybackMixin):
	page_type = 'Playlist'

##	_config_overrides = {
##	    'classes': {
##	        'GridContextMenuX': playlist_menu.ViewContextMenu,
##	        'GridContextMenuX_module': playlist_menu
##	    },
##	    'config': {
##	        'has_toolbar': True,
##	        'config overrides hello': __file__,
##	        #'main_area_tabs': True,
##	        'gridConfig': {
##	            'thumbnailRatio': 1.77777777
##	        }
##	    }
##	}
	__log = register_logger(_LOGNAME+'.Page')

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)