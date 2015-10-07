import weakref
import qshot
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.take.page.take_menu as take_menu
import qshot.entities.take.page.take_actions as take_actions
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(shot_page.Page):
	page_type = 'Take'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': take_menu.ViewContextMenu,
	        'GridContextMenuX_module': take_menu
	    },
	    'config': {
	        'auto_load123': True,
	        'viewLayout_box': True,
	        'viewLayout_card': True,
	        'has_toolbar': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        'sidebar_width': 280
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		self._create_take_guis = []


	def _initialLoad(self):
		"""Buggy cocksucker - load a lot of takes if no filters"""
		if self.sidebar.has_filters():
			self.load(None, caller='TakePage._initialLoad()')


<<<<<<< HEAD
##	def _get_module(self, projectname, what):
##		#if what in self._override_modules:
##		# NOT IN USE, but it should befor project specific pages perhaps
##		#	return self._override_modules
##		return qshot._get_page_module(self.page_type, projectname, what)
=======
	# removed in 3.0
	def _get_module(self, projectname, what):
		#if what in self._override_modules:
		# NOT IN USE, but it should befor project specific pages perhaps
		#	return self._override_modules
		return qshot._get_page_module(self.page_type, projectname, what)
>>>>>>> compatibility

	def set_step(self, step):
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
			return qth.showMessageBox(self.widget, 'No shot selected')
		take_actions.quick_create(shots[0], text,
		                          lambda x: qth.showMessageBox(self.widget, x))
		self.reloadGrid('cmd_quick_create')


	def cmd_create(self): # deprecate
		shots = self.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
		if not shots:
			qth.showMessageBox(self.widget, 'No shot selected')
			return
		#take_actions.show_create_gui(self.widget, self, shots[0])
		self.show_create_gui2(shots[0])

	def show_create_gui2(self, shot): # deprecate
		if CONFIG.reload_dragon:
			reload(take_actions)
		if shot == {}:
			shots = self.get_selected_entities(quiet=True)
			shot = shots[0] if shots else None
		gui = take_actions.show_create_gui__receive_shot_arg(self.widget, self, shot)

		#self.DADDY._take_guis.append(weakref.pro	xy(gui))
		self._create_take_guis.append(weakref.proxy(gui))

	def show_edit_gui(self):
		if CONFIG.reload_dragon:
			reload(take_actions)
		gui = take_actions.show_edit_gui(self)

	def show_qtake(self): # ok 2014-09-09
		take_actions.show_qtake__called_from_takepage(self, noisy=True)
##		self._create_take_guis.append(object)
##		import weakref
##		self._create_take_guis.append(weakref.proxy(gui))
##		if gui is False:
##			self.cmd_create()

