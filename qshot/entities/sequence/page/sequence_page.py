import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.sequence.page.sequence_menu as sequence_menu

class Page(shot_page.Page): # EntityPage
	page_type = 'Sequence'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': sequence_menu.ViewContextMenu,
	        'GridContextMenuX_module': sequence_menu
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777
	    }
	}
