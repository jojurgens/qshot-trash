from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
from qshot.loggers import get_logname, register_logger
#import qshot.entities.version.page.version_menu as version_menu
_LOGNAME = get_logname(__file__)

class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Version'

	_config_overrides = {
	    #'classes':{
	    #    'GridContextMenuX': version_menu.ViewContextMenu,
	    #    'GridContextMenuX_module': version_menu
	    #},
	    'config': {
	        'auto_load': False,
	        'has_sidebar': True,
	        'has_subtabs': True,
	        'sidebar_width': 280,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME).debug
	__signal = register_logger(_LOGNAME+'.signals').warn

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)


	def _on_sidebar_filters_changed(self):
		self.__signal('')
		filters = self.sidebar.get_filters()
		self.load(filters, _caller='_on_sidebar_filters_changed')

	def _after_build(self):
		# GET SEQS *AFTER* BUILDING, SO THAT SEQLIST IS FILLED
		self.__debug('')
		self.get_sequences(self.projectname)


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
			# remember EntityList selection hack 38k39x
			if not hasattr(box.content, '_shit_has_been_selected_hack'):
				box.content.select_items([seqs[0]['code']])
			self.load(_caller='_auto_load')


	def load(self, filters, *args, **kwargs):
		super(Page, self).load(filters, *args, **kwargs)
		self

