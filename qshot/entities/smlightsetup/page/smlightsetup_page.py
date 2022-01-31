from qshot import constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.movie.page.movie_menu as movie_menu

from qshot import loggers

class Page(entity_page.EntityPage):
	page_type = 'SmLightSetup'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: movie_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'seqname'
	    }
	}
	__log = loggers.getLogger(__name__+'.Page')


	def cmd_open_dir(self, *x):
		from qshot import Path
		for p in self.selectedEntities():
			Path(p['hdri_path']).startfile()