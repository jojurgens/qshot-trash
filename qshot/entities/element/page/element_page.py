import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.element.page.element_menu as element_menu

from qshot import loggers

class Page(entity_page.EntityPage):
	page_type = 'Element'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': element_menu.ViewContextMenu,
	        'GridContextMenuX_module': element_menu
	    },
	    'gridConfig2017': {
	        #'thumbnailRatio': 1,
	        #'defaultGrouping': 'category',
	        'gridConfig (page) hello': 87871
	    }
	}
	_log = loggers.getLogger(__name__)

	def receivedDrop(self, view, rowData, dropped):
		# FixMe: What actaully happens when dropping on an existing element?
		if isinstance(dropped, dict):
			# this has changed in dragdrop branch
			dropped = dropped['droppedFiles']
		from qshot.api import element as elm
		elm.create_element_from_file(dropped, self.project)
		self.reloadGridFromPage('Element.receivedDrop')


if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.element(
	    conditions = {
	        'conditions': {
	            'conditions': [['code', 'is', ['kardemomme']]],
	            'operator': 'all'
	        }
	    },
	    has_sidebar=True,
	    has_movie=False,
	    auto_load=False,
	    has_subtabs=False
	)
