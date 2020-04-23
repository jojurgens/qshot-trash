import os, sys, time
TM_TOTAL = TM_IMPORT = time.time()

import qshot.gui.pages.entity_page as entity_page
import qshot.entities.computer.page.form.computer_form as form
import qshot.entities.computer.page.computer_menu as computer_menu


class Page(entity_page.EntityPage):
	page_type = 'Computer'

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'show_all_when_no_filters': True,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': 'Computer',
	                      'trf_hello': '12qdqde',
	                      'code': 'computer',
	                      'name': 'Machine Info',
	                      'icon': 'shotgun.User'})]
	    },
	    'classes': {
	        'GridContextMenuX': computer_menu.ViewContextMenu,
	        'GridContextMenuX_module': computer_menu
	    },
	    'gridConfig2017': {
	        'htmlHeaders': True
	    }
	}
	def _afterBuild(self):
		self._initialLoad(force=True)

##	def reloadGridFromPage(self, caller='', *x, **xx):
##		#if self.toolBar._qubeOnly.isChecked():
##		#	filters = [['tagstr', 'is_not', '']]#: self.toolBar._qubeOnly.isChecked()}
##		#else:
##		#	filters = []
##		self.loadManager.gigaLoad(filters=filters)
