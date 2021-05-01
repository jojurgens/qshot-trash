import qshot.gui.pages.entity_page as entity_page
#import qshot.entities.movie.page.movie_menu as movie_menu
from qshot import loggers

class Page(entity_page.EntityPage):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300
	    }
	}