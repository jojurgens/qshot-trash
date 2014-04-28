from qshot.gui.pages.entity_page import EntityPage
import qshot.gui.pages.page_mixins

class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.page_mixins.PlaybackMixin):
	page_type = 'Sequence'
	_config_page_specific = {
	    'auto_load': True,
	    'has_subtabs': True
	}