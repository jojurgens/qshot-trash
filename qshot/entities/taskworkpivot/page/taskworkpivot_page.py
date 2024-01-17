from qshot.qt import QtWidgets as QtWdg
from qshot import loggers, constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.taskwork.page.taskwork_menu as menu

class Page(entity_page.EntityPage):
	page_type = 'TaskWorkPivot'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 280,
	    },

	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: menu.ViewContextMenu
	    },
	    'gridConfig2017': {
	        'htmlHeaders': {'enabled': True, 'highlight': True}
	    }
	}

	def __init__(self, *args, **kwargs):
		# This serves no purpose except it's a good place to set breakpoints
		super(Page, self).__init__(*args, **kwargs)

	def _qtTest(self): # pushTo3
		dateBox = self.sidebar.boxes.date
		dateBox._saveApplyState('save')
		dateBox._saveApplyState('default')
		QtWdg.QApplication.processEvents()
		dateBox._saveApplyState('restore')
		QtWdg.QApplication.processEvents()
