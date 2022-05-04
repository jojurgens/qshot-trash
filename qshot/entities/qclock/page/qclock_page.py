import os, sys, datetime
if __name__ == '__main__':
	sys.argv = list(sys.argv)
	sys.argv.extend(['-style', 'light'])


	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

from qshot import constants as c
from qshot import loggers
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.qclock.form.qclock_form as form

class Page(entity_page.EntityPage):
	page_type = qshot.constants.QCLOCK_DATA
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


if __name__=='__main__':
	import qshot
	import qshot.application
	qshot.application.EntityWindow.launch(
		Page,
	    auto_load=True,
	)

