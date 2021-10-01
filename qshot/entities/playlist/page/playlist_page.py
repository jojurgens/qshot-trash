import qshot
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback as playback
import qshot.entities.playlist.page.playlist_menu as playlist_menu
import qshot.entities.playlist.page.playlist_scratch as scratch
from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page

from qshot import loggers


class Page(entity_page.EntityPage, playback.PlaybackMixin):
	__log = loggers.getLogger(__name__+'.Page')
	page_type = qshot.constants.PLAYLIST_PAGETYPE

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'gridConfig (page) hello': 398392,
	        'acceptDropXXX': True
	    },

	    'pageConfig2017': {
	        'sidebar_width': 300,
	        'has_sidebar': True,
	        'has_right_sidebar': True,
	        'auto_load': False,
	        #'side_tabs': [('CustomTabTest', {'class': CustomTabTest,
	        #                                 'code': 'CustomTabTest',
	        #                                 'name': 'CustomTabTest',
	        #                                 'icon': qicons.actions.edit_document.QIcon,
	        #                                 'args': {}})]
	    }
	}
	#_refactor_page_constructor = True

	def _buildRightPane(self):
		super(Page, self)._buildRightPane()
		webWidget = QtWebKit.QWebView(self.widget)
		webWidget.setObjectName('assetWebView')
		self.rightPane.tabWidget.addTab(webWidget,
		                                qicons.icons.publish.getQIcon(),
		                                'Info')
		return self.sidePanel

	def receivedDrop(self, view, rowData, dropped):
		reload(scratch)
		scratch.pageReceivedDrop(self, view, rowData, dropped)


	def __EntityPage_mainWidget_on_received_drop(self, view, cell, dropped): # anchor
		isinstance(self, entity_page.EntityPage)
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.pageGrid.reload('Version receivedDrop')
			return

	def _command_delegator(self, what, args):
		if what=='reorderPlaylist':
			reload(scratch)
			self.reorderWidget = scratch.DragDropWidget(self.widget, self.entities())
			self.reorderWidget.updatedOrder.connect(self.reloadGridFromPage)