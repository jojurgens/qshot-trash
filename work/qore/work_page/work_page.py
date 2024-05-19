import os, sys, datetime
if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

from qshot import constants as c
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers

class Page(entity_page.EntityPage):
	page_type = 'Work'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },

	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
	}
	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		#qshot.RAISE_HELL("Totally deprecated")

	def _command_delegator(self, what, args):
		if what=='created_taskwork':
			ids = [x['id'] for x in args['work']]
			if not self.ENTITY_LIST2:
				self.reloadGridFromPage()
				#self.pageGrid._slectRowsById(ids, emitSelectionChanged=True)
			else:
				# This is implemented in separate branch, but may cause some crashing:
				##try:
				##	self.pageGrid._gridUpdateRows([args['work']], insertNew=True,
				##								  caller='TaskWork.'+what)
				##except AttributeError:
				##	try:
				##		self._updateGridRowsFromPage([args['work']],
				##									 caller='TaskWork.'+what)
				##	except:
				##		# A whole bunch of incompatibility issues that we'll deal
				##		# with when everything else is stable
				##		self.reloadGridFromPage(include_ids = [args['work']['id']],
				##								select_rows = [args['work']['id']])
				if args['new']:
					# Temp fix for refreshing model after inserting or updating row
					self.pageGrid._onDisplayDataBuilt(self.pageGrid.DATA)

			self.pageGrid.scrollToById(ids)
			self.pageGrid._slectRowsById(ids, emitSelectionChanged=True)
		else:
			super(Page, self)._command_delegator(what, args)

	def buildPage(self, subtabNameHack=False):
		super(Page, self).buildPage(subtabNameHack=subtabNameHack)
		if self.sidebar:
			# Hack schmack
			self.sidebar._toolBarWidgetsHackSchmack = self.gui.toolBar.guiValues
			self.gui.toolBar.shitHackSignal \
				.connect(lambda: self.sidebar.sidebar_filters_changed.emit())


if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.taskwork()

