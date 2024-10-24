import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt, _import_qtest
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.asset.page.asset_menu as asset_menu

from qshot import loggers

class Page(entity_page.EntityPage):
	page_type = 'Asset'

	_config_overrides = {
	    c.PAGE_CLASSES: {
			c.QGRID_MENU: asset_menu.ViewContextMenu
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1,
	        'defaultGrouping': 'category',
	        'gridConfig (page) hello': 87871
	    }
	}
	_log = loggers.getLogger(__name__)

	def _command_delegator(self, what, args):
		if what=='show_qsd_create_dialog':
			from qshot.filesys.create_files_gui import show_qsd_create_dialog
			show_qsd_create_dialog(self.widget, self.selectedEntities())
		else:
			super(Page, self)._command_delegator(what, args)


	def _qtTest(self):
		self.sidebar.boxes[c.sb_asset_type].listWidget.selectByValue(
			1, 'Char', emitSignals=True
		)
		self._qtTest_createButton()

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.asset(
	    conditions = {
	        'conditions': {
	            'conditions': [['code', 'is', ['kardemomme']]],
	            'operator': 'all'
	        }
	    },
	    has_sidebar=True,
	    has_movie=False,
	    auto_load=False,
	    has_subtabs=False
	)
