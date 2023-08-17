from qshot import constants as c
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.sequence.page.sequence_menu as sequence_menu

class Page(shot_page.Page): # EntityPage
	page_type = 'Sequence'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: sequence_menu.ViewContextMenu
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777
	    }
	}

	def _qtTest_createButton(self):
		pass