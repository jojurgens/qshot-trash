from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.asset.page.asset_page as asset_page
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)+'-mayarigs'

class LoadManager(entity_page.LoadManager):
	def loadWhatever(self, sourcedata):
		self.page.rightPane.tabWidget.currentIndex()
		currentTabWidget = self.page.rightPane.tabWidget.currentWidget()
		if currentTabWidget.objectName()=='assetWebView':
			url = sourcedata['url'] or ''
			currentTabWidget.setUrl(QtCore.QUrl(url))


class Page(asset_page.Page):
	__log = _loggers.register_logger(_LOGNAME+'.Page')
	_loadManagerClass = LoadManager
	_projectOverride = 'mayarigs'

	def _buildSidePanel(self):
		super(Page, self)._buildSidePanel()
		webWidget = QtWebKit.QWebView(self.widget)
		#webWidget.setUrl(QtCore.QUrl('http://www.blendswap.com/blends/view/44360'))
		webWidget.setObjectName('assetWebView')
		self.rightPane.tabWidget.addTab(webWidget,
		                                qicons.icons.publish.getQIcon(),
		                                'Info')
		return self.sidePanel