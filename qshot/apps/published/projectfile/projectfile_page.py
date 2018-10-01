from qshot.qt import QtGui,QtCore,Qt
import qshot.api as api
import qshot.gui.pages.entity_page
import projectfile_scratch as scratch
from qshot.config import default_projects

import qshot.apps.published as qload
import qshot.apps.published.load as load
import projectfile_columns
import projectfile_entity_tabs
import projectfile_menu
import projectfile_toolbar
import projectfile_scratch
import qshot.apps.published.load as load

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishFile'
	_refactor_page_constructor = True
	_log = _loggers.register_logger(_LOGNAME+'.Page')

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': projectfile_menu.ViewContextMenu,
	        'GridContextMenuX_module': projectfile_menu,
	        'columns': projectfile_columns,
	        'entity_tabs': projectfile_entity_tabs,
	        'toolbar': projectfile_toolbar,
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300,
	        'has_right_sidebar': True
	        },
	    'gridConfig2017': {
	        'enableDragXXX': 123,
	        'acceptDropXXX': 123,
	        'thumbnailRatio': 1.77777777,
	        'hello_0': 'Page._config_overrides'
	    }
	}
	def pageLoadFiles(self, parentEntities, context, selectFirstRow=True,
	                  emit_selection_changed=True):
		self._log.debug('')
		self._loadArguments_hack = (parentEntities, context)

		filters = self.toolBar.getFilters()
		# filter hack @9e4901
		# Simplify entity data so that it only contains what is needed.
		# Not really necessary, but makes debugging easier
		data = []
		for ent in parentEntities:
			entry = {}
			data.append(entry)
			for k in ('id','code','type','type','entity_type',
			          'project', 'path_root', 'path_ref'):
				entry[k] = ent.get(k)
			print entry

		files = load.load_filelist(self, data, context,
		                           filters=filters)

		#self.pageGrid.LOADER._beforeLoad(maintain_selection=True)
		self.pageGrid.LOADER.fillGrid(files,
									  emit_selection_changed = not selectFirstRow,
									  caller = 'publishfile_page.Page.load')

		# Select first, unless a previously saved selection has already been applied
		# DISABLED 2018-09-18 - This causes A LOT of crashing!
		if qload._CRAZYCRASH:
			if selectFirstRow and not self.pageGrid.selectedItems():
				self._log.warn('select row')
				v = self.pageGrid.view3()
				v.selectRows(0)
				self._log.nag('select row DONE')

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
		print what, args
		self._command_delegator(what, args)

	def _command_delegator(self, operation, args):
		self._log.nag(operation)
		# cheap hack, should use signals and fanciness
		if 'entities' not in args:
			args['entities'] = self.selectedEntities()
		args['page'] = self
		self.app18.execute_command(operation, args)


	def _on_received_drop(self, view, cell, dropped):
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

		self.app18.execute_command('register_custom_file', {'files':dropped})



##	def _command_dele gator2(self, what, args=None):
##		self.app18.execute_command(what, args)




def standalone(parent, config_global, config_page=None, gridConfig=None, app_id=None):
	if not config_global:
		from qshot.gui.main_config import Config
		config_global = Config(parent)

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
