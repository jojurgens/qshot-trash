import qshot
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback as playback
import qshot.entities.playlist.page.playlist_menu as playlist_menu

from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.asset.page.asset_page as asset_page

import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)


class CustomTabTest(QtGui.QWidget):
	_widget_namex = 'CustomTabTest'
	def __init__(self, parent, APPX, **swallow):
		super(CustomTabTest, self).__init__(parent)
		self.appx = APPX
		self._built = False

	def showEvent(self, event):
		if not self._built:
			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)
			##from qshot.qt.widgets._testing.imagelabel import ArtLabel
			##self.content = ArtLabel(self)
			##self.content.load(r"C:\qvisten_pipeline\qshot\icons\BigBuckBunny_640.png")
			self.content = QtGui.QPushButton('Button')
			lay.addWidget(self.content)
			self._built = True
		super(CustomTabTest, self).showEvent(event)


class Page(entity_page.EntityPage, playback.PlaybackMixin):
	__log = loggers.getLogger(_LOGNAME+'.Page')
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
	        'side_tabs': [('CustomTabTest', {'class': CustomTabTest,
	                                         'code': 'CustomTabTest',
	                                         'name': 'CustomTabTest',
	                                         'icon': qicons.actions.edit_document.QIcon,
	                                         'args': {}})]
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