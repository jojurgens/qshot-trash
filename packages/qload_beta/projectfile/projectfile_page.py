from __future__ import print_function, absolute_import

from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
from qshot import constants as c
import qshot.gui.pages.entity_page
from qshot.config import default_projects

from . import projectfile_columns
from . import projectfile_entity_tabs
from . import projectfile_menu
from . import projectfile_toolbar


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'ProjectFile'
	_log = loggers.getLogger(__name__+'.Page')
	_config_overrides = {
	    c.PAGE_CLASSES_WITH_OVERRIDES: {
	        c.QGRID_MENU: projectfile_menu.ViewContextMenu,
	        c.QGRID_COLUMNCONFIG: projectfile_columns.ColumnConfig,
	        c.PAGE_SUBTABS: projectfile_entity_tabs,
	        c.PAGE_TOOLBAR: projectfile_toolbar,
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300,
	        'has_right_sidebar': True
	        },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'hello_0': 'Page._config_overrides'
	    }
	}
	def signal_from_subtab_2019(self, what, args):
		self._log.debug(what)
		self._command_delegator(what, args)

	def _command_delegator(self, operation, args):
		self._log.nag(operation)
		if 'entities' not in args:
			# cheap hack, should use signals and fanciness
			args['entities'] = self.selectedEntities()
		args['page'] = self
		self.app18._qload_execute_command(operation, args)

	"""
	def receivedDrop(self, view, cell, dropped):
		self._log.debug('')
		rowdata = cell._rowSourceData
		ctx = self.app18.context
		ctx.entity['id'] == rowdata['id']
		if ctx.step != rowdata['step']:
			self.pageGrid.viewManager.currentView.clearSelection(blockSignals=True)
			self.app18.set_context(rowdata)
		if dropped[0].startswith('qshot_drag'):
			# Hack: drop from ExplorerWidget contains custom text to facilitate dropping to Maya
			x, entity_type, operation, args, entries = dropped[0].split('|')
			entries = eval(entries) # ok
			dropped = [x['path'] for x in entries]
		self.app18._qload_execute_command('register_custom_file', {'files': dropped})
	"""

def standalone(parent, config_global, config_page=None, gridConfig=None, app_id=None):
	if not config_global:
		from qshot.gui.main_config import GuiConfig
		config_global = GuiConfig(parent)

	page = Page(parent,
                app_id = app_id or ('qScripts', 'PublishFilePage'),
                project = default_projects['no_project'],
                projectname = default_projects['no_project']['code'],
	            #config_page = {'hello': 'publishfile_page.standalone()'},
                config_global = config_global,
                gridConfig = {'tiss': 'promp'})
	page.buildPage()
##	page.toolBar.view_buttons.hide()
##	page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
##	page.toolBar.view_buttons_menuButton.hide()
##	page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	return page


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	page = standalone(None, None)
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(page.widget)
	page.pageGrid.view3().show()
	page.widget.show()
	page.widget.resize(900, 600)
	qapp.exec_()
