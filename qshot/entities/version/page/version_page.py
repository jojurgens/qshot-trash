from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.gui.pages.page_mixins
from qshot.loggers import get_logname, register_logger
#import qshot.entities.version.page.version_menu as version_menu
_LOGNAME = get_logname(__file__)

class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.page_mixins.PlaybackMixin):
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

