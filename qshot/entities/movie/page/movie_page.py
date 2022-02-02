from qshot.entities.shot.page.shot_page import *
import qshot.entities.movie.page.movie_menu as movie_menu

from qshot import loggers

class Page(Page):# EntityPage
	page_type = 'Movie'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: movie_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'seqname'
	    }
	}
	__log = loggers.getLogger(__name__+'.Page')


	def set_step(self, x=''):
		pass