import qshot
from qshot.qt import QtGui, QtCore, Qt, _PYQT4
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.asset.page.asset_page as asset_page
from qshot import loggers

if qshot.debug.DEBUGGERI.split_entpage_gui:
	from qshot.gui.pages import entity_page_gui_split as entity_page_gui
else:
	from qshot.gui.pages import entity_page_gui


if _PYQT4:
	from PyQt4.QtWebKit import QWebView as QWebEngineView
else:
	try:
		from qtpy.QtWebEngineWidgets import QWebEngineView
	except:
		from qshot.qt import QWebViewPlaceHolder as QWebEngineView
		_ENABLE_WEBVIEW = False


class BlendSwapWebPageHack(QWebEngineView):
	def loadPanel(self, parentPageData, secretArg=''):
		url = parentPageData[0]['url'] or ''
		self.setUrl(QtCore.QUrl(url))

	def clear(self):
		self.setHtml('')

class LoadManager(entity_page.LoadManager):
	def loadWhatever(self, sourcedata):
		webWidget = self.page.rightPane.tabs['webWidget']
		url = sourcedata['url'] or ''
		webWidget.setUrl(QtCore.QUrl(url))

class EntityPage_Gui(entity_page_gui.EntityPage_Gui):
	def _buildRightPane(self):
		panel = super(EntityPage_Gui, self)._buildRightPane()
		webWidget = BlendSwapWebPageHack(self.widget)
		webWidget.setUrl(QtCore.QUrl('http://www.blendswap.com'))
		webWidget.setObjectName('assetlib_demo-webView')
		panel.addTab(webWidget,
					 qicons.apps.blender.getQIcon(),
					 'BlendSwap')
		panel.tabs['webWidget'] = webWidget
		return panel


class Page(asset_page.Page):
	__log = loggers.getLogger(__name__+'-assetlib_demo.Page')
	_loadManagerClass = LoadManager
	_config_overrides = asset_page.Page._config_overrides.copy()
	_config_overrides[c.PAGE_CLASSES] = _config_overrides[c.PAGE_CLASSES].copy()
	_config_overrides[c.PAGE_CLASSES]['gui'] = EntityPage_Gui
