import qshot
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
	        'viewLayout_box': True,
	        'viewLayout_card': True,
	        'has_toolbar': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        'sidebar_width': 280,
	        #'main_area_tabs': True,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def cmd_create(self):
		#if 'qshot-dev' in __file__:
		#	reload(take_actions)
		shots = self.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
		if not shots:
			return self.show_error('No shot selected', title='Error')
		take_actions.show_create_gui(self, shots[0])

	def cmd_edit(self):
		if CONFIG.reload_dragon:
			reload(take_actions)
		take_actions.show_edit_gui(self)


	def _get_module(self, projectname, what):
		#if what in self._override_modules:
		# NOT IN USE, but it should befor project specific pages perhaps
		#	return self._override_modules
		return qshot._get_page_module(self.page_type, projectname, what)


	def _auto0000_lo00000ad(self):
		'''Load data unless we have *a lot* of sequences (feature film)'''
		self.__debug('')
		if not self.sidebar.boxes: # delayed load
			self.sidebar.CALLBACK_WHEN_BUILT = self._auto0000_lo00000ad
			return
		box = self.sidebar.boxes['seqlist']
		seqs = box.get_sequences()
		if len(seqs) < 15:
			box.select_all()
			self.load(_caller='_auto_load')
		elif seqs:
			box.content.select_items([seqs[0]['code']])
			self.load(_caller='_auto_load')

	def set_step(self, step):
		pass

	def _command_delegator(self, what, args):
		if what=='edit':
			self.cmd_edit()