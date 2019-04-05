import qshot
import qshot.entities.playlist.page.playlist_page as playlist_page
from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)


class Page(playlist_page.Page):
	__log = getLogName(_LOGNAME+'.Page')
	page_type = qshot.constants.CUTLIST_PAGETYPE