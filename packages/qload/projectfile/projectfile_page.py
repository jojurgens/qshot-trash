from __future__ import print_function, absolute_import
from qshot.qsix import basestring

from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
from qshot import constants as c
import qshot.gui.pages.entity_page
from qshot.config import default_projects

import qload
import qload.load as load
from . import projectfile_columns
from . import projectfile_entity_tabs
from . import projectfile_menu
from . import projectfile_toolbar
from . import projectfile_scratch
from . import projectfile_scratch as scratch


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishFile'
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

	def reloadGridFromPage(self, highlight=None, caller='', busyCursor='NOT IMPLEMENTED'):
		self._log.debug('')
		if not isinstance(caller, basestring):
			raise TypeError('caller')
		if highlight and not isinstance(highlight, int):
			raise TypeError('highlight')
		selectedCodes = [x['code'] for x in self.selectedEntities()]
		parentEntity, context = self._loadArguments_hack

		# bug: Select specific row is broken in BullShit 3.0
		# todo: Select row for same step as previous selection
		self.pageLoadFiles(parentEntity, context, selectFirstRow=True)
		##self.pageGrid.viewManager.selectRowsByKey('code', selectedCodes,
		##                                          blockSignals=False,
		##                                          highlight=highlight)

	def signal_from_subtab_2019(self, what, args):
		self._log.debug(what)
		self._command_delegator(what, args)

	def _command_delegator(self, operation, args):
		self._log.nag(operation)
		if 'entities' not in args:
			# cheap hack, should use signals and fanciness
			args['entities'] = self.selectedEntities()
		args['page'] = self
		self.app18.execute_command(operation, args)

	def receivedDrop(self, view, cell, dropped):
		self._log.debug('')
		if cell is None:
			self
		rowdata = cell._rowSourceData
		ctx = self.app18.context
		ctx.entity['id'] == rowdata['id']
		if ctx.step != rowdata['step']:
			self.pageGrid.viewManager.currentView.clearSelection(blockSignals=True)
			self.app18.set_context(rowdata)
		if dropped[0].startswith('qshot_drag'):
			# Hack: drop from ExplorerWidget contains custom text to facilitate dropping to Maya
			x, entity_type, operation, args, entries = dropped[0].split('|')
			entries = eval(entries)
			dropped = [x['path'] for x in entries]
		#self.app18.cmd.register_custom_file(files=dropped)

		self.app18.execute_command('register_custom_file', {'files': dropped})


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
