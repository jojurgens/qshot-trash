import os, sys, datetime
from qshot import constants as c
from qshot import loggers
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
import qshot.apps.qproject.gui.pages.position.form.position_form as form
import qshot.apps.qproject.gui.pages.position.position_datatree as datatree


class Page(entity_page.EntityPage):
	page_type = 'Position'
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
				('Form',
				{'class': form.Form,
				 'trf_pageType': 'Position',
				 'trf_hello': 'f3fqf',
				 'code': 'version',
				 'name': 'Form',
				 'icon': 'qicons.actions.edit_document'}),
				('Data', {
					'class': datatree.SearchListWidget,
					'trf_pageType': 'Position',
					'trf_hello': 'f3fqf',
					'code': 'version',
					'name': 'Data',
					'icon': 'qicons.actions.edit_document'},
			)]
	    },
	    #c.PAGE_CLASSES: {
	    #    c.QGRID_MENU: menu.ViewContextMenu
	    #},
	}
	def __init__(self, *x, **xx):
		super(Page, self).__init__(*x, **xx)

	def _on_hotkey_pressed(self, hotkey):
		if hotkey in ('Escape','Esc','esc') and qshot._RUNNING_QCLOCK2:
			self.pageGrid.hidePopups()
		else:
			super(Page, self)._on_hotkey_pressed(hotkey)

if __name__=='__main__':
	import qshot
	import qshot.application
	qshot.application.EntityWindow.launch(
		Page,
	    auto_load=True,
	)

