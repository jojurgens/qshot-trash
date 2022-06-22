from __future__ import absolute_import
import os, sys, datetime

from qshot import constants as c
from qshot import loggers
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page

import qa_hours.page.form.qa_hours_form as form

class Page(entity_page.EntityPage):
	page_type = 'Qa_hours'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300,
			'auto_load': True,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': 'Version',
	                      'trf_hello': 'f3fqf',
	                      'code': 'version',
	                      'name': 'Version Data',
	                      'icon': 'qicons.actions.edit_document'
						  })]
	    },

	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
	}

	def buildPage(self, subtabNameHack=False):
		super(Page, self).buildPage(subtabNameHack=subtabNameHack)
		self.sidebar._toolBarWidgetsHackSchmack = self.gui.toolBar.guiValues
		self.gui.toolBar.shitHackSignal \
			.connect(lambda: self.sidebar.sidebar_filters_changed.emit())