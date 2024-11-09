
import weakref
import qshot
from qshot import constants as c
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.take.page.take_menu as take_menu
import qshot.entities.take.page.take_actions as take_actions
from qshot import loggers

class Page(shot_page.Page):# EntityPage
	page_type = 'Take'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: take_menu.ViewContextMenu
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'shotname'
	    },
	    'config': {
	        'config overrides hello': __file__,
	        'has_text_search': True,
	    }
	}
	__log = loggers.getLogger(__name__+'.Page')

	def __init__(self, *args, **kwargs):
		if kwargs.get('project', {}).get('code')=='knerten5':
			self._config_overrides = self._config_overrides.copy()
			self._config_overrides['gridConfig2017'] = self._config_overrides['gridConfig2017'].copy()
			self._config_overrides['gridConfig2017']['defaultGrouping'] = 'name'
		super(Page, self).__init__(*args, **kwargs)
		self._create_take_guis = []


	def _initialLoad(self):
		"""Buggy crap - load a lot of takes if no filters"""
		if self.sidebar.hasFilters():
			self.loadManager.gigaLoad(None, caller='TakePage._initialLoad()')

	def set_step(self, step=''):
		pass

	def _command_delegator(self, action, args):
		if action=='show_qtake__called_from_takepage':
			take_actions.show_qtake__called_from_takepage(self, noisy=True)
		elif action=='importTake':
			self.importTake(args)
		else:
			super(Page, self)._command_delegator(action, args)

	def importTake(self, args):
		from qshot.apps.sm.footage.import_take_gui import ImportTakeDialog
		self._importTakeGui = ImportTakeDialog(self.widget, args['target_take'])
		self._importTakeGui.resize(1000, 700)
		self._importTakeGui.show()

	def _qtTest_createButton(self):
		pass
