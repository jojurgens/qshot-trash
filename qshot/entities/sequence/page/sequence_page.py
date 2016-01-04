import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.sequence.page.sequence_menu as sequence_menu

class Page(shot_page.Page):
	page_type = 'Sequence'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': sequence_menu.ViewContextMenu,
	        'GridContextMenuX_module': sequence_menu
	    },
	    'config': {
	        'auto_load': True,
	        'has_sidebar': False,
	        'has_subtabs': True,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}
