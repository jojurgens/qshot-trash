import os, sys, datetime
if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

import qshot.entities.taskwork.page.taskwork_menu as menu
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
	        'GridContextMenuX': menu.ViewContextMenu,
	        'GridContextMenuX_module': menu
	    },
	}
	def _command_delegator(self, what, args):
		if what=='submit_to_qore':
			from qshot.apps.qclock.qclock_gui import submit_to_core
			slected = self.selectedEntities()[0]
			def callback():
				if hasattr(self.app18.window, 'showPopupThing'):
					self.showAppMessage('popup', '', 'Synced hours to Qore')
				else:
					self.showAppMessage('info', 'SyncaDoodleDey', 'Synced hours to Qore')

				#self.reloadGridFromPage()
			submit_to_core(self.widget, slected['user_id'],
						   slected['date'], None, callback,
						   ('Do you want to submit the following entries for user %s on %s'
							% (slected['username'], slected['date'].strftime('%B %d'))))
		elif what=='created_taskwork':
			ids = [x['id'] for x in args['work']]
			self.reloadGridFromPage(include_ids = ids,
									select_rows = ids)
			self.pageGrid.scrollToById(ids)
		else:
			super(Page, self)._command_delegator(what, args)


if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.taskwork()

