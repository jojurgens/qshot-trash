import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
import qshot.apps.qproject.gui.pages.taskgroup.form.taskgroup_form as form
import qshot.apps.qproject.gui.pages.taskgroup.form.taskgroup_datatree as datatree

from qshot import loggers

class Page(entity_page.EntityPage):
	page_type = 'TaskGroup'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300,
			'auto_load': True,
	        'side_tabs': [
				('Form',
				{
					'class': form.Form,
					'trf_pageType': 'TaskGroup',
					'trf_hello': 'f3fqf',
					'code': 'version',
					'name': 'Form',
					'icon': 'qicons.actions.edit_document'
					}
				),
				('Data',
				 {
					'class': datatree.SearchListWidget,
					'trf_pageType': 'Position',
					'trf_hello': 'f3fqf',
					'code': 'version',
					'name': 'Data',
					'icon': 'qicons.actions.edit_document'
					},
				 )
			]
	    },
	}