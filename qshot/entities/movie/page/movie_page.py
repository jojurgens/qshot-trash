from qshot.entities.shot.page.shot_page import *
import qshot.entities.movie.page.movie_menu as movie_menu



_LOGNAME = get_logname(__file__)

class Page(Page):
	page_type = 'Movie'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': movie_menu.ViewContextMenu,
	        'GridContextMenuX_module': movie_menu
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
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn


	def get_info(self):
		return ''
	def set_step(self, x):
		pass

	def _initial_load(self):
		pass


##	def _initial_load(self):
##		self.__debug('')
##		if not self.sidebar.boxes: # delayed load
##			self.sidebar.CALLBACK_WHEN_BUILT = self._initial_load
##			return
##		box = self.sidebar.boxes['seqlist']
##
##		seqs = box.get_sequences()
##		if len(seqs) < 15:
##			box.select_all(blockSignals=True)
##			self.load(_caller='_initial_load 1')
##		elif seqs:
##			# ugly hack to avoid reselecting seqs on take page 2014-10-05
##			try:
##				if box.content.get_previously_selected():
##					self.load(_caller='_initial_load 2')
##					return
##			except:
##				pass
##			box.content.select_items([seqs[0]['code']])
##			self.load(_caller='_initial_load 3')