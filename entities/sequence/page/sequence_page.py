import qshot.entities.shot.page.shot_page as shot_page

class Page(shot_page.Page):
	page_type = 'Sequence'

	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'main_area_tabs': True,
	    },
	    'gridConfig': {
	        'thumbnailRatio': 1.77777777
	    }
	}

	def _auto0000_lo00000ad(self):
		self.load(_caller='_auto_load')
