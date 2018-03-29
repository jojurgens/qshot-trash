from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.entity_page_gui as entity_page_gui
import qshot.entities.asset.page.asset_page as asset_page
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)+'-assetlib_demo'

class LoadManager(entity_page.LoadManager):
	def loadWhatever(self, sourcedata):
		self.page.rightPane.tabWidget.currentIndex()
		currentTabWidget = self.page.rightPane.tabWidget.currentWidget()
		if currentTabWidget.objectName()=='assetlib_demo-webView':
			url = sourcedata['url'] or ''
			currentTabWidget.setUrl(QtCore.QUrl(url))

class EntityPage_Gui(entity_page_gui.EntityPage_Gui):
	def _buildSidePanel(self):
		super(EntityPage_Gui, self)._buildSidePanel()
		webWidget = QtWebKit.QWebView(self.widget)
		webWidget.setUrl(QtCore.QUrl('http://www.blendswap.com/blends/view/44360'))
		webWidget.setObjectName('assetlib_demo-webView')
		try:
			self.rightPane.tabWidget.addTab(webWidget,
				                            qicons.apps.blender.getQIcon(),
				                            'BlendSwap')
		except:
			print 'Add tabWidget blendSwap fail'
		return self.rightPane

class Page(asset_page.Page):
	__log = _loggers.register_logger(_LOGNAME+'.Page')
	_loadManagerClass = LoadManager
	_guiClass = EntityPage_Gui
	_projectOverride = 'assetlib_demo'