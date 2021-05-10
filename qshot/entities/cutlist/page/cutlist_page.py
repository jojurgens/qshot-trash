import qshot
import qshot.entities.playlist.page.playlist_page as playlist_page
from qshot import loggers


class Page(playlist_page.Page):
	__log = loggers.getLogger(__name__+'.Page')
	page_type = qshot.constants.CUTLIST_PAGETYPE