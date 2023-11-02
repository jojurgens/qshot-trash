import os, sys, time
TM_TOTAL = TM_IMPORT = time.time()

from qshot import constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.computer.page.form.computer_form as form
import qshot.entities.computer.page.computer_menu as computer_menu


class Page(entity_page.EntityPage):
	page_type = 'Computer'

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': 'Computer',
	                      'trf_hello': '12qdqde',
	                      'code': 'computer',
	                      'name': 'Machine Info',
	                      'icon': 'shotgun.User'})]
	    },
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: computer_menu.ViewContextMenu
	    },
	    'gridConfig2017': {
	        'htmlHeaders': {'enabled': True, 'highlight': True}
	    }
	}
	def _afterBuild(self):
		self._initialLoad(force=True)


	def _command_delegator(self, what, args):
		if what=='userSelected':
			for entry in ({
				'caller': 'CompOOter',
				'column': 'username',
				'rows': self.selectedEntities(),
				'value': args['shortname']
			},{
				'caller': 'CompOOter',
				'column': 'user_id',
				'rows': self.selectedEntities(),
				'value': args['id']
			}):
				self.pageGrid._onDataChanged(entry)

		else:
			super(Page, self)._command_delegator(what, args)