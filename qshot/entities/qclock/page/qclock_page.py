import os, sys, datetime
from qshot import constants as c
from qshot import loggers
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.qclock.form.qclock_form as form

class Page(entity_page.EntityPage):
	page_type = qshot.constants.QCLOCK_DATA
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'gridConfig2017': {
	        'defaultGrouping': 'data_type',
			'overrideSavedGrouping': True
	    },
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300,
			'auto_load': True,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': qshot.constants.QCLOCK_DATA,
	                      'trf_hello': 'f3fqf',
	                      'code': 'version',
	                      'name': 'Version Data',
	                      'icon': 'qicons.actions.edit_document'
						  })]
	    },

	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
	}


if __name__=='__main__':
	import qshot
	import qshot.application
	qshot.application.EntityWindow.launch(
		Page,
	    auto_load=True,
	)

