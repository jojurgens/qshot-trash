from qshot.qt import QtGui,QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.entity_tabs
import qshot.entities.qube.page.qube_menu as qube_menu
import qshot.entities.qube.page._testdata as _testdata


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Qube'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qube_menu.ViewContextMenu,
	        'GridContextMenuX_module': qube_menu
	    },
		'config': {
		    'auto_load': True,
		    'has_toolbar': True,
		    'has_sidebar': False,
		    'has_subtabs': False,
		}
	}