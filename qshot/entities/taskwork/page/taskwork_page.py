import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers

class Page(entity_page.EntityPage):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },

	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	}
	def _command_delegator(self, what, args):
		from qshot.gui.pages.entity_grid import GridUpdater; GridUpdater._gridUpdateRows # navigation helper
		self._pageUpdateRows([args['work']])
		if args['new']:
			# Temp fix for refreshing model after inserting or updating row
			self.pageGrid._onDisplayDataBuilt(self.pageGrid.DATA)
		ids = [args['work']['id']]
		self.pageGrid.scrollToById(ids)
		self.pageGrid._slectRowsById(ids, emitSelectionChanged=True)

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.taskwork()

