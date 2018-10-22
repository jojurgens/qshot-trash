import qshot
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback as playback
import qshot.entities.playlist.page.playlist_menu as playlist_menu

import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)

from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.asset.page.asset_page as asset_page
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)+'-mayarigs'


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


##class LoadManager(entity_page.LoadManager):
##	#def __init__(self, *args, **kwargs):
##	#	super(LoadManager, self).__init__(*args, **kwargs)
##    #
##	#	# Help the IDE navigation:
##	#	assert isinstance(self.page, Page)
##
##	def gigaLoad(self,
##             filters = None,
##             FILTER_GETTER_HACK = None,
##             parentEntities=None,
##             clear=True,
##             force=False,
##             inject=None,
##             maintain_selection=True,
##             caller='Assetfile-page',
##             injectRows2018 = False,
##             step=''):
##		# Help the IDE navigation:
##		from qshot.gui.pages.entity_grid_load import GridLoader
##		from qshot.qgrid2.controller import Controller
##		assert isinstance(self.page.pageGrid, Controller)
##		assert isinstance(self.page.pageGrid.LOADER, GridLoader)
##
##		conditionHack = {'conditions': [['id', 'is_not', 0]],
##		                 'operator': 'all'}
##		self.page.pageGrid.LOADER.load17(conditionHack)


class Page(entity_page.EntityPage, playback.PlaybackMixin):
	__log = _loggers.register_logger(_LOGNAME+'.Page')
	_loadManagerClass = LoadManager
	_projectOverride = 'mayarigs'
	page_type = 'PlayItem'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	    'gridConfig2017': {
	        #'thumbnailRatio': 3.9,
	        #'defaultGrouping': 'seqname',
	        'gridConfig (page) hello': 398392,
	        'acceptDropXXX': True
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': False,
	        'auto_load': True,
	        'side_tabs': [('CustomTabTest', {'class': CustomTabTest,
	                                         'code': 'CustomTabTest',
	                                         'name': 'CustomTabTest',
	                                         'icon': qicons.actions.edit_document.QIcon,
	                                         'args': {}})]
	    }
	}
	_refactor_page_constructor = True

	def _buildRightPane(self):
		super(Page, self)._buildRightPane()
		webWidget = QtWebKit.QWebView(self.widget)
		webWidget.setObjectName('assetWebView')
		self.rightPane.tabWidget.addTab(webWidget,
		                                qicons.icons.publish.getQIcon(),
		                                'Info')
		return self.sidePanel