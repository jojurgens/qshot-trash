from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.qpath import pathstr
import qshot.gui.pages.entity_page
import qshot.gui.pages.playback
from qshot.loggers import get_logname, register_logger
import qshot.entities.version.page.version_menu as version_menu
_LOGNAME = get_logname(__file__)

class Page(qshot.gui.pages.entity_page.EntityPage,
           qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Version'

	_config_overrides = {
	    'classes':{
	        'GridContextMenuX': version_menu.ViewContextMenu,
	        'GridContextMenuX_module': version_menu
	    },
	    'config': {
	        'auto_load_if_filters': True,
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


##	def _on_sidebar_filters_changed(self):
##		self.__signal('')
##		filters = self.sidebar.get_fil ters()
##		if not self.empty_filters(filters):
##			self.load(filters, _caller='_on_sidebar_filters_changed')

##	def _after_build(self):
##		# GET SEQS *AFTER* BUILDING, SO THAT SEQLIST IS FILLED
##		self.__debug('')
##		self.get_sequences(self.projectname)


##	def _initial_load(self):
##		if not self.sidebar.boxes: # delayed load
##			self.sidebar.CALLBACK_WHEN_BUILT = self._initial_load
##			return
##		box = self.sidebar.boxes['seqlist']
##		seqs = box.get_sequences()
##		if len(seqs) < 15:
##			box.select_all(blockSignals=True)
##			self.load(_caller='_auto_load')
##		elif box.content.selectedItems():
##			# remember EntityList selection hack 38k39x
##			if not hasattr(box.content, '_shit_has_been_selected_hack'):
##				box.content.select_items([seqs[0]['code']])
##			self.load(_caller='_auto_load')

	def get_info(self):
		if not self.ENTITY_LIST2:
			return ''
		count_all = len(self.ENTITY_LIST2)
		slected = self.get_selected_entities()
		count_selected = len(slected)
		all_frames = 0
		for v in self.ENTITY_LIST2:
			if v['length']:
				all_frames += v['length']
		slected_frames = 0
		for v in slected:
			if v['length']:
				slected_frames += v['length']

		totalsize = 0
		if count_selected and count_all!=count_selected:
			text = '%i/%s versions (%i frames)' % (count_selected, count_all, slected_frames)
			for v in slected:
				if v['size']:
					totalsize += v['size']

		elif self.ENTITY_LIST2:
			text = '%i version%s (%i frames)' % (count_all, ('','s')[count_all>1], all_frames)
			for v in self.ENTITY_LIST2:
				if v['size']:
					totalsize += v['size']
		else:
			text = ''

		if count_all and totalsize == 0:
			text += ' - 0 kb'
		elif totalsize:
			text += ' - '+pathstr.size_pretty('', totalsize)
		return text