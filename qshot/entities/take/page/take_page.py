
import weakref
import qshot
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.take.page.take_menu as take_menu
import qshot.entities.take.page.take_actions as take_actions
from qshot.loggers2 import getLogName, getLogger
_LOGNAME = getLogName(__file__)

class Page(shot_page.Page):# EntityPage
	page_type = 'Take'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': take_menu.ViewContextMenu,
	        'GridContextMenuX_module': take_menu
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
	__log = getLogger(_LOGNAME+'.Page')

	def __init__(self, *args, **kwargs):
		if kwargs.get('project', {}).get('code')=='knerten5':
			from copy import deepcopy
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
		from qshot.sm.footage.import_take_gui import ImportTakeDialog
		self._importTakeGui = ImportTakeDialog(self.widget, args['target_take'])
		self._importTakeGui.resize(1000, 700)
		self._importTakeGui.show()
