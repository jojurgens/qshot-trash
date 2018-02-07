from qshot.qt import QtGui, QtCore, Qt

if __name__=='__main__':
	qtapp = QtGui.QApplication([])

from qshot.gui.pages.entity_page import EntityPage
import qshot.entities.asset.page.asset_menu as asset_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(EntityPage):
	page_type = 'Asset'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': asset_menu.ViewContextMenu,
	        'GridContextMenuX_module': asset_menu
	    },
	    'config': {
	        'auto_load': True,
	        'has_details': False,
	        'has_sidebar': True,
	        'sidebar_width': 280,
	        'has_subtabs': True,

	        'gridConfig': {
	            'defaultGrouping': 'type'
	        }
	        #'main_area_tabs': 'current' not in __file__,
	        #'gridConfig': {
	        #    'enableDrag': True,
	        #   'enableDrop': True
	        #}
	    }
	}
	__debug = register_logger(_LOGNAME).debug


class AssetWindow(QtGui.QMainWindow):
	_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_rcv_hide_info_popup = QtCore.pyqtSignal()
	def __init__(self, parent=None):
		self._tm = time.time()
		super(AssetWindow, self).__init__(parent)
		from qshot.gui.main_config import Config
		self.config_global = Config(self)
		self.page = Page(self,
		                 app_id = ('qScripts', 'qShot_2.4'),
		                 project = {'code': 'hakkebakke', 'id':958, 'config': {}},
		                 projectname = 'hakkebakke',
		                 config_global = self.config_global)
		self.setCentralWidget(self.page.widget)
		self.page.build()

	def showEvent(self, event):
		super(AssetWindow, self).showEvent(event)
		print 'SHOW WINDOW', round(time.time()-self._tm, 3)
		self.page.load()

	@classmethod
	def launch(cls):
		import qshot.qt.launch
		import qshot.startup
		#qshot.startup._save_session_info()
		qshot.qt.launch.launch(cls, dark=True)

if __name__=='__main__':
	import time
	tm = time.time()
	from qshot.gui.main_config import Config
	class AssetWindow(QtGui.QMainWindow):
		_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
		_sig_rcv_hide_info_popup = QtCore.pyqtSignal()
	window = AssetWindow(None)
	config = Config(window)
	window.config_global = config
	print config
	page = Page(window,
	            app_id = ('qScripts', 'qShot_2.4'),
	            project = {'code': 'HAC K SHIT', 'config': {}},
	            projectname = 'HACK  SHIT',
	            config_global = config)
	window.setCentralWidget(page.widget)
	page.build()
	window.show()
	print 'BUILD WINDOW', round(time.time()-tm, 3)
	qtapp.exec_()