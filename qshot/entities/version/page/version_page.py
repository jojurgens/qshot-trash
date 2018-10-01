from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.qpath import pathstr
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback
from qshot.loggers import get_logname, register_logger
import qshot.entities.version.page.version_menu as version_menu
_LOGNAME = get_logname(__file__)


class Page(entity_page.EntityPage, qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Version'
	_refactor_page_constructor = True

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': version_menu.ViewContextMenu,
	        'GridContextMenuX_module': version_menu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'shotname',
	        'gridConfig (page) hello': 989711
	    }
	}
	_log = register_logger(_LOGNAME+'.Page')

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def getInfoText(self, selectedRowsData):
		if not self.ENTITY_LIST2:
			return ''
		count_all = len(self.ENTITY_LIST2)
		selectedRowsData = selectedRowsData or []
		count_selected = len(selectedRowsData)
		all_frames = 0
		for v in self.ENTITY_LIST2:
			if v['length']:
				all_frames += v['length']
		slected_frames = 0
		for v in selectedRowsData:
			if v['length']:
				slected_frames += v['length']

		totalsize = 0
		if count_selected and count_all!=count_selected:
			text = '%i/%s versions (%i frames)' % (count_selected, count_all, slected_frames)
			for v in selectedRowsData:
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