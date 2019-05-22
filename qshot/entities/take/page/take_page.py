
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
		"""Buggy cocksucker - load a lot of takes if no filters"""
		if self.sidebar.hasFilters():
			self.loadManager.gigaLoad(None, caller='TakePage._initialLoad()')

	def set_step(self, step=''):
		pass

	def _command_delegator(self, what, args):
		if what=='quick_create_take':
			self.cmd_quick_create(**args)
		else:
			super(Page, self)._command_delegator(what, args)


	def cmd_quick_create(self, text):
		if hasattr(self, 'current_shots'):
			shots = self.current_shots
		else:
			shots = self.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
		if not shots:
			import qshot.qt.widgets.dialogs as dialogs
			return dialogs.showMessageBox(self.widget, 'warn', 'No shot selected')
		take_actions.quick_create(shots[0], text,
		                          lambda x: qth.showMessageBox(self.widget, x))
		self.reloadGridFromPage('cmd_quick_create')


	def cmd_create(self): # deprecate
		shots = self.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
		if not shots:
			import qshot.qt.widgets.dialogs as dialogs
			dialogs.showMessageBox(self.widget, 'warn', 'No shot selected')
		else:
			#take_actions.show_create_gui(self.widget, self, shots[0])
			self.show_create_gui2(shots[0])

	def show_create_gui2(self, shot): # deprecate
		if CONFIG.reload_dragon:
			reload(take_actions) # ok
		if shot == {}:
			shots = self.get_selected_entities(quiet=True)
			shot = shots[0] if shots else None
		gui = take_actions.show_create_gui__receive_shot_arg(self.widget, self, shot)

		#self.DADDY._take_guis.append(weakref.pro	xy(gui))
		self._create_take_guis.append(weakref.proxy(gui))

	def show_edit_gui(self):
		if CONFIG.reload_dragon:
			reload(take_actions) # ok
		gui = take_actions.show_edit_gui(self)

	def show_qtake(self): # ok 2014-09-09
		take_actions.show_qtake__called_from_takepage(self, noisy=True)
##		self._create_take_guis.append(object)
##		import weakref
##		self._create_take_guis.append(weakref.proxy(gui))
##		if gui is False:
##			self.cmd_create()

