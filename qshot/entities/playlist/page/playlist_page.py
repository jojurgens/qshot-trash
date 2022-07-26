import qshot
from qshot import constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback as playback
import qshot.entities.playlist.page.playlist_menu as playlist_menu
import qshot.entities.playlist.page.playlist_scratch as scratch
import qshot.entities.playlist.page.playlist_version_form as version_form
from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page

from qshot import loggers
from qshot.qsix import reload


class Page(entity_page.EntityPage, playback.PlaybackMixin):
	__log = loggers.getLogger(__name__+'.Page')
	page_type = qshot.constants.PLAYLIST_PAGETYPE

	_config_overrides = {
	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},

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
	        'side_tabs': [
	            ('Form', {'class': version_form.Form,
	                      'trf_pageType': 'Version',
	                      'trf_hello': 'f3fqf',
	                      'code': 'version',
	                      'name': 'Version Data',
	                      'icon': 'qicons.actions.edit_document'
						  })]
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

	def _command_delegator(self, what, args):
		if what=='reorderPlaylist':
			self.reorderWidget = scratch.DragDropWidget(self.widget, self.entities())
			self.reorderWidget.updatedOrder.connect(self.reloadGridFromPage)
		elif what=='removeFromPlayList':
			scratch.removeFromPlaylist(self, self.selectedEntities())
		elif what=='renamePlaylist':
			scratch.renamePlaylist(self)
		elif what=='deletePlaylist':
			scratch.deletePlaylist(self)
		elif what=='createPlaylist':
			scratch.createPlaylist(self)
		else:
			super(Page, self)._command_delegator(what, args)